
import re

from app.recommendation.comparison import get_policy_comparison
from app.schemas.recommendations import (
    RecommendationPreference,
    RecommendationResponse,
    ProductScore,
    FeatureEvidence,
)


def _normalize_feature_key(value: str) -> str:
    """Normalize feature names into database feature keys."""
    return (
        value.strip()
        .lower()
        .replace(" ", "_")
        .replace("-", "_")
    )


def _parse_si_amounts(value: str | None) -> list[float]:
    """
    Convert documented sum-insured options into rupees.

    Supported examples:
    5L, 10 lakh, 1 Cr, 1.5 crore,
    ₹5,00,000 and Rs. 10,00,000.
    """

    if not value:
        return []

    amounts = []

    # Match lakh/crore notation.
    pattern = (
        r"(?<![\w.])"
        r"(\d+(?:\.\d+)?)\s*"
        r"(crores?|cr|lakhs?|lacs?|lac|l)\b"
    )

    for match in re.finditer(pattern, value.lower()):
        number = float(match.group(1))
        unit = match.group(2)

        if unit in ("crore", "crores", "cr"):
            number *= 10_000_000
        else:
            number *= 100_000

        amounts.append(number)

    # Match explicit currency notation.
    currency_pattern = (
        r"(?:₹|rs\.?\s*)"
        r"(\d{1,3}(?:,\d{2,3})+|\d+)"
    )

    for match in re.finditer(currency_pattern, value.lower()):
        number = float(match.group(1).replace(",", ""))
        amounts.append(number)

    return sorted(set(amounts))


def _eligible_evidence(
    evidence: list[FeatureEvidence],
    include_optional: bool,
) -> list[FeatureEvidence]:
    """Return verified evidence eligible for comparison."""

    eligible = []

    for item in evidence:

        if item.verification_status != "verified":
            continue

        if item.applicability == "unclear":
            continue

        if (
            item.applicability == "optional"
            and not include_optional
        ):
            continue

        eligible.append(item)

    return eligible


def _evaluate_sum_insured(
    evidence: list[FeatureEvidence],
    requested_amount: float,
) -> tuple[str, list[FeatureEvidence], str]:
    """
    Evaluate documented SI options.

    Returns:
        status: matched, unmatched, or unassessed
        evidence: supporting records
        explanation: human-readable reasoning
    """

    amounts = []

    for item in evidence:
        amounts.extend(_parse_si_amounts(item.value_text))

    amounts = sorted(set(amounts))

    if not amounts:
        return (
            "unassessed",
            [],
            "Sum insured could not be assessed because "
            "verified numeric options were unavailable.",
        )

    matching_options = [
        amount
        for amount in amounts
        if amount >= requested_amount
    ]

    if matching_options:
        selected_amount = min(matching_options)

        return (
            "matched",
            evidence,
            (
                "Verified sum-insured options include "
                f"₹{selected_amount:,.0f}, meeting or exceeding "
                f"your requested ₹{requested_amount:,.0f}. "
                "Confirm the selected option in the policy schedule."
            ),
        )

    highest_amount = max(amounts)

    return (
        "unmatched",
        evidence,
        (
            "The highest documented sum-insured option is "
            f"₹{highest_amount:,.0f}, below your requested "
            f"₹{requested_amount:,.0f}."
        ),
    )

def _evaluate_treatment_limit(
    evidence: list[FeatureEvidence],
    treatment_key: str,
    requested_si: float | None,
    minimum_limit: float | None,
) -> tuple[str, list[FeatureEvidence], str]:
    """
    Evaluate a treatment-specific limit using structured policy data.

    Missing evidence is unassessed, not unmatched.
    """

    if requested_si is None:
        return (
            "unassessed",
            [],
            f"{treatment_key}: Sum Insured is required to evaluate "
            "the treatment-specific limit.",
        )

    for item in evidence:

        conditions = item.conditions or {}

        # Table containing limits for multiple SI tiers.
        limits_by_si = conditions.get("limits_by_sum_insured", {})

        # Handle explicit up-to-SI treatments.
        unlimited_treatments = conditions.get("up_to_sum_insured", [])

        if treatment_key in unlimited_treatments:
            return (
                "matched",
                [item],
                f"{treatment_key}: policy wording lists this treatment "
                "as covered up to Sum Insured. Confirm applicable terms.",
            )

        if not isinstance(limits_by_si, dict):
            continue

        # Find exact requested SI tier.
        tier = limits_by_si.get(str(int(requested_si)))

        if not isinstance(tier, dict):
            continue

        treatment_limit = tier.get(treatment_key)

        if not isinstance(treatment_limit, (int, float)):
            continue

        if minimum_limit is None:
            return (
                "matched",
                [item],
                f"{treatment_key}: documented limit is "
                f"₹{treatment_limit:,.0f} for Sum Insured "
                f"₹{requested_si:,.0f}.",
            )

        if treatment_limit >= minimum_limit:
            return (
                "matched",
                [item],
                f"{treatment_key}: documented limit is "
                f"₹{treatment_limit:,.0f}, meeting your minimum "
                f"of ₹{minimum_limit:,.0f}.",
            )

        return (
            "unmatched",
            [item],
            f"{treatment_key}: documented limit is "
            f"₹{treatment_limit:,.0f}, below your minimum "
            f"of ₹{minimum_limit:,.0f}.",
        )

    return (
        "unassessed",
        [],
        f"{treatment_key}: no verified treatment-specific limit "
        "was found for the requested Sum Insured.",
    )

def generate_recommendations(
    preferences: RecommendationPreference,
) -> RecommendationResponse:
    """
    Generate explainable recommendations from verified evidence.

    Important:
    - Missing evidence is not treated as a negative.
    - Optional evidence is excluded unless requested.
    - Sum insured is evaluated against documented numeric options.
    - Scores represent matches among assessed criteria only.
    """

    comparison = get_policy_comparison()

    requested_features = list(
        dict.fromkeys(
            _normalize_feature_key(feature)
            for feature in preferences.preferred_features
            if feature.strip()
        )
    )

    requested_criteria = (
        (1 if preferences.sum_insured is not None else 0)
        + len(requested_features)
        + len(preferences.treatment_requirements)
    )

    results = []

    for product in comparison.products:

        matched_features = []
        unmatched_features = []
        unassessed_features = []

        explanations = []
        supporting_evidence = []

        assessed_criteria = 0
        matched_criteria = 0

        # ------------------------------------------
        # Criterion 1: Actual sum-insured matching
        # ------------------------------------------

        if preferences.sum_insured is not None:

            si_evidence = _eligible_evidence(
                product.features.get("sum_insured", []),
                preferences.include_optional_benefits,
            )

            status, evidence, explanation = _evaluate_sum_insured(
                si_evidence,
                preferences.sum_insured,
            )

            explanations.append(explanation)

            if status == "matched":
                assessed_criteria += 1
                matched_criteria += 1

                matched_features.append("sum_insured")
                supporting_evidence.extend(evidence)

            elif status == "unmatched":
                assessed_criteria += 1

                unmatched_features.append("sum_insured")
                supporting_evidence.extend(evidence)

            else:
                unassessed_features.append("sum_insured")

        # ------------------------------------------
        # Criterion 2: Preferred policy features
        # ------------------------------------------

        for feature_key in requested_features:

            evidence = _eligible_evidence(
                product.features.get(feature_key, []),
                preferences.include_optional_benefits,
            )

            if not evidence:
                unassessed_features.append(feature_key)

                explanations.append(
                    f"{feature_key}: insufficient eligible verified "
                    "evidence; excluded from scoring."
                )

                continue

            assessed_criteria += 1
            matched_criteria += 1

            matched_features.append(feature_key)
            supporting_evidence.extend(evidence)

            applicability_types = {
                item.applicability
                for item in evidence
            }

            if "conditional" in applicability_types:
                explanations.append(
                    f"{feature_key}: verified evidence exists, "
                    "but the benefit is subject to conditions."
                )

            elif "variant_specific" in applicability_types:
                explanations.append(
                    f"{feature_key}: verified evidence exists, "
                    "but availability depends on the selected variant."
                )

            elif "optional" in applicability_types:
                explanations.append(
                    f"{feature_key}: verified optional benefit found."
                )

            else:
                explanations.append(
                    f"{feature_key}: verified policy evidence found."
                )

        # ------------------------------------------
        # Transparent score and evidence coverage
        # ------------------------------------------
        
        # ------------------------------------------
        # Criterion 3: Treatment-specific limits
        # ------------------------------------------

        for requirement in preferences.treatment_requirements:

            treatment_key = _normalize_feature_key(
                requirement.treatment_key
            )

            treatment_evidence = _eligible_evidence(
                product.features.get("modern_treatment", []),
                preferences.include_optional_benefits,
            )

            status, evidence, explanation = _evaluate_treatment_limit(
                evidence=treatment_evidence,
                treatment_key=treatment_key,
                requested_si=preferences.sum_insured,
                minimum_limit=requirement.minimum_limit,
            )

            explanations.append(explanation)

            criterion_name = f"treatment:{treatment_key}"

            if status == "matched":
                assessed_criteria += 1
                matched_criteria += 1
                matched_features.append(criterion_name)
                supporting_evidence.extend(evidence)

            elif status == "unmatched":
                assessed_criteria += 1
                unmatched_features.append(criterion_name)
                supporting_evidence.extend(evidence)

            else:
                unassessed_features.append(criterion_name)

        score = (
            round(
                matched_criteria / assessed_criteria * 100,
                2,
            )
            if assessed_criteria
            else 0.0
        )

        evidence_coverage = (
            round(
                assessed_criteria / requested_criteria * 100,
                2,
            )
            if requested_criteria
            else 0.0
        )

        if not assessed_criteria:
            explanations.append(
                "No requested criteria could be assessed. "
                "A score of zero does not indicate poor coverage."
            )

        # ------------------------------------------
        # Deduplicate supporting evidence
        # ------------------------------------------

        unique_evidence = []
        seen = set()

        for item in supporting_evidence:

            key = (
                item.feature_key,
                item.source_chunk_id,
                item.source_page,
            )

            if key not in seen:
                seen.add(key)
                unique_evidence.append(item)

        # ------------------------------------------
        # Build product recommendation
        # ------------------------------------------

        results.append(
            ProductScore(
                product_id=product.product_id,
                product_name=product.product_name,
                score=score,
                assessed_criteria=assessed_criteria,
                total_requested_criteria=requested_criteria,
                unassessed_criteria=unassessed_features,
                evidence_coverage_pct=evidence_coverage,
                matched_features=matched_features,
                unmatched_features=unmatched_features,
                explanation=explanations,
                evidence=unique_evidence,
            )
        )

    # ------------------------------------------
    # Sort by evidence coverage, then fit score
    # ------------------------------------------

    results.sort(
        key=lambda item: (
            item.evidence_coverage_pct,
            item.score,
            item.assessed_criteria,
        ),
        reverse=True,
    )

    return RecommendationResponse(
        recommendations=results,
    )

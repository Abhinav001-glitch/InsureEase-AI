
from app.recommendation.comparison import get_policy_comparison
from app.schemas.recommendations import FeatureEvidence


DEDUCTIBLE_KEYS = {"deductible"}

APPLICABILITY_GROUPS = (
    "base",
    "conditional",
    "optional",
    "variant_specific",
)


def _build_deductible_evidence(
    evidence: list[FeatureEvidence],
) -> list[dict]:
    """Build records from verified deductible evidence only."""

    records = []

    for item in evidence:
        if item.verification_status != "verified":
            continue

        if item.applicability == "unclear":
            continue

        text = " ".join([
            item.value_text or "",
            item.evidence_text or "",
        ]).lower()

        if "aggregate" in text:
            deductible_basis = "aggregate"
        else:
            deductible_basis = "not_specified"

        records.append({
            "feature_key": item.feature_key,
            "value_text": item.value_text,
            "applicability": item.applicability,
            "deductible_basis": deductible_basis,
            "source_page": item.source_page,
            "source_chunk_id": item.source_chunk_id,
            "evidence_text": item.evidence_text,
        })

    return records


def compare_deductibles(
    include_optional: bool = False,
) -> list[dict]:
    """
    Compare verified deductible provisions.

    Base references are not automatically interpreted as
    mandatory deductible obligations.

    Optional provisions are hidden by default.
    Missing evidence is not interpreted as zero deductible.
    """

    comparison = get_policy_comparison()
    results = []

    visible_groups = (
        APPLICABILITY_GROUPS
        if include_optional
        else ("base", "conditional")
    )

    for product in comparison.products:
        all_records = []

        for feature_key in DEDUCTIBLE_KEYS:
            evidence = product.features.get(feature_key, [])

            all_records.extend(
                _build_deductible_evidence(evidence)
            )

        records_by_applicability = {
            group: [
                item
                for item in all_records
                if item["applicability"] == group
            ]
            for group in APPLICABILITY_GROUPS
        }

        visible_records = {
            group: records_by_applicability[group]
            for group in visible_groups
        }

        base_records = records_by_applicability["base"]

        if base_records:
            base_classification = "base_evidence_present"
        else:
            base_classification = "not_verified"

        results.append({
            "product_id": product.product_id,
            "insurer": product.insurer,
            "product_name": product.product_name,
            "base_classification": base_classification,
            "records_by_applicability": visible_records,
            "status": (
                "verified"
                if any(records_by_applicability.values())
                else "not_verified"
            ),
        })

    return results

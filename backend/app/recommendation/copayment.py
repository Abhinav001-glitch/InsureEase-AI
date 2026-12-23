
from app.recommendation.comparison import get_policy_comparison
from app.schemas.recommendations import FeatureEvidence


COPAYMENT_KEYS = {"copayment"}

APPLICABILITY_GROUPS = (
    "base",
    "conditional",
    "optional",
    "variant_specific",
)


def _build_copayment_evidence(
    evidence: list[FeatureEvidence],
) -> list[dict]:
    """Keep only verified, classifiable copayment evidence."""

    records = []

    for item in evidence:
        if item.verification_status != "verified":
            continue

        if item.applicability == "unclear":
            continue

        records.append({
            "feature_key": item.feature_key,
            "value_text": item.value_text,
            "applicability": item.applicability,
            "source_page": item.source_page,
            "source_chunk_id": item.source_chunk_id,
            "evidence_text": item.evidence_text,
        })

    return records


def _classify_base_copayment(records: list[dict]) -> str:
    """Classify only explicit base copayment evidence."""

    base_records = [
        item
        for item in records
        if item["applicability"] == "base"
    ]

    if not base_records:
        return "not_verified"

    return "verified_base_copayment"


def compare_copayments(include_optional: bool = False) -> list[dict]:
    """
    Compare verified copayment evidence across products.

    Conditional and optional copayments remain separate.
    Missing evidence is never interpreted as zero copayment.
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

        for feature_key in COPAYMENT_KEYS:
            evidence = product.features.get(feature_key, [])
            all_records.extend(
                _build_copayment_evidence(evidence)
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

        base_classification = _classify_base_copayment(
            all_records
        )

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

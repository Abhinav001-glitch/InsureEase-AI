
from app.recommendation.comparison import get_policy_comparison
from app.schemas.recommendations import FeatureEvidence


ROOM_RENT_KEYS = {
    "room_rent_limit",
    "room_rent_modification",
}

APPLICABILITY_GROUPS = (
    "base",
    "conditional",
    "optional",
    "variant_specific",
)


def _build_room_evidence(
    evidence: list[FeatureEvidence],
) -> list[dict]:

    records = []

    for item in evidence:
        if item.verification_status != "verified":
            continue

        if item.applicability == "unclear":
            continue

        records.append({
            "feature_key": item.feature_key,
            "applicability": item.applicability,
            "value_text": item.value_text,
            "source_page": item.source_page,
            "source_chunk_id": item.source_chunk_id,
            "evidence_text": item.evidence_text,
        })

    return records


def _classify_base_room_rent(
    records: list[dict],
) -> str:

    base_records = [
        item for item in records
        if item["applicability"] == "base"
        and item["feature_key"] == "room_rent_limit"
    ]

    if not base_records:
        return "not_verified"

    values = [
        (item.get("value_text") or "").lower()
        for item in base_records
    ]

    if any("no limit" in value for value in values):
        return "no_separate_room_rent_limit"

    if any(
        term in value
        for value in values
        for term in (
            "private single",
            "twin sharing",
            "single private",
        )
    ):
        return "room_category_restriction"

    return "verified_restriction_unspecified"


def compare_room_rent(
    include_optional: bool = False,
) -> list[dict]:

    comparison = get_policy_comparison()
    results = []

    for product in comparison.products:

        all_records = []

        for feature_key in ROOM_RENT_KEYS:
            evidence = product.features.get(feature_key, [])

            all_records.extend(
                _build_room_evidence(evidence)
            )

        records_by_applicability = {
            group: [
                item for item in all_records
                if item["applicability"] == group
            ]
            for group in APPLICABILITY_GROUPS
        }

        base_classification = _classify_base_room_rent(
            all_records
        )

        visible_groups = (
            APPLICABILITY_GROUPS
            if include_optional
            else ("base", "conditional")
        )

        visible_records = {
            group: records_by_applicability[group]
            for group in visible_groups
        }

        results.append({
            "product_id": product.product_id,
            "insurer": product.insurer,
            "product_name": product.product_name,
            "base_classification": base_classification,
            "records_by_applicability": visible_records,
            "status": (
                "verified"
                if records_by_applicability["base"]
                else "not_verified"
            ),
        })

    return results

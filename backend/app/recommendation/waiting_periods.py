
import re

from app.recommendation.comparison import get_policy_comparison


WAITING_PERIOD_KEYS = {
    "initial_waiting_period",
    "specific_disease_waiting_period",
    "pre_existing_disease_waiting_period",
}

APPLICABILITY_CATEGORIES = (
    "base",
    "conditional",
    "optional",
    "variant_specific",
)


def _parse_duration_months(value: str | None) -> float | None:
    """Extract an explicitly stated duration and convert it to months."""

    if not value:
        return None

    text = value.lower()

    day_match = re.search(r"(\d+(?:\.\d+)?)\s*days?\b", text)
    if day_match:
        return float(day_match.group(1)) / 30.4375

    month_match = re.search(r"(\d+(?:\.\d+)?)\s*months?\b", text)
    if month_match:
        return float(month_match.group(1))

    year_match = re.search(r"(\d+(?:\.\d+)?)\s*years?\b", text)
    if year_match:
        return float(year_match.group(1)) * 12

    return None


def _get_waiting_period_evidence(evidence: list) -> list:
    """Keep verified evidence with a known applicability classification."""

    return [
        item
        for item in evidence
        if (
            item.verification_status == "verified"
            and item.applicability in APPLICABILITY_CATEGORIES
        )
    ]


def compare_waiting_periods(
    include_optional: bool = True,
) -> list[dict]:
    """
    Return explicitly extracted waiting-period durations.

    Base, conditional, optional and variant-specific records remain
    distinguishable. No missing duration is inferred from policy text.
    """

    comparison = get_policy_comparison()
    results = []

    for product in comparison.products:
        product_result = {
            "product_id": product.product_id,
            "insurer": product.insurer,
            "product_name": product.product_name,
            "waiting_periods": {},
        }

        for feature_key in WAITING_PERIOD_KEYS:
            evidence = _get_waiting_period_evidence(
                product.features.get(feature_key, [])
            )

            records = []

            for item in evidence:
                if (
                    item.applicability == "optional"
                    and not include_optional
                ):
                    continue

                duration = _parse_duration_months(item.value_text)

                # A verified feature without an explicit duration
                # is not enough to establish a waiting-period length.
                if duration is None:
                    continue

                records.append({
                    "duration_months": round(duration, 2),
                    "applicability": item.applicability,
                    "value_text": item.value_text,
                    "source_page": item.source_page,
                    "source_chunk_id": item.source_chunk_id,
                    "evidence_text": item.evidence_text,
                })

            records_by_applicability = {
                category: [
                    record
                    for record in records
                    if record["applicability"] == category
                ]
                for category in APPLICABILITY_CATEGORIES
            }

            product_result["waiting_periods"][feature_key] = {
                "records": records,
                "records_by_applicability": records_by_applicability,
                "status": "verified" if records else "not_verified",
            }

        results.append(product_result)

    return results

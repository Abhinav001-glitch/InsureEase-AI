
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from app.services.feature_extractor import (
    evidence_supports_feature,
    hospitalization_duration_is_complete,
    sum_insured_values_are_complete,
)


def check(name, actual, expected):
    status = "PASS" if actual == expected else "FAIL"
    print(f"{status} | {name} | Expected: {expected} | Actual: {actual}")
    return actual == expected


def main():
    tests = []

    tests.append(check(
        "Copayment evidence",
        evidence_supports_feature(
            "copayment",
            "Co-payment of 10% shall apply."
        ),
        True
    ))

    tests.append(check(
        "Pre-hospitalization evidence",
        evidence_supports_feature(
            "pre_hospitalization",
            "Medical expenses incurred 60 days before hospitalization."
        ),
        True
    ))

    tests.append(check(
        "Post-hospitalization evidence",
        evidence_supports_feature(
            "post_hospitalization",
            "Expenses for 180 days after discharge."
        ),
        True
    ))

    tests.append(check(
        "Ambulance evidence",
        evidence_supports_feature(
            "ambulance_cover",
            "Emergency road ambulance expenses are covered."
        ),
        True
    ))

    tests.append(check(
        "ReAssure X evidence",
        evidence_supports_feature(
            "reassure_x",
            "ReAssureX benefit is triggered after the first paid claim."
        ),
        True
    ))

    tests.append(check(
        "Pre-hospitalization duration completeness",
        hospitalization_duration_is_complete(
            "pre_hospitalization",
            "60 days",
            "Covered for 60 days before hospitalization."
        ),
        True
    ))

    tests.append(check(
        "Reject missing hospitalization duration",
        hospitalization_duration_is_complete(
            "pre_hospitalization",
            "Covered before hospitalization",
            "Covered for 60 days before hospitalization."
        ),
        False
    ))

    tests.append(check(
        "Reject incomplete sum insured amounts",
        sum_insured_values_are_complete(
            "5 lakh",
            "Sum insured options are Rs. 5 lakh and Rs. 10 lakh."
        ),
        False
    ))

    print("\n" + "=" * 65)
    print(f"RESULT: {sum(tests)}/{len(tests)} passed")


if __name__ == "__main__":
    main()

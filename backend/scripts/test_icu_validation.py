
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from app.services.feature_extractor import evidence_supports_feature


TEST_CASES = [
    (
        "Generic ICU definition",
        "ICU means Intensive Care Unit with dedicated medical staff.",
        False,
    ),
    (
        "ICU percentage limit",
        "ICU expenses shall be limited to 2% of the sum insured.",
        True,
    ),
    (
        "Maximum ICU charge",
        "Maximum ICU charges payable shall not exceed Rs. 10,000 per day.",
        True,
    ),
    (
        "ICU per-day cap",
        "ICU room charges are capped at Rs. 5,000 per day.",
        True,
    ),
    (
        "Unrelated fraud clause",
        "Any fraudulent claim shall result in forfeiture of all benefits.",
        False,
    ),
    (
        "ICU definition with nursing charges",
        "ICU expenses include ICU bed, critical care nursing and intensivist charges.",
        False,
    ),
]


def main():
    passed = 0

    print("\nICU VALIDATION TESTS")
    print("=" * 65)

    for name, evidence, expected in TEST_CASES:
        actual = evidence_supports_feature("icu_limit", evidence)
        success = actual == expected

        if success:
            passed += 1

        print(
            f"{'PASS' if success else 'FAIL'} | "
            f"{name} | Expected: {expected} | Actual: {actual}"
        )

    print("=" * 65)
    print(f"RESULT: {passed}/{len(TEST_CASES)} passed")


if __name__ == "__main__":
    main()

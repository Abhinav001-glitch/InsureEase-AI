
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from app.services.feature_extractor import get_candidate_chunks


INSURERS = [
    "care_health",
    "hdfc_ergo",
    "star_health",
    "niva_bupa",
]


def main():
    print("\nCANDIDATE RETRIEVAL SUMMARY")
    print("=" * 65)

    total = 0

    for insurer in INSURERS:
        chunks = get_candidate_chunks(insurer, limit=1000)

        counts = {
            "customer_information_sheet": 0,
            "policy_wording": 0,
            "brochure": 0,
        }

        for chunk in chunks:
            doc_type = chunk["document_type"]
            if doc_type in counts:
                counts[doc_type] += 1

        total += len(chunks)

        print(f"\n{insurer.upper()}")
        print(f"Total candidates: {len(chunks)}")
        print(f"CIS: {counts['customer_information_sheet']}")
        print(f"Policy wording: {counts['policy_wording']}")
        print(f"Brochure: {counts['brochure']}")

    print("\n" + "=" * 65)
    print(f"TOTAL CANDIDATE CHUNKS: {total}")


if __name__ == "__main__":
    main()


import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from app.services.feature_extractor import (
    get_product_chunks,
    get_candidate_chunks,
    evidence_supports_feature,
)

CHECKS = {
    "care_health": ["icu_limit"],
    "hdfc_ergo": ["icu_limit"],
    "star_health": [
        "post_hospitalization",
        "specific_disease_waiting_period",
        "day_care_treatment",
    ],
    "niva_bupa": ["icu_limit"],
}


def main():
    for insurer, feature_keys in CHECKS.items():
        all_chunks = get_product_chunks(insurer)
        candidates = get_candidate_chunks(insurer, limit=1000)

        candidate_ids = {
            chunk["chunk_id"] for chunk in candidates
        }

        print(f"\n{'=' * 65}")
        print(insurer.upper())

        for key in feature_keys:
            missed = [
                chunk for chunk in all_chunks
                if chunk["chunk_id"] not in candidate_ids
                and evidence_supports_feature(
                    key, chunk["text"]
                )
            ]

            print(f"\n{key}: {len(missed)} missed chunks")

            for chunk in missed[:3]:
                print(
                    f"\nPage {chunk['page_number']} | "
                    f"{chunk['document_type']} | "
                    f"{chunk['chunk_id']}"
                )
                print(chunk["text"][:650].replace("\n", " "))


if __name__ == "__main__":
    main()

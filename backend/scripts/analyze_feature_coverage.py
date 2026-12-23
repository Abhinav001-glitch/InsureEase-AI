
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from app.services.feature_extractor import (
    get_product_chunks,
    get_candidate_chunks,
    FEATURE_CATEGORIES,
    evidence_supports_feature,
)

INSURERS = [
    "care_health",
    "hdfc_ergo",
    "star_health",
    "niva_bupa",
]


def main():
    for insurer in INSURERS:
        all_chunks = get_product_chunks(insurer)
        candidates = get_candidate_chunks(insurer, limit=1000)

        print(f"\n{'=' * 60}")
        print(insurer.upper())
        print(f"All chunks: {len(all_chunks)}")
        print(f"Candidate chunks: {len(candidates)}")
        print("-" * 60)

        for key in FEATURE_CATEGORIES:
            all_matches = [
                c for c in all_chunks
                if evidence_supports_feature(key, c["text"])
            ]

            candidate_matches = [
                c for c in candidates
                if evidence_supports_feature(key, c["text"])
            ]

            if all_matches:
                status = (
                    "RETRIEVED"
                    if candidate_matches
                    else "MISSED BY RETRIEVAL"
                )
                print(
                    f"{key}: {len(all_matches)} full-document "
                    f"matches | {len(candidate_matches)} candidates "
                    f"| {status}"
                )
            else:
                print(f"{key}: NO TEXTUAL MATCH FOUND")


if __name__ == "__main__":
    main()


from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from app.services.feature_extractor import get_candidate_chunks

TARGETS = {
    "hdfc_ergo": ["chunk_00268", "chunk_00269"],
    "niva_bupa": ["chunk_00501"],
}

for insurer, target_ids in TARGETS.items():

    print("\n" + "=" * 70)
    print(f"INSURER: {insurer.upper()}")
    print("=" * 70)

    chunks = get_candidate_chunks(insurer, limit=30)

    for chunk in chunks:

        if chunk["chunk_id"] not in target_ids:
            continue

        print("\n" + "-" * 60)
        print(f"Chunk ID: {chunk['chunk_id']}")
        print(f"Document: {chunk['document_type']}")
        print(f"Page: {chunk['page_number']}")
        print("\nORIGINAL SOURCE TEXT:\n")
        print(chunk["text"])

print("\nInspection completed.")

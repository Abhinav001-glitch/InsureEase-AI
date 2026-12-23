
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from app.services.feature_extractor import (
    get_candidate_chunks,
    extract_features_from_chunk,
)

insurer = "care_health"

chunks = get_candidate_chunks(insurer, limit=30)

chunk = next(
    item for item in chunks
    if item["chunk_id"] == "chunk_00010"
)

if not chunks:
    raise RuntimeError("No candidate chunks found")

chunk = chunks[0]

print("=" * 60)
print("INSUREEASE AI - SINGLE CHUNK EXTRACTION")
print("=" * 60)

print(f"Insurer: {chunk['insurer']}")
print(f"Product: {chunk['product']}")
print(f"Document: {chunk['document_type']}")
print(f"Page: {chunk['page_number']}")
print(f"Chunk ID: {chunk['chunk_id']}")

print("\nExtracting policy features...")

features = extract_features_from_chunk(chunk)

print(f"\nVerified features extracted: {len(features)}")

for feature in features:
    print("\n" + "-" * 50)
    print(f"Feature: {feature.feature_name}")
    print(f"Key: {feature.feature_key}")
    print(f"Value: {feature.value_text}")
    print(f"Applicability: {feature.applicability}")
    print(f"Page: {feature.source_page}")
    print(f"Evidence: {feature.evidence_text}")

print("\nSingle extraction test completed!")


from pathlib import Path
import sys

# Add backend directory to Python path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from app.schemas.policy_features import (
    ExtractedFeature,
    FeatureExtractionResult
)

feature = ExtractedFeature(
    feature_key="pre_hospitalization",
    feature_name="Pre-hospitalization expenses",
    value_text="Covered for 60 days",
    applicability="conditional",
    source_chunk_id="care_health_001",
    source_document_type="policy_wording",
    source_filename="policy_wording.pdf",
    source_page=17,
    evidence_text="Medical expenses incurred 60 days before hospitalization.",
    confidence=0.95
)

result = FeatureExtractionResult(
    insurer="care_health",
    product_name="Care Supreme",
    features=[feature]
)

print(result.model_dump_json(indent=2))
print("\nPolicy feature schema test passed!")

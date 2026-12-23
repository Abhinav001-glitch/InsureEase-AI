
from typing import Any, Literal

from pydantic import BaseModel, Field


Applicability = Literal[
    "base",
    "optional",
    "variant_specific",
    "conditional",
    "unclear"
]


class ExtractedFeature(BaseModel):
    feature_key: str = Field(min_length=2, max_length=100)
    feature_name: str = Field(min_length=2, max_length=200)

    value_text: str | None = None
    numeric_value: float | None = None
    unit: str | None = None

    conditions: dict[str, Any] = Field(default_factory=dict)

    applicability: Applicability = "unclear"

    source_chunk_id: str
    source_document_type: str
    source_filename: str
    source_page: int = Field(gt=0)

    evidence_text: str = Field(min_length=5)

    confidence: float | None = Field(default=None, ge=0, le=1)


class FeatureExtractionResult(BaseModel):
    insurer: str
    product_name: str
    features: list[ExtractedFeature] = Field(default_factory=list)

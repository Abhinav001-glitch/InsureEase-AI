
from typing import Any, Literal

from pydantic import BaseModel, Field


Applicability = Literal[
    "base",
    "optional",
    "variant_specific",
    "conditional",
    "unclear",
]

VerificationStatus = Literal[
    "verified",
    "not_verified",
]


class FeatureEvidence(BaseModel):
    feature_key: str
    feature_name: str | None = None
    value_text: str | None = None

    conditions: dict[str, Any] = Field(default_factory=dict)

    applicability: Applicability = "unclear"

    source_page: int | None = None
    source_chunk_id: str | None = None
    evidence_text: str | None = None

    verification_status: VerificationStatus = "verified"


class ProductComparison(BaseModel):
    product_id: int
    insurer: str
    product_name: str
    product_variant: str | None = None
    policy_uin: str | None = None

    features: dict[str, list[FeatureEvidence]] = Field(
        default_factory=dict
    )


class ComparisonResponse(BaseModel):
    products: list[ProductComparison]
    compared_features: list[str] = Field(default_factory=list)
    disclaimer: str = (
        "This comparison is informational. Actual coverage depends on "
        "the issued policy schedule, applicable terms, conditions, "
        "exclusions and endorsements."
    )

class TreatmentLimitPreference(BaseModel):
    treatment_key: str = Field(min_length=2, max_length=100)
    minimum_limit: float | None = Field(default=None, gt=0)

class RecommendationPreference(BaseModel):
    treatment_requirements: list[TreatmentLimitPreference] = Field(
        default_factory=list
    )
    sum_insured: float | None = Field(default=None, gt=0)
    preferred_features: list[str] = Field(default_factory=list)
    include_optional_benefits: bool = False



class ProductScore(BaseModel):
    product_id: int
    product_name: str

    score: float = Field(ge=0, le=100)

    assessed_criteria: int = 0
    total_requested_criteria: int = 0
    unassessed_criteria: list[str] = Field(default_factory=list)
    evidence_coverage_pct: float = Field(default=0, ge=0, le=100)

    matched_features: list[str] = Field(default_factory=list)
    unmatched_features: list[str] = Field(default_factory=list)

    explanation: list[str] = Field(default_factory=list)
    evidence: list[FeatureEvidence] = Field(default_factory=list)


class RecommendationResponse(BaseModel):
    recommendations: list[ProductScore]
    disclaimer: str = (
        "Scores are based on available verified policy information "
        "and the stated preferences. They are not a guarantee of "
        "coverage, claim approval or suitability."
    )

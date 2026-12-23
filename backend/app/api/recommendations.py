from fastapi import APIRouter, HTTPException, Query

from app.recommendation.comparison import get_policy_comparison
from app.recommendation.waiting_periods import compare_waiting_periods
from app.recommendation.room_rent import compare_room_rent
from app.recommendation.copayment import compare_copayments
from app.recommendation.deductibles import compare_deductibles
from app.schemas.recommendations import ComparisonResponse
from app.recommendation.restoration import compare_restoration
from app.recommendation.bonuses import compare_bonuses
from app.schemas.recommendations import (
    ComparisonResponse,
    RecommendationPreference,
)
from app.recommendation.scoring import generate_recommendations



router = APIRouter(
    prefix="/api/recommendations",
    tags=["Recommendations"],
)


@router.get(
    "/compare",
    response_model=ComparisonResponse,
)
def compare_policies():
    """
    Compare all insurance products using verified
    policy features stored in PostgreSQL.
    """

    try:
        return get_policy_comparison()

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to compare policies: {str(exc)}",
        )


@router.get("/waiting-periods")
def get_waiting_period_comparison(
    include_optional: bool = Query(
        default=False,
        description="Include optional waiting-period modifications.",
    ),
):
    """
    Compare verified initial, specified-disease and
    pre-existing-disease waiting periods.

    Base, conditional, optional and variant-specific
    evidence are kept separate.
    """

    try:
        return {
            "include_optional": include_optional,
            "products": compare_waiting_periods(
                include_optional=include_optional,
            ),
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to compare waiting periods: {str(exc)}",
        )

@router.get("/room-rent")
def get_room_rent_comparison(
    include_optional: bool = Query(
        default=False,
        description="Include optional room-rent modifications.",
    ),
):
    """
    Compare verified room-rent limits and modifications.
    """

    try:
        return {
            "include_optional": include_optional,
            "products": compare_room_rent(
                include_optional=include_optional,
            ),
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to compare room-rent limits: {str(exc)}",
        )

@router.get("/copayments")
def get_copayment_comparison(
    include_optional: bool = Query(
        default=False,
        description="Include optional copayment provisions."
    )
):
    try:
        return {
            "include_optional": include_optional,
            "products": compare_copayments(
                include_optional=include_optional
            ),
        }
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to compare copayments: {str(exc)}"
        )

@router.get("/deductibles")
def get_deductible_comparison(
    include_optional: bool = Query(
        default=False,
        description="Include optional deductible provisions."
    )
):
    try:
        return {
            "include_optional": include_optional,
            "products": compare_deductibles(
                include_optional=include_optional
            ),
        }
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to compare deductibles: {str(exc)}"
        )

@router.get("/restoration")
def get_restoration_comparison(
    include_optional: bool = Query(
        default=False,
        description="Include optional restoration benefits."
    )
):
    try:
        return {
            "include_optional": include_optional,
            "products": compare_restoration(
                include_optional=include_optional
            ),
        }
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to compare restoration benefits: {str(exc)}"
        )

@router.get("/bonuses")
def get_bonus_comparison(
    include_optional: bool = Query(
        default=False,
        description="Include optional no-claim and cumulative bonus provisions."
    )
):
    try:
        return {
            "include_optional": include_optional,
            "products": compare_bonuses(
                include_optional=include_optional
            ),
        }
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to compare bonus benefits: {str(exc)}"
        )

@router.post("/generate")
def create_recommendations(
    preferences: RecommendationPreference,
):
    """
    Generate explainable policy recommendations
    using verified policy evidence.
    """

    try:
        return generate_recommendations(preferences)

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to generate recommendations: {str(exc)}",
        )
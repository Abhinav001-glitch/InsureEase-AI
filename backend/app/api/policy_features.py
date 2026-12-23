from typing import Any, Literal

import psycopg
from psycopg.rows import dict_row
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from app.services.feature_extractor import DATABASE_URL


router = APIRouter(
    prefix="/api/policy-features",
    tags=["Policy Features"],
)


class FeatureReviewRequest(BaseModel):
    verification_status: Literal["verified", "rejected"]

    feature_name: str | None = Field(default=None, min_length=2, max_length=200)
    value_text: str | None = None
    applicability: Literal[
        "base", "optional", "variant_specific", "conditional", "unclear"
    ] | None = None
    conditions: dict[str, Any] | None = None


@router.get("/pending")
def get_pending_features(
    product_id: int | None = Query(default=None, gt=0),
    upload_id: str | None = Query(default=None, min_length=32, max_length=32),
):
    if not DATABASE_URL:
        raise HTTPException(status_code=500, detail="DATABASE_URL is not configured.")

    query = """
        SELECT
            pf.id AS feature_id,
            pf.product_id,
            ip.insurer,
            ip.product_name,
            ip.product_variant,
            pf.feature_key,
            pf.feature_name,
            pf.value_text,
            pf.numeric_value,
            pf.unit,
            pf.conditions,
            pf.applicability,
            pf.source_document_type,
            pf.source_filename,
            pf.source_page,
            pf.source_chunk_id,
            pf.evidence_text,
            pf.confidence,
            pf.verification_status,
            d.metadata->>'upload_id' AS upload_id
        FROM policy_features pf
        JOIN insurance_products ip ON ip.id = pf.product_id
        LEFT JOIN document_chunks d ON d.chunk_id = pf.source_chunk_id
        WHERE pf.verification_status = 'pending'
          AND (%s::bigint IS NULL OR pf.product_id = %s::bigint)
          AND (%s::text IS NULL OR d.metadata->>'upload_id' = %s::text)
        ORDER BY pf.product_id, pf.source_page, pf.feature_key, pf.id;
    """

    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                query,
                (product_id, product_id, upload_id, upload_id),
            )
            rows = cursor.fetchall()

    return {
        "total": len(rows),
        "features": rows,
    }


@router.patch("/{feature_id}/verify")
def review_feature(feature_id: int, request: FeatureReviewRequest):
    if not DATABASE_URL:
        raise HTTPException(status_code=500, detail="DATABASE_URL is not configured.")

    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id
                FROM policy_features
                WHERE id = %s AND verification_status = 'pending';
                """,
                (feature_id,),
            )

            if not cursor.fetchone():
                raise HTTPException(
                    status_code=404,
                    detail="Pending feature not found. It may already have been reviewed.",
                )

            cursor.execute(
                """
                UPDATE policy_features
                SET
                    verification_status = %s,
                    feature_name = COALESCE(%s, feature_name),
                    value_text = COALESCE(%s, value_text),
                    applicability = COALESCE(%s, applicability),
                    conditions = COALESCE(%s::jsonb, conditions),
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
                RETURNING
                    id AS feature_id,
                    product_id,
                    feature_key,
                    feature_name,
                    value_text,
                    applicability,
                    conditions,
                    verification_status,
                    source_page,
                    source_chunk_id,
                    evidence_text;
                """,
                (
                    request.verification_status,
                    request.feature_name,
                    request.value_text,
                    request.applicability,
                    psycopg.types.json.Jsonb(request.conditions)
                    if request.conditions is not None else None,
                    feature_id,
                ),
            )

            updated = cursor.fetchone()

    return {
        "message": "Feature review completed.",
        "feature": updated,
    }

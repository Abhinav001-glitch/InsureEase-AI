
import os
from pathlib import Path
from collections import defaultdict

import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

from app.schemas.recommendations import (
    ComparisonResponse,
    ProductComparison,
    FeatureEvidence,
)


# --------------------------------------------------
# Database configuration
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")


# --------------------------------------------------
# Comparison service
# --------------------------------------------------

def get_policy_comparison() -> ComparisonResponse:
    """
    Fetch all verified policy features for every product.

    Only verified records are included.
    Multiple evidence records for the same feature are preserved.

    Missing features are not treated as exclusions or
    proof that a benefit is unavailable.
    """

    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is not configured.")

    query = """
        SELECT
            ip.id AS product_id,
            ip.insurer,
            ip.product_name,
            ip.product_variant,
            ip.policy_uin,

            pf.feature_key,
            pf.feature_name,
            pf.value_text,
            pf.conditions,
            pf.applicability,
            pf.source_page,
            pf.source_chunk_id,
            pf.evidence_text,
            pf.verification_status

        FROM insurance_products AS ip

        INNER JOIN policy_features AS pf
            ON pf.product_id = ip.id

        WHERE pf.verification_status = 'verified'

        ORDER BY
            ip.id,
            pf.feature_key,
            pf.source_page,
            pf.id;
    """

    products = {}

    # --------------------------------------------------
    # Fetch verified features
    # --------------------------------------------------

    with psycopg.connect(
        DATABASE_URL,
        row_factory=dict_row
    ) as connection:

        with connection.cursor() as cursor:
            cursor.execute(query)
            rows = cursor.fetchall()

    # --------------------------------------------------
    # Group evidence by product and feature
    # --------------------------------------------------

    for row in rows:

        product_id = row["product_id"]

        if product_id not in products:
            products[product_id] = {
                "product_id": product_id,
                "insurer": row["insurer"],
                "product_name": row["product_name"],
                "product_variant": row["product_variant"],
                "policy_uin": row["policy_uin"],
                "features": defaultdict(list),
            }

        evidence = FeatureEvidence(
            feature_key=row["feature_key"],
            feature_name=row["feature_name"],
            value_text=row["value_text"],
            conditions=row["conditions"] or {},
            applicability=row["applicability"],
            source_page=row["source_page"],
            source_chunk_id=row["source_chunk_id"],
            evidence_text=row["evidence_text"],
            verification_status=row["verification_status"],
        )

        products[product_id]["features"][
            row["feature_key"]
        ].append(evidence)

    # --------------------------------------------------
    # Build comparison response
    # --------------------------------------------------

    comparison_products = []
    all_feature_keys = set()

    for product_data in products.values():

        features = dict(product_data["features"])

        all_feature_keys.update(features.keys())

        comparison_products.append(
            ProductComparison(
                product_id=product_data["product_id"],
                insurer=product_data["insurer"],
                product_name=product_data["product_name"],
                product_variant=product_data["product_variant"],
                policy_uin=product_data["policy_uin"],
                features=features,
            )
        )

    # --------------------------------------------------
    # Return response
    # --------------------------------------------------

    return ComparisonResponse(
        products=comparison_products,
        compared_features=sorted(all_feature_keys),
    )


import json
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv


ROOT = Path(__file__).resolve().parents[2]
OUTPUT_FILE = ROOT / "data" / "processed" / "verified_policy_features.json"

load_dotenv(ROOT / "backend" / ".env")
DATABASE_URL = os.getenv("DATABASE_URL")

CURATED_INSURERS = (
    "care_health",
    "hdfc_ergo",
    "star_health",
    "niva_bupa",
)


def main():
    if not DATABASE_URL:
        raise ValueError("DATABASE_URL not found in backend/.env")

    query = """
        SELECT
            ip.insurer,
            ip.product_name,
            ip.product_variant,
            ip.policy_uin,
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
            pf.evidence_text,
            pf.confidence,
            pf.extraction_method,
            dc.chunk_text AS source_chunk_text
        FROM policy_features pf
        JOIN insurance_products ip
            ON ip.id = pf.product_id
        JOIN document_chunks dc
            ON dc.chunk_id = pf.source_chunk_id
        WHERE pf.verification_status = 'verified'
          AND ip.insurer = ANY(%s)
        ORDER BY
            ip.insurer,
            ip.product_name,
            pf.feature_key,
            pf.source_document_type,
            pf.source_page,
            pf.source_chunk_id;
    """

    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, (list(CURATED_INSURERS),))
            columns = [item.name for item in cursor.description] #type: ignore
            records = [
                dict(zip(columns, row))
                for row in cursor.fetchall()
            ]

    if not records:
        raise RuntimeError("No verified curated-policy features found.")

    # Convert database-specific values into JSON-compatible values.
    for record in records:
        record["numeric_value"] = (
            str(record["numeric_value"])
            if record["numeric_value"] is not None
            else None
        )
        record["confidence"] = (
            float(record["confidence"])
            if record["confidence"] is not None
            else None
        )

    products = sorted({
        (r["insurer"], r["product_name"])
        for r in records
    })

    output = {
        "project": "InsureEase AI",
        "description": "Verified features for the four curated insurance policies.",
        "source": "PostgreSQL policy_features table",
        "verification_status": "verified",
        "product_count": len(products),
        "feature_count": len(records),
        "products": [
            {"insurer": insurer, "product_name": name}
            for insurer, name in products
        ],
        "features": records,
    }

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(output, file, ensure_ascii=False, indent=2, default=str)

    print("=" * 60)
    print("VERIFIED FEATURE EXPORT COMPLETED")
    print("=" * 60)
    print(f"Products: {len(products)}")
    print(f"Verified features: {len(records)}")
    print(f"Output: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()

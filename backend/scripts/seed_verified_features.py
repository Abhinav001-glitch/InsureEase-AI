import argparse
import json
import os
from decimal import Decimal
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg.types.json import Jsonb


ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = ROOT / "backend" / ".env"
EXPORT_FILE = ROOT / "data" / "processed" / "verified_policy_features.json"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    load_dotenv(ENV_FILE)
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL is missing from backend/.env")

    data = json.loads(EXPORT_FILE.read_text(encoding="utf-8"))
    features = data["features"]

    if len(features) != 65:
        raise RuntimeError(
            f"Expected 65 verified features, found {len(features)}"
        )

    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            products = {}
            for feature in features:
                key = (
                    feature["insurer"],
                    feature["product_name"],
                    feature["product_variant"],
                )
                if key in products:
                    continue

                cur.execute(
                    """
                    SELECT id, policy_uin
                    FROM insurance_products
                    WHERE insurer = %s
                      AND product_name = %s
                      AND product_variant = %s
                    """,
                    key,
                )
                rows = cur.fetchall()

                if len(rows) != 1:
                    raise RuntimeError(
                        f"Expected one product for {key}, found {len(rows)}. "
                        "Run seed_insurance_products.sql first."
                    )

                product_id, policy_uin = rows[0]
                if policy_uin != feature["policy_uin"]:
                    raise RuntimeError(
                        f"Policy UIN mismatch for {key}: "
                        f"database={policy_uin}, export={feature['policy_uin']}"
                    )

                products[key] = product_id

            resolved = []
            for number, feature in enumerate(features, start=1):
                cur.execute(
                    """
                    SELECT chunk_id
                    FROM document_chunks
                    WHERE insurer = %s
                      AND product = %s
                      AND document_type = %s
                      AND filename = %s
                      AND page_number = %s
                      AND chunk_text = %s
                    """,
                    (
                        feature["insurer"],
                        feature["product_name"],
                        feature["source_document_type"],
                        feature["source_filename"],
                        feature["source_page"],
                        feature["source_chunk_text"],
                    ),
                )
                matches = cur.fetchall()

                if len(matches) != 1:
                    raise RuntimeError(
                        f"Feature {number} ({feature['feature_key']}): "
                        f"expected exactly one matching source chunk, "
                        f"found {len(matches)}. No features have been inserted."
                    )

                product_key = (
                    feature["insurer"],
                    feature["product_name"],
                    feature["product_variant"],
                )
                resolved.append(
                    (feature, products[product_key], matches[0][0])
                )

            print("VALIDATION PASSED")
            print(f"Products matched: {len(products)}")
            print(f"Source chunks matched: {len(resolved)}")

            if args.dry_run:
                print("DRY RUN: no database records were inserted.")
                return

            inserted = 0
            for feature, product_id, chunk_id in resolved:
                numeric_value = feature.get("numeric_value")
                if numeric_value is not None:
                    numeric_value = Decimal(str(numeric_value))

                cur.execute(
                    """
                    INSERT INTO policy_features (
                        product_id,
                        feature_key,
                        feature_name,
                        value_text,
                        numeric_value,
                        unit,
                        conditions,
                        applicability,
                        source_chunk_id,
                        source_document_type,
                        source_filename,
                        source_page,
                        evidence_text,
                        confidence,
                        verification_status,
                        extraction_method
                    )
                    VALUES (
                        %s, %s, %s, %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s, %s, 'verified', %s
                    )
                    ON CONFLICT (product_id, feature_key, source_chunk_id)
                    DO NOTHING
                    """,
                    (
                        product_id,
                        feature["feature_key"],
                        feature["feature_name"],
                        feature.get("value_text"),
                        numeric_value,
                        feature.get("unit"),
                        Jsonb(feature.get("conditions") or {}),
                        feature["applicability"],
                        chunk_id,
                        feature["source_document_type"],
                        feature["source_filename"],
                        feature["source_page"],
                        feature["evidence_text"],
                        feature["confidence"],
                        feature["extraction_method"],
                    ),
                )
                inserted += cur.rowcount

            print("SEED COMPLETED")
            print(f"Features processed: {len(resolved)}")
            print(f"New features inserted: {inserted}")
            print(f"Already present: {len(resolved) - inserted}")


if __name__ == "__main__":
    main()

import psycopg

from app.services.feature_extractor import (
    DATABASE_URL,
    extract_features_from_chunk,
    save_features,
)


MAX_UPLOAD_CHUNKS = 15

FEATURE_KEYWORDS = [
    "sum insured",
    "room rent",
    "icu",
    "waiting period",
    "pre-existing disease",
    "co-payment",
    "copayment",
    "deductible",
    "sub-limit",
    "exclusion",
    "restoration",
    "no claim bonus",
    "cumulative bonus",
    "day care",
    "ambulance",
    "modern treatment",
    "hospitalization",
    "hospitalisation",
]


def extract_uploaded_document_features(
    upload_id: str,
    max_chunks: int = MAX_UPLOAD_CHUNKS,
) -> dict:

    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is not configured.")

    if not upload_id or len(upload_id) != 32:
        raise ValueError("Invalid upload ID.")

    if max_chunks < 1 or max_chunks > 30:
        raise ValueError("max_chunks must be between 1 and 30.")

    with psycopg.connect(
        DATABASE_URL,
        row_factory=psycopg.rows.dict_row,
    ) as connection:

        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    insurer,
                    product,
                    metadata->>'upload_id' AS upload_id
                FROM document_chunks
                WHERE metadata->>'upload_id' = %s
                  AND metadata->>'source' = 'user_upload'
                LIMIT 1;
                """,
                (upload_id,),
            )
            upload = cursor.fetchone()

        if not upload:
            raise ValueError("Uploaded document was not found.")

        insurer = upload["insurer"]
        product_name = upload["product"]

        # A unique upload-specific variant keeps this product
        # separate from curated products and other uploads.
        product_variant = f"Uploaded {upload_id[:8]}"

        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO insurance_products (
                    insurer,
                    product_name,
                    product_variant,
                    policy_uin
                )
                VALUES (%s, %s, %s, NULL)
                ON CONFLICT (
                    insurer,
                    product_name,
                    product_variant
                )
                DO UPDATE SET updated_at = CURRENT_TIMESTAMP
                RETURNING id;
                """,
                (insurer, product_name, product_variant),
            )
            product_id = cursor.fetchone()["id"]

        # Rank only chunks belonging to this exact upload.
        score_sql = " + ".join(
            ["CASE WHEN chunk_text ILIKE %s THEN 1 ELSE 0 END"]
            * len(FEATURE_KEYWORDS)
        )

        query = f"""
            SELECT
                chunk_id,
                insurer,
                product,
                document_type,
                filename,
                page_number,
                chunk_text,
                ({score_sql}) AS relevance_score
            FROM document_chunks
            WHERE metadata->>'upload_id' = %s
              AND metadata->>'source' = 'user_upload'
            ORDER BY
                relevance_score DESC,
                CASE
                    WHEN document_type = 'customer_information_sheet'
                        THEN 1
                    WHEN document_type = 'policy_wording'
                        THEN 2
                    ELSE 3
                END,
                page_number ASC
            LIMIT %s;
        """

        patterns = [f"%{keyword}%" for keyword in FEATURE_KEYWORDS]

        with connection.cursor() as cursor:
            cursor.execute(
                query,
                patterns + [upload_id, max_chunks],
            )
            rows = cursor.fetchall()

    if not rows:
        raise ValueError("No chunks found for this uploaded document.")

    total_extracted = 0
    total_saved = 0
    processed_chunks = 0
    failed_chunks = []

    for row in rows:
        chunk = {
            "chunk_id": row["chunk_id"],
            "insurer": row["insurer"],
            "product": row["product"],
            "document_type": row["document_type"],
            "filename": row["filename"],
            "page_number": row["page_number"],
            "text": row["chunk_text"],
        }

        try:
            features = extract_features_from_chunk(chunk)

            saved = save_features(
                features,
                product_id,
            )

            total_extracted += len(features)
            total_saved += saved
            processed_chunks += 1

        except Exception as exc:
            failed_chunks.append({
                "chunk_id": chunk["chunk_id"],
                "page_number": chunk["page_number"],
                "error": str(exc),
            })

    return {
        "upload_id": upload_id,
        "product_id": product_id,
        "insurer": insurer,
        "product_name": product_name,
        "product_variant": product_variant,
        "chunks_selected": len(rows),
        "chunks_processed": processed_chunks,
        "chunks_failed": len(failed_chunks),
        "features_extracted": total_extracted,
        "features_saved": total_saved,
        "verification_status": "pending",
        "failed_chunks": failed_chunks,
    }

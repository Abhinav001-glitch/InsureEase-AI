import json
import os
from pathlib import Path

import numpy as np
import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector
from psycopg.types.json import Jsonb


ROOT = Path(__file__).resolve().parents[2]

load_dotenv(ROOT / "backend" / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")

CHUNKS_PATH = (
    ROOT / "data" / "processed" /
    "star_health_structured_chunks.json"
)

EMBEDDINGS_PATH = (
    ROOT / "data" / "processed" /
    "star_health_structured_embeddings.npy"
)

EXPECTED_UIN = "SHAHLIP26044V092526"
EXPECTED_PRODUCT = "Star Comprehensive Insurance Policy"
SOURCE_MARKER = "star_structured_extraction"


def main():
    if not DATABASE_URL:
        raise ValueError("DATABASE_URL not found in backend/.env")

    chunks = json.loads(CHUNKS_PATH.read_text(encoding="utf-8"))
    embeddings = np.load(EMBEDDINGS_PATH)

    if len(chunks) != len(embeddings):
        raise ValueError(
            f"Mismatch: {len(chunks)} chunks, "
            f"{len(embeddings)} embeddings"
        )

    if embeddings.shape != (len(chunks), 384):
        raise ValueError(f"Unexpected embedding shape: {embeddings.shape}")

    if not np.isfinite(embeddings).all():
        raise ValueError("Embeddings contain invalid numeric values.")

    chunk_ids = [chunk["chunk_id"] for chunk in chunks]

    if len(chunk_ids) != len(set(chunk_ids)):
        raise ValueError("Duplicate chunk IDs found in input.")

    for chunk in chunks:
        if chunk["insurer"] != "star_health":
            raise ValueError("Unexpected insurer in structured chunks.")

        if chunk["product"] != EXPECTED_PRODUCT:
            raise ValueError("Unexpected product in structured chunks.")

        if chunk["filename"] != "customer_information_sheet.pdf":
            raise ValueError("Unexpected source filename.")

        if int(chunk["page_number"]) != 3:
            raise ValueError("Unexpected source page.")

    upsert_query = """
        INSERT INTO document_chunks (
            chunk_id,
            insurer,
            product,
            document_type,
            filename,
            page_number,
            chunk_text,
            embedding,
            metadata
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (chunk_id) DO UPDATE SET
            insurer = EXCLUDED.insurer,
            product = EXCLUDED.product,
            document_type = EXCLUDED.document_type,
            filename = EXCLUDED.filename,
            page_number = EXCLUDED.page_number,
            chunk_text = EXCLUDED.chunk_text,
            embedding = EXCLUDED.embedding,
            metadata = EXCLUDED.metadata
    """

    upserted = 0

    with psycopg.connect(DATABASE_URL) as conn:
        register_vector(conn)

        with conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM document_chunks")
            before_total = cursor.fetchone()[0]

            cursor.execute(
                """
                SELECT COUNT(*)
                FROM document_chunks
                WHERE chunk_id = ANY(%s)
                """,
                (chunk_ids,)
            )
            existing = cursor.fetchone()[0]

            print(f"Chunks prepared: {len(chunks)}")
            print(f"Existing matching IDs: {existing}")
            print(f"Database records before: {before_total}")

            for chunk, embedding in zip(chunks, embeddings):
                metadata = {
                    "chunk_id": chunk["chunk_id"],
                    "insurer": chunk["insurer"],
                    "product": chunk["product"],
                    "document_type": chunk["document_type"],
                    "filename": chunk["filename"],
                    "page_number": int(chunk["page_number"]),
                    "source": SOURCE_MARKER,
                    "policy_uin": EXPECTED_UIN
                }

                cursor.execute(
                    upsert_query,
                    (
                        chunk["chunk_id"],
                        chunk["insurer"],
                        chunk["product"],
                        chunk["document_type"],
                        chunk["filename"],
                        int(chunk["page_number"]),
                        chunk["text"],
                        embedding.astype(np.float32),
                        Jsonb(metadata)
                    )
                )

                upserted += cursor.rowcount

        conn.commit()

        with conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM document_chunks")
            after_total = cursor.fetchone()[0]

            cursor.execute(
                """
                SELECT COUNT(*)
                FROM document_chunks
                WHERE chunk_id = ANY(%s)
                  AND metadata->>'source' = %s
                  AND metadata->>'policy_uin' = %s
                """,
                (chunk_ids, SOURCE_MARKER, EXPECTED_UIN)
            )
            verified = cursor.fetchone()[0]

    print("\nTargeted Star Health ingestion completed.")
    print(f"Records inserted or updated: {upserted}")
    print(f"Structured records verified: {verified}/{len(chunks)}")
    print(f"Database records after: {after_total}")
    print(f"Database record increase: {after_total - before_total}")


if __name__ == "__main__":
    main()

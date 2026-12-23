
import json
import os
from pathlib import Path

import numpy as np
import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / "backend" / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")


def main():
    embeddings = np.load(
        ROOT / "data" / "processed" / "chunk_embeddings.npy"
    )

    chunks_data = json.load(
        open(
            ROOT / "data" / "processed" / "document_chunks.json",
            encoding="utf-8"
        )
    )

    query_embedding = embeddings[0]

    with psycopg.connect(DATABASE_URL) as conn:
        register_vector(conn)

        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    insurer,
                    product,
                    document_type,
                    page_number,
                    chunk_text,
                    1 - (embedding <=> %s) AS similarity
                FROM document_chunks
                ORDER BY embedding <=> %s
                LIMIT 5
                """,
                (query_embedding, query_embedding)
            )

            results = cursor.fetchall()

    print("\nVECTOR SEARCH RESULTS")
    print("=" * 70)

    for index, result in enumerate(results, 1):
        insurer, product, doc_type, page, text, similarity = result

        print(f"\nResult {index}")
        print(f"Insurer: {insurer}")
        print(f"Product: {product}")
        print(f"Document: {doc_type}")
        print(f"Page: {page}")
        print(f"Similarity: {similarity:.4f}")
        print(f"Text: {text[:300]}...")


if __name__ == "__main__":
    main()

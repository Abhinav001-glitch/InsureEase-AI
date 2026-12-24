
import os
from pathlib import Path

import numpy as np
import psycopg
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from pgvector.psycopg import register_vector


ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

HDFC_STRUCTURED_BOOST = 0.16

_model = None


def get_embedding_model():
    global _model

    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)

    return _model


def is_hdfc_optima_question(question: str, insurer: str | None = None):
    normalized = question.lower()

    return (
        insurer == "hdfc_ergo"
        or "optima secure" in normalized
        or "hdfc ergo" in normalized
    )


def retrieve_chunks(
    question: str,
    top_k: int = 5,
    insurer: str | None = None,
    upload_id: str | None = None
):
    if not DATABASE_URL:
        raise ValueError("DATABASE_URL not configured")

    if not question.strip():
        return []

    if upload_id and len(upload_id) != 32:
        raise ValueError("Invalid upload_id.")

    model = get_embedding_model()

    query_embedding = model.encode(
        question,
        normalize_embeddings=True,
        convert_to_numpy=True
    ).astype(np.float32)

    boost_hdfc = is_hdfc_optima_question(question, insurer)

    with psycopg.connect(DATABASE_URL) as conn:
        register_vector(conn)

        with conn.cursor() as cursor:

            if upload_id:
                cursor.execute(
                    """
                    SELECT
                        chunk_id,
                        insurer,
                        product,
                        document_type,
                        filename,
                        page_number,
                        chunk_text,
                        1 - (embedding <=> %s) AS similarity
                    FROM document_chunks
                    WHERE metadata->>'upload_id' = %s
                    ORDER BY embedding <=> %s
                    LIMIT %s
                    """,
                    (
                        query_embedding,
                        upload_id,
                        query_embedding,
                        top_k
                    )
                )

            else:
                cursor.execute(
                    """
                    SELECT
                        chunk_id,
                        insurer,
                        product,
                        document_type,
                        filename,
                        page_number,
                        chunk_text,
                        1 - (embedding <=> %s) AS similarity
                    FROM document_chunks
                    WHERE NOT (metadata ? 'upload_id')
                      AND (%s::text IS NULL OR insurer = %s)
                    ORDER BY
                        (
                            1 - (embedding <=> %s)
                            +
                            CASE
                                WHEN %s
                                 AND insurer = 'hdfc_ergo'
                                 AND metadata->>'source' = 'table_aware_extraction'
                                THEN %s
                                ELSE 0
                            END
                        ) DESC
                    LIMIT %s
                    """,
                    (
                        query_embedding,
                        insurer,
                        insurer,
                        query_embedding,
                        boost_hdfc,
                        HDFC_STRUCTURED_BOOST,
                        top_k
                    )
                )

            rows = cursor.fetchall()

    results = []

    for row in rows:
        results.append({
            "chunk_id": row[0],
            "insurer": row[1],
            "product": row[2],
            "document_type": row[3],
            "filename": row[4],
            "page_number": row[5],
            "text": row[6],
            "similarity": float(row[7])
        })

    return results

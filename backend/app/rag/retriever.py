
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

_model = None


def get_embedding_model():
    global _model

    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)

    return _model


def retrieve_chunks(
    question: str,
    top_k: int = 5,
    insurer: str | None = None
):
    if not DATABASE_URL:
        raise ValueError("DATABASE_URL not configured")

    if not question.strip():
        return []

    model = get_embedding_model()

    query_embedding = model.encode(
        question,
        normalize_embeddings=True,
        convert_to_numpy=True
    ).astype(np.float32)

    with psycopg.connect(DATABASE_URL) as conn:
        register_vector(conn)

        with conn.cursor() as cursor:

            if insurer:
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
                    WHERE insurer = %s
                    ORDER BY embedding <=> %s
                    LIMIT %s
                    """,
                    (
                        query_embedding,
                        insurer,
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
                    ORDER BY embedding <=> %s
                    LIMIT %s
                    """,
                    (
                        query_embedding,
                        query_embedding,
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

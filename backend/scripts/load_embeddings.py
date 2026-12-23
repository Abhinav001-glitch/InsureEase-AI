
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

CHUNKS_PATH = ROOT / "data" / "processed" / "document_chunks.json"
EMBEDDINGS_PATH = ROOT / "data" / "processed" / "chunk_embeddings.npy"


def main():
    if not DATABASE_URL:
        raise ValueError("DATABASE_URL not found in backend/.env")

    with open(CHUNKS_PATH, "r", encoding="utf-8") as file:
        data = json.load(file)

    chunks = data["chunks"]
    embeddings = np.load(EMBEDDINGS_PATH)

    if len(chunks) != len(embeddings):
        raise ValueError(
            f"Mismatch: {len(chunks)} chunks, "
            f"{len(embeddings)} embeddings"
        )

    print(f"Chunks loaded: {len(chunks)}")
    print(f"Embeddings loaded: {embeddings.shape}")

    records = []

    for index, chunk in enumerate(chunks):
        metadata = chunk.get("metadata", {})

        records.append((
            chunk.get("chunk_id", f"chunk_{index}"),
            metadata.get("insurer", chunk.get("insurer", "unknown")),
            metadata.get("product", chunk.get("product", "unknown")),
            metadata.get("document_type", chunk.get("document_type", "unknown")),
            metadata.get("filename", chunk.get("filename", "unknown")),
            int(metadata.get("page_number", chunk.get("page_number", 1))),
            chunk.get("text", chunk.get("chunk_text", "")),
            embeddings[index].astype(np.float32),
            Jsonb(metadata)
        ))

    insert_query = """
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
        ON CONFLICT (chunk_id) DO NOTHING
    """

    with psycopg.connect(DATABASE_URL) as conn:
        register_vector(conn)

        with conn.cursor() as cursor:
            cursor.executemany(insert_query, records)

        conn.commit()

        with conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM document_chunks")
            total = cursor.fetchone()[0]

    print("\nIngestion completed!")
    print(f"Records in database: {total}")


if __name__ == "__main__":
    main()

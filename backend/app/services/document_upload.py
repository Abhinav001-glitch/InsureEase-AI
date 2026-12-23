import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pymupdf
import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector
from psycopg.types.json import Jsonb
from sentence_transformers import SentenceTransformer


ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")
UPLOAD_DIR = ROOT.parent / "data" / "uploads"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
CHUNK_SIZE = 1200
CHUNK_OVERLAP = 200

_embedding_model = None


def get_embedding_model():
    global _embedding_model

    if _embedding_model is None:
        _embedding_model = SentenceTransformer(MODEL_NAME)

    return _embedding_model


def clean_text(text: str) -> str:
    text = text.replace("\u00a0", " ")
    text = text.replace("\u00ad", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def split_into_chunks(text: str) -> list[str]:
    if not text:
        return []

    if len(text) <= CHUNK_SIZE:
        return [text]

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))

        if end < len(text):
            search_start = start + int(CHUNK_SIZE * 0.7)

            paragraph_end = text.rfind("\n", search_start, end)
            sentence_end = text.rfind(". ", search_start, end)
            boundary = max(paragraph_end, sentence_end)

            if boundary > start:
                end = boundary + 1

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        next_start = max(start + 1, end - CHUNK_OVERLAP)

        while (
            next_start < len(text)
            and not text[next_start].isspace()
        ):
            next_start += 1

        start = next_start

    return chunks


def process_uploaded_pdf(
    file_bytes: bytes,
    filename: str,
    insurer: str,
    product: str,
    document_type: str,
) -> dict:

    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is not configured.")

    if not file_bytes.startswith(b"%PDF"):
        raise ValueError("The uploaded file is not a valid PDF.")

    upload_id = uuid.uuid4().hex

    safe_filename = re.sub(
        r"[^a-zA-Z0-9._-]",
        "_",
        Path(filename).name
    )

    if not safe_filename.lower().endswith(".pdf"):
        raise ValueError("Only PDF files are supported.")

    upload_folder = UPLOAD_DIR / upload_id
    upload_folder.mkdir(parents=True, exist_ok=True)

    saved_path = upload_folder / safe_filename

    try:
        with pymupdf.open(
            stream=file_bytes,
            filetype="pdf"
        ) as document:

            pages = []

            for page_number, page in enumerate(document, start=1):
                text = clean_text(page.get_text("text"))

                if text:
                    pages.append({
                        "page_number": page_number,
                        "text": text,
                    })

        if not pages:
            raise ValueError(
                "No extractable text found. "
                "Scanned PDFs require OCR and are not supported yet."
            )

        chunks = []

        for page in pages:
            for chunk_text in split_into_chunks(page["text"]):
                chunks.append({
                    "chunk_id": (
                        f"upload_{upload_id}_{len(chunks) + 1:05d}"
                    ),
                    "page_number": page["page_number"],
                    "text": chunk_text,
                })

        if not chunks:
            raise ValueError("No usable document chunks were generated.")

        model = get_embedding_model()

        embeddings = model.encode(
            [chunk["text"] for chunk in chunks],
            batch_size=32,
            show_progress_bar=False,
            normalize_embeddings=True,
            convert_to_numpy=True,
        ).astype(np.float32)

        if embeddings.shape[1] != 384:
            raise ValueError("Unexpected embedding dimension.")

        saved_path.write_bytes(file_bytes)

        uploaded_at = datetime.now(timezone.utc).isoformat()

        records = []

        for index, chunk in enumerate(chunks):
            metadata = {
                "upload_id": upload_id,
                "uploaded_at": uploaded_at,
                "original_filename": filename,
                "source": "user_upload",
                "insurer": insurer,
                "product": product,
                "document_type": document_type,
                "page_number": chunk["page_number"],
            }

            records.append((
                chunk["chunk_id"],
                insurer,
                product,
                document_type,
                safe_filename,
                chunk["page_number"],
                chunk["text"],
                embeddings[index],
                Jsonb(metadata),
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
        """

        with psycopg.connect(DATABASE_URL) as conn:
            register_vector(conn)

            with conn.cursor() as cursor:
                cursor.executemany(insert_query, records)

        return {
            "upload_id": upload_id,
            "filename": safe_filename,
            "insurer": insurer,
            "product": product,
            "document_type": document_type,
            "pages_processed": len(pages),
            "chunks_created": len(chunks),
            "embedding_dimension": int(embeddings.shape[1]),
            "status": "processed",
        }

    except Exception:
        if upload_folder.exists():
            import shutil
            shutil.rmtree(upload_folder, ignore_errors=True)
        raise


def list_uploaded_documents() -> list[dict]:
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is not configured.")

    query = """
        SELECT
            metadata->>'upload_id' AS upload_id,
            filename,
            insurer,
            product,
            document_type,
            COUNT(*) AS chunk_count,
            MIN(created_at) AS uploaded_at
        FROM document_chunks
        WHERE metadata->>'source' = 'user_upload'
        GROUP BY
            metadata->>'upload_id',
            filename,
            insurer,
            product,
            document_type
        ORDER BY MIN(created_at) DESC
    """

    with psycopg.connect(
        DATABASE_URL,
        row_factory=psycopg.rows.dict_row
    ) as conn:
        with conn.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchall()

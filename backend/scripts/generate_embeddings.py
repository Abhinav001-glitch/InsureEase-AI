
import json
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CHUNKS_FILE = PROJECT_ROOT / "data" / "processed" / "document_chunks.json"
OUTPUT_FILE = PROJECT_ROOT / "data" / "processed" / "chunk_embeddings.npy"
METADATA_FILE = PROJECT_ROOT / "data" / "processed" / "embedding_metadata.json"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
BATCH_SIZE = 32


def main():
    print("Loading document chunks...")

    with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)
        chunks = data["chunks"]

    if not chunks:
        raise ValueError("No document chunks found.")

    texts = [chunk["text"] for chunk in chunks]

    print(f"Total chunks: {len(texts)}")
    print(f"Loading embedding model: {MODEL_NAME}")

    model = SentenceTransformer(MODEL_NAME)

    print("Generating embeddings...")

    embeddings = model.encode(
        texts,
        batch_size=BATCH_SIZE,
        show_progress_bar=True,
        normalize_embeddings=True,
        convert_to_numpy=True,
    )

    embeddings = embeddings.astype(np.float32)

    np.save(OUTPUT_FILE, embeddings)

    metadata = {
        "model": MODEL_NAME,
        "embedding_dimension": int(embeddings.shape[1]),
        "total_embeddings": int(embeddings.shape[0]),
        "source_file": "document_chunks.json",
        "embedding_file": "chunk_embeddings.npy",
        "normalized": True,
    }

    with open(METADATA_FILE, "w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=4)

    print("\nEmbedding generation completed!")
    print(f"Embeddings shape: {embeddings.shape}")
    print(f"Saved embeddings: {OUTPUT_FILE}")
    print(f"Saved metadata: {METADATA_FILE}")


if __name__ == "__main__":
    main()

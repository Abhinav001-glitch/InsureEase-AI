import json
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

INPUT_FILE = Path(
    "../data/processed/star_health_structured_chunks.json"
)

OUTPUT_FILE = Path(
    "../data/processed/star_health_structured_embeddings.npy"
)

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def main():
    chunks = json.loads(INPUT_FILE.read_text(encoding="utf-8"))

    if not chunks:
        raise ValueError("No structured chunks found.")

    texts = [chunk["text"] for chunk in chunks]

    print(f"Embedding {len(texts)} Star Health structured chunks...")

    model = SentenceTransformer(MODEL_NAME)

    embeddings = model.encode(
        texts,
        batch_size=32,
        show_progress_bar=True,
        normalize_embeddings=True,
        convert_to_numpy=True
    ).astype(np.float32)

    if embeddings.shape != (len(chunks), 384):
        raise ValueError(
            f"Unexpected embedding shape: {embeddings.shape}"
        )

    norms = np.linalg.norm(embeddings, axis=1)

    if not np.allclose(norms, 1.0, atol=1e-4):
        raise ValueError("Embeddings are not normalized.")

    np.save(OUTPUT_FILE, embeddings)

    print("\nEmbedding validation successful.")
    print("Shape:", embeddings.shape)
    print("Data type:", embeddings.dtype)
    print("Minimum norm:", float(norms.min()))
    print("Maximum norm:", float(norms.max()))
    print("Saved:", OUTPUT_FILE)


if __name__ == "__main__":
    main()

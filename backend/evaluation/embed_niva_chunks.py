
import json
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer


INPUT_FILE = Path(
    "../data/processed/niva_bupa_structured_chunks.json"
)

OUTPUT_FILE = Path(
    "../data/processed/niva_bupa_structured_embeddings.npy"
)

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Structured chunks file not found: {INPUT_FILE}"
        )

    chunks = json.loads(
        INPUT_FILE.read_text(encoding="utf-8")
    )

    if not chunks:
        raise ValueError("No structured chunks found.")

    texts = [chunk["text"] for chunk in chunks]

    print(
        f"Embedding {len(texts)} Niva Bupa structured chunks..."
    )

    model = SentenceTransformer(MODEL_NAME)

    embeddings = model.encode(
        texts,
        batch_size=32,
        show_progress_bar=True,
        normalize_embeddings=True,
        convert_to_numpy=True,
    ).astype(np.float32)

    expected_shape = (len(chunks), 384)

    if embeddings.shape != expected_shape:
        raise ValueError(
            f"Unexpected embedding shape: {embeddings.shape}. "
            f"Expected: {expected_shape}"
        )

    norms = np.linalg.norm(embeddings, axis=1)

    if not np.allclose(norms, 1.0, atol=1e-4):
        raise ValueError(
            "Embeddings are not normalized."
        )

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    np.save(OUTPUT_FILE, embeddings)

    print("\nEmbedding validation successful.")
    print("Shape:", embeddings.shape)
    print("Data type:", embeddings.dtype)
    print("Minimum norm:", float(norms.min()))
    print("Maximum norm:", float(norms.max()))
    print("Saved:", OUTPUT_FILE)


if __name__ == "__main__":
    main()

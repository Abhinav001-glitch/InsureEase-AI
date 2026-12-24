
import json
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer


DATASET_FILE = Path("evaluation/datasets/insurance_qa.json")
CHUNKS_FILE = Path("../data/processed/hdfc_optima_secure_table_chunks.json")
EMBEDDINGS_FILE = Path(
    "../data/processed/hdfc_optima_secure_table_embeddings.npy"
)

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
TOP_K = 5


def main():
    dataset = json.loads(DATASET_FILE.read_text(encoding="utf-8"))
    questions = [
        item
        for item in dataset["questions"]
        if item["insurer"].strip().lower() == "hdfc ergo"
    ]

    chunks = json.loads(CHUNKS_FILE.read_text(encoding="utf-8"))
    embeddings = np.load(EMBEDDINGS_FILE)

    if embeddings.shape != (len(chunks), 384):
        raise ValueError("Chunk and embedding dimensions do not match.")

    model = SentenceTransformer(MODEL_NAME)

    hits = 0
    reciprocal_ranks = []

    print(f"\nTesting {len(questions)} HDFC questions")
    print(f"Structured chunks: {len(chunks)}")
    print("=" * 90)

    for item in questions:
        query_embedding = model.encode(
            item["question"],
            normalize_embeddings=True,
            convert_to_numpy=True
        ).astype(np.float32)

        scores = embeddings @ query_embedding
        ranked_indices = np.argsort(scores)[::-1][:TOP_K]

        expected_pages = {
            source["pdf_page"]
            for source in item["expected_sources"]
            if source["document"] == "policy_wording.pdf"
        }

        retrieved_pages = [
            chunks[index]["page_number"]
            for index in ranked_indices
        ]

        matching_ranks = [
            rank
            for rank, page in enumerate(retrieved_pages, start=1)
            if page in expected_pages
        ]

        if matching_ranks:
            hits += 1
            reciprocal_ranks.append(1 / matching_ranks[0])
        else:
            reciprocal_ranks.append(0)

        print(f"\n{item['id']}: {item['question']}")
        print(
            f"Expected pages: {sorted(expected_pages)} | "
            f"Hit: {'YES' if matching_ranks else 'NO'}"
        )

        for rank, index in enumerate(ranked_indices, start=1):
            chunk = chunks[index]
            print(
                f"  {rank}. Score={scores[index]:.4f} | "
                f"Page={chunk['page_number']} | "
                f"{chunk['text']}"
            )

    total = len(questions)

    print("\n" + "=" * 90)
    print("STRUCTURED-CHUNK RETRIEVAL RESULTS")
    print(f"Questions: {total}")
    print(f"Hit Rate@{TOP_K}: {hits / total:.3f} ({hits}/{total})")
    print(f"MRR@{TOP_K}: {sum(reciprocal_ranks) / total:.3f}")


if __name__ == "__main__":
    main()

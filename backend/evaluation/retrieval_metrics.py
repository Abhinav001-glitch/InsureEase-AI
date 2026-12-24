
from pathlib import Path


def normalize_filename(filename: str) -> str:
    """Normalize a filename for source matching."""
    return Path(filename).name.strip().lower()


def source_key(source: dict) -> tuple[str, int]:
    """Create a comparable document/page identifier."""
    return (
        normalize_filename(source["document"]),
        int(source["pdf_page"])
    )


def evaluate_retrieval(
    retrieved_chunks: list[dict],
    expected_sources: list[dict],
    k: int = 5
) -> dict:
    """
    Calculate Hit Rate@K, Recall@K and Reciprocal Rank@K
    for one evaluation question.
    """

    retrieved = retrieved_chunks[:k]

    expected = {
        source_key(source)
        for source in expected_sources
    }

    if not expected:
        return {
            "hit": 0,
            "recall": 0.0,
            "reciprocal_rank": 0.0,
            "relevant_ranks": []
        }

    relevant_ranks = []
    retrieved_relevant = set()

    for rank, chunk in enumerate(retrieved, start=1):
        key = (
            normalize_filename(chunk["filename"]),
            int(chunk["page_number"])
        )

        if key in expected:
            retrieved_relevant.add(key)
            relevant_ranks.append(rank)

    hit = 1 if retrieved_relevant else 0
    recall = len(retrieved_relevant) / len(expected)

    reciprocal_rank = (
        1.0 / relevant_ranks[0]
        if relevant_ranks
        else 0.0
    )

    return {
        "hit": hit,
        "recall": recall,
        "reciprocal_rank": reciprocal_rank,
        "relevant_ranks": relevant_ranks
    }


def aggregate_metrics(results: list[dict]) -> dict:
    """Calculate dataset-level averages."""

    if not results:
        return {
            "hit_rate_at_5": 0.0,
            "recall_at_5": 0.0,
            "mrr_at_5": 0.0
        }

    count = len(results)

    return {
        "hit_rate_at_5": sum(
            item["hit"] for item in results
        ) / count,

        "recall_at_5": sum(
            item["recall"] for item in results
        ) / count,

        "mrr_at_5": sum(
            item["reciprocal_rank"] for item in results
        ) / count
    }

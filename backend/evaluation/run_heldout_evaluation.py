import json
from pathlib import Path
from datetime import datetime, timezone

from app.rag.retriever import retrieve_chunks
from evaluation.retrieval_metrics import (
    evaluate_retrieval,
    aggregate_metrics
)

BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "datasets" / "insurance_qa_heldout.json"
RESULTS_DIR = BASE_DIR / "results"
TOP_K = 5

INSURER_DB_MAPPING = {
    "Care Health": "care_health",
    "HDFC ERGO": "hdfc_ergo",
    "Niva Bupa": "niva_bupa",
    "Star Health": "star_health",
}


def main():
    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    questions = dataset["questions"]
    question_results = []

    print(f"\nRunning HELD-OUT retrieval evaluation on {len(questions)} questions...")
    print(f"Retrieval depth: Top {TOP_K}")
    print("Existing benchmark and retrieval configuration remain unchanged.\n")

    for index, item in enumerate(questions, start=1):
        question_id = item["id"]
        print(f"[{index}/{len(questions)}] {question_id}: {item['question']}")

        db_insurer = INSURER_DB_MAPPING.get(item["insurer"])
        if not db_insurer:
            raise ValueError(
                f"Unknown insurer in held-out dataset: {item['insurer']}"
            )

        retrieved = retrieve_chunks(
            question=item["question"],
            insurer=db_insurer,
            top_k=TOP_K
        )

        metrics = evaluate_retrieval(
            retrieved_chunks=retrieved,
            expected_sources=item["expected_sources"],
            k=TOP_K
        )

        question_results.append({
            "id": question_id,
            "insurer": item["insurer"],
            "product_name": item["product_name"],
            "question": item["question"],
            "metrics": metrics,
            "retrieved_sources": [
                {
                    "filename": chunk["filename"],
                    "page_number": chunk["page_number"],
                    "similarity": chunk["similarity"]
                }
                for chunk in retrieved
            ]
        })

        print(
            f"  Hit: {metrics['hit']} | "
            f"Recall: {metrics['recall']:.2f} | "
            f"RR: {metrics['reciprocal_rank']:.2f}"
        )

    overall = aggregate_metrics(
        [item["metrics"] for item in question_results]
    )

    insurer_results = {}
    for insurer in sorted({item["insurer"] for item in question_results}):
        insurer_items = [
            item["metrics"]
            for item in question_results
            if item["insurer"] == insurer
        ]
        insurer_results[insurer] = aggregate_metrics(insurer_items)

    report = {
        "dataset_name": dataset.get("dataset_name"),
        "dataset_version": dataset.get("version"),
        "evaluation_type": "held_out",
        "evaluated_at": datetime.now(timezone.utc).isoformat(),
        "total_questions": len(question_results),
        "top_k": TOP_K,
        "overall_metrics": overall,
        "metrics_by_insurer": insurer_results,
        "question_results": question_results
    }

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    output_path = RESULTS_DIR / "heldout_retrieval_evaluation.json"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)

    print("\n" + "=" * 50)
    print("HELD-OUT RETRIEVAL EVALUATION SUMMARY")
    print("=" * 50)
    print(f"Questions evaluated: {len(question_results)}")
    print(f"Hit Rate@5: {overall['hit_rate_at_5']:.3f}")
    print(f"Recall@5:   {overall['recall_at_5']:.3f}")
    print(f"MRR@5:      {overall['mrr_at_5']:.3f}")
    print("\nMetrics by insurer:")
    for insurer, metrics in insurer_results.items():
        print(
            f"{insurer}: "
            f"Hit={metrics['hit_rate_at_5']:.3f}, "
            f"Recall={metrics['recall_at_5']:.3f}, "
            f"MRR={metrics['mrr_at_5']:.3f}"
        )

    print(f"\nDetailed report saved to:\n{output_path}")


if __name__ == "__main__":
    main()

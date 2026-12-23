
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from app.rag.retriever import retrieve_chunks

question = "Does Care Supreme cover pre-hospitalization expenses?"

results = retrieve_chunks(question, top_k=5)

print("\nQUESTION:", question)
print("=" * 70)

for i, result in enumerate(results, 1):
    print(f"\nResult {i}")
    print("Insurer:", result["insurer"])
    print("Product:", result["product"])
    print("Page:", result["page_number"])
    print("Similarity:", round(result["similarity"], 4))
    print("Text:", result["text"][:400])

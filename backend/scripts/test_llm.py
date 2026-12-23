
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from app.rag.retriever import retrieve_chunks
from app.rag.llm_service import generate_answer

question = "Does Care Supreme cover pre-hospitalization expenses?"

print("Retrieving policy information...")

context = retrieve_chunks(
    question,
    top_k=5,
    insurer="care_health"
)

print("Generating answer through OpenRouter...\n")

answer = generate_answer(question, context)

print("=" * 70)
print("INSUREEASE AI RESPONSE")
print("=" * 70)
print(answer)
print("=" * 70)

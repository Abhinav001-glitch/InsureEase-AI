
from app.rag.retriever import retrieve_chunks
from app.rag.llm_service import generate_answer


def ask_question(
    question: str,
    insurer: str | None = None,
    top_k: int = 5,
    upload_id: str | None = None
):
    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    context = retrieve_chunks(
        question=question,
        top_k=top_k,
        insurer=insurer,
        upload_id=upload_id
    )

    answer = generate_answer(
        question=question,
        context=context
    )

    sources = []

    for item in context:
        sources.append({
            "insurer": item["insurer"],
            "product": item["product"],
            "document_type": item["document_type"],
            "filename": item["filename"],
            "page_number": item["page_number"],
            "similarity": item["similarity"],
            "text": item["text"]
        })

    return {
        "question": question,
        "answer": answer,
        "sources": sources
    }

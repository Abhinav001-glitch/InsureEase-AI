
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.rag.pipeline import ask_question

router = APIRouter(prefix="/api/rag", tags=["RAG"])


class QuestionRequest(BaseModel):
    upload_id: str | None = Field(
        default=None,
        min_length=32,
        max_length=32,
        description="Optional upload ID to search one uploaded document"
    )
    question: str = Field(
        min_length=3,
        max_length=1000,
        description="Insurance-related question"
    )

    insurer: str | None = Field(
        default=None,
        description="Optional insurer filter: care_health, hdfc_ergo, star_health, niva_bupa"
    )

    top_k: int = Field(default=5, ge=1, le=10)


@router.post("/ask")
def ask(request: QuestionRequest):

    try:
        result = ask_question(
            upload_id=request.upload_id,
            question=request.question,
            insurer=request.insurer,
            top_k=request.top_k
        )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while processing your question."
        )

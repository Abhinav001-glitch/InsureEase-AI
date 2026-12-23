from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.services.document_upload import (
    process_uploaded_pdf,
    list_uploaded_documents,
)
from app.services.uploaded_feature_extraction import (
    extract_uploaded_document_features,
)

router = APIRouter(
    prefix="/api/documents",
    tags=["Documents"],
)

MAX_FILE_SIZE = 20 * 1024 * 1024

ALLOWED_DOCUMENT_TYPES = {
    "brochure",
    "customer_information_sheet",
    "policy_wording",
    "other",
}


@router.post("/upload")
def upload_document(
    file: UploadFile = File(...),
    insurer: str = Form(...),
    product: str = Form(...),
    document_type: str = Form(...),
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported.",
        )

    if document_type not in ALLOWED_DOCUMENT_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Invalid document type.",
        )

    try:
        file_bytes = file.file.read(MAX_FILE_SIZE + 1)

        if len(file_bytes) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Maximum PDF size is 20 MB.",
            )

        result = process_uploaded_pdf(
            file_bytes=file_bytes,
            filename=file.filename,
            insurer=insurer.strip(),
            product=product.strip(),
            document_type=document_type,
        )

        return result

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(exc)}",
        )


@router.get("/")
def get_uploaded_documents():
    try:
        documents = list_uploaded_documents()

        return {
            "total": len(documents),
            "documents": documents,
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to retrieve documents: {str(exc)}",
        )

@router.post("/{upload_id}/extract-features")
def extract_document_features(upload_id: str, max_chunks: int = 15):
    try:
        return extract_uploaded_document_features(
            upload_id=upload_id,
            max_chunks=max_chunks,
        )

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc))

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Feature extraction failed: {str(exc)}",
        )

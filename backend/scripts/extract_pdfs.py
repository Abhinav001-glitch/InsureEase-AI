
from pathlib import Path
import json
import pymupdf
from datetime import datetime, timezone

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_FILE = OUTPUT_DIR / "extracted_documents.json"

# Product metadata
PRODUCTS = {
    "care_health": "Care Supreme",
    "hdfc_ergo": "my: Optima Secure",
    "star_health": "Star Comprehensive Insurance Policy",
    "niva_bupa": "ReAssure 2.0",
}

DOCUMENT_TYPES = {
    "brochure.pdf": "brochure",
    "customer_information_sheet.pdf": "customer_information_sheet",
    "policy_wording.pdf": "policy_wording",
}


def extract_pdf(pdf_path: Path) -> dict:
    insurer = pdf_path.parent.name
    document_type = DOCUMENT_TYPES.get(
        pdf_path.name, "other"
    )

    result = {
        "insurer": insurer,
        "product": PRODUCTS.get(insurer, "Unknown"),
        "document_type": document_type,
        "filename": pdf_path.name,
        "source_path": str(pdf_path.relative_to(PROJECT_ROOT)),
        "page_count": 0,
        "pages": [],
        "total_characters": 0,
        "empty_pages": [],
    }

    with pymupdf.open(pdf_path) as document:
        result["page_count"] = len(document)

        for page_number, page in enumerate(document, start=1):
            text = page.get_text("text").strip()

            page_data = {
                "page_number": page_number,
                "text": text,
                "character_count": len(text),
            }

            result["pages"].append(page_data)
            result["total_characters"] += len(text)

            if len(text) < 30:
                result["empty_pages"].append(page_number)

    return result


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    pdf_files = sorted(RAW_DIR.rglob("*.pdf"))

    if not pdf_files:
        print("No PDFs found in data/raw/")
        return

    extracted_documents = []

    print("=" * 70)
    print("INSUREEASE AI - PDF EXTRACTION")
    print("=" * 70)

    for index, pdf_path in enumerate(pdf_files, start=1):
        print(
            f"\n[{index}/{len(pdf_files)}] "
            f"{pdf_path.parent.name}/{pdf_path.name}"
        )

        try:
            document = extract_pdf(pdf_path)
            extracted_documents.append(document)

            print(f"Pages: {document['page_count']}")
            print(f"Characters: {document['total_characters']}")
            print(f"Low-text pages: {len(document['empty_pages'])}")

        except Exception as error:
            print(f"ERROR: {error}")

    output = {
        "project": "InsureEase AI",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "document_count": len(extracted_documents),
        "documents": extracted_documents,
    }

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(output, file, ensure_ascii=False, indent=2)

    print("\n" + "=" * 70)
    print("EXTRACTION COMPLETED")
    print("=" * 70)
    print(f"Documents extracted: {len(extracted_documents)}")
    print(f"Output: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()

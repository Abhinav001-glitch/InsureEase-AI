
from pathlib import Path
import fitz

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "raw"

print("=" * 90)
print("INSUREEASE AI — PDF DOCUMENT INSPECTION")
print("=" * 90)

if not RAW_DIR.exists():
    print(f"ERROR: Raw data directory not found: {RAW_DIR}")
    raise SystemExit(1)

pdf_files = sorted(RAW_DIR.rglob("*.pdf"))

if not pdf_files:
    print("No PDF files found in data/raw/")
    raise SystemExit(0)

print(f"\nTotal PDFs found: {len(pdf_files)}")

for pdf_path in pdf_files:
    print(f"\n{'-' * 90}")
    print(f"Insurer: {pdf_path.parent.name}")
    print(f"File: {pdf_path.name}")
    print(f"Size: {pdf_path.stat().st_size / (1024 * 1024):.2f} MB")

    try:
        with fitz.open(pdf_path) as doc:

            page_count = len(doc)
            metadata = doc.metadata or {}

            first_page_text = (
                doc[0].get_text("text") if page_count > 0 else ""
            )

            total_text_chars = sum(
                len(page.get_text("text"))
                for page in doc
            )

            print(f"Pages: {page_count}")
            print(f"PDF Title: {metadata.get('title') or 'Not available'}")
            print(f"Total extracted characters: {total_text_chars}")

            if total_text_chars < 100:
                print("Text Status: POSSIBLY SCANNED — OCR may be needed")
            else:
                print("Text Status: Text extraction available")

            print("\nFIRST PAGE TEXT:")
            print(first_page_text[:900].strip() or "No extractable text")

    except Exception as error:
        print(f"ERROR: Could not read PDF: {error}")

print("\n" + "=" * 90)
print("INSPECTION COMPLETED")
print("=" * 90)
print(f"Successfully attempted inspection of {len(pdf_files)} PDFs.")

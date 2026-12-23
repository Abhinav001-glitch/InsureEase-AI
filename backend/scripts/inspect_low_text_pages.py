
from pathlib import Path
import json
import pymupdf

PROJECT_ROOT = Path(__file__).resolve().parents[2]
JSON_FILE = PROJECT_ROOT / "data" / "processed" / "extracted_documents.json"

with JSON_FILE.open("r", encoding="utf-8") as file:
    data = json.load(file)

print("=" * 70)
print("INSUREEASE AI - LOW TEXT PAGE INSPECTION")
print("=" * 70)

for document in data["documents"]:
    if not document["empty_pages"]:
        continue

    pdf_path = PROJECT_ROOT / document["source_path"]

    print(f"\nInsurer: {document['insurer']}")
    print(f"Document: {document['filename']}")

    with pymupdf.open(pdf_path) as pdf:
        for page_number in document["empty_pages"]:
            page = pdf[page_number - 1]
            text = page.get_text("text").strip()
            images = page.get_images(full=True)

            print(f"\nPage: {page_number}")
            print(f"Extracted characters: {len(text)}")
            print(f"Embedded images: {len(images)}")
            print("Text preview:", repr(text[:300]))

print("\nInspection completed.")

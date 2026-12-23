
from pathlib import Path
import json
import re

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "extracted_documents.json"
)

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "document_chunks.json"
)

CHUNK_SIZE = 1200
CHUNK_OVERLAP = 200


def clean_text(text: str) -> str:
    """Normalize whitespace without removing meaningful content."""

    text = text.replace("\u00a0", " ")
    text = text.replace("\u00ad", "")

    # Normalize horizontal whitespace
    text = re.sub(r"[ \t]+", " ", text)

    # Remove excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def split_into_chunks(text: str) -> list[str]:
    """Split text into overlapping, paragraph-aware chunks."""

    if not text:
        return []

    if len(text) <= CHUNK_SIZE:
        return [text]

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))

        # Try to end at a paragraph or sentence boundary
        if end < len(text):
            search_start = start + int(CHUNK_SIZE * 0.7)

            paragraph_end = text.rfind("\n", search_start, end)
            sentence_end = text.rfind(". ", search_start, end)
            boundary = max(paragraph_end, sentence_end)

            if boundary > start:
                end = boundary + 1

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        next_start = max(start + 1, end - CHUNK_OVERLAP)

        # Avoid starting in the middle of a word
        while (
            next_start < len(text)
            and not text[next_start].isspace()
        ):
            next_start += 1

        start = next_start

    return chunks


def main():
    if not INPUT_FILE.exists():
        print("Extracted document JSON not found.")
        return

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    all_chunks = []
    chunk_id = 1

    print("=" * 70)
    print("INSUREEASE AI - DOCUMENT CHUNKING")
    print("=" * 70)

    for document in data["documents"]:
        document_chunk_count = 0

        for page in document["pages"]:
            text = clean_text(page["text"])

            if not text:
                continue

            page_chunks = split_into_chunks(text)

            for chunk_text in page_chunks:
                chunk = {
                    "chunk_id": f"chunk_{chunk_id:05d}",
                    "insurer": document["insurer"],
                    "product": document["product"],
                    "document_type": document["document_type"],
                    "filename": document["filename"],
                    "page_number": page["page_number"],
                    "text": chunk_text,
                    "character_count": len(chunk_text),
                }

                all_chunks.append(chunk)
                chunk_id += 1
                document_chunk_count += 1

        print(
            f"{document['insurer']} / "
            f"{document['filename']}: "
            f"{document_chunk_count} chunks"
        )

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    output = {
        "project": "InsureEase AI",
        "chunk_size": CHUNK_SIZE,
        "chunk_overlap": CHUNK_OVERLAP,
        "total_chunks": len(all_chunks),
        "chunks": all_chunks,
    }

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(output, file, ensure_ascii=False, indent=2)

    print("\n" + "=" * 70)
    print("CHUNKING COMPLETED")
    print("=" * 70)
    print(f"Total chunks: {len(all_chunks)}")
    print(f"Output: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()

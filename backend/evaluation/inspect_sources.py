from pathlib import Path
import pymupdf
import re

root = Path("data/raw")
output = Path("data/processed/evaluation_source_index.txt")

keywords = [
    "room rent", "icu", "waiting period", "pre-hospitalization",
    "post-hospitalization", "exclusion", "day care", "daycare",
    "no claim bonus", "no claim discount", "restoration",
    "co-payment", "copayment", "deductible", "eligibility",
    "reimbursement", "claim procedure", "pre-existing disease",
    "modern treatment", "domiciliary", "maternity"
]

results = []

for pdf_path in sorted(root.rglob("*.pdf")):
    print(f"Inspecting: {pdf_path}")

    doc = pymupdf.open(pdf_path)

    for page_num, page in enumerate(doc, start=1):
        text = re.sub(r"\s+", " ", page.get_text()).strip()

        if not text:
            continue

        matched = [
            word for word in keywords
            if word in text.lower()
        ]

        if matched:
            results.append(
                f"\n{'=' * 90}\n"
                f"FILE: {pdf_path}\n"
                f"PDF PAGE: {page_num}\n"
                f"TOPICS: {', '.join(matched)}\n"
                f"TEXT:\n{text}\n"
            )

    doc.close()

output.write_text("\n".join(results), encoding="utf-8")

print("\n" + "=" * 60)
print(f"Indexed {len(results)} relevant pages.")
print(f"Saved to: {output}")

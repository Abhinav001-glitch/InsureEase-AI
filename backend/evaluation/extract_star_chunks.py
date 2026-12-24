import json
import re
from pathlib import Path

import pymupdf


PDF_PATH = Path("../data/raw/star_health/customer_information_sheet.pdf")
OUTPUT_PATH = Path("../data/processed/star_health_structured_chunks.json")

PRODUCT = "Star Comprehensive Insurance Policy"
UIN = "SHAHLIP26044V092526"
INSURER = "star_health"
PAGE_NUMBER = 3


def clean(text):
    return re.sub(r"\s+", " ", text).strip()


def make_chunk(chunk_id, benefit, coverage, context, section):
    coverage = coverage.rstrip(" .")
    evidence = (
        "Health insurance policy evidence from Star Health. "
        f"Insurer: Star Health. "
        f"Product: {PRODUCT}. "
        f"Policy UIN: {UIN}. "
        "Document: Customer Information Sheet. "
        f"Section: {section}. "
        f"Benefit: {benefit}. "
        f"Coverage under this policy: {coverage}. "
        f"This evidence answers questions about {context}. "
        f"For the Star Health {PRODUCT} policy, "
        f"the applicable coverage for {benefit} is {coverage}. "
        "This is the specific policy benefit entry, "
        "not a general description of health insurance coverage."
    )

    return {
        "chunk_id": chunk_id,
        "insurer": INSURER,
        "product": PRODUCT,
        "document_type": "customer_information_sheet",
        "filename": "customer_information_sheet.pdf",
        "page_number": PAGE_NUMBER,
        "text": evidence,
        "character_count": len(evidence),
    }


def main():
    document = pymupdf.open(PDF_PATH)

    try:
        page_text = clean(document[PAGE_NUMBER - 1].get_text("text"))
    finally:
        document.close()

    required_phrases = [
        "Medical Expenses incurred up to 60 days prior",
        "All day care procedures requiring less than 24 hours",
    ]

    for phrase in required_phrases:
        if phrase.lower() not in page_text.lower():
            raise ValueError(
                f"Expected source wording not found on PDF page {PAGE_NUMBER}: "
                f"{phrase}"
            )

    chunks = [
        make_chunk(
            chunk_id="star_comprehensive_pre_hospitalization_cis_p3",
            benefit="Pre-Hospitalization",
            coverage=(
                "Medical Expenses incurred up to 60 days prior "
                "to the date of hospitalization."
            ),
            context=(
                "pre-hospitalization medical expenses, medical bills "
                "before hospital admission, and the number of days "
                "before hospitalization covered by the policy"
            ),
            section="II(5)",
        ),
        make_chunk(
            chunk_id="star_comprehensive_day_care_cis_p3",
            benefit="Day Care Treatment",
            coverage=(
                "All day care procedures requiring less than "
                "24 hours of hospitalization."
            ),
            context=(
                "day-care procedures, daycare treatments, medical "
                "procedures completed in less than 24 hours, and "
                "treatments that do not require a 24-hour hospital stay"
            ),
            section="II(2)",
        ),
    ]

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(
        json.dumps(chunks, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"Generated structured chunks: {len(chunks)}")
    print(f"Source: customer_information_sheet.pdf, page {PAGE_NUMBER}")

    for chunk in chunks:
        print(f"\n{chunk['chunk_id']}")
        print(chunk["text"])

    print(f"\nOutput: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()


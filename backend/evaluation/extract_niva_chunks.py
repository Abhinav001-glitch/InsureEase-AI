
import json
import re
from pathlib import Path

import pymupdf


PRODUCT = "ReAssure 2.0"
UIN = "NBHHLIP27054V032627"
INSURER = "niva_bupa"

POLICY_PATH = Path("../data/raw/niva_bupa/policy_wording.pdf")
CIS_PATH = Path("../data/raw/niva_bupa/customer_information_sheet.pdf")

OUTPUT_PATH = Path(
    "../data/processed/niva_bupa_structured_chunks.json"
)


def clean(text):
    return re.sub(r"\s+", " ", text).strip()


def make_chunk(
    chunk_id,
    document_type,
    filename,
    page_number,
    section,
    benefit,
    coverage,
    context,
):
    coverage = coverage.rstrip(" .")

    evidence = (
        "Health insurance policy evidence from Niva Bupa. "
        "Insurer: Niva Bupa. "
        f"Product: {PRODUCT}. "
        f"Policy UIN: {UIN}. "
        f"Document: {filename.replace('_', ' ').replace('.pdf', '')}. "
        f"Section: {section}. "
        f"Benefit: {benefit}. "
        f"Coverage under this policy: {coverage}. "
        f"This evidence answers questions about {context}. "
        f"For the Niva Bupa {PRODUCT} policy, "
        f"the applicable policy provision for {benefit} "
        f"is {coverage}. "
        "This is specific policy wording, not a general "
        "description of health insurance coverage."
    )

    return {
        "chunk_id": chunk_id,
        "insurer": INSURER,
        "product": PRODUCT,
        "document_type": document_type,
        "filename": filename,
        "page_number": page_number,
        "text": evidence,
        "character_count": len(evidence),
    }


def read_page(pdf_path, page_number):
    document = pymupdf.open(pdf_path)

    try:
        return clean(
            document[page_number - 1].get_text("text")
        )
    finally:
        document.close()


def require_phrases(page_text, page_number, phrases):
    for phrase in phrases:
        if phrase.lower() not in page_text.lower():
            raise ValueError(
                f"Expected source wording not found on "
                f"PDF page {page_number}: {phrase}"
            )


def main():
    # Read the exact source pages.
    policy_p6 = read_page(POLICY_PATH, 6)
    policy_p7 = read_page(POLICY_PATH, 7)
    policy_p17 = read_page(POLICY_PATH, 17)

    cis_p1 = read_page(CIS_PATH, 1)

    # Validate source evidence before creating chunks.
    require_phrases(
        policy_p6,
        6,
        [
            "2 hours",
            "24 hours",
            "AYUSH",
        ],
    )

    require_phrases(
        cis_p1,
        1,
        [
            "Expenses before and after hospitalization: 60 and",
            "180 days respectively",
        ],
    )

    require_phrases(
        policy_p7,
        7,
        [
            "Annual Health Checkup",
            "once every Policy Year",
        ],
    )

    require_phrases(
        policy_p17,
        17,
        [
            "Maternity Expenses",
            "ectopic pregnancy",
        ],
    )

    # Generate four focused structured evidence chunks.
    chunks = [

        # NIVA-01: Minimum hospitalization duration.
        make_chunk(
            chunk_id=(
                "niva_reassure_minimum_hospitalization_policy_p6"
            ),
            document_type="policy_wording",
            filename="policy_wording.pdf",
            page_number=6,
            section="4.2",
            benefit="Expenses during Hospitalization",
            coverage=(
                "Hospitalization must be for 2 hours or more. "
                "For AYUSH treatment in an AYUSH Hospital, "
                "the minimum hospitalization duration is "
                "24 hours."
            ),
            context=(
                "minimum hospital admission duration, minimum "
                "hours of hospitalization, 24-hour hospitalization "
                "rules, and AYUSH hospitalization requirements"
            ),
        ),

        # NIVA-02: Pre- and post-hospitalization expenses.
        make_chunk(
            chunk_id=(
                "niva_reassure_pre_post_hospitalization_cis_p1"
            ),
            document_type="customer_information_sheet",
            filename="customer_information_sheet.pdf",
            page_number=1,
            section="4.3",
            benefit="Pre- and Post-Hospitalization Expenses",
            coverage=(
                "Expenses before and after hospitalization are "
                "covered for 60 and 180 days respectively, "
                "up to the Sum Insured."
            ),
            context=(
                "pre-hospitalization expenses, post-hospitalization "
                "expenses, medical bills before admission, medical "
                "bills after discharge, and the number of covered "
                "days before and after hospitalization"
            ),
        ),

        # NIVA-03: Annual health check-up.
        make_chunk(
            chunk_id=(
                "niva_reassure_annual_health_checkup_policy_p7"
            ),
            document_type="policy_wording",
            filename="policy_wording.pdf",
            page_number=7,
            section="Annual Health Checkup",
            benefit="Annual Health Checkup",
            coverage=(
                "The Annual Health Checkup is available once "
                "every Policy Year from day 1 of the policy. "
                "Tests must be booked through the insurer's "
                "digital assets, such as the Mobile App. "
                "The benefit is available only on a cashless "
                "basis; reimbursement is not allowed."
            ),
            context=(
                "annual health check-up eligibility, when the "
                "benefit can be used, policy year, day-one "
                "availability, cashless check-ups, and "
                "reimbursement eligibility"
            ),
        ),

        # NIVA-10: Maternity expenses exclusion.
        make_chunk(
            chunk_id=(
                "niva_reassure_maternity_exclusion_policy_p17"
            ),
            document_type="policy_wording",
            filename="policy_wording.pdf",
            page_number=17,
            section="5.1.16 - Maternity Expenses (Code-Excl18)",
            benefit="Maternity Expenses Exclusion",
            coverage=(
                "Expenses related to childbirth, including "
                "complicated deliveries and caesarean sections, "
                "are excluded, except for ectopic pregnancy. "
                "Expenses towards miscarriage are excluded "
                "unless the miscarriage is due to an accident. "
                "Lawful medical termination of pregnancy during "
                "the policy period is also excluded."
            ),
            context=(
                "maternity coverage, childbirth expenses, delivery, "
                "caesarean section, ectopic pregnancy, miscarriage, "
                "and standard maternity exclusions"
            ),
        ),
    ]

    # Save generated chunks.
    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    OUTPUT_PATH.write_text(
        json.dumps(
            chunks,
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    # Display generated evidence for verification.
    print(f"Generated structured chunks: {len(chunks)}")

    for chunk in chunks:
        print("\n" + "=" * 70)
        print(chunk["chunk_id"])

        print(
            f"Source: {chunk['filename']}, "
            f"page {chunk['page_number']}"
        )

        print(f"Document type: {chunk['document_type']}")
        print(chunk["text"])

    print(f"\nOutput: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()

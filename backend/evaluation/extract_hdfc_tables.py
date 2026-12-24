
import json
import re
from pathlib import Path

import pymupdf

PDF_PATH = Path("../data/raw/hdfc_ergo/policy_wording.pdf")
OUTPUT_PATH = Path(
    "../data/processed/hdfc_optima_secure_table_chunks.json"
)

PAGES = [61, 62, 63, 66, 67]
OPTIMA_SECURE_COLUMN = 3

PRODUCT = "my: Optima Secure"
UIN = "HDFHLIP26058V082526"


def clean(value):
    if value is None:
        return ""
    return re.sub(r"\s+", " ", str(value)).strip()


def benefit_context(benefit):
    """Add benefit-specific natural-language context for retrieval."""

    name = re.sub(r"[\s_-]+", " ", benefit.lower()).strip()

    contexts = {
        "room rent": (
            "hospital room rent limit, room rent eligibility, "
            "hospital room charges, room category restrictions, "
            "eligible hospital room type, single private room, "
            "room rent sublimits, and whether the policy pays "
            "room rent at actuals or applies a fixed monetary limit"
        ),
        "icu": (
            "intensive care unit charges, ICU room charges, "
            "ICU room rent limits, and ICU hospitalization expenses"
        ),
        "pre hospitalization": (
            "pre-hospitalization medical expenses, medical bills "
            "before hospital admission, expenses incurred prior to "
            "hospitalization, the pre-hospitalization coverage period, "
            "and how many days before admission are covered. "
            "This benefit specifies a 60-day pre-hospitalization "
            "coverage period"
        ),
        "post hospitalization": (
            "post-hospitalization medical expenses, medical bills "
            "after hospital discharge, expenses incurred following "
            "hospitalization, the post-hospitalization coverage period, "
            "and how many days after discharge are covered. "
            "This benefit specifies a 180-day post-hospitalization "
            "coverage period"
        ),
        "day care treatment": (
            "day-care procedures, daycare treatments, medical "
            "procedures that do not require 24-hour hospital admission, "
            "treatments completed in less than 24 hours, procedures "
            "covered without an overnight hospital stay, and the "
            "day-care treatment coverage limit"
        ),
        "automatic restore benefit": (
            "restoration of the base sum insured after it is used, "
            "and the amount of sum insured restored"
        ),
        "aggregate deductible": (
            "the aggregate deductible amount, deductible options, "
            "and the amount the policyholder must pay before coverage"
        ),
        "ped": (
            "pre-existing disease waiting period modification, "
            "and the reduced waiting period for pre-existing diseases"
        ),
        "pre existing disease waiting period modification": (
            "pre-existing disease waiting period modification, "
            "and the reduced waiting period for pre-existing diseases"
        ),
        "modification of room rent": (
            "optional room rent modification, room category selection, "
            "and room rent eligibility"
        ),
        "unlimited restore": (
            "unlimited restoration of sum insured, repeated restoration, "
            "and restoration during a policy year"
        ),
        "parenthood": (
            "maternity expenses, embryo freezing, IVF treatment, "
            "and parenthood-related medical expenses"
        ),
        "ayush": (
            "AYUSH hospitalization and Ayurveda, Yoga, Unani, Siddha "
            "and Homeopathy treatment expenses"
        ),
        "organ donor": (
            "organ donor medical expenses and expenses related "
            "to organ harvesting for transplantation"
        ),
        "road ambulance": (
            "road ambulance charges and emergency transportation "
            "to a hospital"
        ),
        "domiciliary hospitalization": (
            "medical treatment at home when domiciliary hospitalization "
            "conditions are met"
        ),
        "home healthcare": (
            "home healthcare treatment and medical care provided at home"
        ),
        "e opinion": (
            "medical second opinion and expert opinion for critical illness"
        ),
        "global health": (
            "international medical coverage and health treatment abroad"
        ),
        "overseas travel": (
            "overseas medical expenses and medical coverage during travel"
        ),
        "infinite benefit": (
            "infinite sum insured benefit and unlimited sum insured"
        ),
    }

    for keyword, context in contexts.items():
        if keyword in name:
            return context

    return (
        f"policy coverage, eligibility, limits and conditions "
        f"related to {benefit}"
    )


def make_chunk(chunk_id, page_number, section, benefit, coverage):
    context = benefit_context(benefit)

    # Remove trailing punctuation to avoid duplicate full stops.
    coverage = coverage.rstrip(" .")

    evidence = (
        f"Health insurance policy evidence from HDFC ERGO. "
        f"Insurer: HDFC ERGO. "
        f"Product: {PRODUCT}. "
        f"Policy UIN: {UIN}. "
        f"Document: Policy wording. "
        f"Section: {section}. "
        f"Benefit: {benefit}. "
        f"Coverage under this policy: {coverage}. "
        f"This evidence answers questions about {context}. "
        f"For the HDFC ERGO {PRODUCT} policy, "
        f"the applicable coverage for {benefit} is {coverage}. "
        f"This is the specific policy benefit entry for {benefit}, "
        f"not a general description of health insurance coverage."
    )

    return {
        "chunk_id": chunk_id,
        "insurer": "hdfc_ergo",
        "product": PRODUCT,
        "document_type": "policy_wording",
        "filename": "policy_wording.pdf",
        "page_number": page_number,
        "text": evidence,
        "character_count": len(evidence)
    }


def extract_table_chunks(document):
    chunks = []

    for page_number in PAGES:
        page = document[page_number - 1]
        tables = page.find_tables().tables

        if not tables:
            print(f"WARNING: No table found on page {page_number}")
            continue

        for table_index, table in enumerate(tables):
            rows = table.extract()

            for row_index, row in enumerate(rows):
                if len(row) <= OPTIMA_SECURE_COLUMN:
                    continue

                benefit = clean(row[1])
                coverage = clean(row[OPTIMA_SECURE_COLUMN])
                section = clean(row[0])

                if not benefit or not coverage:
                    continue

                if benefit.lower() in {"plans", "plan"}:
                    continue

                if coverage.replace(" ", "").lower() == "optimasecure":
                    continue

                chunks.append(
                    make_chunk(
                        chunk_id=(
                            f"hdfc_optima_secure_table_"
                            f"p{page_number}_t{table_index}_r{row_index}"
                        ),
                        page_number=page_number,
                        section=section,
                        benefit=benefit,
                        coverage=coverage
                    )
                )

    return chunks


def extract_addon_chunks():
    addons = [
        {
            "chunk_id": "hdfc_optima_secure_addon_unlimited_restore_p69",
            "section": "Add-on Covers",
            "benefit": "Unlimited Restore (Add-on)",
            "coverage": (
                "Provides unlimited restoration in a Policy Year."
            )
        },
        {
            "chunk_id": "hdfc_optima_secure_addon_parenthood_p69",
            "section": "Add-on Covers",
            "benefit": "Parenthood",
            "coverage": (
                "Covers Maternity Expenses, Embryo freezing costs "
                "and IVF treatments post waiting period of 2 years."
            )
        }
    ]

    return [
        make_chunk(
            chunk_id=addon["chunk_id"],
            page_number=69,
            section=addon["section"],
            benefit=addon["benefit"],
            coverage=addon["coverage"]
        )
        for addon in addons
    ]


def main():
    document = pymupdf.open(PDF_PATH)

    try:
        chunks = extract_table_chunks(document)
    finally:
        document.close()

    addon_chunks = extract_addon_chunks()
    chunks.extend(addon_chunks)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    OUTPUT_PATH.write_text(
        json.dumps(chunks, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print(f"\nGenerated structured chunks: {len(chunks)}")
    print(f"Table chunks: {len(chunks) - len(addon_chunks)}")
    print(f"Add-on chunks: {len(addon_chunks)}")
    print(f"Output: {OUTPUT_PATH}")

    for chunk in chunks:
        print(
            f"\nPage {chunk['page_number']} | "
            f"{chunk['chunk_id']}\n{chunk['text']}"
        )


if __name__ == "__main__":
    main()


from pathlib import Path
import re
import pymupdf

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "raw"

for insurer in ["care_health", "star_health"]:
    folder = RAW_DIR / insurer

    print(f"\n{'=' * 65}")
    print(insurer.upper())
    print("=" * 65)

    for filename in ["customer_information_sheet.pdf", "policy_wording.pdf"]:
        path = folder / filename

        print(f"\n{filename}")

        with pymupdf.open(path) as doc:
            text = "\n".join(page.get_text() for page in doc)

        uins = sorted(set(re.findall(
            r"\b[A-Z]{2,6}HLIP\d{5}V\d{6}\b",
            text
        )))

        print("UINs found:", uins if uins else "None found")

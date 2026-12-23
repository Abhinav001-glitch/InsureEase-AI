
from pathlib import Path
import sys
import io
import re
import json
from datetime import datetime
from contextlib import redirect_stdout
from collections import Counter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from app.services.feature_extractor import (
    get_candidate_chunks,
    extract_features_from_chunk,
)

# ============================================================
# CONFIGURATION
# ============================================================

INSURERS = [
    "care_health",
    "hdfc_ergo",
    "star_health",
    "niva_bupa",
]

CHUNKS_PER_INSURER = 5

REPORT_DIR = ROOT / "data" / "processed"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

REPORT_PATH = REPORT_DIR / "extraction_quality_report.json"

# ============================================================
# REPORT DATA
# ============================================================

report = {
    "project": "InsureEase AI",
    "generated_at": datetime.now().isoformat(timespec="seconds"),
    "chunks_per_insurer_requested": CHUNKS_PER_INSURER,
    "insurers": {},
    "overall": {},
}

overall_chunks = 0
overall_verified = 0
overall_rejected = 0
overall_errors = 0

overall_categories = Counter()
overall_rejection_reasons = Counter()

# ============================================================
# HEADER
# ============================================================

print("=" * 70)
print("INSUREEASE AI - EXTRACTION QUALITY EVALUATION")
print("=" * 70)

print(f"Insurers: {len(INSURERS)}")
print(f"Maximum chunks per insurer: {CHUNKS_PER_INSURER}")
print(f"Maximum API calls: {len(INSURERS) * CHUNKS_PER_INSURER}")

# ============================================================
# PROCESS EACH INSURER
# ============================================================

for insurer in INSURERS:

    print("\n\n" + "=" * 70)
    print(f"INSURER: {insurer.upper()}")
    print("=" * 70)

    insurer_report = {
        "chunks_selected": 0,
        "chunks_processed": 0,
        "verified_features": 0,
        "rejected_features": 0,
        "errors": 0,
        "features": [],
        "rejection_reasons": {},
        "chunk_results": [],
    }

    categories = Counter()
    rejection_reasons = Counter()

    try:
        chunks = get_candidate_chunks(
            insurer,
            limit=CHUNKS_PER_INSURER,
        )

    except Exception as error:
        print(f"Candidate retrieval failed: {error}")
        insurer_report["errors"] += 1
        overall_errors += 1
        report["insurers"][insurer] = insurer_report
        continue

    insurer_report["chunks_selected"] = len(chunks)

    if not chunks:
        print("No candidate chunks found.")
        report["insurers"][insurer] = insurer_report
        continue

    for chunk in chunks:

        print("\n" + "-" * 60)
        print(f"Product: {chunk['product']}")
        print(f"Document: {chunk['document_type']}")
        print(f"Page: {chunk['page_number']}")
        print(f"Chunk: {chunk['chunk_id']}")

        chunk_result = {
            "chunk_id": chunk["chunk_id"],
            "product": chunk["product"],
            "document_type": chunk["document_type"],
            "page_number": chunk["page_number"],
            "verified_features": [],
            "rejected_features": [],
            "error": None,
        }

        captured_output = io.StringIO()

        try:
            with redirect_stdout(captured_output):
                features = extract_features_from_chunk(chunk)

            logs = captured_output.getvalue()

            insurer_report["chunks_processed"] += 1
            overall_chunks += 1

            # ------------------------------------------------
            # COLLECT REJECTION LOGS
            # ------------------------------------------------

            for line in logs.splitlines():

                line = line.strip()

                if line.startswith("Rejected "):
                    chunk_result["rejected_features"].append(line)

                    rejection_reasons[line.split(":")[0]] += 1

            rejected_count = len(chunk_result["rejected_features"])

            insurer_report["rejected_features"] += rejected_count
            overall_rejected += rejected_count

            # ------------------------------------------------
            # COLLECT VERIFIED FEATURES
            # ------------------------------------------------

            for feature in features:

                feature_data = {
                    "feature_key": feature.feature_key,
                    "feature_name": feature.feature_name,
                    "value_text": feature.value_text,
                    "applicability": feature.applicability,
                    "source_chunk_id": feature.source_chunk_id,
                    "source_document_type": feature.source_document_type,
                    "source_page": feature.source_page,
                    "evidence_text": feature.evidence_text,
                    "confidence": feature.confidence,
                }

                chunk_result["verified_features"].append(feature_data)

                insurer_report["features"].append(feature_data)

                categories[feature.feature_key] += 1

                print(
                    f"VERIFIED: {feature.feature_name} "
                    f"({feature.feature_key})"
                )

            verified_count = len(features)

            insurer_report["verified_features"] += verified_count
            overall_verified += verified_count

            print(f"Verified: {verified_count}")
            print(f"Rejected: {rejected_count}")

            # Display model and validation logs without dumping
            # the entire raw model response.
            for line in logs.splitlines():

                line = line.strip()

                if (
                    line.startswith("OpenRouter model:")
                    or line.startswith("Rejected ")
                ):
                    print(line)

        except Exception as error:

            error_message = str(error)

            chunk_result["error"] = error_message

            insurer_report["errors"] += 1
            overall_errors += 1

            print(f"ERROR: {error_message}")

            # Stop evaluation if the API is unavailable,
            # rate-limited, or credits are insufficient.
            error_lower = error_message.lower()

            stop_keywords = (
                "429",
                "402",
                "rate limit",
                "insufficient",
                "payment required",
                "unauthorized",
                "401",
                "403",
            )

            if any(
                keyword in error_lower
                for keyword in stop_keywords
            ):
                print(
                    "\nStopping evaluation to prevent "
                    "unnecessary API requests."
                )

                chunk_result["error"] = error_message
                insurer_report["chunk_results"].append(
                    chunk_result
                )

                break

        insurer_report["chunk_results"].append(chunk_result)

    # --------------------------------------------------------
    # INSURER SUMMARY
    # --------------------------------------------------------

    insurer_report["rejection_reasons"] = dict(rejection_reasons)

    insurer_report["verified_feature_categories"] = dict(categories)

    insurer_report["evidence_acceptance_rate"] = round(
        insurer_report["verified_features"]
        / max(
            insurer_report["verified_features"]
            + insurer_report["rejected_features"],
            1,
        )
        * 100,
        2,
    )

    report["insurers"][insurer] = insurer_report

    overall_categories.update(categories)
    overall_rejection_reasons.update(rejection_reasons)

    print("\n" + "=" * 55)
    print(f"{insurer.upper()} SUMMARY")
    print("=" * 55)

    print(f"Chunks selected: {insurer_report['chunks_selected']}")
    print(f"Chunks processed: {insurer_report['chunks_processed']}")
    print(f"Verified features: {insurer_report['verified_features']}")
    print(f"Rejected features: {insurer_report['rejected_features']}")
    print(f"Errors: {insurer_report['errors']}")

    print("\nFeature categories:")

    for key, count in categories.items():
        print(f"  {key}: {count}")

# ============================================================
# OVERALL SUMMARY
# ============================================================

overall_acceptance_rate = round(
    overall_verified / max(overall_verified + overall_rejected, 1) * 100,
    2,
)

report["overall"] = {
    "chunks_processed": overall_chunks,
    "verified_features": overall_verified,
    "rejected_features": overall_rejected,
    "errors": overall_errors,
    "evidence_acceptance_rate": overall_acceptance_rate,
    "feature_categories": dict(overall_categories),
    "rejection_reasons": dict(overall_rejection_reasons),
}

# ============================================================
# SAVE JSON REPORT
# ============================================================

with open(REPORT_PATH, "w", encoding="utf-8") as file:
    json.dump(report, file, indent=4, ensure_ascii=False)

# ============================================================
# FINAL OUTPUT
# ============================================================

print("\n\n" + "=" * 70)
print("FINAL EXTRACTION QUALITY REPORT")
print("=" * 70)

print(f"Total chunks processed: {overall_chunks}")
print(f"Verified features: {overall_verified}")
print(f"Rejected features: {overall_rejected}")
print(f"Errors: {overall_errors}")

print(
    f"Evidence acceptance rate: "
    f"{overall_acceptance_rate}%"
)

print("\nFeature categories:")

for key, count in overall_categories.items():
    print(f"  {key}: {count}")

print("\nRejection reasons:")

for reason, count in overall_rejection_reasons.items():
    print(f"  {reason}: {count}")

print("\nJSON report saved to:")
print(REPORT_PATH)

print("\nExtraction quality evaluation completed.")

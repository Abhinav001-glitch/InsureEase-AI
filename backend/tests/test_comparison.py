from app.schemas.recommendations import FeatureEvidence


def test_feature_evidence_accepts_structured_conditions():
    conditions = {
        "limits_by_sum_insured": {
            "500000": {
                "oral_chemotherapy": 125000,
                "balloon_sinuplasty": 50000,
            },
            "1000000": {
                "oral_chemotherapy": 200000,
                "balloon_sinuplasty": 100000,
            },
        },
        "limit_basis": "per policy period",
    }

    evidence = FeatureEvidence(
        feature_key="modern_treatment",
        feature_name="Modern treatment limits - Table 1",
        value_text="Limits vary by Sum Insured.",
        conditions=conditions,
        applicability="base",
        source_page=10,
        source_chunk_id="chunk_00718",
        evidence_text="Coverage for Modern Treatments table.",
        verification_status="verified",
    )

    assert evidence.conditions == conditions


def test_nested_sum_insured_mappings_survive_serialization():
    conditions = {
        "limits_by_sum_insured": {
            "500000": {"oral_chemotherapy": 125000},
            "1000000": {"oral_chemotherapy": 200000},
        }
    }

    evidence = FeatureEvidence(
        feature_key="modern_treatment",
        conditions=conditions,
    )

    serialized = evidence.model_dump()

    assert serialized["conditions"]["limits_by_sum_insured"]["500000"][
        "oral_chemotherapy"
    ] == 125000

    assert serialized["conditions"]["limits_by_sum_insured"]["1000000"][
        "oral_chemotherapy"
    ] == 200000


def test_existing_feature_evidence_works_without_conditions():
    evidence = FeatureEvidence(
        feature_key="icu_limit",
        feature_name="ICU coverage limit",
        value_text="ICU admission payable up to Base Sum Insured.",
        applicability="base",
    )

    assert evidence.conditions == {}

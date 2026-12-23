from app.recommendation.scoring import _evaluate_treatment_limit
from app.schemas.recommendations import FeatureEvidence


def make_evidence(conditions):
    return FeatureEvidence(
        feature_key="modern_treatment",
        feature_name="Modern treatment limits - Table 1",
        value_text="Limits vary by Sum Insured.",
        conditions=conditions,
        applicability="base",
        source_page=10,
        source_chunk_id="chunk_00718",
        evidence_text="Modern treatment limits table.",
        verification_status="verified",
    )


def test_treatment_limit_meets_minimum():
    evidence = [
        make_evidence({
            "limits_by_sum_insured": {
                "1000000": {
                    "oral_chemotherapy": 200000
                }
            }
        })
    ]

    status, supporting, explanation = _evaluate_treatment_limit(
        evidence,
        "oral_chemotherapy",
        1000000,
        150000,
    )

    assert status == "matched"
    assert len(supporting) == 1
    assert "200,000" in explanation


def test_treatment_limit_below_minimum():
    evidence = [
        make_evidence({
            "limits_by_sum_insured": {
                "1000000": {
                    "oral_chemotherapy": 200000
                }
            }
        })
    ]

    status, supporting, explanation = _evaluate_treatment_limit(
        evidence,
        "oral_chemotherapy",
        1000000,
        300000,
    )

    assert status == "unmatched"
    assert len(supporting) == 1
    assert "below your minimum" in explanation


def test_treatment_covered_up_to_sum_insured():
    evidence = [
        make_evidence({
            "up_to_sum_insured": [
                "bronchial_thermoplasty"
            ]
        })
    ]

    status, supporting, explanation = _evaluate_treatment_limit(
        evidence,
        "bronchial_thermoplasty",
        1000000,
        500000,
    )

    assert status == "matched"
    assert len(supporting) == 1


def test_missing_treatment_evidence_is_unassessed():
    status, supporting, explanation = _evaluate_treatment_limit(
        [],
        "oral_chemotherapy",
        1000000,
        300000,
    )

    assert status == "unassessed"
    assert supporting == []


def test_missing_sum_insured_is_unassessed():
    evidence = [
        make_evidence({
            "limits_by_sum_insured": {
                "1000000": {
                    "oral_chemotherapy": 200000
                }
            }
        })
    ]

    status, supporting, explanation = _evaluate_treatment_limit(
        evidence,
        "oral_chemotherapy",
        None,
        150000,
    )

    assert status == "unassessed"
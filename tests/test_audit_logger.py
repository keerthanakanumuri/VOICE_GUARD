from src.audit.logger import create_audit_record

def test_audit_record_creation():
    result = {
        "violations": [],
        "risk": {
            "risk_score": 0,
            "risk_level": "low"
        },
        "compliance": {
            "is_compliant": True,
            "invariant_errors": []
        }
    }

    record = create_audit_record("CALL001", result)

    assert record["call_id"] == "CALL001"
    assert record["audit_id"]
    assert record["timestamp"]
    assert record["compliance"]["is_compliant"] is True

def test_unique_audit_ids():
    result = {
        "violations": [],
        "risk": {"risk_score": 0, "risk_level": "low"},
        "compliance": {"is_compliant": True, "invariant_errors": []}
    }

    first = create_audit_record("CALL001", result)
    second = create_audit_record("CALL001", result)

    assert first["audit_id"] != second["audit_id"]
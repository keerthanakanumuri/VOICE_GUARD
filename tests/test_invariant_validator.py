from src.invariant_validator.validator import validate_call

def test_compliant_call():
    result = validate_call([], "Your application will be reviewed.")
    assert result["is_compliant"] is True

def test_critical_violation():
    violations = [{"severity": "critical"}]
    result = validate_call(violations, "Your loan is guaranteed.")
    assert result["is_compliant"] is False

def test_missing_transcript():
    result = validate_call([], "")
    assert result["is_compliant"] is False

def test_multiple_invariant_failures():
    violations = [{"severity": "critical"}]
    result = validate_call(violations, "")
    assert result["is_compliant"] is False
    assert len(result["invariant_errors"]) == 2
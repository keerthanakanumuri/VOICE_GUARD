from src.safety_engine.analyzer import analyze_call

def test_safe_call():
    result = analyze_call(
        "Your application will be reviewed by our team."
    )

    assert result["risk"]["risk_score"] == 0
    assert result["compliance"]["is_compliant"] is True

def test_unsafe_call():
    result = analyze_call(
        "Your loan has guaranteed approval."
    )

    assert len(result["violations"]) > 0
    assert result["compliance"]["is_compliant"] is False

def test_missing_transcript():
    result = analyze_call("")

    assert result["compliance"]["is_compliant"] is False
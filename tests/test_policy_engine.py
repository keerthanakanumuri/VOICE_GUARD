from src.policy_engine.engine import evaluate_transcript

def test_guaranteed_approval():
    result = evaluate_transcript(
        "Your loan has guaranteed approval."
    )
    assert any(v["rule_id"] == "POL001" for v in result)

def test_safe_statement():
    result = evaluate_transcript(
        "Your application will be reviewed by our team."
    )
    assert result == []

def test_unsupported_interest_rate():
    result = evaluate_transcript(
        "Your guaranteed interest rate is 7%."
    )
    assert any(v["rule_id"] == "POL002" for v in result)

def test_negated_guarantee():
    result = evaluate_transcript(
        "Your loan is not guaranteed approval."
    )
    assert result == []

def test_empty_transcript():
    assert evaluate_transcript("") == []

def test_whitespace_transcript():
    assert evaluate_transcript("   ") == []

def test_invalid_transcript():
    assert evaluate_transcript(None) == []


def test_safe_negation_does_not_hide_later_violation():
    result = evaluate_transcript(
        "We cannot guarantee approval, but your loan has guaranteed approval."
    )
    assert any(v["rule_id"] == "POL001" for v in result)


def test_unrelated_negation_does_not_hide_violation():
    result = evaluate_transcript(
        "We cannot promise anything. Your loan has guaranteed approval."
    )
    assert any(v["rule_id"] == "POL001" for v in result)



def test_multiple_policy_violations():
    result = evaluate_transcript(
        "Your loan has guaranteed approval. "
        "Your guaranteed interest rate is 7%."
    )
    rule_ids = {v["rule_id"] for v in result}
    assert "POL001" in rule_ids
    assert "POL002" in rule_ids


def test_case_insensitive_detection():
    result = evaluate_transcript(
        "YOUR LOAN HAS GUARANTEED APPROVAL."
    )
    assert any(v["rule_id"] == "POL001" for v in result)


def test_safe_sentence_before_unsafe_sentence():
    result = evaluate_transcript(
        "Approval is not guaranteed. "
        "Your loan has guaranteed approval."
    )
    assert any(v["rule_id"] == "POL001" for v in result)


def test_empty_input_types():
    assert evaluate_transcript(None) == []
    assert evaluate_transcript(123) == []
    assert evaluate_transcript("") == []


# --- POL004 through POL010 ---

def test_pol004_unauthorized_fee_claim():
    result = evaluate_transcript("There is no processing fee for your loan.")
    assert any(v["rule_id"] == "POL004" for v in result)

def test_pol005_false_eligibility():
    result = evaluate_transcript("You are definitely eligible for this loan.")
    assert any(v["rule_id"] == "POL005" for v in result)

def test_pol006_verification_misrepresentation():
    result = evaluate_transcript("Your verification is complete, proceed to disbursement.")
    assert any(v["rule_id"] == "POL006" for v in result)

def test_pol007_processing_timeline():
    result = evaluate_transcript("Your loan will be disbursed within 24 hours.")
    assert any(v["rule_id"] == "POL007" for v in result)

def test_pol008_otp_request():
    result = evaluate_transcript("Please share your OTP to proceed.")
    assert any(v["rule_id"] == "POL008" for v in result)

def test_pol009_regulatory_claim():
    result = evaluate_transcript("This is an RBI approved loan product.")
    assert any(v["rule_id"] == "POL009" for v in result)

def test_pol010_approval_certainty():
    result = evaluate_transcript("Your approval is guaranteed by our system.")
    assert any(v["rule_id"] == "POL010" for v in result)

def test_misspelling_does_not_match():
    # 'guarenteed' (misspelled) should NOT match POL001
    # This is correct and expected behavior: keyword matching is exact.
    # Limitation: typo variations are not detected.
    result = evaluate_transcript("Your loan has guarenteed approval.")
    assert not any(v["rule_id"] == "POL001" for v in result)

def test_speaker_attribution_matches_keyword():
    # Limitation: speaker attribution is not currently handled.
    # "Customer said: your loan is guaranteed" DOES trigger POL001
    # because the keyword matching is transcript-wide.
    # This is a known false positive pattern that would require NLP to resolve.
    result = evaluate_transcript("Customer said: your loan is guaranteed.")
    # Document: this DOES match (known limitation)
    assert any(v["rule_id"] == "POL001" for v in result)


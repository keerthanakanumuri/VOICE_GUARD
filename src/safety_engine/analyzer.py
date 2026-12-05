from src.policy_engine.engine import evaluate_transcript
from src.safety_engine.risk_scorer import calculate_risk
from src.invariant_validator.validator import validate_call

def analyze_call(transcript):
    violations = evaluate_transcript(transcript)

    risk = calculate_risk(violations)

    validation = validate_call(violations, transcript)

    return {
        "violations": violations,
        "risk": risk,
        "compliance": validation
    }
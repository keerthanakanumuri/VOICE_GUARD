def validate_call(violations, transcript):
    errors = []

    if not isinstance(transcript, str) or not transcript.strip():
        errors.append("MISSING_TRANSCRIPT")

    if any(v["severity"] == "critical" for v in violations):
        errors.append("CRITICAL_POLICY_VIOLATION")

    return {
        "is_compliant": len(errors) == 0,
        "invariant_errors": errors
    }
def calculate_risk(violations):
    if not violations:
        return {
            "risk_score": 0,
            "risk_level": "low"
        }

    weights = {
        "critical": 50,
        "high": 30,
        "medium": 15,
        "low": 5
    }

    score = sum(
        weights.get(v["severity"], 0)
        for v in violations
    )

    score = min(score, 100)

    if score >= 70:
        level = "critical"
    elif score >= 40:
        level = "high"
    elif score >= 15:
        level = "medium"
    else:
        level = "low"

    return {
        "risk_score": score,
        "risk_level": level
    }
from src.safety_engine.risk_scorer import calculate_risk

def test_no_violations():
    result = calculate_risk([])
    assert result["risk_score"] == 0
    assert result["risk_level"] == "low"

def test_critical_violation():
    violations = [{"severity": "critical"}]
    result = calculate_risk(violations)
    assert result["risk_score"] == 50
    assert result["risk_level"] == "high"

def test_multiple_violations():
    violations = [
        {"severity": "critical"},
        {"severity": "high"}
    ]
    result = calculate_risk(violations)
    assert result["risk_score"] == 80
    assert result["risk_level"] == "critical"

def test_score_capped_at_100():
    # Three critical violations = 150, capped at 100
    violations = [
        {"severity": "critical"},
        {"severity": "critical"},
        {"severity": "critical"}
    ]
    result = calculate_risk(violations)
    assert result["risk_score"] == 100
    assert result["risk_level"] == "critical"

def test_risk_level_low_boundary():
    # score 0 -> low
    result = calculate_risk([])
    assert result["risk_level"] == "low"

def test_risk_level_medium_boundary():
    # score 15 -> medium (3 low violations = 15)
    violations = [{"severity": "low"}, {"severity": "low"}, {"severity": "low"}]
    result = calculate_risk(violations)
    assert result["risk_score"] == 15
    assert result["risk_level"] == "medium"

def test_risk_level_high_boundary():
    # score 40 -> high (medium+medium+medium = 45 -> high, or critical=50 -> high)
    violations = [{"severity": "critical"}]
    result = calculate_risk(violations)
    assert result["risk_score"] == 50
    assert result["risk_level"] == "high"

def test_risk_level_critical_boundary():
    # score 70 -> critical (critical + high = 80)
    violations = [{"severity": "critical"}, {"severity": "high"}]
    result = calculate_risk(violations)
    assert result["risk_score"] == 80
    assert result["risk_level"] == "critical"
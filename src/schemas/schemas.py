from typing import List, Optional, Dict
from pydantic import BaseModel, ConfigDict

class AnalyzeRequest(BaseModel):
    call_id: str
    transcript: str

class ViolationOut(BaseModel):
    rule_id: str
    rule_name: str
    severity: str
    evidence: str

class RiskOut(BaseModel):
    risk_score: int
    risk_level: str

class ComplianceOut(BaseModel):
    is_compliant: bool
    invariant_errors: List[str]

class AnalyzeResponse(BaseModel):
    call_id: str
    violations: List[ViolationOut]
    risk: RiskOut
    compliance: ComplianceOut
    audit_id: str

class AuditRecordOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    audit_id: str
    call_id: str
    timestamp: str
    violations: List[ViolationOut]
    risk: RiskOut
    compliance: ComplianceOut
    transcript: Optional[str] = None

class MetricsResponse(BaseModel):
    total_calls: int
    compliant_calls: int
    non_compliant_calls: int
    critical_violations: int
    average_risk_score: float
    risk_distribution: Dict[str, int]

from datetime import datetime, timezone
from uuid import uuid4

def create_audit_record(call_id, result, transcript=None):
    return {
        "audit_id": str(uuid4()),
        "call_id": call_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "violations": result["violations"],
        "risk": result["risk"],
        "compliance": result["compliance"],
        "transcript": transcript
    }

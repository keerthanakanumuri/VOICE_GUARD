import os
from sqlalchemy.exc import IntegrityError, OperationalError
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import text, func

from src.safety_engine.analyzer import analyze_call
from src.audit.logger import create_audit_record
from src.audit.database import engine, SessionLocal, Base
from src.audit.models import AuditRecord
from src.schemas import (
    AnalyzeRequest, AnalyzeResponse, AuditRecordOut, MetricsResponse
)

Base.metadata.create_all(bind=engine)

# Add transcript column if it doesn't exist (SQLite migration)
with engine.begin() as connection:
    try:
        connection.execute(text("ALTER TABLE audit_records ADD COLUMN transcript TEXT"))
    except OperationalError as e:
        if "duplicate column" not in str(e).lower():
            raise  # re-raise genuine schema errors
        # column already exists — safe to ignore
    connection.execute(text(
        "CREATE UNIQUE INDEX IF NOT EXISTS "
        "uq_audit_records_call_id ON audit_records (call_id)"
    ))

app = FastAPI(
    title="VoiceGuard",
    description="AI Voice Agent Safety and Compliance Platform",
    version="1.0.0"
)

# Allow origins can be overridden via environment variable for production deployments.
# Wildcard ("*") cannot be combined with allow_credentials=True in browsers, so we
# use explicit origins. The default covers local Vite dev (5173) and nginx (80/8080).
_default_origins = [
    "http://localhost:5173",
    "http://localhost:80",
    "http://localhost:8080",
    "http://localhost",
]
_allowed_origins_env = os.environ.get("ALLOWED_ORIGINS", "")
allowed_origins = (
    [o.strip() for o in _allowed_origins_env.split(",") if o.strip()]
    if _allowed_origins_env
    else _default_origins
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/", include_in_schema=True)
def home():
    return {"project": "VoiceGuard", "status": "running", "version": "1.0.0"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(request: AnalyzeRequest, db: Session = Depends(get_db)):
    result = analyze_call(request.transcript)
    audit_record = create_audit_record(request.call_id, result, transcript=request.transcript)

    db_record = AuditRecord(**audit_record)
    db.add(db_record)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()

        existing_record = db.query(AuditRecord).filter(
            AuditRecord.call_id == request.call_id
        ).first()

        if existing_record:
            raise HTTPException(
                status_code=409,
                detail="This call has already been analyzed."
            )

        raise

    return {
        "call_id": request.call_id,
        **result,
        "audit_id": audit_record["audit_id"]
    }

@app.get("/audit")
def get_audit_records(  # returns {total_count, records} — not directly modelled by AuditRecordOut
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):
    total = db.query(func.count(AuditRecord.audit_id)).scalar()
    records = (
        db.query(AuditRecord)
        .order_by(AuditRecord.timestamp.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return {
        "total_count": total,
        "records": [
            {
                "audit_id": r.audit_id,
                "call_id": r.call_id,
                "timestamp": r.timestamp,
                "violations": r.violations,
                "risk": r.risk,
                "compliance": r.compliance,
                "transcript": r.transcript
            }
            for r in records
        ]
    }

@app.get("/audit/{call_id}", response_model=AuditRecordOut)
def get_audit_record_by_call_id(call_id: str, db: Session = Depends(get_db)):
    record = db.query(AuditRecord).filter(AuditRecord.call_id == call_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Audit record not found")
    return {
        "audit_id": record.audit_id,
        "call_id": record.call_id,
        "timestamp": record.timestamp,
        "violations": record.violations,
        "risk": record.risk,
        "compliance": record.compliance,
        "transcript": record.transcript
    }

@app.get("/metrics", response_model=MetricsResponse)
def get_metrics(db: Session = Depends(get_db)):
    records = db.query(AuditRecord).all()
    total = len(records)
    compliant = sum(1 for r in records if r.compliance.get("is_compliant", False))
    non_compliant = total - compliant
    all_violations = [v for r in records for v in (r.violations or [])]
    critical_count = sum(1 for v in all_violations if v.get("severity") == "critical")
    scores = [r.risk.get("risk_score", 0) for r in records]
    avg_score = round(sum(scores) / total, 2) if total > 0 else 0.0
    risk_dist: dict = {}
    for r in records:
        level = r.risk.get("risk_level", "low")
        risk_dist[level] = risk_dist.get(level, 0) + 1
    return {
        "total_calls": total,
        "compliant_calls": compliant,
        "non_compliant_calls": non_compliant,
        "critical_violations": critical_count,
        "average_risk_score": avg_score,
        "risk_distribution": risk_dist
    }

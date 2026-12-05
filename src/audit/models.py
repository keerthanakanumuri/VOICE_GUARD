from sqlalchemy import Column, String, JSON
from src.audit.database import Base

class AuditRecord(Base):
    __tablename__ = "audit_records"
    __table_args__ = {"extend_existing": True}

    audit_id = Column(String, primary_key=True, index=True)
    call_id = Column(String, nullable=False, unique=True, index=True)
    timestamp = Column(String, nullable=False)
    violations = Column(JSON, nullable=False)
    risk = Column(JSON, nullable=False)
    compliance = Column(JSON, nullable=False)
    transcript = Column(String, nullable=True)

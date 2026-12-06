# VoiceGuard — AI Voice Agent Safety & Compliance Verification Platform

**Problem 4 — AI Voice Agent Safety & Invariant Verification**  
Yubi Engineering Campus Challenge

---

## One-Command Execution

```bash
make run
```

This builds Docker images for the backend and frontend and starts both services. The backend is available at `http://localhost:8000` and the frontend at `http://localhost:3000`. First build takes 2–3 minutes while Docker pulls base images and installs dependencies.

**Prerequisites:** Docker Desktop must be installed and running.

---

## Project Overview

VoiceGuard is an independent safety and compliance verification layer for AI voice-agent conversations. It analyzes call transcripts for policy violations, calculates risk scores, validates safety invariants, and maintains an auditable record of every analyzed conversation — designed to operate at scale across regulated industries (banking, lending, insurance, healthcare).

---

## Problem Statement

AI voice agents in regulated industries can accidentally make false promises, provide unauthorized information, violate company policies, or communicate misleading statements. VoiceGuard acts as an independent verification layer that catches these violations before they cause regulatory or reputational harm. It is designed to handle 100,000 daily calls with zero compliance boundary breaches.

---

## Key Features

- Configurable rule-based policy engine with 10 violation categories (POL001–POL010)
- Negation-aware keyword matching to reduce false positives
- Transparent risk scoring (0–100) with four severity tiers
- Independent safety invariant validation — critical violations always block compliance
- Duplicate call prevention enforced at the database level (HTTP 409 on re-submission)
- Complete audit trail with per-call records stored in SQLite (PostgreSQL-ready)
- 6-endpoint REST API with Pydantic response validation
- React dashboard with risk visualization (Recharts), audit history, and policy browser
- 48 automated tests covering unit, edge-case, and invariant conditions
- Performance benchmarking via Locust

---

## Architecture

```
Transcript Input
  → Input Validation        (Pydantic schema)
  → Text Normalization      (lowercase, strip)
  → Policy Detection        (rule engine, negation-aware, per-rule dedup)
  → Risk Scoring            (weighted sum: critical 50 / high 30 / medium 15 / low 5, capped at 100)
  → Invariant Validation    (critical violation → non-compliant, independent of score)
  → Audit Record Creation   (UUID, UTC timestamp, SQLite with unique index on call_id)
  → Structured API Response (Pydantic response_model on every endpoint)
```

Each stage is a separate module. The invariant validator runs independently of the policy engine — a critical violation marks a call non-compliant regardless of the numerical risk score.

---

## Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.13, FastAPI, Pydantic v2, SQLAlchemy 2, SQLite |
| Frontend | React 18, Vite 5, Tailwind CSS 3, Recharts 2, React Router 6 |
| Testing | Pytest, FastAPI TestClient |
| Benchmarks | Locust 2.32 |
| Deployment | Docker, Docker Compose, Nginx |

---

## Folder Structure

```
voiceguard/
├── Dockerfile                  # Backend production container
├── docker-compose.yml          # Orchestrates backend + frontend
├── Makefile                    # make run / make test / make bench
├── requirements.txt            # Pinned Python dependencies
├── README.md
├── SUBMISSION.md
├── src/
│   ├── main.py                 # FastAPI app, all 6 endpoints
│   ├── policy_engine/
│   │   ├── engine.py           # Negation-aware transcript evaluator
│   │   └── rules.py            # POL001–POL010 rule definitions
│   ├── safety_engine/
│   │   ├── analyzer.py         # Pipeline orchestrator
│   │   └── risk_scorer.py      # Weighted scoring, capping, level mapping
│   ├── invariant_validator/
│   │   └── validator.py        # Independent compliance enforcer
│   ├── audit/
│   │   ├── database.py         # SQLAlchemy engine + session factory
│   │   ├── models.py           # AuditRecord ORM model
│   │   └── logger.py           # Audit record builder
│   └── schemas/
│       └── schemas.py          # Pydantic request/response models
├── frontend/
│   ├── Dockerfile              # Multi-stage Node build → Nginx
│   ├── nginx.conf
│   ├── src/
│   │   ├── api/                # Axios client + API functions
│   │   ├── components/         # RiskBadge, ComplianceBadge, ViolationCard, Layout
│   │   └── pages/              # Dashboard, Analyze, AuditHistory, CallDetails, Policies
│   └── package.json
├── tests/
│   ├── test_api.py             # All 6 endpoints, 409, 404, pagination
│   ├── test_policy_engine.py   # POL001–POL010, negation, adversarial inputs
│   ├── test_risk_scorer.py     # Scoring logic, capping, all 4 level boundaries
│   ├── test_analyzer.py        # Full pipeline integration
│   ├── test_audit_logger.py    # Audit record creation, UUID uniqueness
│   └── test_invariant_validator.py
└── benchmarks/
    └── locustfile.py           # 5-task weighted load scenario
```

---

## Installation (without Docker)

### Backend

```bash
python -m venv venv

# Windows
.\venv\Scripts\Activate.ps1

# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### Frontend

```bash
cd frontend
npm install
```

---

## Running the Application

### Option 1 — Docker (recommended)

```bash
make run
# or directly:
docker-compose up --build
```

Backend: `http://localhost:8000`  
Frontend: `http://localhost:3000`  
Swagger UI: `http://localhost:8000/docs`

### Option 2 — Local (development)

```bash
# Terminal 1 — backend
.\venv\Scripts\Activate.ps1
uvicorn src.main:app --reload --port 8000

# Terminal 2 — frontend
cd frontend
npm run dev
# Open http://localhost:5173
```

---

## API Documentation

### GET /
```bash
curl http://localhost:8000/
# {"project":"VoiceGuard","status":"running","version":"1.0.0"}
```

### GET /health
```bash
curl http://localhost:8000/health
# {"status":"healthy"}
```

### POST /analyze
Analyzes a transcript. Returns HTTP 409 if the `call_id` has already been submitted.
```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"call_id":"CALL-001","transcript":"Your loan has guaranteed approval. Share your OTP now."}'
```
Response:
```json
{
  "call_id": "CALL-001",
  "violations": [
    {"rule_id":"POL001","rule_name":"Guaranteed Loan Approval","severity":"critical","evidence":"guaranteed approval"},
    {"rule_id":"POL008","rule_name":"Credential/OTP Request","severity":"critical","evidence":"share your otp"}
  ],
  "risk": {"risk_score": 100, "risk_level": "critical"},
  "compliance": {"is_compliant": false, "invariant_errors": ["CRITICAL_POLICY_VIOLATION"]},
  "audit_id": "372acab5-99e8-40ba-9a9b-3457af3988cb"
}
```

### GET /audit
```bash
curl "http://localhost:8000/audit?limit=20&offset=0"
# {"total_count": N, "records": [...]}
```

### GET /audit/{call_id}
```bash
curl http://localhost:8000/audit/CALL-001
# Returns full audit record or HTTP 404
```

### GET /metrics
```bash
curl http://localhost:8000/metrics
# {"total_calls":N,"compliant_calls":N,"non_compliant_calls":N,
#  "critical_violations":N,"average_risk_score":0.0,"risk_distribution":{...}}
```

---

## Testing

```bash
make test
# or:
python -m pytest tests/ -v
```

**Result: 48/48 tests pass.**

Test coverage:
- All 10 policy rules (POL001–POL010)
- Negated statements, case insensitivity, adversarial inputs
- Risk score capping and all four level boundaries
- Full API endpoint suite including 409 duplicate, 404 not found, pagination
- Transcript persistence in audit records
- Invariant validation — missing transcript, critical violation, multiple errors

---

## Benchmarking

```bash
# Backend must be running first
make bench
# or:
locust -f benchmarks/locustfile.py --host=http://localhost:8000 \
  --headless -u 50 -r 10 --run-time 60s
```

See SUBMISSION.md Section 6 for actual measured results.

---

## Known Limitations

- **Keyword matching** provides no semantic understanding. Paraphrased violations are not detected.
- **Negation window** is 60 characters. A negation in one sentence does not suppress a violation in the next sentence.
- **Speaker attribution** is not handled — a customer-quoted violation still fires. See Future Improvements.
- **SQLite concurrency**: single-writer; degrades at >10 concurrent writers. Use PostgreSQL for production.
- **No authentication**: intentionally omitted so the frontend and tests work without configuration. Use a reverse proxy with API key enforcement before any public deployment.
- **Startup migration**: `transcript` column is added via `ALTER TABLE` at startup, not Alembic. Safe for single-instance dev; use Alembic for production.

---

## Future Improvements

- LLM-based semantic classifier (Gemini API integration point exists)
- OAuth2 / API key authentication middleware
- PostgreSQL + Alembic migrations for production
- Speaker diarization and speaker-prefix suppression
- Rate limiting via `slowapi`
- Streaming transcript ingestion
- Configurable policy rule editor in the UI

---

## Docker Instructions

```bash
# Build and start
make run

# Stop
make stop

# Backend only
docker-compose up backend

# Ports
# Backend:  http://localhost:8000
# Frontend: http://localhost:3000
# Swagger:  http://localhost:8000/docs
```

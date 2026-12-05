# VoiceGuard — AI Voice Agent Safety & Compliance Verification Platform

## 1. Project Overview

VoiceGuard is an independent safety and compliance verification layer for AI voice-agent conversations. It analyzes transcripts for policy violations, calculates risk scores, validates safety invariants, and maintains an auditable record of every analyzed conversation.

## 2. Problem Statement

AI voice agents in banking, lending, insurance, healthcare, and customer support can accidentally make false promises, provide unauthorized information, violate company policies, or communicate misleading statements. VoiceGuard acts as an independent verification layer to catch these violations before they cause regulatory or reputational harm.

## 3. Key Features

- Configurable rule-based policy engine with 10 violation categories (POL001–POL010)
- Negation-aware keyword matching to reduce false positives
- Transparent risk scoring (0–100) with four severity tiers
- Independent safety invariant validation
- Duplicate call prevention (HTTP 409 on re-submission)
- Complete audit trail with per-call records
- REST API for external integrations
- React dashboard with risk visualization
- Performance benchmarking via Locust
- Docker support for local and production deployment

## 4. Architecture

The analysis pipeline follows this sequence:

```
Transcript Input
  → Input Validation (Pydantic)
  → Text Normalization (lowercase)
  → Policy Detection (rule engine with negation handling)
  → Risk Scoring (weighted sum, capped at 100)
  → Invariant Validation (critical violation check)
  → Audit Record Creation (UUID, timestamp, SQLite)
  → Structured API Response
```

## 5. Technology Stack

**Backend:** Python 3.13, FastAPI, Pydantic, SQLAlchemy, SQLite  
**Frontend:** React, Vite, Tailwind CSS, Recharts, React Router  
**Testing:** Pytest, FastAPI TestClient, HTTPX  
**Benchmarks:** Locust  
**Deployment:** Docker, Docker Compose, Nginx  

## 6. Folder Structure

```
voiceguard/
├── src/
│   ├── main.py
│   ├── api/
│   ├── audit/
│   │   ├── database.py
│   │   ├── logger.py
│   │   └── models.py
│   ├── policy_engine/
│   │   ├── engine.py
│   │   └── rules.py
│   ├── safety_engine/
│   │   ├── analyzer.py
│   │   └── risk_scorer.py
│   ├── invariant_validator/
│   │   └── validator.py
│   └── schemas/
│       └── schemas.py
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   └── pages/
│   └── package.json
├── tests/
├── benchmarks/
│   └── locustfile.py
├── requirements.txt
├── Dockerfile.backend
├── docker-compose.yml
├── README.md
└── SUBMISSION.md
```

## 7. Installation

### Backend

```bash
# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Frontend

```bash
cd frontend
npm install
```

## 8. Running the Application

### Backend

```bash
# From workspace root, with venv active
uvicorn src.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm run dev
# Open http://localhost:5173
```

## 9. API Documentation

### GET /
Returns project info.
```bash
curl http://localhost:8000/
```

### GET /health
Returns service health status.
```bash
curl http://localhost:8000/health
```

### POST /analyze
Analyzes a transcript and returns violations, risk, compliance, and audit ID. Returns HTTP 409 if the call_id has already been analyzed.
```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"call_id": "CALL-001", "transcript": "Your loan has guaranteed approval."}'
```

### GET /audit
Returns paginated audit records with total count.
```bash
curl "http://localhost:8000/audit?limit=20&offset=0"
```

### GET /audit/{call_id}
Returns a single audit record by call ID. Returns 404 if not found.
```bash
curl http://localhost:8000/audit/CALL-001
```

### GET /metrics
Returns aggregate platform metrics.
```bash
curl http://localhost:8000/metrics
```

## 10. Testing

```bash
# From workspace root, with venv active
python -m pytest tests/ -v
```

Test files:
- `tests/test_api.py` — endpoint tests including 409, 404, pagination, metrics
- `tests/test_policy_engine.py` — all 10 policy rules, negation, adversarial inputs
- `tests/test_risk_scorer.py` — scoring logic, boundaries, capping
- `tests/test_analyzer.py` — full analysis pipeline
- `tests/test_audit_logger.py` — audit record creation
- `tests/test_invariant_validator.py` — invariant validation

## 11. Benchmarking

```bash
# With backend running:
locust -f benchmarks/locustfile.py --host=http://localhost:8000
# Open http://localhost:8089

# Headless (10 users, 60 seconds):
locust -f benchmarks/locustfile.py --host=http://localhost:8000 --headless -u 10 -r 2 --run-time 60s
```

The benchmark includes five task types with weighted frequencies: safe transcript analysis (5×), violation transcript analysis (3×), audit listing (2×), metrics (2×), and health checks (1×).

## 12. Known Limitations

- **Keyword matching** provides no semantic understanding. It cannot detect paraphrases, synonyms, or novel violation patterns.
- **Negation handling** uses a 60-character look-behind window. Negations in a previous sentence may not suppress a violation in the next sentence.
- **Speaker attribution** is not handled: if a customer says a prohibited phrase and the transcript attributes it to them (e.g., `"Customer: your loan is guaranteed"`), the engine still flags it as a violation. This is a known false positive pattern. The recommended near-term mitigation is a speaker-prefix suppression heuristic: before recording a match, check whether the matched position is preceded by a speaker label such as `customer:`, `caller:`, or `user:` using a pattern like `^(customer|caller|agent|user)[\s:]+`. If the match falls within that attributed turn, suppress it. Full suppression requires speaker diarization.
- **SQLite concurrency**: SQLite is single-writer. Under high concurrent write load, write operations queue. Use PostgreSQL for production.
- **No authentication**: the API has no auth layer and is intentionally left open so the frontend and test suite work without configuration. Before any public or internet-facing deployment, place VoiceGuard behind a reverse proxy (e.g., Nginx or a cloud API gateway) that enforces API key validation or OAuth2. Do not expose port 8000 directly to untrusted networks.
- **No rate limiting**: add a middleware like `slowapi` for production.
- **SQLite ALTER TABLE migration**: the `transcript` column is added via a raw `ALTER TABLE` statement at app startup rather than through a migration tool. This is safe for single-instance SQLite development. For production use or a PostgreSQL deployment, replace this with [Alembic](https://alembic.sqlalchemy.org/). The migration path is: `pip install alembic`, run `alembic init alembic`, configure `alembic.ini` to point at `DATABASE_URL`, generate a migration with `alembic revision --autogenerate -m "add transcript column"`, and apply it with `alembic upgrade head`. Multi-instance deployments should run migrations as a separate pre-startup step, not inside the application process.

## 13. Future Improvements

- Replace keyword matching with an LLM-based classifier (Gemini API integration point exists)
- Add authentication (OAuth2 / API keys) via middleware; intentionally omitted to avoid requiring configuration for the frontend and test suite
- Migrate to PostgreSQL for production; replace the startup `ALTER TABLE` with Alembic migrations
- Add rate limiting and request throttling
- Support streaming transcript ingestion
- Speaker diarization / speaker-prefix suppression to avoid flagging customer-attributed statements (e.g., skip matches preceded by `^(customer|caller|user)[\s:]+`)
- Webhook callbacks when analysis completes
- Configurable rules via UI (CRUD policy editor)

## 14. Docker Instructions

```bash
# Build and start both services
docker-compose up --build

# Backend: http://localhost:8000
# Frontend: http://localhost:3000

# Stop
docker-compose down
```

The backend runs on port 8000, the frontend (Nginx) on port 3000. The SQLite database is volume-mounted from the host.

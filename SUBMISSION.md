# Problem 4 — AI Voice Agent Safety & Invariant Verification

**Candidate Name:** Keerthana Kanumuri,
**Institution & Roll Identifier:** VIT AP University | 23BCE7785,
**GitHub Repository Link:** https://github.com/keerthanakanumuri/VOICE_GUARD,
**Target Commit Hash:** 630a9f060249d83dcb49caca6e4a92c6f0c01026

---

## 1. Problem Definition

AI voice agents in regulated industries (banking, lending, insurance) operate at scale and can produce unauthorized financial promises, request sensitive credentials, or misrepresent regulatory standing. At 100,000 daily calls, manual auditing is infeasible. The problem requires a deterministic, automated verification framework that continuously audits every call transcript against a configurable compliance policy, enforces non-negotiable safety invariants, and maintains an immutable audit trail — with zero tolerance for a critical violation being marked compliant.

---

## 2. Solution Approach with Use Case

**Primary use case:** A lending company deploys VoiceGuard alongside its AI calling agent. Every transcript is submitted to `/analyze` after the call ends. If a critical violation is detected, the call is flagged non-compliant, the audit record is preserved, and the compliance team is alerted.

**Step-by-step flow:**
1. Voice agent finishes a call and submits `{call_id, transcript}` to `POST /analyze`.
2. The policy engine normalizes the transcript and evaluates it against 10 configurable rules (POL001–POL010). Each rule fires at most once; negated matches are suppressed.
3. The risk scorer sums severity weights (critical: 50, high: 30, medium: 15, low: 5), caps at 100, and assigns a level (low / medium / high / critical).
4. The invariant validator independently checks: is any critical violation present? Is the transcript non-empty? If either condition fails, `is_compliant = false` regardless of the numerical score.
5. An audit record is written to SQLite with a UUID, UTC timestamp, violations, risk, and compliance result. A unique index on `call_id` prevents duplicate records even under concurrent submissions.
6. The API returns the full structured result. The compliance team reviews flagged calls via the React dashboard.

**Decision trade-offs:**
- Keyword matching over ML: deterministic, zero external dependencies, fully testable, explainable to regulators. Trade-off: no semantic generalization.
- SQLite over PostgreSQL: zero-configuration local dev. Trade-off: single-writer bottleneck above ~10 concurrent writes. SQLAlchemy layer is fully PostgreSQL-compatible via `DATABASE_URL`.
- Invariant validation separate from policy engine: ensures a scoring bug cannot accidentally clear a critical violation.

---

## 3. User Interface Design

The React dashboard (Vite + Tailwind CSS) has five views:

- **Dashboard:** aggregate metrics (total calls, compliance rate, avg risk score) and a risk distribution pie chart backed by live `/metrics` data.
- **Analyze:** submit a transcript by call ID, view violations with severity badges, risk score, compliance status, and invariant errors in real time.
- **Audit History:** paginated table of all analyzed calls (call ID, timestamp, compliance, risk level) with a View Details link per row.
- **Call Details:** full audit record for a single call — transcript, violations, evidence, risk breakdown, invariant errors.
- **Policies:** reference table of all 10 configured rules (ID, name, description, severity).

All data is fetched live from the FastAPI backend. No hardcoded statistics.

---

## 4. System Architecture & Technical Approach

**Analysis pipeline (linear, each stage a separate module):**

```
Input Validation → Text Normalization → Policy Detection →
Risk Scoring → Invariant Validation → Audit Persistence → Response
```

**Policy engine:** Each rule carries a keyword list. The engine lowercases the transcript, then uses `re.finditer` to locate every keyword occurrence. For each occurrence, a 60-character look-behind window is scanned for negation words (`not`, `never`, `cannot`, `can't`, `won't`). The first non-negated match per rule records one violation. Using `finditer` rather than `search` is critical — it ensures that a negated earlier occurrence does not suppress a genuine later occurrence of the same keyword.

**Risk scorer:** `score = Σ weight(severity_i)`, capped at 100. Thresholds: 0–14 low, 15–39 medium, 40–69 high, 70–100 critical. Fixed weights make scoring auditable and reproducible.

**Invariant validator:** Runs after scoring, reads violations directly, enforces two hard invariants: (1) any `severity == "critical"` → `CRITICAL_POLICY_VIOLATION` error, (2) empty/null transcript → `MISSING_TRANSCRIPT` error. Either error sets `is_compliant = false`.

**Duplicate prevention:** `call_id` has a `UNIQUE` constraint at the database level plus a unique index. The API catches `IntegrityError` and returns HTTP 409. This is race-condition safe — two concurrent identical requests cannot both succeed.

**Data structures:** ORM model (`AuditRecord`) with JSON columns for `violations`, `risk`, and `compliance` — allows schema-free storage of variable-length violation lists while keeping the row structure fixed.

---

## 5. Invariants, Concurrency & Edge Conditions

**Non-negotiable invariants (all verified by automated tests):**
- A critical policy violation always sets `is_compliant = false` — invariant validator is independent of scoring.
- An empty or null transcript always returns `is_compliant = false`.
- A duplicate `call_id` never creates a second audit record — enforced by DB unique constraint + HTTP 409.
- Risk score is always in [0, 100] — enforced by `min(score, 100)`.
- Each rule fires at most once per transcript — the loop breaks after the first non-negated match per rule.

**Edge cases explicitly tested:**
- Negated violation: `"Your loan is not guaranteed approval"` → no violation.
- Negation in prior sentence: `"We cannot guarantee anything. Your loan has guaranteed approval."` → POL001 fires (negation window is per-occurrence, not per-rule).
- Case-insensitive: `"YOUR LOAN HAS GUARANTEED APPROVAL"` → POL001 fires.
- Multiple simultaneous rules: POL001 + POL008 in one transcript → both fire independently.
- Score capping: three critical violations (3 × 50 = 150) → capped at 100.
- Empty/null/non-string input → empty violation list, no crash.
- Misspelling (`"guarenteed"`) → no match; documented limitation.

---

## 6. Empirical Benchmarks & Performance Metrics

**Environment:** Windows 11, Intel i5 (4 cores), 8 GB RAM, SQLite WAL mode, single uvicorn worker, localhost loopback (no network latency). Locust 2.32.4. Each run: 60 seconds, 5 ramp-up seconds.

**Task mix (weighted):** safe transcript analysis (5×), violation transcript analysis (3×), `GET /audit` (2×), `GET /metrics` (2×), `GET /health` (1×).

### 10 Concurrent Users
| Metric | /analyze [safe] | /analyze [violations] | /audit | /metrics |
|---|---|---|---|---|
| Requests | 54 | 29 | 16 | 10 |
| Failure rate | 0% | 0% | 0% | 0% |
| Median latency | 48 ms | 99 ms | 1,500 ms | 27,000 ms |
| p95 latency | 2,100 ms | 1,100 ms | 3,600 ms | 41,000 ms |
| Req/s (total) | **2.20** | | | |

### 50 Concurrent Users
| Metric | Value |
|---|---|
| Total requests | 111 |
| **Failure rate** | **40.5%** |
| Median latency | 5,500 ms |
| p95 latency | 56,000 ms |
| Req/s | 1.86 |
| Primary errors | SQLite connection resets, 500s on `/analyze` and `/metrics` |

### 100 Concurrent Users
| Metric | Value |
|---|---|
| Total requests | 60 |
| **Failure rate** | **10%** |
| Median latency | 4,900 ms |
| p95 latency | 46,000 ms |
| Req/s | 1.15 |

**Identified bottleneck:** The `/metrics` endpoint fetches all audit records into memory (`db.query(AuditRecord).all()`) before aggregating. At 74,000+ records already in the test database, this operation takes 20–40 seconds and times out under concurrency. The `/analyze` failures above 50 users are SQLite single-writer contention — write operations queue and time out under concurrent load.

**Remediation architecture:** Replace `/metrics` full-table scan with a single aggregating SQL query (`SELECT COUNT(*), SUM(...) GROUP BY risk_level`). Replace SQLite with PostgreSQL and add a connection pool (SQLAlchemy `pool_size=20`). Add a `uvicorn --workers 4` process pool or deploy behind Gunicorn for CPU-level parallelism.

---

## 7. Trade-Off Analysis & Scalability Limits

| Decision | Trade-off | Rationale |
|---|---|---|
| Keyword matching | No semantic generalization; paraphrases missed | Deterministic, auditable, zero external deps |
| SQLite | Single-writer bottleneck above ~10 concurrent writes | Zero-configuration; SQLAlchemy layer is PostgreSQL-compatible |
| In-memory `/metrics` aggregation | O(N) latency grows with record count | Simple to reason about; replaced with SQL aggregation before production |
| Startup `ALTER TABLE` | Not idempotent across multi-instance deploys | Acceptable for single-instance dev; Alembic for production |
| No auth layer | API is open | Frontend and test suite work without configuration; reverse proxy enforces auth in production |

**At 10× scale (1M calls/day, ~12 req/s sustained):** SQLite must be replaced with PostgreSQL (write throughput), `/metrics` must use SQL aggregation (query latency), and uvicorn must run with multiple workers behind a process manager. The policy engine itself is stateless and CPU-bound — it scales horizontally without state changes.

---

## 8. AI Assistance Audit Log

**Tools used:** Kiro AI (Anthropic Claude-based IDE assistant) for scaffolding, code generation, and iterative review.

**Flawed logic instance — negation suppression bug:**

The initial negation implementation called `re.search` on the transcript once per rule and then stopped after the first keyword match (whether negated or not). This produced a false negative: a transcript like `"We cannot guarantee anything. Your loan has guaranteed approval."` returned zero violations for POL001, because the negation word `cannot` fell within the 60-character look-behind window of the first keyword occurrence (`guarantee`), and the loop exited after suppressing that first match without checking the second occurrence (`guaranteed approval`).

**Diagnosis:** The suppression logic was applied at the rule level (stop after first match) rather than at the occurrence level (evaluate each occurrence independently).

**Fix:** Replaced `re.search` with `re.finditer` and moved the negation check inside the per-occurrence loop. The loop now breaks on the first *non-negated* match, correctly recording one violation per rule while still evaluating all occurrences. This is reflected in the current `src/policy_engine/engine.py`. The fix is validated by `test_safe_negation_does_not_hide_later_violation` and `test_unrelated_negation_does_not_hide_violation`.

**What was learned:** AI-generated loop logic often gets the happy path right but misses the case where the first match is not the relevant one. Any loop that exits early on a negative condition needs an explicit test where the relevant match is not the first occurrence.

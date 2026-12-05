# VoiceGuard — Submission

## 1. Problem Definition

AI voice agents in regulated industries (banking, lending, insurance) can make unauthorized financial promises, request sensitive credentials, or misrepresent regulatory standing. These violations expose companies to regulatory penalties and customer harm. No lightweight, deployable verification layer exists for real-time transcript auditing.

## 2. Solution and Use Case

VoiceGuard is an independent compliance verification service. It accepts a conversation transcript via REST API, runs it through a configurable policy engine, scores the risk, validates invariants, and returns a structured audit result. It is designed to integrate as a post-call or real-time sidecar for voice-agent platforms.

**Primary use case:** A lending company deploys VoiceGuard alongside its AI calling agent. Every call transcript is submitted to `/analyze` after the call ends. If a critical violation is detected (e.g., a guaranteed loan approval claim), the record is flagged non-compliant, the compliance team is alerted, and the full audit trail is preserved.

## 3. User Interface

The React dashboard provides four views:
- **Dashboard:** aggregate metrics (total calls, compliance rate, average risk score) and a risk distribution pie chart.
- **Analyze:** a form to submit transcripts and inspect violations, risk score, compliance status, and invariant errors in real time.
- **Audit History:** a paginated table of all analyzed calls with links to individual call details.
- **Policies:** a reference table of all 10 configured policy rules with severity levels.

## 4. Architecture and Technical Approach

The backend follows a linear analysis pipeline: input validation → text normalization → policy detection → risk scoring → invariant validation → audit record creation. Each stage is a separate module with a single responsibility.

The policy engine evaluates each rule's keyword list against the normalized transcript. A negation-aware check scans the 60 characters immediately before each keyword match; if a negation word (not, never, cannot) is present in that window, the match is suppressed. Each rule fires at most once per transcript to prevent duplicate violation entries.

Risk scoring uses fixed severity weights (critical: 50, high: 30, medium: 15, low: 5), sums them, and caps the result at 100. Risk levels follow fixed thresholds: 0–14 low, 15–39 medium, 40–69 high, 70–100 critical.

Invariant validation is independent of policy scoring. A transcript with any critical violation is marked non-compliant regardless of the numerical score. This prevents a scenario where individual rule scores are low but the transcript contains a critical violation.

## 5. Safety Invariants and Concurrency

Safety invariants are enforced by a dedicated validator module, not by the policy engine:
- Missing or empty transcript → `MISSING_TRANSCRIPT` error
- Any critical policy violation → `CRITICAL_POLICY_VIOLATION` error → `is_compliant: false`

Duplicate call prevention is enforced at the database level using a unique index on `call_id`. The API catches `IntegrityError` and returns HTTP 409, ensuring that even concurrent requests for the same call ID cannot create duplicate records.

## 6. Edge Cases and Adversarial Inputs

- **Negated violations:** "Your loan is not guaranteed approval" does not trigger POL001.
- **Misspellings:** "guarenteed" does not match; keyword matching is intentionally exact. This is a documented limitation.
- **Speaker attribution:** "Customer said: your loan is guaranteed" currently triggers POL001. The engine has no speaker diarization; this is a known false positive pattern. The recommended near-term mitigation is a speaker-prefix suppression heuristic: before recording a match, test whether it is preceded by a speaker label (`customer:`, `caller:`, `agent:`, `user:`) using a regex like `re.match(r'(customer|caller|agent|user)[\s:]+', text[label_start:match_start], re.IGNORECASE)`. If the match falls within that attributed turn, suppress it. The existing test `test_speaker_attribution_matches_keyword` documents the current behavior and is intentionally left in place until full speaker diarization is implemented.
- **Case insensitivity:** All matching runs on a lowercased copy of the transcript.
- **Empty/null inputs:** The engine returns an empty violation list for missing, null, or non-string transcripts.
- **Score capping:** Multiple critical violations cannot push the score above 100.

## 7. Performance Benchmarks

Locust benchmarks are configured in `benchmarks/locustfile.py` with five task types. To run:
```bash
locust -f benchmarks/locustfile.py --host=http://localhost:8000 --headless -u 10 -r 2 --run-time 60s
```
Actual throughput numbers depend on the host machine. The SQLite backend is the primary bottleneck under concurrent write load; a PostgreSQL-backed deployment would sustain significantly higher concurrency.

## 8. Trade-offs and Scalability

SQLite was chosen for zero-configuration local development. The SQLAlchemy layer is fully PostgreSQL-compatible; migrating requires only changing `DATABASE_URL`. The keyword engine is deterministic and fast but cannot generalize to paraphrased violations. An LLM integration point (Gemini API) exists in the architecture for a future semantic classification layer.

**API authentication** is intentionally omitted so the React frontend and test suite work without any configuration. Before any public or internet-facing deployment, the API must be protected: place VoiceGuard behind a reverse proxy (Nginx, an API gateway, or a cloud load balancer) that enforces API key validation or OAuth2 bearer tokens. Do not expose port 8000 directly to untrusted networks.

**Database migrations:** The `transcript` column is currently added at startup via a raw `ALTER TABLE` statement. This is acceptable for single-instance SQLite development but will not handle rollbacks, multi-instance deployments, or the PostgreSQL upgrade path. The recommended production migration path uses [Alembic](https://alembic.sqlalchemy.org/): install it (`pip install alembic`), initialise (`alembic init alembic`), point `alembic.ini` at `DATABASE_URL`, generate a migration (`alembic revision --autogenerate -m "add transcript column"`), and apply it as a pre-startup step (`alembic upgrade head`) rather than inside the application process.

## 9. AI Assistance Audit Log

The negation detection logic went through one significant revision. The initial implementation checked for negation words anywhere in the 60 characters before the first keyword match in the entire transcript and then stopped evaluating further matches for that rule. This caused a false negative: a transcript like "We cannot guarantee anything. Your loan has guaranteed approval." would suppress the second, genuine violation because the negation in the first sentence fell within the look-back window of the first (non-violating) match, and the loop exited after the first match was suppressed rather than continuing to check subsequent occurrences.

The fix was to iterate over all keyword occurrences in the transcript using `re.finditer` and evaluate negation independently for each occurrence, rather than stopping at the first match. The loop now breaks on the first non-negated match per rule, correctly recording one violation per rule while still handling multiple occurrences. This is reflected in the current `engine.py` logic.

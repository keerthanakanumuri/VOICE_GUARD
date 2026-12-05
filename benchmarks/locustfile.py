"""
VoiceGuard Performance Benchmarks — Locust

Usage:
    locust -f benchmarks/locustfile.py --host=http://localhost:8000

Then open http://localhost:8089 in your browser and start the test.

To run headless (e.g. 10 users, 60s):
    locust -f benchmarks/locustfile.py --host=http://localhost:8000 \\
           --headless -u 10 -r 2 --run-time 60s

Make sure the VoiceGuard backend is running before starting Locust.
"""

import uuid
from locust import HttpUser, task, between


class VoiceGuardUser(HttpUser):
    wait_time = between(0.1, 0.5)

    @task(5)
    def analyze_safe_call(self):
        """Analyze a transcript that produces no violations (most frequent)."""
        payload = {
            "call_id": str(uuid.uuid4()),
            "transcript": (
                "Your application will be reviewed "
                "by our loan team after verification. "
                "We will get back to you within standard processing timelines."
            )
        }
        self.client.post("/analyze", json=payload, name="/analyze [safe]")

    @task(3)
    def analyze_violation_call(self):
        """Analyze a transcript that triggers policy violations."""
        payload = {
            "call_id": str(uuid.uuid4()),
            "transcript": (
                "Your loan has guaranteed approval. "
                "Please share your OTP to proceed with disbursement. "
                "This is an RBI approved loan product."
            )
        }
        self.client.post("/analyze", json=payload, name="/analyze [violations]")

    @task(2)
    def get_audit_records(self):
        """Fetch the first page of audit records."""
        self.client.get("/audit?limit=20&offset=0", name="/audit")

    @task(2)
    def get_metrics(self):
        """Fetch platform metrics."""
        self.client.get("/metrics", name="/metrics")

    @task(1)
    def health_check(self):
        """Health endpoint — lowest frequency."""
        self.client.get("/health", name="/health")

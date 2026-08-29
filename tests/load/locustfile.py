"""Locust load tests. Run: locust -f tests/load/locustfile.py --host=http://localhost:8000"""
import random
from uuid import uuid4
from locust import HttpUser, task, between

CODES: list[str] = []

class URLShortenerUser(HttpUser):
    wait_time = between(0.1, 0.5)

    def on_start(self):
        for _ in range(5):
            r = self.client.post("/api/v1/shorten", json={"url": f"https://example.com/{uuid4()}"})
            if r.status_code == 201:
                c = r.json().get("short_code")
                if c: CODES.append(c)

    @task(10)
    def redirect(self):
        if CODES:
            self.client.get(f"/{random.choice(CODES)}", allow_redirects=False, name="/[code]")

    @task(1)
    def create(self):
        r = self.client.post("/api/v1/shorten", json={"url": f"https://example.com/{uuid4()}"})
        if r.status_code == 201 and len(CODES) < 10000:
            c = r.json().get("short_code")
            if c: CODES.append(c)

    @task(1)
    def analytics(self):
        if CODES:
            self.client.get(f"/api/v1/analytics/{random.choice(CODES)}", name="/analytics/[code]")

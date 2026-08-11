from __future__ import annotations

import os

import requests


class AwxClient:
    """Simple AWX REST API client."""

    def __init__(self, host: str | None = None, token: str | None = None):
        self.host = (host or os.environ["CONTROLLER_HOST"]).rstrip("/")
        self.token = token or os.environ["CONTROLLER_OAUTH_TOKEN"]

        self.session = requests.Session()
        self.session.headers.update(
            {
                "Authorization": f"Bearer {self.token}",
                "Accept": "application/json",
            }
        )

    def url(self, path: str) -> str:
        """Return an absolute URL."""
        if path.startswith("http://") or path.startswith("https://"):
            return path
        return f"{self.host}{path}"

    def get(self, path: str) -> dict:
        """GET a single object."""
        response = self.session.get(self.url(path))
        response.raise_for_status()
        return response.json()

    def get_all(self, path: str) -> list[dict]:
        """
        GET all pages from a paginated AWX endpoint.

        Returns only the combined 'results' list.
        """
        url = self.url(path)
        results: list[dict] = []

        while url:
            response = self.session.get(url)
            response.raise_for_status()

            page = response.json()

            results.extend(page.get("results", []))

            next_url = page.get("next")

            if next_url:
                url = self.url(next_url)
            else:
                url = None

        return results

    def job(self, job_id: int) -> dict:
        """Return a single job."""
        return self.get(f"/api/v2/jobs/{job_id}/")

    def job_events(self, job_id: int) -> list[dict]:
        """Return all events for a job."""
        return self.get_all(f"/api/v2/jobs/{job_id}/job_events/")

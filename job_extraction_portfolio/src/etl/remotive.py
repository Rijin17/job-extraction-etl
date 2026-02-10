import requests
from typing import List, Dict, Any
from datetime import datetime
from .base import BaseSource
from .models import Job

class RemotiveSource(BaseSource):
    BASE_URL = "https://remotive.com/api/remote-jobs"

    def fetch_jobs(self, limit: int = 50) -> List[Job]:
        print(f"Fetching jobs from Remotive...")
        try:
            response = requests.get(self.BASE_URL, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # The API returns a dict with a "jobs" list
            raw_jobs = data.get("jobs", [])
            print(f"Found {len(raw_jobs)} total jobs on Remotive. Processing top {limit}...")

            normalized_jobs = []
            for item in raw_jobs[:limit]:
                job = self._normalize(item)
                if job:
                    normalized_jobs.append(job)
            
            return normalized_jobs

        except Exception as e:
            print(f"Error fetching Remotive jobs: {e}")
            return []

    def _normalize(self, raw: Dict[str, Any]) -> Job:
        # Parse date if possible. Remotive returns "2023-10-25T14:30:00"
        posted_at = None
        if raw.get("publication_date"):
            try:
                posted_at = datetime.fromisoformat(raw["publication_date"])
            except ValueError:
                pass

        return Job(
            source_id=self.source_id, # We will get this ID from the DB
            source_job_id=str(raw.get("id")),
            title=raw.get("title", "No Title"),
            url=raw.get("url", ""),
            company=raw.get("company_name", ""),
            location=raw.get("candidate_required_location", ""),
            salary_raw=raw.get("salary", ""),
            description=raw.get("description", ""), # Contains HTML
            posted_at=posted_at,
            raw_payload=raw
        )

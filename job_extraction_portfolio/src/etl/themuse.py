import requests
from typing import List, Dict, Any
from datetime import datetime
from .base import BaseSource
from .models import Job

class TheMuseSource(BaseSource):
    BASE_URL = "https://www.themuse.com/api/public/jobs"

    def fetch_jobs(self, limit: int = 50) -> List[Job]:
        print(f"Fetching jobs from The Muse...")
        try:
            # The Muse uses pagination (page=1, page=2). 
            # For this simple v1, we just fetch page 1.
            params = {"page": 1}
            response = requests.get(self.BASE_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            raw_jobs = data.get("results", [])
            print(f"Found {len(raw_jobs)} total jobs on The Muse (Page 1). Processing top {limit}...")

            normalized_jobs = []
            for item in raw_jobs[:limit]:
                job = self._normalize(item)
                if job:
                    normalized_jobs.append(job)
            
            return normalized_jobs

        except Exception as e:
            print(f"Error fetching The Muse jobs: {e}")
            return []

    def _normalize(self, raw: Dict[str, Any]) -> Job:
        # The Muse returns "publication_date": "2023-09-01T12:00:00Z"
        posted_at = None
        if raw.get("publication_date"):
            try:
                posted_at = datetime.fromisoformat(raw["publication_date"].replace("Z", "+00:00"))
            except ValueError:
                pass

        # Company is a dict: {"name": "Google", "id": 123}
        company_name = raw.get("company", {}).get("name", "Unknown")

        # Location is a list of dicts: [{"name": "New York, NY"}]
        locations = [l.get("name") for l in raw.get("locations", [])]
        location_str = ", ".join(locations) if locations else "Unknown"

        return Job(
            source_id=self.source_id,
            source_job_id=str(raw.get("id")),
            title=raw.get("name", "No Title"),
            url=raw.get("refs", {}).get("landing_page", ""),
            company=company_name,
            location=location_str,
            salary_raw="", # The Muse Public API rarely gives salary
            description=raw.get("contents", ""), # HTML
            posted_at=posted_at,
            raw_payload=raw
        )

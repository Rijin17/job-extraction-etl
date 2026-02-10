from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Dict, Any

@dataclass
class Job:
    source_id: int
    source_job_id: str
    title: str
    url: str
    company: str
    location: Optional[str] = None
    salary_raw: Optional[str] = None
    description: Optional[str] = None
    posted_at: Optional[datetime] = None
    raw_payload: Optional[Dict[str, Any]] = None

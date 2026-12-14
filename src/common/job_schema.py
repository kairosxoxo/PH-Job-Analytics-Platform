from datetime import datetime
from typing import Any, Literal, TypedDict

class JobRecord(TypedDict):
    source: Literal["jobstreet", "indeed", "linkedin"]
    source_job_id: str | None
    title: str
    company: str | None
    location: str | None
    salary_text: str | None
    description: str | None
    employment_type: str | None
    workplace_type: str | None
    job_url: str
    canonical_url: str
    posted_at: datetime | None
    scraped_at: datetime
    raw_data: dict[str, Any]
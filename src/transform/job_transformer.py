from datetime import datetime, timezone
from typing import Any, Literal
from urllib.parse import urlsplit, urlunsplit

def normalize_job_url(
        url: str | None,
        source: Literal["jobstreet", "indeed", "linkedin"]
) -> str | None:

    if url is None or not url.strip():
        return None

    parts = urlsplit(url.strip())

    if source == "jobstreet":
        path = parts.path.rstrip("/")

        return urlunsplit((
            parts.scheme,
            parts.netloc,
            path,
            "",
            ""
        ))

    return urlunsplit((
        parts.scheme,
        parts.netloc,
        parts.path,
        parts.query,
        parts.fragment
    ))

def standardize_job(
        raw_job: dict[str, Any],
        source: Literal["jobstreet", "indeed", "linkedin"],
        source_job_id: str | None = None
) -> dict[str, Any]:

    job_url = raw_job.get("url")

    canonical_url = normalize_job_url(
        job_url,
        source
    )

    standardized_job = {
        "source": source,
        "source_job_id": source_job_id,
        "title": raw_job.get("title"),
        "company": raw_job.get("company"),
        "location": raw_job.get("location"),
        "salary_text": raw_job.get("salary"),
        "description": raw_job.get("description"),
        "employment_type": raw_job.get("employment_type"),
        "workplace_type": raw_job.get("workplace_type"),
        "job_url": job_url,
        "canonical_url": canonical_url,
        "posted_at": raw_job.get("posted_at"),
        "scraped_at": datetime.now(timezone.utc),
        "raw_data": dict(raw_job)
    }

    return standardized_job

def validate_job(job: dict[str, Any]) -> list[str]:

    errors = []

    allowed_sources = ("jobstreet", "indeed", "linkedin")

    if job.get("source") not in allowed_sources:
        errors.append("Invalid or missing source.")

    required_fields = ("title", "job_url", "canonical_url")

    for field in required_fields:
        value = job.get(field)

        if not isinstance(value, str) or not value.strip():
            errors.append(f"{field} is missing or empty.")

    optional_text_fields = (
        "source_job_id",
        "company",
        "location",
        "salary_text",
        "description",
        "employment_type",
        "workplace_type"
    )

    for field in optional_text_fields:

        if field not in job:
            errors.append(f"{field} field is missing.")
            continue

        value = job[field]

        if value is not None and not isinstance(value, str):
            errors.append(f"{field} must be a string or None.")

    scraped_at = job.get("scraped_at")

    if not isinstance(scraped_at, datetime):
        errors.append("scraped_at must be a datetime.")
    elif scraped_at.tzinfo is None or scraped_at.utcoffset() is None:
        errors.append("scraped_at must be timezone-aware.")

    if "posted_at" not in job:
        errors.append("posted_at field is missing.")
    else:
        posted_at = job.get("posted_at")

        if posted_at is not None:
            if not isinstance(posted_at, datetime):
                errors.append("posted_at must be a datetime or None.")
            elif posted_at.tzinfo is None or posted_at.utcoffset() is None:
                errors.append("posted_at must be timezone-aware.")

    if not isinstance(job.get("raw_data"), dict):
        errors.append("raw_data must be a dictionary.")

    return errors

def remove_duplicates(
        jobs: list[dict[str, Any]]
) -> list[dict[str, Any]]:

    unique_jobs = []
    seen_keys = set()

    for job in jobs:

        source = job["source"]
        canonical_url = job["canonical_url"]

        deduplication_key = (source, canonical_url)

        if deduplication_key not in seen_keys:
            seen_keys.add(deduplication_key)
            unique_jobs.append(job)

    return unique_jobs

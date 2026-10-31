def remove_duplicates(jobs: list[dict]) -> list[dict]:
    unique_jobs = []
    seen_keys = set()

    for job in jobs:
        url = ((job.get("url") or "").strip().split("?",1)[0].split("#",1)[0].rstrip("/"))

        if not url:
            unique_jobs.append(job)
            continue

        if url not in seen_keys:
            seen_keys.add(url)
            unique_jobs.append(job)
            
    return unique_jobs

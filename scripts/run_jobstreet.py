from collections import defaultdict
from src.extract.jobstreet_scraper import JobStreetScraper

from src.transform.job_transformer import (
    standardize_job,
    validate_job,
    remove_duplicates
)

def main():
    scraper = JobStreetScraper()

    raw_jobs = scraper.extract_jobs("Data Engineer")

    standardized_jobs = []
    invalid_jobs = []

    for raw_job in raw_jobs:
        standardized_job = standardize_job(
            raw_job,
            "jobstreet"
        )

        errors = validate_job(standardized_job)

        if errors:
            invalid_jobs.append(errors)
            continue

        standardized_jobs.append(standardized_job)

    jobs_by_key = defaultdict(list)

    for job in standardized_jobs:
        key = (job["source"], job["canonical_url"])
        jobs_by_key[key].append(job)

    duplicate_groups = {
        key: records
        for key, records in jobs_by_key.items()
        if len(records) > 1
    }

    print("\n--- DUPLICATE AUDIT ---")

    print(f"Duplicate groups: {len(duplicate_groups)}")

    duplicates_removed = sum(
        len(records) - 1
        for records in duplicate_groups.values()
    )

    print(f"Extra duplicate records: {duplicates_removed}")

    for (source, canonical_url), records in duplicate_groups.items():
        print(f"\nSource: {source}")
        print(f"Canonical URL: {canonical_url}")

        for index, job in enumerate(records, start=1):
            print(f"\nRecord {index}:")
            print(f"Title: {job['title']}")
            print(f"Company: {job['company']}")
            print(f"Original URL: {job['job_url']}")

    unique_jobs = remove_duplicates(standardized_jobs)

    print(f"Raw jobs extracted: {len(raw_jobs)}")
    print(f"Valid jobs: {len(standardized_jobs)}")
    print(f"Invalid jobs: {len(invalid_jobs)}")
    print(f"Final number of unique jobs: {len(unique_jobs)}")

if __name__ == "__main__":
    main()
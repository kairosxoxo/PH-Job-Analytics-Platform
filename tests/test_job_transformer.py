import unittest
from datetime import datetime, timezone

from src.transform.job_transformer import (
    normalize_job_url,
    remove_duplicates,
    standardize_job,
    validate_job
)

class TestNormalizeJobUrl(unittest.TestCase):

    def test_removes_query_and_fragment_from_jobstreet(self):
        url = "https://www.jobstreet.com.ph/job/95106761?ref=search#details"

        result = normalize_job_url(url, "jobstreet")

        self.assertEqual(
            result,
            "https://www.jobstreet.com.ph/job/95106761"
        )

    def test_removes_trailing_slash_from_jobstreet(self):
        url = "https://www.jobstreet.com.ph/job/95106761/"

        result = normalize_job_url(url, "jobstreet")

        self.assertEqual(
            result,
            "https://www.jobstreet.com.ph/job/95106761"
        )

    def test_preserves_query_and_fragment_for_indeed(self):
        url = "https://ph.indeed.com/viewjob?jk=abc123&from=search#details"

        result = normalize_job_url(url, "indeed")

        self.assertEqual(result, url)

    def test_preserves_query_and_fragment_for_linkedin(self):
        url = "https://www.linkedin.com/jobs/view/123456?trackingId=abc#details"

        result = normalize_job_url(url, "linkedin")

        self.assertEqual(result, url)

    def test_returns_none_for_missing_url(self):
        self.assertIsNone(normalize_job_url(None, "jobstreet"))
        self.assertIsNone(normalize_job_url("", "indeed"))

class TestRemoveDuplicates(unittest.TestCase):
    def test_keeps_jobs_with_different_canonical_urls(self):
        jobs = [
            {
                "source": "jobstreet",
                "canonical_url": "https://example.com/job/1001"
            },
            {
                "source": "jobstreet",
                "canonical_url": "https://example.com/job/1002"
            }
        ]

        clean_jobs = remove_duplicates(jobs)

        self.assertEqual(len(clean_jobs), 2)
        self.assertEqual(clean_jobs, jobs)

    def test_removes_standardized_duplicates_from_same_source(self):
        canonical_url = "https://example.com/job/123"

        jobs = [
            {
                "source": "jobstreet",
                "canonical_url": canonical_url,
                "title": "Data Engineer"
            },
            {
                "source": "jobstreet",
                "canonical_url": canonical_url,
                "title": "Data Engineer - Duplicate"
            }
        ]

        clean_jobs = remove_duplicates(jobs)

        self.assertEqual(len(clean_jobs), 1)
        self.assertEqual(clean_jobs[0], jobs[0])

    def test_keeps_same_url_from_different_sources(self):
        canonical_url = "https://example.com/job/123"

        jobs = [
            {
                "source": "jobstreet",
                "canonical_url": canonical_url
            },
            {
                "source": "indeed",
                "canonical_url": canonical_url
            }
        ]

        clean_jobs = remove_duplicates(jobs)

        self.assertEqual(len(clean_jobs), 2)
        self.assertEqual(clean_jobs, jobs)

class TestStandardizeJob(unittest.TestCase):

    def test_standardizes_job_fields(self):
        raw_job = {
            "title": "Data Engineer",
            "company": "Example Company",
            "location": "Makati City",
            "salary": "₱60,000 - ₱80,000",
            "description": "Build and maintain data pipelines.",
            "employment_type": "Full-time",
            "workplace_type": "Hybrid",
            "url": "https://www.jobstreet.com.ph/job/95106761"
        }

        standardized_job = standardize_job(
            raw_job,
            "jobstreet",
            source_job_id="95106761"
        )

        self.assertEqual(standardized_job["source"], "jobstreet")
        self.assertEqual(standardized_job["source_job_id"], "95106761")
        self.assertEqual(standardized_job["title"], "Data Engineer")
        self.assertEqual(standardized_job["salary_text"], "₱60,000 - ₱80,000")
        self.assertEqual(standardized_job["job_url"], raw_job["url"])
        self.assertEqual(
            standardized_job["canonical_url"],
            "https://www.jobstreet.com.ph/job/95106761"
        )

        self.assertIsInstance(standardized_job["scraped_at"], datetime)
        self.assertEqual(standardized_job["scraped_at"].tzinfo, timezone.utc)

        self.assertEqual(standardized_job["raw_data"], raw_job)
        self.assertIsNot(standardized_job["raw_data"], raw_job)

    def test_handles_missing_optional_fields(self):
        raw_job = {
            "title": "Data Engineer",
            "url": "https://www.jobstreet.com.ph/job/95106761"
        }

        standardized_job = standardize_job(
            raw_job,
            "jobstreet"
        )

        self.assertIsNone(standardized_job["source_job_id"])
        self.assertIsNone(standardized_job["company"])
        self.assertIsNone(standardized_job["location"])
        self.assertIsNone(standardized_job["salary_text"])
        self.assertIsNone(standardized_job["description"])
        self.assertIsNone(standardized_job["employment_type"])
        self.assertIsNone(standardized_job["workplace_type"])
        self.assertIsNone(standardized_job["posted_at"])

    def test_automatically_normalizes_jobstreet_url(self):
        raw_job = {
            "title": "Data Engineer",
            "url": "https://www.jobstreet.com.ph/job/95106761/?ref=search#details"
        }

        standardized_job = standardize_job(
            raw_job,
            "jobstreet"
        )

        self.assertEqual(
            standardized_job["job_url"],
            raw_job["url"]
        )

        self.assertEqual(
            standardized_job["canonical_url"],
            "https://www.jobstreet.com.ph/job/95106761"
        )

class TestValidateJob(unittest.TestCase):

    def test_accepts_valid_job(self):
        raw_job = {
            "title": "Data Engineer",
            "company": "Example Company",
            "location": "Makati City",
            "salary": "₱60,000 - ₱80,000",
            "description": "Build and maintain data pipelines.",
            "url": "https://www.jobstreet.com.ph/job/95106761"
        }

        job = standardize_job(
            raw_job,
            "jobstreet"
        )

        errors = validate_job(job)

        self.assertEqual(errors, [])

    def test_rejects_job_with_missing_required_fields(self):
        raw_job = {
            "company": "Example Company",
            "location": "Makati City"
        }

        job = standardize_job(
            raw_job,
            "jobstreet"
        )

        errors = validate_job(job)

        self.assertIn("title is missing or empty.", errors)
        self.assertIn("job_url is missing or empty.", errors)
        self.assertIn("canonical_url is missing or empty.", errors)

    def test_rejects_invalid_sources(self):
        raw_job = {
            "title": "Data Engineer",
            "url": "https://example.com/job/123"
        }

        job = standardize_job(
            raw_job,
            "jobstreet"
        )

        job["source"] = "glassdoor"

        errors = validate_job(job)

        self.assertIn("Invalid or missing source.", errors)

    def test_accepts_all_supported_sources(self):
        raw_job = {
            "title": "Data Engineer",
            "url": "https://example.com/job/123"
        }

        canonical_url = "https://example.com/job/123"

        for source in ("jobstreet", "indeed", "linkedin"):

            with self.subTest(source=source):

                job = standardize_job(
                    raw_job,
                    source,
                    canonical_url
                )

                errors = validate_job(job)

                self.assertEqual(errors, [])

    def test_rejects_timezone_naive_timestamp(self):
        raw_job = {
            "title": "Data Engineer",
            "url": "https://example.com/job/123"
        }

        job = standardize_job(
            raw_job,
            "jobstreet"
        )

        job["scraped_at"] = datetime(2026, 11, 9, 10, 30)

        errors = validate_job(job)

        self.assertIn(
            "scraped_at must be timezone-aware.",
            errors
        )

    def test_rejects_non_datetime_timestamp(self):
        raw_job = {
            "title": "Data Engineer",
            "url": "https://example.com/job/123"
        }

        job = standardize_job(
            raw_job,
            "jobstreet"
        )

        job["scraped_at"] = "November 15, 2026"

        errors = validate_job(job)

        self.assertIn(
            "scraped_at must be a datetime.",
            errors
        )

    def test_rejects_non_dictionary_raw_data(self):
        raw_job = {
            "title": "Data Engineer",
            "url": "https://example.com/job/123"
        }

        job = standardize_job(
            raw_job,
            "jobstreet"
        )

        job["raw_data"] = ["incorrect", "data", "type"]

        errors = validate_job(job)

        self.assertIn(
            "raw_data must be a dictionary.",
            errors
        )

    def test_rejects_non_datetime_posted_at(self):
        raw_job = {
            "title": "Data Engineer",
            "url": "https://example.com/job/123"
        }

        job = standardize_job(
            raw_job,
            "jobstreet"
        )

        job["posted_at"] = "November 15, 2026"

        errors = validate_job(job)

        self.assertIn(
            "posted_at must be a datetime or None.",
            errors
        )

    def test_rejects_timezone_naive_posted_at(self):
        raw_job = {
            "title": "Data Engineer",
            "url": "https://example.com/job/123"
        }

        job = standardize_job(
            raw_job,
            "jobstreet"
        )

        job["posted_at"] = datetime(2026, 11, 15, 10, 30)

        errors = validate_job(job)

        self.assertIn(
            "posted_at must be timezone-aware.",
            errors
        )

    def test_accepts_timezone_aware_posted_at(self):
        raw_job = {
            "title": "Data Engineer",
            "url": "https://example.com/job/123",
            "posted_at": datetime(
                2026, 11, 15, 10, 30,
                tzinfo=timezone.utc
            )
        }

        job = standardize_job(
            raw_job,
            "jobstreet"
        )

        errors = validate_job(job)

        self.assertEqual(errors, [])

    def test_rejects_non_string_optional_fields(self):
        raw_job = {
            "title": "Data Engineer",
            "url": "https://example.com/job/123"
        }

        job = standardize_job(
            raw_job,
            "jobstreet"
        )

        job["company"] = 12345

        errors = validate_job(job)

        self.assertIn(
            "company must be a string or None.",
            errors
        )

    def test_accepts_missing_optional_fields(self):
        raw_job = {
            "title": "Data Engineer",
            "url": "https://example.com/job/123"
        }

        job = standardize_job(
            raw_job,
            "jobstreet"
        )

        errors = validate_job(job)

        self.assertEqual(errors, [])

    def test_rejects_missing_posted_at_key(self):
        raw_job = {
            "title": "Data Engineer",
            "url": "https://example.com/job/123"
        }

        job = standardize_job(
            raw_job,
            "jobstreet"
        )

        del job["posted_at"]

        errors = validate_job(job)

        self.assertIn(
            "posted_at field is missing.",
            errors
        )

    def test_rejects_missing_optional_field_key(self):
        raw_job = {
            "title": "Data Engineer",
            "url": "https://example.com/job/123"
        }

        job = standardize_job(
            raw_job,
            "jobstreet"
        )

        del job["company"]

        errors = validate_job(job)

        self.assertIn(
            "company field is missing.",
            errors
        )

if __name__ == "__main__":
    unittest.main()

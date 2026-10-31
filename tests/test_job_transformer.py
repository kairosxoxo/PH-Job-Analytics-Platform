import unittest
from src.transform.job_transformer import remove_duplicates

class TestRemoveDuplicates(unittest.TestCase):
    def test_removes_duplicate_job_urls(self):
        jobs = [
            {
                "url": "https://www.jobstreet.com.ph/job/95106761?type=standard&ref=search-standalone#sol=31adf3a03504bf880f17752006d8c89e9189813f"
            },
            {
                "url": "https://www.jobstreet.com.ph/job/95106761?type=standard&ref=search-standalone#sol=142d8aad8e01c8ca4eb3ee821f121a7d2f7b73d3"
            }
        ]

        clean_jobs = remove_duplicates(jobs)

        self.assertEqual(len(clean_jobs), 1)
        self.assertEqual(clean_jobs[0]["url"], jobs[0]["url"])

    def test_keeps_jobs_with_different_urls(self):
        jobs = [
              {
                "url": "https://www.jobstreet.com.ph/job/1001"
            },
            {
                "url": "https://www.jobstreet.com.ph/job/1002"
            }
        ]

        clean_jobs = remove_duplicates(jobs)

        self.assertEqual(len(clean_jobs), 2)
        self.assertEqual(clean_jobs, jobs)

    def test_keeps_jobs_without_urls(self):
        jobs = [
            {
                "title": "Data Analyst",
                "url": None
            },
            {
                "title": "Data Engineer",
                "url": None
            }
        ]

        clean_jobs = remove_duplicates(jobs)

        self.assertEqual(len(clean_jobs), 2)
        self.assertEqual(clean_jobs, jobs)

    def test_removes_url_fragments(self):
        jobs = [
            {
                "url": "https://www.jobstreet.com.ph/job/95106761#sol=first"
            },
            {
                "url": "https://www.jobstreet.com.ph/job/95106761#sol=second"
            }
        ]

        clean_jobs = remove_duplicates(jobs)

        self.assertEqual(len(clean_jobs), 1)
        self.assertEqual(clean_jobs[0]["url"], jobs[0]["url"])

    def test_removes_query_strings(self):
        jobs = [
            {
                "url": "https://www.jobstreet.com.ph/job/95106761?ref=search"
            },
            {
                "url": "https://www.jobstreet.com.ph/job/95106761?ref=homepage"
            }
        ]

        clean_jobs = remove_duplicates(jobs)

        self.assertEqual(len(clean_jobs), 1)
        self.assertEqual(clean_jobs[0]["url"], jobs[0]["url"])

    def test_removes_trailing_slashes(self):
        jobs = [
             {
                "url": "https://www.jobstreet.com.ph/job/95106761"
            },
            {
                "url": "https://www.jobstreet.com.ph/job/95106761/"
            }
        ]

        clean_jobs = remove_duplicates(jobs)

        self.assertEqual(len(clean_jobs), 1)
        self.assertEqual(clean_jobs[0]["url"], jobs[0]["url"])



if __name__ == "__main__":
    unittest.main()

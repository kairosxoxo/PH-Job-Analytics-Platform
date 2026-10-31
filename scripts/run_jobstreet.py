from src.extract.jobstreet_scraper import JobStreetScraper
from src.transform.job_transformer import remove_duplicates

def main():
    scraper = JobStreetScraper()

    jobs = scraper.extract_jobs("Data Engineer")

    clean_jobs = remove_duplicates(jobs)

    print(f"Final number of unique jobs: {len(clean_jobs)}")


if __name__ == "__main__":
    main()
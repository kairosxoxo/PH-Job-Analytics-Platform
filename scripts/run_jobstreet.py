from src.extract.jobstreet_scraper import JobStreetScraper


def main():
    scraper = JobStreetScraper()
    scraper.extract_jobs("Data Engineer")


if __name__ == "__main__":
    main()
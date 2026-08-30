from abc import ABC, abstractmethod


class BaseScraper(ABC):
    """
    Base class for all job scrapers. 
    Every scraper (JobStreet, Indeed, LinkedIn) must inherit from this class.
    """

    @abstractmethod
    def extract_jobs(self, keyword: str) -> list[dict]:
        """
        Search for Jobs on the website
        """

        pass
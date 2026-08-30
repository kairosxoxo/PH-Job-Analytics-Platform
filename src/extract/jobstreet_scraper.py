from playwright.sync_api import sync_playwright
from src.extract.base_scraper import BaseScraper

class JobStreetScraper(BaseScraper):
    """
    Scraper for Jobstreet Philippines.
    """

    def get_text(self, job_card, selector: str) -> str | None:
        locator = job_card.locator(selector)

        if locator.count() > 0:
            return locator.inner_text().strip()

        return None

    def extract_jobs(self, keyword: str) -> list[dict]:
        """
        Extract jobs from JobStreet.
        """

        jobs = []

        with sync_playwright() as p:
            context = p.chromium.launch_persistent_context(
                user_data_dir="sessions/jobstreet",
                headless=False
            )

            page = context.new_page()

            page.goto("https://www.jobstreet.com.ph")
            page.wait_for_load_state("domcontentloaded")

            login_button = page.locator("#google-signin-button")

            if login_button.count() > 0:
                 print("JobStreet login required.")
                 input("Please log in to JobStreet, then press Enter to continue...")

            else:
                print("Existing JobStreet session found.")

            search_box = page.locator("#keywords-input")
            address_box = page.locator("#SearchBar__Where")
            search_button = page.locator("#searchButton")

            search_box.fill(keyword)
            address_box.fill("Philippines")

            search_button.click()

            job_cards = page.locator('[data-testid="job-card"]')

            job_cards.first.wait_for()

            job_count = job_cards.count()

            print(f"Jobs found: {job_count}")

            for i in range(job_count):

                job_card = job_cards.nth(i)

                title = self.get_text(
                    job_card,
                    '[data-automation = "jobTitle"]'
                )

                company = self.get_text(
                    job_card,
                    '[data-automation = "jobCompany"]'
                )

                location = self.get_text(
                    job_card,
                    '[data-automation = "jobLocation"]'
                )

                salary = self.get_text(
                    job_card,
                    '[data-automation = "jobSalary"]'
                )

                description = self.get_text(
                    job_card,
                    '[data-automation = "jobShortDescription"]'
                )

                job_link = job_card.locator(
                    '[data-automation="job-list-view-job-link"]'
                )

                if job_link.count() > 0:
                    href = job_link.get_attribute("href")

                    if href:
                        url = "https://www.jobstreet.com.ph" + href
                    else:
                        url = None

                else:
                    url = None

                job = {
                    "title": title,
                    "company": company,
                    "location": location,
                    "salary": salary,
                    "description": description,
                    "url": url
                }

                jobs.append(job)

                print(f"Job {len(jobs)}: {title} | {company}")

            print("\nTotal Jobs Extracted: ", len(jobs))
            
            print("\nFirst Job Extracted: ")
            print(jobs[0])
            
            input("Press Enter to close the browser...")

            print(f"Searching for: {keyword}")

            print(f"Page Title: {page.title()}")

            #browser.close()

        return jobs


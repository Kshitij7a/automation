"""
scrapers/linkedin_scraper.py
-----------------------------
Fetches fresher job listings from LinkedIn using their public
"guest" Jobs API endpoint (no authentication required).

LinkedIn's guest endpoint:
  GET https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search
      ?keywords=<keyword>&location=<location>
      &f_E=1         ← Experience level: Entry level
      &start=<offset>

The response is plain HTML fragments – we parse them with BeautifulSoup.
"""

import time
import requests
from bs4 import BeautifulSoup

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
BASE_URL = "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"
PAGE_SIZE = 25  # LinkedIn returns up to 25 items per request

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}


def scrape_linkedin(keyword: str, location: str, max_results: int) -> list[dict]:
    """Return a list of fresher job dicts from LinkedIn for the given keyword."""
    jobs: list[dict] = []
    start = 0

    while len(jobs) < max_results:
        params = {
            "keywords": keyword,
            "location": location,
            "f_E": "1",           # Entry level experience filter
            "start": start,
        }

        try:
            response = requests.get(BASE_URL, params=params, headers=HEADERS, timeout=15)
            response.raise_for_status()
        except requests.RequestException as exc:
            print(f"[LinkedIn] Request failed: {exc}")
            break

        soup = BeautifulSoup(response.text, "lxml")
        cards = soup.find_all("div", class_="base-card")

        if not cards:
            break  # No more results

        for card in cards:
            if len(jobs) >= max_results:
                break
            job = _parse_card(card)
            if job:
                jobs.append(job)

        start += PAGE_SIZE
        time.sleep(1)  # polite crawl delay

    return jobs


def _parse_card(card: "BeautifulSoup") -> dict | None:
    """Extract job fields from a single LinkedIn card HTML element."""
    try:
        # Job title
        title_tag = card.find("h3", class_="base-search-card__title")
        title = title_tag.get_text(strip=True) if title_tag else "N/A"

        # Company name
        company_tag = card.find("h4", class_="base-search-card__subtitle")
        company = company_tag.get_text(strip=True) if company_tag else "N/A"

        # Posted date (LinkedIn uses <time> tag with a datetime attribute)
        time_tag = card.find("time")
        date = (
            time_tag.get("datetime", time_tag.get_text(strip=True))
            if time_tag
            else "N/A"
        )

        # Direct application URL
        link_tag = card.find("a", class_="base-card__full-link")
        url = link_tag["href"].strip() if link_tag and link_tag.get("href") else ""
        if not url:
            return None  # Skip cards without a link

        # Brief description (LinkedIn doesn't include it in list view; use location)
        location_tag = card.find("span", class_="job-search-card__location")
        description = location_tag.get_text(strip=True) if location_tag else ""

        return {
            "id": url,
            "title": title,
            "company": company,
            "description": description,
            "date": date,
            "url": url,
            "source": "LinkedIn",
        }
    except Exception as exc:
        print(f"[LinkedIn] Error parsing card: {exc}")
        return None

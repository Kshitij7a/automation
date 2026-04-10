"""
scrapers/internshala_scraper.py
--------------------------------
Scrapes fresher internship listings from Internshala.

Internshala URL pattern:
  https://internshala.com/internships/keywords-<keyword>/
  https://internshala.com/jobs/fresher-jobs/keywords-<keyword>/

Both pages return server-rendered HTML that is straightforward to parse
with BeautifulSoup.
"""

import time
import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://internshala.com/",
}

INTERNSHIP_URL = "https://internshala.com/internships/keywords-{keyword}/"
JOB_URL        = "https://internshala.com/jobs/fresher-jobs/keywords-{keyword}/"


def scrape_internshala(keyword: str, max_results: int) -> list[dict]:
    """Return a list of fresher internship/job dicts from Internshala."""
    jobs: list[dict] = []

    for url_template in (INTERNSHIP_URL, JOB_URL):
        if len(jobs) >= max_results:
            break
        url = url_template.format(keyword=keyword.replace(" ", "-").lower())
        jobs.extend(_fetch_listings(url, max_results - len(jobs)))
        time.sleep(1)

    return jobs


def _fetch_listings(url: str, limit: int) -> list[dict]:
    """Fetch and parse a single Internshala search results page."""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
    except requests.RequestException as exc:
        print(f"[Internshala] Request failed for {url}: {exc}")
        return []

    soup = BeautifulSoup(resp.text, "lxml")
    listings: list[dict] = []

    # Internshala uses <div class="individual_internship"> for each card
    cards = soup.find_all("div", class_="individual_internship")

    for card in cards[:limit]:
        job = _parse_card(card)
        if job:
            listings.append(job)

    return listings


def _parse_card(card: "BeautifulSoup") -> dict | None:
    """Extract fields from a single Internshala listing card."""
    try:
        # Title
        title_tag = card.find("h3", class_="job-internship-name") or card.find(
            "h3", class_="heading_4_5"
        )
        title = title_tag.get_text(strip=True) if title_tag else "N/A"

        # Company
        company_tag = card.find("p", class_="company-name")
        company = company_tag.get_text(strip=True) if company_tag else "N/A"

        # Description: combine stipend, duration, and location fields
        details: list[str] = []
        for detail_div in card.find_all("div", class_="detail-main-emphasis"):
            details.append(detail_div.get_text(strip=True))
        description = " | ".join(details) if details else "See listing for details"

        # Posted / deadline date
        date_tag = card.find("div", class_="status-container")
        date = date_tag.get_text(strip=True) if date_tag else "N/A"

        # Link – Internshala uses relative URLs
        link_tag = card.find("a", class_="job-title-href") or card.find(
            "a", attrs={"class": lambda c: c and "view_detail_button" in c}
        )
        if not link_tag:
            # Fallback: find the first <a> with an href inside the card
            link_tag = card.find("a", href=True)

        relative_url = link_tag["href"].strip() if link_tag and link_tag.get("href") else ""
        if not relative_url:
            return None

        full_url = (
            relative_url
            if relative_url.startswith("http")
            else f"https://internshala.com{relative_url}"
        )

        return {
            "id": full_url,
            "title": title,
            "company": company,
            "description": description,
            "date": date,
            "url": full_url,
            "source": "Internshala",
        }
    except Exception as exc:
        print(f"[Internshala] Error parsing card: {exc}")
        return None

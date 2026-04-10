"""scrapers/__init__.py – exposes a single run_all_scrapers() helper."""

from .linkedin_scraper   import scrape_linkedin
from .internshala_scraper import scrape_internshala
from .wellfound_scraper  import scrape_wellfound


def run_all_scrapers(keywords: list[str], location: str, max_results: int) -> list[dict]:
    """Run every scraper and return a combined, deduplicated list of job dicts.

    Each job dict has the keys:
        id          – unique identifier (URL or platform-specific ID)
        title       – job / internship title
        company     – company name
        description – short role description / requirements snippet
        date        – posted date or application deadline (string)
        url         – direct application link
        source      – which platform the listing came from
    """
    all_jobs: list[dict] = []

    for keyword in keywords:
        print(f"[scrapers] Searching for '{keyword}' on LinkedIn …")
        all_jobs.extend(scrape_linkedin(keyword, location, max_results))

        print(f"[scrapers] Searching for '{keyword}' on Internshala …")
        all_jobs.extend(scrape_internshala(keyword, max_results))

        print(f"[scrapers] Searching for '{keyword}' on Wellfound …")
        all_jobs.extend(scrape_wellfound(keyword, max_results))

    # Remove duplicates that may appear across keyword searches (same URL)
    seen_urls: set[str] = set()
    unique_jobs: list[dict] = []
    for job in all_jobs:
        if job["url"] not in seen_urls:
            seen_urls.add(job["url"])
            unique_jobs.append(job)

    print(f"[scrapers] Total unique listings fetched: {len(unique_jobs)}")
    return unique_jobs

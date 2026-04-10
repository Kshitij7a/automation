"""
scrapers/wellfound_scraper.py
------------------------------
Scrapes fresher software-engineering job listings from Wellfound
(formerly AngelList Talent).

Wellfound renders most of its job listings via JavaScript, so we use
Selenium with a headless Chrome browser to load the page before parsing.

SETUP
-----
1. Install Google Chrome (or Chromium) on your machine.
2. `pip install selenium webdriver-manager`
3. The webdriver-manager library downloads the correct ChromeDriver
   automatically – no manual driver installation needed.

Wellfound search URL:
  https://wellfound.com/jobs?q=<keyword>&role=software-engineer&experience=entry-level
"""

import time

from bs4 import BeautifulSoup

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.support.ui import WebDriverWait
    from webdriver_manager.chrome import ChromeDriverManager

    _SELENIUM_AVAILABLE = True
except ImportError:
    _SELENIUM_AVAILABLE = False

BASE_URL = (
    "https://wellfound.com/jobs"
    "?q={keyword}&role=software-engineer&experience=entry-level"
)

# Seconds to wait for the job cards to appear in the DOM
PAGE_LOAD_WAIT = 10


def scrape_wellfound(keyword: str, max_results: int) -> list[dict]:
    """Return a list of fresher job dicts from Wellfound for the given keyword."""
    if not _SELENIUM_AVAILABLE:
        print(
            "[Wellfound] Selenium / webdriver-manager not installed. "
            "Run: pip install selenium webdriver-manager"
        )
        return []

    url = BASE_URL.format(keyword=keyword.replace(" ", "+"))
    driver = _build_driver()

    try:
        driver.get(url)
        # Wait until at least one job card is present
        try:
            WebDriverWait(driver, PAGE_LOAD_WAIT).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, "[data-test='StartupResult']")
                )
            )
        except Exception:
            pass  # Page may have loaded with a different structure; try anyway

        # Scroll down once to trigger lazy-loaded cards
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight / 2);")
        time.sleep(2)

        html = driver.page_source
    finally:
        driver.quit()

    return _parse_page(html, max_results)


def _build_driver() -> "webdriver.Chrome":
    """Create a headless Chrome WebDriver instance."""
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )

    service = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=options)


def _parse_page(html: str, limit: int) -> list[dict]:
    """Parse the Wellfound job listing page HTML."""
    soup = BeautifulSoup(html, "lxml")
    jobs: list[dict] = []

    # Each company block is wrapped in a div with data-test="StartupResult"
    company_blocks = soup.find_all("div", attrs={"data-test": "StartupResult"})

    for block in company_blocks:
        if len(jobs) >= limit:
            break

        # Company name
        company_tag = block.find("h2")
        company = company_tag.get_text(strip=True) if company_tag else "N/A"

        # Individual job roles inside the company block
        role_divs = block.find_all("div", attrs={"data-test": "JobListing"})

        # Fallback: try anchor tags that look like job links
        if not role_divs:
            role_divs = block.find_all("a", href=lambda h: h and "/jobs/" in h)

        for role in role_divs:
            if len(jobs) >= limit:
                break
            job = _parse_role(role, company)
            if job:
                jobs.append(job)

    return jobs


def _parse_role(role: "BeautifulSoup", company: str) -> dict | None:
    """Extract fields from a single Wellfound role element."""
    try:
        # Title
        title_tag = role.find("span", attrs={"data-test": "jobTitle"}) or role.find(
            "h3"
        )
        if title_tag is None:
            title_tag = role if role.name == "a" else role.find("a")
        title = title_tag.get_text(strip=True) if title_tag else "N/A"

        # Description / metadata row
        meta_tag = role.find("span", attrs={"data-test": "jobListingMetadata"})
        description = meta_tag.get_text(strip=True) if meta_tag else "See listing for details"

        # URL
        link_tag = role.find("a", href=True) if role.name != "a" else role
        relative_url = link_tag["href"].strip() if link_tag and link_tag.get("href") else ""
        if not relative_url:
            return None

        full_url = (
            relative_url
            if relative_url.startswith("http")
            else f"https://wellfound.com{relative_url}"
        )

        return {
            "id": full_url,
            "title": title,
            "company": company,
            "description": description,
            "date": "N/A",   # Wellfound does not prominently show post dates
            "url": full_url,
            "source": "Wellfound",
        }
    except Exception as exc:
        print(f"[Wellfound] Error parsing role: {exc}")
        return None

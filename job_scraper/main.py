"""
main.py
-------
Orchestrator for the automated job / internship scraper.

Usage
-----
    # Run once immediately (useful for testing):
    python main.py

    # Start the daily scheduler (blocks until stopped):
    python scheduler.py

DELIVERY_METHOD (set in .env):
    email            → Option A  – send via Gmail / SMTP
    whatsapp_kit     → Option B-1 – send via pywhatkit (needs WhatsApp Web session)
    whatsapp_twilio  → Option B-2 – send via Twilio API
"""

import os
import sys

# Allow imports from this package when run as `python main.py`
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv

load_dotenv()

import config
from deduplication import filter_new_jobs, load_seen_ids, mark_as_seen, save_seen_ids
from notifier import send_email, send_whatsapp_pywhatkit, send_whatsapp_twilio
from scrapers import run_all_scrapers


def run_pipeline() -> None:
    """Execute the full scrape → deduplicate → notify pipeline."""
    print("=" * 60)
    print("[main] Starting job scraper pipeline …")

    # 1. Scrape all platforms
    all_jobs = run_all_scrapers(
        keywords    = config.SEARCH_KEYWORDS,
        location    = config.LOCATION,
        max_results = config.MAX_RESULTS_PER_PLATFORM,
    )

    # 2. Filter out already-delivered listings
    seen_ids  = load_seen_ids()
    new_jobs  = filter_new_jobs(all_jobs, seen_ids)
    print(f"[main] New listings (not yet delivered): {len(new_jobs)}")

    if not new_jobs:
        print("[main] Nothing new to send today.")
        return

    # 3. Deliver the digest
    delivery_method = os.getenv("DELIVERY_METHOD", "email").lower().strip()

    if delivery_method == "email":
        send_email(new_jobs)

    elif delivery_method == "whatsapp_kit":
        send_whatsapp_pywhatkit(new_jobs)

    elif delivery_method == "whatsapp_twilio":
        send_whatsapp_twilio(new_jobs)

    else:
        print(
            f"[main] Unknown DELIVERY_METHOD '{delivery_method}'. "
            "Valid values: email | whatsapp_kit | whatsapp_twilio"
        )
        return

    # 4. Mark delivered jobs as seen so they are not sent again
    updated_seen = mark_as_seen(new_jobs, seen_ids)
    save_seen_ids(updated_seen)
    print(f"[main] Pipeline complete. {len(new_jobs)} listing(s) delivered.")


if __name__ == "__main__":
    run_pipeline()

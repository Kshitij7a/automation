"""
scheduler.py
-------------
Schedules the daily job-scrape-and-notify pipeline to run automatically.

HOW IT WORKS
------------
This module uses the `schedule` library to run the pipeline every day at
the time specified in config.py (default 18:00 / 6 PM).

Run this module directly to start the scheduler:
    python scheduler.py

The process will block, sleeping between checks, until you stop it
(Ctrl-C or kill the process).

ALTERNATIVE: OS-level scheduling
---------------------------------
For a more robust setup (no always-on Python process needed) you can use:

  • cron (Linux/macOS):
        crontab -e
        # Add:
        0 18 * * * /usr/bin/python3 /path/to/job_scraper/main.py

  • Task Scheduler (Windows):
        1. Open Task Scheduler → Create Basic Task.
        2. Set the trigger to Daily at 18:00.
        3. Set the action to: python C:\\path\\to\\job_scraper\\main.py
"""

import time

import schedule

import config
from main import run_pipeline


def _scheduled_job() -> None:
    """Wrapper called by the scheduler at the configured time."""
    print("[scheduler] Triggered daily pipeline.")
    run_pipeline()


def start() -> None:
    """Register the daily job and start the blocking scheduler loop."""
    run_time = f"{config.SCHEDULE_HOUR:02d}:{config.SCHEDULE_MINUTE:02d}"
    print(f"[scheduler] Daily pipeline scheduled at {run_time} every day.")
    print("[scheduler] Press Ctrl-C to stop.\n")

    schedule.every().day.at(run_time).do(_scheduled_job)

    while True:
        schedule.run_pending()
        time.sleep(30)  # check every 30 seconds


if __name__ == "__main__":
    start()

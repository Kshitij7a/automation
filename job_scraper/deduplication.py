"""
deduplication.py
-----------------
Keeps track of job IDs that have already been delivered so that the same
listing is never sent twice.

Storage format: a plain JSON file (list of ID strings).
The ID used is the direct application URL, which is unique per listing.
"""

import json
import os
from config import SEEN_JOBS_FILE


def load_seen_ids() -> set[str]:
    """Load the set of already-delivered job IDs from disk."""
    if not os.path.exists(SEEN_JOBS_FILE):
        return set()
    try:
        with open(SEEN_JOBS_FILE, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return set(data)
    except (json.JSONDecodeError, IOError) as exc:
        print(f"[deduplication] Could not read {SEEN_JOBS_FILE}: {exc}. Starting fresh.")
        return set()


def save_seen_ids(seen_ids: set[str]) -> None:
    """Persist the updated set of delivered job IDs to disk."""
    try:
        with open(SEEN_JOBS_FILE, "w", encoding="utf-8") as fh:
            json.dump(sorted(seen_ids), fh, indent=2)
    except IOError as exc:
        print(f"[deduplication] Could not write {SEEN_JOBS_FILE}: {exc}")


def filter_new_jobs(jobs: list[dict], seen_ids: set[str]) -> list[dict]:
    """Return only jobs whose ID has not been seen before."""
    return [job for job in jobs if job["id"] not in seen_ids]


def mark_as_seen(jobs: list[dict], seen_ids: set[str]) -> set[str]:
    """Add the IDs of the supplied jobs to seen_ids and return the updated set."""
    for job in jobs:
        seen_ids.add(job["id"])
    return seen_ids

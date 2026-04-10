"""
config.py
---------
Central configuration for the job scraper.

HOW TO SET UP CREDENTIALS
--------------------------
1. Copy `.env.example` to `.env` in this directory.
2. Fill in the values as described in that file.
3. Never commit your `.env` file – it is already listed in .gitignore.
"""

import os
from dotenv import load_dotenv

load_dotenv()  # reads .env from the current working directory

# ---------------------------------------------------------------------------
# Search parameters
# ---------------------------------------------------------------------------

# Keywords used across all scrapers
SEARCH_KEYWORDS = ["Python", "Java", "Web Development", "Software Engineering"]

# Experience level filter string (used in URL/query params where supported)
EXPERIENCE_LEVEL = "fresher"  # maps to "0-1 years" on most platforms

# Country / location to filter listings
LOCATION = "India"

# Maximum number of listings to fetch per platform per run
MAX_RESULTS_PER_PLATFORM = 20

# ---------------------------------------------------------------------------
# File paths
# ---------------------------------------------------------------------------

# JSON file that stores IDs of jobs already delivered (deduplication store)
SEEN_JOBS_FILE = "seen_jobs.json"

# ---------------------------------------------------------------------------
# Email credentials (Option A)
# ---------------------------------------------------------------------------
# Set these in your .env file:
#   EMAIL_SENDER=you@gmail.com
#   EMAIL_PASSWORD=your_app_password   ← use a Gmail App Password, NOT your real password
#   EMAIL_RECIPIENT=recipient@example.com
#
# Gmail setup: https://support.google.com/accounts/answer/185833

EMAIL_SENDER    = os.getenv("EMAIL_SENDER", "")
EMAIL_PASSWORD  = os.getenv("EMAIL_PASSWORD", "")
EMAIL_RECIPIENT = os.getenv("EMAIL_RECIPIENT", "")
EMAIL_SMTP_HOST = os.getenv("EMAIL_SMTP_HOST", "smtp.gmail.com")
EMAIL_SMTP_PORT = int(os.getenv("EMAIL_SMTP_PORT", "587"))

# ---------------------------------------------------------------------------
# WhatsApp – Option B-1: pywhatkit (no API key needed)
# ---------------------------------------------------------------------------
# Set your own WhatsApp number (with country code, no '+'):
#   WHATSAPP_RECIPIENT=919876543210
#
# pywhatkit opens WhatsApp Web in your default browser and sends the message.
# Your machine must be logged in to WhatsApp Web.

WHATSAPP_RECIPIENT_PYWHATKIT = os.getenv("WHATSAPP_RECIPIENT", "")

# ---------------------------------------------------------------------------
# WhatsApp – Option B-2: Twilio API (headless / server-friendly)
# ---------------------------------------------------------------------------
# Sign up at https://www.twilio.com, enable the WhatsApp sandbox, then set:
#   TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
#   TWILIO_AUTH_TOKEN=your_auth_token
#   TWILIO_WHATSAPP_FROM=whatsapp:+14155238886   ← sandbox number
#   TWILIO_WHATSAPP_TO=whatsapp:+91XXXXXXXXXX    ← your verified number

TWILIO_ACCOUNT_SID   = os.getenv("TWILIO_ACCOUNT_SID", "")
TWILIO_AUTH_TOKEN    = os.getenv("TWILIO_AUTH_TOKEN", "")
TWILIO_WHATSAPP_FROM = os.getenv("TWILIO_WHATSAPP_FROM", "")
TWILIO_WHATSAPP_TO   = os.getenv("TWILIO_WHATSAPP_TO", "")

# ---------------------------------------------------------------------------
# Delivery schedule
# ---------------------------------------------------------------------------
# Time (24-hour) at which the daily summary is sent
SCHEDULE_HOUR   = int(os.getenv("SCHEDULE_HOUR", "18"))   # 6 PM
SCHEDULE_MINUTE = int(os.getenv("SCHEDULE_MINUTE", "0"))

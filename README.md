# Automated Job & Internship Scraper

Scrapes fresher (0–1 year experience) IT job and internship listings from
**LinkedIn**, **Internshala**, and **Wellfound** every day and delivers a
digest to you via **Email** or **WhatsApp**.

---

## Features

| Feature | Detail |
|---|---|
| **Platforms** | LinkedIn · Internshala · Wellfound |
| **Filters** | Entry-level / Fresher · Python · Java · Web Dev · Software Engineering |
| **Deduplication** | JSON file tracks already-sent listings so you never get duplicates |
| **Delivery** | Option A – Email (smtplib) · Option B – WhatsApp (pywhatkit or Twilio) |
| **Scheduling** | `schedule` library (daily at 6 PM) or OS cron / Task Scheduler |

---

## Project Structure

```
job_scraper/
├── config.py               # All settings & credential loading
├── main.py                 # Pipeline orchestrator (run once or import)
├── scheduler.py            # Start the daily scheduler loop
├── deduplication.py        # JSON-based seen-jobs store
├── notifier.py             # Email + WhatsApp formatters & senders
├── scrapers/
│   ├── __init__.py         # run_all_scrapers() helper
│   ├── linkedin_scraper.py
│   ├── internshala_scraper.py
│   └── wellfound_scraper.py
├── requirements.txt
└── .env.example            # Copy to .env and fill in your credentials
```

---

## Quick Start

### 1 — Clone & enter the project

```bash
git clone https://github.com/Kshitij7a/automation.git
cd automation/job_scraper
```

### 2 — Create a virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
```

### 3 — Install dependencies

```bash
pip install -r requirements.txt
```

> **Chrome** must be installed on your machine for the Wellfound scraper
> (uses headless Chrome via Selenium). `webdriver-manager` downloads the
> matching ChromeDriver automatically.

### 4 — Configure credentials

```bash
cp .env.example .env
```

Open `.env` and fill in the values for your chosen delivery method (see
[Credentials Setup](#credentials-setup) below).

### 5 — Run once (test)

```bash
python main.py
```

### 6 — Start the daily scheduler

```bash
python scheduler.py
```

The process will print a confirmation and wait until 18:00 every day to
run the pipeline. Stop it with **Ctrl-C**.

---

## Credentials Setup

### Option A – Email (Gmail)

1. Enable **2-Step Verification** on your Google account.
2. Go to [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
   and create an App Password (select "Mail" + your device).
3. In `.env`:

```dotenv
EMAIL_SENDER=you@gmail.com
EMAIL_PASSWORD=xxxx xxxx xxxx xxxx   # 16-char App Password (spaces are OK)
EMAIL_RECIPIENT=you@gmail.com
DELIVERY_METHOD=email
```

### Option B-1 – WhatsApp via pywhatkit

No API key needed, but your machine must be **logged in to WhatsApp Web**
in the default browser.

```dotenv
WHATSAPP_RECIPIENT=919876543210   # country code + number, no '+'
DELIVERY_METHOD=whatsapp_kit
```

### Option B-2 – WhatsApp via Twilio (headless / server-friendly)

1. Create a free account at [twilio.com](https://www.twilio.com).
2. In the Twilio Console go to **Messaging → Try it out → Send a WhatsApp message**.
3. Follow the sandbox activation steps.
4. In `.env`:

```dotenv
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_WHATSAPP_FROM=whatsapp:+14155238886
TWILIO_WHATSAPP_TO=whatsapp:+919876543210
DELIVERY_METHOD=whatsapp_twilio
```

---

## OS-level Scheduling (Alternative to scheduler.py)

### Linux / macOS — cron

```bash
crontab -e
# Add the following line (runs at 18:00 every day):
0 18 * * * /path/to/venv/bin/python /path/to/job_scraper/main.py
```

### Windows — Task Scheduler

1. Open **Task Scheduler** → **Create Basic Task**.
2. Trigger: **Daily** at **18:00**.
3. Action: **Start a program** →
   - Program: `C:\path\to\venv\Scripts\python.exe`
   - Arguments: `C:\path\to\job_scraper\main.py`

---

## Customisation

| Setting | Where | Default |
|---|---|---|
| Keywords to search | `config.py` → `SEARCH_KEYWORDS` | Python, Java, Web Development, Software Engineering |
| Location | `config.py` → `LOCATION` | India |
| Max results per platform per keyword | `config.py` → `MAX_RESULTS_PER_PLATFORM` | 20 |
| Delivery time | `.env` → `SCHEDULE_HOUR` / `SCHEDULE_MINUTE` | 18:00 |

---

## Libraries Used

| Library | Purpose |
|---|---|
| `requests` | HTTP requests |
| `beautifulsoup4` + `lxml` | HTML parsing |
| `selenium` + `webdriver-manager` | Headless browser (Wellfound) |
| `schedule` | In-process daily scheduler |
| `python-dotenv` | Load `.env` credentials |
| `pywhatkit` | WhatsApp Web automation (Option B-1) |
| `twilio` | Twilio WhatsApp API (Option B-2) |

Install all at once:

```bash
pip install -r requirements.txt
```

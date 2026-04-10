"""
notifier.py
-----------
Formats the scraped job list into a human-readable message and delivers it
via one of two channels:

  Option A – Email   : uses Python's built-in smtplib (SMTP + TLS)
  Option B – WhatsApp: two sub-options
      B-1  pywhatkit : opens WhatsApp Web in a browser (needs active session)
      B-2  Twilio API: fully headless, production-grade

Choose which delivery method to use by calling the appropriate function from
main.py, or set DELIVERY_METHOD in your .env file.
"""

import smtplib
import textwrap
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import config


# ---------------------------------------------------------------------------
# Message formatting
# ---------------------------------------------------------------------------

def format_jobs_as_text(jobs: list[dict]) -> str:
    """Return a plain-text summary of the job listings."""
    if not jobs:
        return "No new fresher job/internship listings found today."

    lines = [
        f"🚀 Daily Fresher Job & Internship Digest – {datetime.now().strftime('%d %b %Y')}",
        f"Total new listings: {len(jobs)}",
        "=" * 60,
    ]

    for i, job in enumerate(jobs, start=1):
        lines.append(f"\n{i}. [{job['source']}] {job['title']}")
        lines.append(f"   Company    : {job['company']}")
        lines.append(f"   Details    : {job['description']}")
        lines.append(f"   Date       : {job['date']}")
        lines.append(f"   Apply here : {job['url']}")

    lines.append("\n" + "=" * 60)
    lines.append("Happy job hunting! 🎯")
    return "\n".join(lines)


def format_jobs_as_html(jobs: list[dict]) -> str:
    """Return an HTML-formatted email body for the job listings."""
    if not jobs:
        return "<p>No new fresher job/internship listings found today.</p>"

    date_str = datetime.now().strftime("%d %b %Y")
    rows = ""
    for i, job in enumerate(jobs, start=1):
        rows += textwrap.dedent(f"""
            <tr style="background:{'#f9f9f9' if i % 2 == 0 else '#ffffff'}">
              <td style="padding:8px;border:1px solid #ddd">{i}</td>
              <td style="padding:8px;border:1px solid #ddd">
                <strong>{job['title']}</strong><br>
                <small style="color:#555">{job['company']} · {job['source']}</small>
              </td>
              <td style="padding:8px;border:1px solid #ddd">{job['description']}</td>
              <td style="padding:8px;border:1px solid #ddd">{job['date']}</td>
              <td style="padding:8px;border:1px solid #ddd">
                <a href="{job['url']}" style="color:#1a73e8">Apply →</a>
              </td>
            </tr>
        """)

    return textwrap.dedent(f"""
        <html><body style="font-family:Arial,sans-serif;font-size:14px">
          <h2>🚀 Daily Fresher Job &amp; Internship Digest – {date_str}</h2>
          <p>Total new listings: <strong>{len(jobs)}</strong></p>
          <table style="border-collapse:collapse;width:100%">
            <thead>
              <tr style="background:#1a73e8;color:#fff">
                <th style="padding:8px;border:1px solid #ddd">#</th>
                <th style="padding:8px;border:1px solid #ddd">Role</th>
                <th style="padding:8px;border:1px solid #ddd">Details</th>
                <th style="padding:8px;border:1px solid #ddd">Date</th>
                <th style="padding:8px;border:1px solid #ddd">Link</th>
              </tr>
            </thead>
            <tbody>{rows}</tbody>
          </table>
          <p style="margin-top:20px">Happy job hunting! 🎯</p>
        </body></html>
    """)


# ---------------------------------------------------------------------------
# Option A – Email via smtplib
# ---------------------------------------------------------------------------

def send_email(jobs: list[dict]) -> None:
    """Send the job digest as an HTML email via SMTP.

    Requires in .env (or environment):
        EMAIL_SENDER, EMAIL_PASSWORD, EMAIL_RECIPIENT,
        EMAIL_SMTP_HOST, EMAIL_SMTP_PORT

    Gmail users: create an App Password at
        https://myaccount.google.com/apppasswords
    and use that as EMAIL_PASSWORD.
    """
    if not all([config.EMAIL_SENDER, config.EMAIL_PASSWORD, config.EMAIL_RECIPIENT]):
        raise ValueError(
            "EMAIL_SENDER, EMAIL_PASSWORD, and EMAIL_RECIPIENT must be set in .env"
        )

    subject = (
        f"🚀 Fresher Job Digest – {datetime.now().strftime('%d %b %Y')} "
        f"({len(jobs)} new listings)"
    )

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"]    = config.EMAIL_SENDER
    msg["To"]      = config.EMAIL_RECIPIENT

    # Attach both plain-text and HTML parts (email clients show the best one)
    msg.attach(MIMEText(format_jobs_as_text(jobs), "plain"))
    msg.attach(MIMEText(format_jobs_as_html(jobs), "html"))

    with smtplib.SMTP(config.EMAIL_SMTP_HOST, config.EMAIL_SMTP_PORT) as server:
        server.ehlo()
        server.starttls()          # Upgrade to TLS
        server.login(config.EMAIL_SENDER, config.EMAIL_PASSWORD)
        server.sendmail(config.EMAIL_SENDER, config.EMAIL_RECIPIENT, msg.as_string())

    print(f"[notifier] Email sent to {config.EMAIL_RECIPIENT}")


# ---------------------------------------------------------------------------
# Option B-1 – WhatsApp via pywhatkit (browser-based)
# ---------------------------------------------------------------------------

def send_whatsapp_pywhatkit(jobs: list[dict]) -> None:
    """Send the job digest via WhatsApp using pywhatkit.

    pywhatkit opens WhatsApp Web in your default browser and types the message.
    Your machine must be logged in to WhatsApp Web before running this.

    Requires in .env:
        WHATSAPP_RECIPIENT  e.g. 919876543210  (country code + number, no +)

    Install: pip install pywhatkit
    """
    try:
        import pywhatkit  # noqa: PLC0415 (lazy import – optional dependency)
    except ImportError:
        raise ImportError("Run: pip install pywhatkit") from None

    if not config.WHATSAPP_RECIPIENT_PYWHATKIT:
        raise ValueError("WHATSAPP_RECIPIENT must be set in .env")

    text = format_jobs_as_text(jobs)
    now  = datetime.now()

    # Send 2 minutes from now so WhatsApp Web has time to load
    send_hour   = now.hour
    send_minute = now.minute + 2
    if send_minute >= 60:
        send_hour   = (send_hour + 1) % 24
        send_minute = send_minute - 60

    pywhatkit.sendwhatmsg(
        phone_no     = f"+{config.WHATSAPP_RECIPIENT_PYWHATKIT}",
        message      = text,
        time_hour    = send_hour,
        time_min     = send_minute,
        wait_time    = 20,   # seconds to wait after opening WhatsApp Web
        tab_close    = True,
    )
    print("[notifier] WhatsApp message scheduled via pywhatkit.")


# ---------------------------------------------------------------------------
# Option B-2 – WhatsApp via Twilio API (headless / server-friendly)
# ---------------------------------------------------------------------------

def send_whatsapp_twilio(jobs: list[dict]) -> None:
    """Send the job digest via WhatsApp using the Twilio API.

    Steps to set up:
    1. Sign up at https://www.twilio.com (free tier available).
    2. In the Twilio Console, go to Messaging → Try it out → Send a WhatsApp message.
    3. Follow the sandbox activation steps (send a join code from your WhatsApp).
    4. Set the four TWILIO_* variables in your .env file.

    Requires in .env:
        TWILIO_ACCOUNT_SID   e.g. ACxxxxxxxxxxxxxxxx
        TWILIO_AUTH_TOKEN    e.g. your_auth_token
        TWILIO_WHATSAPP_FROM e.g. whatsapp:+14155238886
        TWILIO_WHATSAPP_TO   e.g. whatsapp:+919876543210

    Install: pip install twilio
    """
    try:
        from twilio.rest import Client  # noqa: PLC0415
    except ImportError:
        raise ImportError("Run: pip install twilio") from None

    missing = [
        var for var in (
            config.TWILIO_ACCOUNT_SID,
            config.TWILIO_AUTH_TOKEN,
            config.TWILIO_WHATSAPP_FROM,
            config.TWILIO_WHATSAPP_TO,
        )
        if not var
    ]
    if missing:
        raise ValueError(
            "TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_WHATSAPP_FROM, "
            "and TWILIO_WHATSAPP_TO must all be set in .env"
        )

    client = Client(config.TWILIO_ACCOUNT_SID, config.TWILIO_AUTH_TOKEN)
    text   = format_jobs_as_text(jobs)

    # WhatsApp messages have a 1600-character limit; split if needed
    chunks = _split_message(text, max_len=1500)
    for chunk in chunks:
        client.messages.create(
            body = chunk,
            from_= config.TWILIO_WHATSAPP_FROM,
            to   = config.TWILIO_WHATSAPP_TO,
        )

    print(f"[notifier] WhatsApp message(s) sent via Twilio ({len(chunks)} part(s)).")


def _split_message(text: str, max_len: int = 1500) -> list[str]:
    """Split a long text into chunks no longer than max_len characters."""
    if len(text) <= max_len:
        return [text]

    chunks = []
    lines  = text.splitlines(keepends=True)
    chunk  = ""
    for line in lines:
        if len(chunk) + len(line) > max_len:
            chunks.append(chunk)
            chunk = ""
        chunk += line
    if chunk:
        chunks.append(chunk)
    return chunks

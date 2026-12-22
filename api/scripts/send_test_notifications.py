"""Send yourself a real test notification by WhatsApp, email and SMS.

Provider credentials and your own contact details are read from api/.env, which git ignores.
See the README section "Send yourself a test notification" for how to get each credential.

Run from the api folder:
    .\\.venv\\Scripts\\python.exe scripts\\send_test_notifications.py --dry-run         # show what would be sent
    .\\.venv\\Scripts\\python.exe scripts\\send_test_notifications.py                   # every configured channel
    .\\.venv\\Scripts\\python.exe scripts\\send_test_notifications.py --only whatsapp
    .\\.venv\\Scripts\\python.exe scripts\\send_test_notifications.py --only whatsapp --text "Hi from my app"

A free-form WhatsApp `--text` message is delivered only within 24 hours of your last message to the
business number; outside that window, WhatsApp only delivers approved templates such as hello_world.
"""

from __future__ import annotations

import argparse
import os
import re
import smtplib
import ssl
import sys
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path

import httpx
from dotenv import load_dotenv

CHANNELS = ("whatsapp", "email", "sms")
DEFAULT_ENV_FILE = Path(__file__).resolve().parents[1] / ".env"

WHATSAPP_HINTS = {
    190: "The access token is invalid or expired. Temporary tokens from the Meta dashboard last 24 hours; "
         "create a new one, or a permanent system user token.",
    100: "A parameter is invalid. Check WHATSAPP_PHONE_NUMBER_ID (the ID, not the phone number itself).",
    131030: "Your number isn't on the test number's allowed list. In the Meta app dashboard, open "
            "WhatsApp > API Setup, add your number under 'To', and confirm it with the code WhatsApp sends.",
    132001: "That template doesn't exist in that language. The test number starts with 'hello_world' in 'en_US'.",
    131047: "More than 24 hours have passed since you last messaged the business number. Send a template instead of --text.",
    130429: "Rate limit hit. Wait a minute and try again.",
}


class Skip(Exception):
    """The channel isn't configured; not an error."""


def env(name: str, default: str = "") -> str:
    return os.environ.get(name, default).strip()


def require(*names: str) -> None:
    missing = [name for name in names if not env(name)]
    if missing:
        raise Skip(f"set {', '.join(missing)} in api/.env")


def mask(value: str) -> str:
    if "@" in value:
        name, _, domain = value.partition("@")
        return f"{name[:1]}***@{domain}"
    digits = re.sub(r"\D", "", value)
    return f"+{digits[:2]}******{digits[-4:]}" if len(digits) > 6 else "***"


def whatsapp_number(value: str) -> str:
    digits = re.sub(r"\D", "", value)
    if len(digits) < 11:
        raise SystemExit(f"NOTIFY_WHATSAPP_TO must include the country code, e.g. 919876543210 (got {len(digits)} digits)")
    return digits


def send_whatsapp(dry_run: bool, text: str | None) -> str:
    require("NOTIFY_WHATSAPP_TO")
    to = whatsapp_number(env("NOTIFY_WHATSAPP_TO"))
    require("WHATSAPP_TOKEN", "WHATSAPP_PHONE_NUMBER_ID")
    version = env("WHATSAPP_API_VERSION", "v23.0")
    base = env("WHATSAPP_API_BASE", "https://graph.facebook.com")       # override only to test against a fake
    if text:
        payload = {"type": "text", "text": {"preview_url": False, "body": text}}
        what = f"text {text!r}"
    else:
        template = env("WHATSAPP_TEMPLATE", "hello_world")
        language = env("WHATSAPP_TEMPLATE_LANGUAGE", "en_US")
        payload = {"type": "template", "template": {"name": template, "language": {"code": language}}}
        what = f"template {template} ({language})"
    if dry_run:
        return f"would send {what} to {mask(to)}"
    response = httpx.post(
        f"{base}/{version}/{env('WHATSAPP_PHONE_NUMBER_ID')}/messages",
        headers={"Authorization": f"Bearer {env('WHATSAPP_TOKEN')}"},
        json={"messaging_product": "whatsapp", "recipient_type": "individual", "to": to, **payload},
        timeout=20,
    )
    data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
    if response.is_error:
        error = data.get("error", {})
        code = error.get("code", response.status_code)
        hint = WHATSAPP_HINTS.get(code, "")
        raise RuntimeError(f"WhatsApp error {code}: {error.get('message', response.text)}. {hint}".strip())
    return f"sent {what} to {mask(to)}: message id {data['messages'][0]['id']} (check your WhatsApp)"


def send_email(dry_run: bool) -> str:
    require("NOTIFY_EMAIL_TO")
    to = env("NOTIFY_EMAIL_TO")
    sender = env("EMAIL_FROM") or env("SMTP_USERNAME")
    if not sender:
        raise Skip("set SMTP_USERNAME and SMTP_PASSWORD (for Gmail, an app password) in api/.env")
    if env("SMTP_USERNAME"):
        require("SMTP_PASSWORD")
    host, port = env("SMTP_HOST", "smtp.gmail.com"), int(env("SMTP_PORT", "587"))
    if dry_run:
        return f"would email {mask(to)} from {mask(sender)} through {host}:{port}"

    sent_at = datetime.now().strftime("%d %b %Y, %H:%M")
    message = EmailMessage()
    message["From"] = f"Build & Learn <{sender}>"
    message["To"] = to
    message["Subject"] = "Build & Learn: test notification"
    message.set_content(f"This is a test email notification from your Build & Learn project, sent at {sent_at}.\n\n"
                        "If you can read this, SMTP is set up correctly.")
    message.add_alternative(
        f"<p>This is a test email notification from your <strong>Build &amp; Learn</strong> project, sent at {sent_at}.</p>"
        "<p>If you can read this, SMTP is set up correctly.</p>", subtype="html")

    if port == 465:
        smtp = smtplib.SMTP_SSL(host, port, timeout=20, context=ssl.create_default_context())
    else:
        smtp = smtplib.SMTP(host, port, timeout=20)
    with smtp:
        smtp.ehlo()
        if port != 465:
            if smtp.has_extn("starttls"):
                smtp.starttls(context=ssl.create_default_context())
                smtp.ehlo()
            elif env("SMTP_USERNAME"):
                raise RuntimeError(f"{host}:{port} doesn't offer STARTTLS; refusing to send the password unencrypted")
        if env("SMTP_USERNAME"):
            try:
                smtp.login(env("SMTP_USERNAME"), env("SMTP_PASSWORD"))
            except smtplib.SMTPAuthenticationError as exc:
                raise RuntimeError("SMTP login failed. For Gmail, turn on 2-Step Verification and use a 16-character "
                                   "app password (myaccount.google.com/apppasswords), not your normal password.") from exc
        smtp.send_message(message)
    return f"emailed {mask(to)} (check your inbox, and the spam folder the first time)"


def send_sms(dry_run: bool) -> str:
    require("NOTIFY_SMS_TO")
    to = "+" + re.sub(r"\D", "", env("NOTIFY_SMS_TO"))
    require("TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "TWILIO_FROM")
    base = env("TWILIO_API_BASE", "https://api.twilio.com")              # override only to test against a fake
    body = "Build & Learn: this is a test SMS notification from your project."
    if dry_run:
        return f"would text {mask(to)} from {env('TWILIO_FROM')}"
    sid = env("TWILIO_ACCOUNT_SID")
    response = httpx.post(f"{base}/2010-04-01/Accounts/{sid}/Messages.json",
                          auth=(sid, env("TWILIO_AUTH_TOKEN")),
                          data={"To": to, "From": env("TWILIO_FROM"), "Body": body}, timeout=20)
    data = response.json()
    if response.is_error:
        raise RuntimeError(f"Twilio error {data.get('code')}: {data.get('message')}. Trial accounts can only text "
                           "numbers verified in the Twilio console, and SMS to India may need DLT registration.")
    return f"texted {mask(to)}: {data['sid']} ({data['status']})"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Send yourself a test notification by WhatsApp, email and SMS.")
    parser.add_argument("--only", help="comma-separated channels: whatsapp,email,sms")
    parser.add_argument("--dry-run", action="store_true", help="show what would be sent without sending")
    parser.add_argument("--text", help="send this free-form WhatsApp text instead of the template")
    parser.add_argument("--env-file", default=str(DEFAULT_ENV_FILE), help="settings file (default: api/.env)")
    args = parser.parse_args(argv)

    load_dotenv(args.env_file, override=False)
    channels = [c.strip() for c in args.only.split(",")] if args.only else list(CHANNELS)
    unknown = set(channels) - set(CHANNELS)
    if unknown:
        parser.error(f"unknown channel(s): {', '.join(sorted(unknown))}")

    senders = {"whatsapp": lambda: send_whatsapp(args.dry_run, args.text),
               "email": lambda: send_email(args.dry_run),
               "sms": lambda: send_sms(args.dry_run)}
    attempted = failed = 0
    for channel in channels:
        try:
            result = senders[channel]()
        except Skip as reason:
            print(f"- {channel}: skipped ({reason})")
            continue
        except Exception as exc:  # noqa: BLE001 - report every failure and carry on with the next channel
            attempted += 1
            failed += 1
            print(f"x {channel}: failed. {exc}")
            continue
        attempted += 1
        print(f"+ {channel}: {result}")
    if attempted == 0:
        print("Nothing was sent: no channel is configured yet. See the README section 'Send yourself a test notification'.")
        return 2
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

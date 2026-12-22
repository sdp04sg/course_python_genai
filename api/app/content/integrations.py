"""Third-Party Integrations: WhatsApp, email, SMS, OTP, payment gateways and a notification handler.

Examples use placeholder numbers and addresses (+91 98765 43210, +1 415 555 0100, asha@example.com)
and test-only secrets. Worked solutions fake each provider with `httpx.MockTransport`, so they run
offline without real keys.
"""

from app.content._build import lesson, question, section

CONTENT = {
    "int-api-clients": lesson(
        "Every integration in this course (WhatsApp, email, SMS, OTP and payments) is an HTTP call to someone else's server, which can be slow, fail or rate-limit you. Wrap each provider in a small client of your own with secrets from the environment, timeouts, safe retries and idempotency keys, behind an interface your app depends on.",
        [
            section(
                "Keep secrets out of code",
                "Provider credentials (API keys, auth tokens, webhook secrets) belong in environment variables or a secrets manager, never in the repository. Locally, put them in a git-ignored `.env` file and commit a `.env.example` with empty values so others know what to set.\n\n"
                "`pydantic-settings` reads and validates them at startup, so a missing key fails immediately instead of on the first payment. `SecretStr` hides the value in logs and tracebacks. Keep separate **test** and **live** keys (Razorpay's `rzp_test_` and `rzp_live_`, Stripe's `sk_test_` and `sk_live_`), and rotate a key at once if it leaks.",
                r'''
                # pip install pydantic-settings
                from pydantic import SecretStr
                from pydantic_settings import BaseSettings, SettingsConfigDict


                class Settings(BaseSettings):
                    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

                    whatsapp_token: SecretStr               # read from WHATSAPP_TOKEN
                    whatsapp_phone_number_id: str
                    twilio_account_sid: str
                    twilio_auth_token: SecretStr
                    razorpay_key_id: str                    # public: the browser needs it
                    razorpay_key_secret: SecretStr          # private: server only
                    http_timeout_seconds: float = 10.0


                settings = Settings()                       # raises a ValidationError if a key is missing
                print(settings.whatsapp_token)              # **********  (safe in logs)
                token = settings.whatsapp_token.get_secret_value()   # the real value, only where it's needed
                ''',
            ),
            section(
                "One client per provider, always with a timeout",
                "Create one `httpx.Client` per provider and reuse it. It keeps connections open (much faster than reconnecting each time) and holds the base URL and authentication in one place. Providers authenticate in a few ways:\n\n"
                "- **Bearer token**: WhatsApp Cloud API, Resend and SendGrid send `Authorization: Bearer <token>`.\n"
                "- **HTTP Basic**: Twilio uses the account SID and auth token; Razorpay uses the key ID and key secret.\n"
                "- **Signed requests**: AWS services such as Amazon SES sign each request; use `boto3`, which does it for you.\n\n"
                "Always set a timeout. httpx defaults to 5 seconds; set it deliberately, with a short connect timeout. Without one, a hung provider ties up your workers. Map the provider's errors to your own exception types, so the rest of your code never depends on vendor-specific error formats.",
                r'''
                import httpx


                class ProviderError(Exception):
                    """The provider rejected the request (a 4xx). Retrying the same request won't help."""


                class ProviderUnavailable(Exception):
                    """A temporary failure (timeout, 429 or 5xx). Safe to retry later."""


                whatsapp = httpx.Client(
                    base_url="https://graph.facebook.com/v23.0",
                    headers={"Authorization": f"Bearer {token}"},
                    timeout=httpx.Timeout(10.0, connect=3.0),     # never wait forever on someone else's server
                )
                twilio = httpx.Client(
                    base_url="https://api.twilio.com/2010-04-01",
                    auth=(settings.twilio_account_sid, settings.twilio_auth_token.get_secret_value()),
                    timeout=httpx.Timeout(10.0, connect=3.0),
                )
                ''',
            ),
            section(
                "Retry only what is safe, with backoff and idempotency keys",
                "Retry temporary failures: timeouts, dropped connections, `429 Too Many Requests` and `500`, `502`, `503` and `504`. Don't retry `400`, `401`, `403` or `422`, because the same request will fail the same way. Wait longer before each attempt (exponential backoff) with random jitter, honour a `Retry-After` header when the provider sends one, and cap the number of attempts.\n\n"
                "Retrying a `POST` is dangerous: if the first attempt timed out *after* the provider processed it, a retry could send the SMS twice or charge the card twice. Providers that support it (Stripe, Resend and many others) accept an **idempotency key**, a unique value you send with the request. The provider performs the action once and returns the same result for every request with that key. Generate the key once per logical operation and reuse it on every retry. When a provider has no idempotency keys, deduplicate yourself, for example with a unique `receipt` or reference stored in your database.",
                r'''
                import random
                import time
                import uuid

                import httpx

                RETRYABLE = {429, 500, 502, 503, 504}


                def post_with_retries(client: httpx.Client, path: str, payload: dict, attempts: int = 4) -> httpx.Response:
                    key = str(uuid.uuid4())                        # one key for the whole operation
                    for attempt in range(1, attempts + 1):
                        retry_after = None
                        try:
                            response = client.post(path, json=payload, headers={"Idempotency-Key": key})
                        except httpx.TransportError:               # includes every httpx timeout
                            if attempt == attempts:
                                raise
                        else:
                            if response.status_code not in RETRYABLE or attempt == attempts:
                                return response
                            retry_after = response.headers.get("Retry-After")
                        if retry_after and retry_after.isdigit():
                            delay = float(retry_after)             # the provider told us when to come back
                        else:
                            delay = random.uniform(0, 0.5 * 2 ** (attempt - 1))   # backoff with full jitter
                        time.sleep(delay)
                    raise AssertionError("unreachable")
                ''',
            ),
            section(
                "Depend on your interface, not the vendor",
                "Define the operation your app needs (\"send an SMS\", \"create a payment order\") as a small interface, and write one adapter per provider. Business code calls `sms.send(to, text)` and never imports `twilio`. You can then switch from Twilio to MSG91, run a fake in tests, or fail over to a second provider during an outage, all without touching business logic. This is the **ports and adapters** (hexagonal) pattern.",
                r'''
                from typing import Protocol


                class SmsSender(Protocol):
                    def send(self, to: str, text: str) -> str:
                        """Send a message and return the provider's message ID."""
                        ...


                class FakeSms:
                    """Used in tests and local development: records messages instead of sending them."""

                    def __init__(self) -> None:
                        self.sent: list[tuple[str, str]] = []

                    def send(self, to: str, text: str) -> str:
                        self.sent.append((to, text))
                        return f"fake-{len(self.sent)}"


                def notify_shipped(sms: SmsSender, phone: str, order_id: int) -> str:
                    return sms.send(phone, f"Your order #{order_id} has shipped.")   # knows nothing about vendors
                ''',
            ),
        ],
        [
            "Load credentials from the environment, validate them at startup and keep them out of logs with `SecretStr`.",
            "Reuse one client per provider, and always set connect and read timeouts.",
            "Retry timeouts, 429s and 5xx responses with exponential backoff and jitter; never retry 4xx validation errors.",
            "Send the same idempotency key on every retry of a `POST`, so the provider performs the action only once.",
            "Hide each vendor behind your own interface, so you can swap providers, fail over and test with fakes.",
        ],
        r'''
        import random
        import time
        import uuid

        import httpx

        RETRYABLE = {429, 500, 502, 503, 504}


        class ProviderError(Exception):
            """The provider rejected the request (4xx). Retrying the same request won't help."""

            def __init__(self, status: int, detail: str):
                super().__init__(f"{status}: {detail}")
                self.status = status


        class ProviderUnavailable(Exception):
            """Still failing after every retry: queue the work and try again later."""


        class ProviderClient:
            def __init__(self, base_url: str, token: str, *, transport=None, attempts: int = 4,
                         base_delay: float = 0.5, sleep=time.sleep):
                self.http = httpx.Client(
                    base_url=base_url,
                    headers={"Authorization": f"Bearer {token}"},
                    timeout=httpx.Timeout(10.0, connect=3.0),
                    transport=transport,
                )
                self.attempts = attempts
                self.base_delay = base_delay
                self.sleep = sleep

            def post(self, path: str, payload: dict, idempotency_key: str | None = None) -> dict:
                key = idempotency_key or str(uuid.uuid4())
                for attempt in range(1, self.attempts + 1):
                    retry_after = None
                    try:
                        response = self.http.post(path, json=payload, headers={"Idempotency-Key": key})
                    except httpx.TransportError as exc:            # timeouts, refused or dropped connections
                        reason = type(exc).__name__
                    else:
                        if response.is_success:
                            return response.json()
                        if response.status_code not in RETRYABLE:
                            raise ProviderError(response.status_code, response.text)
                        reason = str(response.status_code)
                        retry_after = response.headers.get("Retry-After")
                    if attempt == self.attempts:
                        raise ProviderUnavailable(f"gave up after {attempt} attempts (last: {reason})")
                    self.sleep(self._delay(attempt, retry_after))
                raise AssertionError("unreachable")

            def _delay(self, attempt: int, retry_after: str | None) -> float:
                if retry_after is not None and retry_after.isdigit():
                    return min(float(retry_after), 30.0)           # the provider said when to come back
                return random.uniform(0, self.base_delay * 2 ** (attempt - 1))   # backoff with full jitter


        # --- Tests against a fake provider: no network and no real keys ---
        seen_keys = []
        script = iter(["timeout", 503, 429, 200])


        def flaky_provider(request: httpx.Request) -> httpx.Response:
            assert request.headers["Authorization"] == "Bearer test-token"
            seen_keys.append(request.headers["Idempotency-Key"])
            step = next(script)
            if step == "timeout":
                raise httpx.ConnectTimeout("connect timed out", request=request)
            if step == 429:
                return httpx.Response(429, headers={"Retry-After": "2"})
            if step == 503:
                return httpx.Response(503, text="maintenance")
            return httpx.Response(200, json={"id": "msg_1", "status": "queued"})


        delays: list[float] = []
        client = ProviderClient("https://api.example.test", "test-token",
                                transport=httpx.MockTransport(flaky_provider), sleep=delays.append)
        assert client.post("/messages", {"to": "+919876543210", "text": "Hi"}) == {"id": "msg_1", "status": "queued"}
        assert len(seen_keys) == 4 and len(set(seen_keys)) == 1     # one idempotency key for every attempt
        assert len(delays) == 3 and delays[2] == 2.0                # backoff, backoff, then Retry-After

        rejecting = ProviderClient("https://api.example.test", "test-token", sleep=delays.append,
                                   transport=httpx.MockTransport(lambda request: httpx.Response(400, json={"error": "invalid number"})))
        try:
            rejecting.post("/messages", {"to": "not-a-number", "text": "Hi"})
            raise AssertionError("expected ProviderError")
        except ProviderError as exc:
            assert exc.status == 400                                # not retried
        assert len(delays) == 3

        down = ProviderClient("https://api.example.test", "test-token", sleep=lambda seconds: None,
                              transport=httpx.MockTransport(lambda request: httpx.Response(503)))
        try:
            down.post("/messages", {"to": "+919876543210", "text": "Hi"})
            raise AssertionError("expected ProviderUnavailable")
        except ProviderUnavailable as exc:
            print(exc)                                              # gave up after 4 attempts (last: 503)
        print("client tests passed; backoff delays:", [round(d, 2) for d in delays])
        ''',
        [
            question("An SMS API call timed out. Why is it risky to simply send the same POST again?",
                     ["Timeouts mean the API key is wrong", "The provider may have processed the first request, so a plain retry could send the SMS twice",
                      "HTTP forbids repeating a POST", "The second request will always time out too"], 1,
                     "A timeout tells you nothing about whether the provider acted. Send the same idempotency key on the retry (or deduplicate yourself) so the action happens once."),
            question("Which response should your client retry automatically?",
                     ["400 Bad Request", "401 Unauthorized", "503 Service Unavailable", "422 Unprocessable Entity"], 2,
                     "503 is temporary. The 4xx responses describe a problem with the request itself, which a retry won't fix."),
            question("Why should business code call your own `SmsSender` interface instead of the Twilio SDK directly?",
                     ["The SDK is slower", "So you can swap providers, fail over and test with a fake without changing business logic",
                      "Twilio requires it", "It removes the need for API keys"], 1,
                     "An adapter isolates vendor details in one place: the rest of the app depends on the operation, not the vendor."),
        ],
    ),
    "int-webhooks": lesson(
        "A webhook is the provider calling you: \"payment captured\", \"SMS delivered\", \"customer replied on WhatsApp\". Anyone can POST to a public URL, so verify the signature over the raw body, reject old replayed requests, answer within seconds and process each event once by deduplicating on its ID.",
        [
            section(
                "How webhooks work",
                "You register an HTTPS URL in the provider's dashboard and choose which events to receive. When one happens, the provider POSTs it to you, usually as JSON (Twilio sends form data). It expects a `2xx` response within a few seconds; otherwise it retries with backoff, for hours or even days. That has three consequences:\n\n"
                "- Events can arrive **more than once**, so processing must be idempotent.\n"
                "- Events can arrive **out of order**, so a late `payment.authorized` must not undo a `payment.captured`.\n"
                "- Events can arrive **late**, after the user has gone, which is why webhooks, not the browser, are the source of truth for payments.\n\n"
                "Your laptop isn't reachable from the internet, so during development use a tunnel such as `ngrok http 8000` or `cloudflared tunnel --url http://localhost:8000`, or a provider CLI such as `stripe listen --forward-to localhost:8000/webhooks/stripe`.",
                r'''
                from fastapi import FastAPI, Request

                app = FastAPI()


                @app.post("/webhooks/payments")
                async def payments_webhook(request: Request) -> dict:
                    body = await request.body()        # raw bytes: needed to check the signature
                    # 1. verify the signature   2. skip duplicates   3. enqueue the work   4. return 200 quickly
                    return {"received": True}
                ''',
            ),
            section(
                "Verify the signature over the raw body",
                "The provider signs each request with a secret only you and it know, usually an HMAC-SHA256 of the request body. Compute the same HMAC and compare with `hmac.compare_digest`, which takes the same time whether or not the strings match, so an attacker can't learn the signature byte by byte.\n\n"
                "Sign and verify the **raw bytes** exactly as received. If you parse the JSON and serialise it again, the key order or whitespace can change and the signature won't match. Each provider uses its own header:\n\n"
                "- **Razorpay**: `X-Razorpay-Signature`, the hex HMAC-SHA256 of the body with your webhook secret.\n"
                "- **Meta (WhatsApp)**: `X-Hub-Signature-256: sha256=<hex>`, keyed with your app secret.\n"
                "- **Stripe**: `Stripe-Signature: t=<timestamp>,v1=<hex>`, an HMAC of `\"{t}.{body}\"`.\n"
                "- **Twilio**: `X-Twilio-Signature`, a base64 HMAC-SHA1 of the full URL plus the sorted form parameters.",
                r'''
                import hashlib
                import hmac

                from fastapi import HTTPException, Request


                def verify_hex_hmac(body: bytes, received: str | None, secret: bytes, prefix: str = "") -> None:
                    """Razorpay style (prefix="") or Meta style (prefix="sha256=")."""
                    expected = prefix + hmac.new(secret, body, hashlib.sha256).hexdigest()
                    if not received or not hmac.compare_digest(expected, received):
                        raise HTTPException(status_code=401, detail="invalid signature")


                @app.post("/webhooks/razorpay")
                async def razorpay_webhook(request: Request) -> dict:
                    body = await request.body()
                    verify_hex_hmac(body, request.headers.get("X-Razorpay-Signature"), RAZORPAY_WEBHOOK_SECRET)
                    event = await request.json()       # parse only after the signature is checked
                    return {"received": event["event"]}
                ''',
            ),
            section(
                "Replays, duplicates and slow work",
                "A valid signed request recorded by an attacker can be sent again later (a **replay**). When the provider signs a timestamp, as Stripe does, reject requests older than about 5 minutes. Always deduplicate on the provider's event ID (`X-Razorpay-Event-Id`, Stripe's `event.id`, WhatsApp's message `id`): store it with a unique constraint and skip events you've already seen, still returning `200` so the provider stops retrying.\n\n"
                "Do as little as possible inside the request: verify, record, enqueue and return. Sending emails, calling other APIs or generating invoices happens in a background worker, so a slow step doesn't make the provider time out and retry.",
                r'''
                import sqlite3

                db = sqlite3.connect("webhooks.sqlite3")
                db.execute("CREATE TABLE IF NOT EXISTS processed_events (id TEXT PRIMARY KEY, type TEXT)")


                def first_time_seen(event_id: str, event_type: str) -> bool:
                    with db:                               # commits, or rolls back on error
                        cursor = db.execute("INSERT OR IGNORE INTO processed_events VALUES (?, ?)", (event_id, event_type))
                    return cursor.rowcount == 1            # 0 means a duplicate delivery


                # In the endpoint, after verifying the signature:
                #     if first_time_seen(event["id"], event["type"]):
                #         process_event.delay(event["id"])   # a background job does the real work
                #     return {"received": True}             # 200 either way
                ''',
            ),
        ],
        [
            "Webhooks can arrive late, more than once and out of order; design for all three.",
            "Verify the HMAC signature over the raw request body, with `hmac.compare_digest`, before parsing or trusting anything.",
            "Reject stale timestamps when the provider signs one, and deduplicate on the event ID with a unique constraint.",
            "Return a 2xx within seconds, even for duplicates, and do the real work in a background job.",
            "Use a tunnel (ngrok, cloudflared) or the provider's CLI to receive webhooks on your laptop.",
        ],
        r'''
        import hashlib
        import hmac
        import json
        import sqlite3
        import time

        from fastapi import FastAPI, HTTPException, Request
        from fastapi.testclient import TestClient

        SECRET = b"whsec_test_only_change_me"
        TOLERANCE_SECONDS = 300


        def signature(body: bytes, timestamp: int, secret: bytes = SECRET) -> str:
            return hmac.new(secret, f"{timestamp}.".encode() + body, hashlib.sha256).hexdigest()


        def verify(body: bytes, header: str | None, now: float) -> None:
            """Checks a Stripe-style header: t=<unix time>,v1=<hex HMAC of "t.body">."""
            if not header:
                raise HTTPException(400, "missing signature")
            parts = dict(item.split("=", 1) for item in header.split(",") if "=" in item)
            try:
                timestamp, received = int(parts["t"]), parts["v1"]
            except (KeyError, ValueError):
                raise HTTPException(400, "malformed signature")
            if abs(now - timestamp) > TOLERANCE_SECONDS:
                raise HTTPException(400, "timestamp outside tolerance")       # probably a replay
            if not hmac.compare_digest(signature(body, timestamp), received):
                raise HTTPException(400, "bad signature")


        db = sqlite3.connect(":memory:", check_same_thread=False)
        db.execute("CREATE TABLE processed_events (id TEXT PRIMARY KEY, type TEXT NOT NULL)")
        work_queue: list[dict] = []
        app = FastAPI()


        @app.post("/webhooks/payments")
        async def payments_webhook(request: Request) -> dict:
            body = await request.body()                                       # exactly the bytes that were signed
            verify(body, request.headers.get("Webhook-Signature"), time.time())
            event = json.loads(body)
            with db:
                inserted = db.execute("INSERT OR IGNORE INTO processed_events VALUES (?, ?)",
                                      (event["id"], event["type"])).rowcount
            if not inserted:
                return {"status": "duplicate"}                                # still 200: stop retrying
            work_queue.append(event)                                          # a worker does the slow part
            return {"status": "queued"}


        client = TestClient(app)
        event = {"id": "evt_1", "type": "payment.captured", "data": {"order_id": "1042", "amount": 49900}}
        body = json.dumps(event).encode()
        now = int(time.time())


        def deliver(raw: bytes, header: str):
            return client.post("/webhooks/payments", content=raw,
                               headers={"Webhook-Signature": header, "Content-Type": "application/json"})


        assert deliver(body, f"t={now},v1={signature(body, now)}").json() == {"status": "queued"}
        assert deliver(body, f"t={now},v1={signature(body, now)}").json() == {"status": "duplicate"}

        tampered = body.replace(b"49900", b"100")
        assert deliver(tampered, f"t={now},v1={signature(body, now)}").json()["detail"] == "bad signature"

        old = now - 3600
        assert deliver(body, f"t={old},v1={signature(body, old)}").json()["detail"] == "timestamp outside tolerance"

        reformatted = json.dumps(event, indent=2).encode()                    # same data, different bytes
        assert deliver(reformatted, f"t={now},v1={signature(body, now)}").status_code == 400

        assert deliver(body, f"t={now},v1={signature(body, now, b'wrong-secret')}").status_code == 400
        assert [item["id"] for item in work_queue] == ["evt_1"]               # processed exactly once
        print("webhook tests passed")
        ''',
        [
            question("Why must you verify a webhook signature over the raw request body rather than re-serialised JSON?",
                     ["Raw bytes are faster to hash", "Re-serialising can change key order or whitespace, so the HMAC no longer matches",
                      "JSON can't be hashed", "Providers sign the headers, not the body"], 1,
                     "The provider signed exact bytes. Any change to those bytes, even a harmless-looking one, changes the HMAC."),
            question("A payment provider delivers the same `payment.captured` event twice. What should your endpoint do the second time?",
                     ["Return 500 so it stops", "Process it again", "Recognise the event ID as already processed and return 200 without repeating the work", "Return 404"], 2,
                     "Deduplicate on the event ID and still acknowledge with a 2xx, or the provider will keep retrying."),
            question("Why compare signatures with `hmac.compare_digest` instead of `==`?",
                     ["It's shorter to write", "It takes the same time whether or not the strings match, preventing timing attacks",
                      "`==` can't compare strings", "It also checks the timestamp"], 1,
                     "`==` returns as soon as a character differs, and that timing difference can leak the correct signature."),
        ],
    ),
    "int-email-smtp": lesson(
        "Email is the most common notification channel: welcome messages, receipts, password resets. Python's standard library builds and sends it. Combine `EmailMessage` (HTML with a plain-text fallback, plus attachments), SMTP over TLS, and Jinja2 templates that escape user data.",
        [
            section(
                "Build a message with EmailMessage",
                "`email.message.EmailMessage` builds a correct MIME message. `set_content()` adds the plain-text body; `add_alternative(..., subtype=\"html\")` adds an HTML version, and mail clients show the best part they support. Always include the plain-text part: some clients and screen readers prefer it, and spam filters distrust HTML-only mail. `add_attachment()` attaches files such as an invoice PDF.\n\n"
                "Use `formataddr` for display names, and `make_msgid` for a unique `Message-ID`, which helps threading and lets you match bounces to messages.",
                r'''
                from email.message import EmailMessage
                from email.utils import formataddr, make_msgid

                message = EmailMessage()
                message["From"] = formataddr(("Acme Store", "orders@acme.example"))
                message["To"] = "asha@example.com"
                message["Reply-To"] = "support@acme.example"
                message["Subject"] = "Order #1042 confirmed"
                message["Message-ID"] = make_msgid(domain="acme.example")
                message.set_content("Thanks, Asha! Order #1042 is confirmed.")                 # text/plain
                message.add_alternative("<p>Thanks, Asha! Order <b>#1042</b> is confirmed.</p>", subtype="html")

                with open("invoice-1042.pdf", "rb") as pdf:
                    message.add_attachment(pdf.read(), maintype="application", subtype="pdf", filename="invoice-1042.pdf")
                ''',
            ),
            section(
                "Send it over SMTP with TLS",
                "Every email provider (Gmail, Amazon SES, SendGrid, Postmark, Brevo, Zoho...) offers an SMTP server. Connect on port 587, upgrade to TLS with `starttls()` (with a default SSL context, which verifies the certificate), log in, then `send_message()`. Port 465 uses TLS from the first byte with `smtplib.SMTP_SSL`.\n\n"
                "A personal Gmail account works for experiments: turn on 2-Step Verification, create an **app password** and use `smtp.gmail.com`. It has daily sending limits and a personal reputation, though, so production apps use a transactional email provider (next lesson).\n\n"
                "In development, send to a local catcher such as Mailpit (`docker run -p 1025:1025 -p 8025:8025 axllent/mailpit`) and read the messages at http://localhost:8025, so no real person receives a test email. Sending takes a second or more and can fail, so send from a background job, not inside the web request.",
                r'''
                import os
                import smtplib
                import ssl

                SMTP_HOST = os.environ.get("SMTP_HOST", "localhost")      # smtp.gmail.com, email-smtp.ap-south-1.amazonaws.com...
                SMTP_PORT = int(os.environ.get("SMTP_PORT", "1025"))       # 587 for real servers, 1025 for Mailpit


                def send_email(message) -> None:
                    with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=15) as smtp:
                        if SMTP_PORT == 587:
                            smtp.starttls(context=ssl.create_default_context())   # encrypt and verify the certificate
                            smtp.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"])
                        smtp.send_message(message)
                ''',
            ),
            section(
                "Templates with Jinja2",
                "Keep email copy in templates, not f-strings scattered through the code. Jinja2 gives you variables, loops and filters, and template inheritance for a shared header and footer. Turn on **autoescaping** for HTML templates: a customer named `<script>...` must appear as text, not run as code or break your layout. Use `StrictUndefined` so a missing variable raises an error instead of silently rendering an empty string.\n\n"
                "Email HTML is old-fashioned. Use simple tables and inline styles, because many clients ignore `<style>` blocks and modern CSS. Tools such as MJML or a provider's template editor help. Always preview in a few real clients.",
                r'''
                # pip install jinja2      templates/order_confirmed.html and templates/order_confirmed.txt
                from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape

                env = Environment(
                    loader=FileSystemLoader("templates"),
                    autoescape=select_autoescape(["html"]),   # escape .html templates, not .txt ones
                    undefined=StrictUndefined,                # a missing variable is an error
                )

                context = {"name": "Asha", "order_id": 1042, "total": "₹499.00"}
                html = env.get_template("order_confirmed.html").render(context)
                text = env.get_template("order_confirmed.txt").render(context)
                ''',
            ),
        ],
        [
            "Build messages with `EmailMessage`: a plain-text part, an HTML alternative and attachments.",
            "Send over SMTP on port 587 with `starttls()` and a verifying SSL context, or port 465 with `SMTP_SSL`.",
            "Catch test emails locally with Mailpit, and send real ones from a background job.",
            "Render emails from Jinja2 templates with autoescaping for HTML and `StrictUndefined`.",
            "Gmail app passwords are fine for experiments; production apps use a transactional email provider.",
        ],
        r'''
        import email
        import smtplib
        from email import policy
        from email.message import EmailMessage
        from email.utils import formataddr, make_msgid

        from aiosmtpd.controller import Controller      # pip install aiosmtpd jinja2
        from jinja2 import DictLoader, Environment, StrictUndefined, select_autoescape

        TEMPLATES = {
            "order_confirmed.html": (
                "<h1>Thanks, {{ name }}!</h1>"
                "<p>Order <strong>#{{ order_id }}</strong> is confirmed.</p>"
                "<table>{% for item in items %}"
                "<tr><td>{{ item.name }}</td><td>{{ item.qty }} x ₹{{ '%.2f'|format(item.paise / 100) }}</td></tr>"
                "{% endfor %}</table>"
                "<p>Total: ₹{{ '%.2f'|format(total_paise / 100) }}</p>"
            ),
            "order_confirmed.txt": (
                "Thanks, {{ name }}!\n"
                "Order #{{ order_id }} is confirmed.\n"
                "{% for item in items %}- {{ item.name }}: {{ item.qty }} x Rs {{ '%.2f'|format(item.paise / 100) }}\n{% endfor %}"
                "Total: Rs {{ '%.2f'|format(total_paise / 100) }}\n"
            ),
        }
        env = Environment(loader=DictLoader(TEMPLATES), autoescape=select_autoescape(["html"]), undefined=StrictUndefined)


        def build_order_email(to: str, context: dict) -> EmailMessage:
            message = EmailMessage()
            message["From"] = formataddr(("Acme Store", "orders@acme.example"))
            message["To"] = to
            message["Subject"] = f"Order #{context['order_id']} confirmed"
            message["Message-ID"] = make_msgid(domain="acme.example")
            message.set_content(env.get_template("order_confirmed.txt").render(context))
            message.add_alternative(env.get_template("order_confirmed.html").render(context), subtype="html")
            return message


        class Inbox:
            """A local SMTP server's handler that keeps every message it receives."""

            def __init__(self) -> None:
                self.envelopes = []

            async def handle_DATA(self, server, session, envelope):
                self.envelopes.append(envelope)
                return "250 Message accepted"


        inbox = Inbox()
        controller = Controller(inbox, hostname="127.0.0.1", port=2525)
        controller.start()
        try:
            items = [{"name": "Notebook", "qty": 2, "paise": 14950}, {"name": "Pen set", "qty": 1, "paise": 20000}]
            context = {"name": "Asha <script>alert(1)</script>", "order_id": 1042, "items": items,
                       "total_paise": sum(item["qty"] * item["paise"] for item in items)}
            with smtplib.SMTP("127.0.0.1", 2525, timeout=10) as smtp:     # production: port 587 + starttls() + login()
                smtp.send_message(build_order_email("asha@example.com", context))
        finally:
            controller.stop()

        envelope = inbox.envelopes[0]
        assert envelope.rcpt_tos == ["asha@example.com"]
        received = email.message_from_bytes(envelope.content, policy=policy.default)
        assert received["Subject"] == "Order #1042 confirmed"
        html = received.get_body(preferencelist=("html",)).get_content()
        text = received.get_body(preferencelist=("plain",)).get_content()
        assert "&lt;script&gt;" in html and "<script>" not in html          # escaped in the HTML part
        assert "Total: Rs 499.00" in text and "- Notebook: 2 x Rs 149.50" in text

        try:
            env.get_template("order_confirmed.txt").render({"name": "Asha"})  # forgot order_id, items, total
            raise AssertionError("expected an error")
        except Exception as exc:
            print("missing variable caught:", exc)
        print(text)
        ''',
        [
            question("Why should a notification email include a plain-text part as well as HTML?",
                     ["SMTP requires two parts", "Some clients and screen readers prefer text, and spam filters distrust HTML-only mail",
                      "HTML can't contain links", "It halves the message size"], 1,
                     "A `multipart/alternative` message lets every client show the best version it supports."),
            question("What does `smtp.starttls(context=ssl.create_default_context())` do on port 587?",
                     ["Logs in", "Upgrades the connection to TLS and verifies the server's certificate", "Compresses the email", "Sends the message"], 1,
                     "STARTTLS encrypts the connection before you send credentials, and the default context checks the certificate."),
            question("A customer's name contains `<script>`. What keeps it from running in your HTML email?",
                     ["Gmail removes it", "Jinja2 autoescaping turns `<` and `>` into `&lt;` and `&gt;`", "SMTP strips HTML", "Nothing can"], 1,
                     "With autoescaping on, user data is rendered as text instead of markup."),
        ],
    ),
    "int-email-providers": lesson(
        "Production email goes through a transactional provider such as Amazon SES, SendGrid, Postmark, Mailgun or Resend: better deliverability, an HTTP API, delivery and bounce events, and higher limits. Getting mail into the inbox also needs SPF, DKIM and DMARC, an unsubscribe header, and a suppression list fed by bounce and complaint events.",
        [
            section(
                "Send through an HTTP email API",
                "Providers accept email over SMTP or over an HTTPS API. The API is usually faster, returns a message ID you can match to later events, and supports templates, tags and idempotency keys. Wrap each provider in an adapter with the same `send()` method, as in the first lesson, so you can switch providers or fail over between two.\n\n"
                "Amazon SES is cheap at volume and is called with `boto3`; Resend, Postmark and SendGrid have simple JSON APIs. New SES accounts start in a **sandbox** that can only send to verified addresses until you request production access.",
                r'''
                import boto3                        # pip install boto3   (credentials from the environment or an IAM role)
                import httpx

                ses = boto3.client("sesv2", region_name="ap-south-1")
                response = ses.send_email(
                    FromEmailAddress="Acme Store <orders@acme.example>",
                    Destination={"ToAddresses": ["asha@example.com"]},
                    Content={"Simple": {
                        "Subject": {"Data": "Order #1042 confirmed"},
                        "Body": {"Text": {"Data": text}, "Html": {"Data": html}},
                    }},
                    ConfigurationSetName="transactional",     # routes delivery, bounce and complaint events
                )
                print(response["MessageId"])

                # The same email through Resend's HTTP API
                resend = httpx.Client(base_url="https://api.resend.com", timeout=10,
                                      headers={"Authorization": f"Bearer {RESEND_API_KEY}"})
                result = resend.post("/emails", headers={"Idempotency-Key": "order-1042-confirmation"}, json={
                    "from": "Acme Store <orders@acme.example>",
                    "to": ["asha@example.com"],
                    "subject": "Order #1042 confirmed",
                    "html": html,
                    "text": text,
                })
                result.raise_for_status()
                print(result.json()["id"])
                ''',
            ),
            section(
                "Deliverability: SPF, DKIM, DMARC and unsubscribe",
                "Mailbox providers decide whether your mail is genuine and wanted. Set up three DNS records for your sending domain (your provider shows the exact values):\n\n"
                "- **SPF** lists the servers allowed to send for your domain.\n"
                "- **DKIM** adds a cryptographic signature that proves the message wasn't altered and came from your domain.\n"
                "- **DMARC** tells receivers what to do when SPF or DKIM fails (`p=none`, `quarantine` or `reject`) and where to send reports.\n\n"
                "Since 2024, Gmail and Yahoo require bulk senders (about 5,000+ messages a day to Gmail) to have all three, to support **one-click unsubscribe** (the `List-Unsubscribe` and `List-Unsubscribe-Post` headers from RFC 8058) on marketing mail, and to keep spam complaints under 0.3%. Send marketing from a separate subdomain or stream (for example `news.acme.example`), so a bad campaign can't hurt password-reset delivery.",
                r'''
                acme.example.                TXT    "v=spf1 include:mail.provider.example ~all"
                s1._domainkey.acme.example.  CNAME  s1.dkim.provider.example.
                _dmarc.acme.example.         TXT    "v=DMARC1; p=quarantine; rua=mailto:dmarc-reports@acme.example"

                # Headers on every marketing email:
                List-Unsubscribe: <https://acme.example/unsubscribe?token=...>, <mailto:unsubscribe@acme.example>
                List-Unsubscribe-Post: List-Unsubscribe=One-Click
                ''',
                "text",
            ),
            section(
                "Bounces, complaints and the suppression list",
                "Providers report what happened to each message: delivered, bounced, marked as spam. SES publishes these events through a configuration set to SNS or EventBridge; Resend, Postmark and SendGrid send webhooks. Verify each webhook's signature, translate the provider's format into your own event, and act on it:\n\n"
                "- **Hard bounce** (the address doesn't exist): never email it again.\n"
                "- **Soft bounce** (mailbox full, server busy): the provider retries; suppress after repeated failures.\n"
                "- **Complaint** (marked as spam): stop all non-essential email to that person immediately.\n\n"
                "Check the suppression list before every send. Repeatedly mailing dead or complaining addresses ruins your sender reputation, and providers suspend accounts with high bounce or complaint rates.",
                r'''
                SUPPRESSED: dict[str, str] = {}        # in production: a table with a unique email column


                def handle_email_event(event: dict) -> None:
                    """`event` is already verified and translated from the provider's own format."""
                    address = event["email"].lower()
                    if event["type"] == "bounce" and event["permanent"]:
                        SUPPRESSED[address] = "hard bounce"
                    elif event["type"] == "complaint":
                        SUPPRESSED[address] = "spam complaint"


                def can_email(address: str) -> bool:
                    return address.lower() not in SUPPRESSED
                ''',
            ),
        ],
        [
            "Transactional providers give you an HTTP API, delivery events, higher limits and better reputation than personal SMTP.",
            "Put each provider behind the same `send()` interface, and use idempotency keys where the provider supports them.",
            "Set up SPF, DKIM and DMARC for your sending domain; bulk senders must also support one-click unsubscribe.",
            "Separate marketing from transactional mail, so a bad campaign can't hurt password resets.",
            "Suppress hard-bounced and complaining addresses, and check the list before every send.",
        ],
        r'''
        import base64
        import hashlib
        import hmac
        import json
        from dataclasses import dataclass, field
        from typing import Protocol

        import httpx

        UNSUBSCRIBE_SECRET = b"test-only-unsubscribe-secret"


        class EmailSender(Protocol):
            def send(self, *, to: str, subject: str, html: str, text: str,
                     headers: dict[str, str], idempotency_key: str) -> str: ...


        class ResendSender:
            def __init__(self, api_key: str, sender: str, transport=None):
                self.sender = sender
                self.http = httpx.Client(base_url="https://api.resend.com", timeout=10, transport=transport,
                                         headers={"Authorization": f"Bearer {api_key}"})

            def send(self, *, to, subject, html, text, headers, idempotency_key) -> str:
                response = self.http.post("/emails", headers={"Idempotency-Key": idempotency_key}, json={
                    "from": self.sender, "to": [to], "subject": subject, "html": html, "text": text, "headers": headers,
                })
                response.raise_for_status()
                return response.json()["id"]


        def unsubscribe_token(address: str) -> str:
            address = address.lower()
            mac = hmac.new(UNSUBSCRIBE_SECRET, address.encode(), hashlib.sha256).hexdigest()[:32]
            return base64.urlsafe_b64encode(address.encode()).decode().rstrip("=") + "." + mac


        def read_unsubscribe_token(token: str) -> str | None:
            encoded, _, mac = token.partition(".")
            try:
                address = base64.urlsafe_b64decode(encoded + "=" * (-len(encoded) % 4)).decode()
            except ValueError:
                return None
            expected = hmac.new(UNSUBSCRIBE_SECRET, address.encode(), hashlib.sha256).hexdigest()[:32]
            return address if hmac.compare_digest(expected, mac) else None


        @dataclass
        class Mailer:
            sender: EmailSender
            suppressed: dict[str, str] = field(default_factory=dict)

            def send_marketing(self, to: str, campaign: str, subject: str, html: str, text: str) -> str | None:
                if to.lower() in self.suppressed:
                    return None                                      # never mail suppressed addresses
                url = f"https://acme.example/unsubscribe?token={unsubscribe_token(to)}"
                headers = {"List-Unsubscribe": f"<{url}>, <mailto:unsubscribe@acme.example>",
                           "List-Unsubscribe-Post": "List-Unsubscribe=One-Click"}
                return self.sender.send(to=to, subject=subject, html=html, text=text, headers=headers,
                                        idempotency_key=f"{campaign}:{to.lower()}")   # a resend can't duplicate it

            def handle_event(self, event: dict) -> None:
                address = event["email"].lower()
                if event["type"] == "bounce" and event["permanent"]:
                    self.suppressed[address] = "hard bounce"
                elif event["type"] == "complaint":
                    self.suppressed[address] = "spam complaint"

            def unsubscribe(self, token: str) -> bool:                # POST /unsubscribe from the one-click header
                address = read_unsubscribe_token(token)
                if address is None:
                    return False
                self.suppressed[address] = "unsubscribed"
                return True


        requests_seen = []


        def fake_resend(request: httpx.Request) -> httpx.Response:
            requests_seen.append(request)
            return httpx.Response(200, json={"id": f"email_{len(requests_seen)}"})


        mailer = Mailer(ResendSender("re_test_key", "Acme <news@news.acme.example>", httpx.MockTransport(fake_resend)))
        assert mailer.send_marketing("Asha@Example.com", "dec-sale", "Sale!", "<p>20% off</p>", "20% off") == "email_1"
        sent = requests_seen[0]
        payload = json.loads(sent.content)
        assert sent.headers["Idempotency-Key"] == "dec-sale:asha@example.com"
        assert payload["headers"]["List-Unsubscribe-Post"] == "List-Unsubscribe=One-Click"

        token = payload["headers"]["List-Unsubscribe"].split("token=")[1].split(">")[0]
        assert read_unsubscribe_token(token) == "asha@example.com"
        assert read_unsubscribe_token(token[:-1] + ("0" if token[-1] != "0" else "1")) is None   # tampered
        assert mailer.unsubscribe(token)
        assert mailer.send_marketing("asha@example.com", "jan-sale", "Sale!", "<p>Hi</p>", "Hi") is None

        mailer.handle_event({"type": "bounce", "permanent": True, "email": "gone@example.com"})
        mailer.handle_event({"type": "bounce", "permanent": False, "email": "full@example.com"})
        mailer.handle_event({"type": "complaint", "email": "angry@example.com"})
        assert mailer.suppressed == {"asha@example.com": "unsubscribed", "gone@example.com": "hard bounce",
                                     "angry@example.com": "spam complaint"}
        assert mailer.send_marketing("full@example.com", "jan-sale", "Sale!", "<p>Hi</p>", "Hi") == "email_2"
        print("suppression list:", mailer.suppressed)
        ''',
        [
            question("Which DNS record proves that an email was signed by your domain and not altered in transit?",
                     ["SPF", "DKIM", "MX", "CNAME"], 1,
                     "DKIM adds a signature that receivers verify with a public key published in your DNS."),
            question("An address hard-bounced yesterday. What should happen to tomorrow's newsletter for that address?",
                     ["Send it twice to be sure", "Skip it: the address is on the suppression list", "Send it from another domain", "Retry every hour"], 1,
                     "The address doesn't exist. Mailing it again only harms your sender reputation."),
            question("Why send marketing email from a separate subdomain or stream?",
                     ["It's cheaper", "So complaints about campaigns don't hurt the reputation of password resets and receipts",
                      "Gmail requires two domains", "Subdomains skip spam filters"], 1,
                     "Reputation is tracked per domain and stream; isolating marketing protects critical transactional email."),
        ],
    ),
    "int-sms": lesson(
        "SMS reaches every phone without an app, which makes it the fallback channel for OTPs and urgent alerts. Store numbers in E.164 format, send through a provider such as Twilio, track delivery from signed status callbacks, and respect cost, message length, opt-outs and country rules such as India's DLT registration.",
        [
            section(
                "Store phone numbers in E.164",
                "**E.164** is the international format: `+`, the country code, then the national number, with no spaces and at most 15 digits, for example `+919876543210` or `+14155550100`. People type numbers in many ways (`098765 43210`, `+91-98765-43210`, `(415) 555-0100`), so parse and normalise them once, at the edge, and store only E.164 in a column with a unique index.\n\n"
                "Use `phonenumbers`, the Python port of Google's libphonenumber. It knows every country's numbering plan: give it a default region for numbers typed without a country code, check that the number is valid, and check its type, because landlines can't receive SMS or WhatsApp. WhatsApp's API takes the same digits without the `+`.",
                r'''
                # pip install phonenumbers
                import phonenumbers
                from phonenumbers import NumberParseException, PhoneNumberFormat, PhoneNumberType


                def to_e164(raw: str, default_region: str = "IN") -> str:
                    try:
                        number = phonenumbers.parse(raw, default_region)   # region is used only without a +country code
                    except NumberParseException as exc:
                        raise ValueError(f"not a phone number: {raw!r}") from exc
                    if not phonenumbers.is_valid_number(number):
                        raise ValueError(f"invalid number: {raw!r}")
                    return phonenumbers.format_number(number, PhoneNumberFormat.E164)


                print(to_e164("098765 43210"))                    # +919876543210
                print(to_e164("+1 (415) 555-0100"))               # +14155550100

                number = phonenumbers.parse("+919876543210")
                print(phonenumbers.number_type(number) == PhoneNumberType.MOBILE)         # True
                print(phonenumbers.format_number(number, PhoneNumberFormat.INTERNATIONAL))  # +91 98765 43210
                ''',
            ),
            section(
                "Send an SMS with Twilio",
                "Twilio, Vonage, Plivo, Amazon SNS, and in India MSG91, Gupshup, Kaleyra and Exotel all work the same way: authenticate, give a sender, a recipient and the text, and get back a message ID. With Twilio, the sender is a number you rent, an alphanumeric sender ID where the country allows it, or a **Messaging Service** (a pool of senders that also handles opt-outs).\n\n"
                "The API answers immediately with status `queued`; delivery happens later and is reported to your `status_callback` URL. Use the SDK, or call the REST API directly. It's a form-encoded POST with HTTP Basic auth, which is easy to wrap in your own adapter.",
                r'''
                # pip install twilio
                from twilio.rest import Client

                client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
                message = client.messages.create(
                    to="+919876543210",
                    from_="+14155550100",                      # or messaging_service_sid="MG..."
                    body="Your Acme order #1042 has shipped. Track it: https://acme.example/t/1042",
                    status_callback="https://api.acme.example/webhooks/twilio/status",
                )
                print(message.sid, message.status)             # SM...  queued

                # The same call with httpx: form fields and HTTP Basic auth
                import httpx

                response = httpx.post(
                    f"https://api.twilio.com/2010-04-01/Accounts/{TWILIO_ACCOUNT_SID}/Messages.json",
                    auth=(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN),
                    data={"To": "+919876543210", "From": "+14155550100", "Body": "Your Acme order #1042 has shipped.",
                          "StatusCallback": "https://api.acme.example/webhooks/twilio/status"},
                    timeout=10,
                )
                response.raise_for_status()
                print(response.json()["sid"])
                ''',
            ),
            section(
                "Length, cost, opt-outs and country rules",
                "SMS is billed per **segment**. With the GSM-7 alphabet (basic Latin letters, digits and common symbols) one segment holds 160 characters, or 153 each when a message is split. A single character outside GSM-7, such as an emoji, `₹`, curly quotes or Hindi text, switches the whole message to UCS-2: 70 characters, or 67 per part. A friendly emoji can triple the cost, so keep transactional SMS short and plain.\n\n"
                "Countries regulate business SMS:\n\n"
                "- **India**: TRAI's DLT rules require you to register your business (Principal Entity ID), your sender ID (header) and every message template, with its variables, on a DLT platform. Unregistered messages are blocked, and promotional SMS may only be sent during daytime hours. Indian providers handle the registration paperwork.\n"
                "- **United States**: messages from ordinary local numbers need A2P 10DLC brand and campaign registration; toll-free numbers need verification.\n"
                "- **Everywhere**: honour **STOP**. Twilio blocks further messages to a number that replied STOP to your sender, and marketing always needs prior consent.",
            ),
            section(
                "Status callbacks, replies and signature checks",
                "Twilio POSTs form-encoded updates to your status callback as the message moves through `queued`, `sent`, `delivered`, `undelivered` or `failed`, with an `ErrorCode` on failure (for example 30003 unreachable handset, 30006 landline or unreachable carrier, 30007 filtered by the carrier). Messages *to* your number are POSTed to the number's incoming webhook, and you can reply with TwiML XML.\n\n"
                "Verify `X-Twilio-Signature` on both. It is an HMAC of the **exact public URL** Twilio called plus the sorted form fields, so behind a proxy or load balancer, rebuild the public `https://` URL instead of using the internal one.",
                r'''
                from fastapi import FastAPI, HTTPException, Request, Response
                from twilio.request_validator import RequestValidator
                from twilio.twiml.messaging_response import MessagingResponse

                app = FastAPI()
                validator = RequestValidator(TWILIO_AUTH_TOKEN)
                PUBLIC_BASE = "https://api.acme.example"            # the URL Twilio calls, not the internal one


                async def verified_form(request: Request) -> dict:
                    form = dict(await request.form())               # needs: pip install python-multipart
                    url = PUBLIC_BASE + request.url.path
                    if not validator.validate(url, form, request.headers.get("X-Twilio-Signature", "")):
                        raise HTTPException(status_code=403, detail="invalid Twilio signature")
                    return form


                @app.post("/webhooks/twilio/status")
                async def sms_status(request: Request) -> Response:
                    form = await verified_form(request)
                    record_status(form["MessageSid"], form["MessageStatus"], form.get("ErrorCode"))
                    return Response(status_code=204)


                @app.post("/webhooks/twilio/inbound")
                async def sms_inbound(request: Request) -> Response:
                    form = await verified_form(request)
                    reply = MessagingResponse()
                    if form["Body"].strip().upper() == "STATUS":
                        reply.message(latest_order_status(form["From"]))
                    return Response(content=str(reply), media_type="application/xml")
                ''',
            ),
        ],
        [
            "Normalise every phone number to E.164 with `phonenumbers` and store it in a unique column.",
            "Check that a number is valid and can receive SMS (not a landline) before sending.",
            "SMS providers queue messages; the final delivery status arrives later at your status callback.",
            "One non-GSM-7 character (an emoji, `₹`) cuts a segment from 160 to 70 characters and raises the cost.",
            "Follow country rules (DLT registration in India, 10DLC in the US), honour STOP and verify `X-Twilio-Signature`.",
        ],
        r'''
        import httpx                                    # pip install httpx phonenumbers twilio fastapi python-multipart
        import phonenumbers
        from fastapi import FastAPI, HTTPException, Request, Response
        from fastapi.testclient import TestClient
        from phonenumbers import NumberParseException, PhoneNumberFormat, PhoneNumberType
        from twilio.request_validator import RequestValidator

        ACCOUNT_SID, AUTH_TOKEN = "AC" + "0" * 32, "test-auth-token"
        PUBLIC_BASE = "https://api.acme.example"


        def to_e164(raw: str, default_region: str = "IN") -> str:
            try:
                number = phonenumbers.parse(raw, default_region)
            except NumberParseException as exc:
                raise ValueError(f"not a phone number: {raw!r}") from exc
            if not phonenumbers.is_valid_number(number):
                raise ValueError(f"invalid number: {raw!r}")
            if phonenumbers.number_type(number) == PhoneNumberType.FIXED_LINE:
                raise ValueError(f"landline numbers can't receive SMS: {raw!r}")
            return phonenumbers.format_number(number, PhoneNumberFormat.E164)


        class TwilioSms:
            def __init__(self, account_sid: str, auth_token: str, sender: str, transport=None):
                self.sender = sender
                self.http = httpx.Client(base_url=f"https://api.twilio.com/2010-04-01/Accounts/{account_sid}",
                                         auth=(account_sid, auth_token), timeout=10, transport=transport)

            def send(self, to: str, text: str) -> str:
                response = self.http.post("/Messages.json", data={
                    "To": to, "From": self.sender, "Body": text,
                    "StatusCallback": f"{PUBLIC_BASE}/webhooks/twilio/status",
                })
                response.raise_for_status()
                return response.json()["sid"]


        # Statuses only move forward; a late "sent" must not overwrite "delivered".
        RANK = {"queued": 0, "sending": 1, "sent": 2, "delivered": 3, "undelivered": 3, "failed": 3}
        messages: dict[str, dict] = {}
        app = FastAPI()
        validator = RequestValidator(AUTH_TOKEN)


        @app.post("/webhooks/twilio/status")
        async def sms_status(request: Request) -> Response:
            form = dict(await request.form())
            if not validator.validate(PUBLIC_BASE + request.url.path, form, request.headers.get("X-Twilio-Signature", "")):
                raise HTTPException(403, "invalid Twilio signature")
            message = messages.get(form["MessageSid"])
            if message and RANK[form["MessageStatus"]] > RANK[message["status"]]:
                message["status"] = form["MessageStatus"]
                message["error_code"] = form.get("ErrorCode")
            return Response(status_code=204)


        # Normalising numbers
        assert to_e164("098765 43210") == to_e164("+91-98765-43210") == "+919876543210"
        assert to_e164("(415) 555-0100", "US") == "+14155550100"
        for bad in ["12345", "hello", "022 2657 0000"]:                     # too short, not a number, a landline
            try:
                to_e164(bad)
                raise AssertionError(f"accepted {bad}")
            except ValueError as exc:
                print("rejected:", exc)

        # Sending through a fake Twilio API
        def fake_twilio(request: httpx.Request) -> httpx.Response:
            assert request.headers["Authorization"].startswith("Basic ")
            fields = dict(httpx.QueryParams(request.content.decode()))
            assert fields["To"] == "+919876543210" and fields["Body"].startswith("Your order")
            return httpx.Response(201, json={"sid": "SM" + "a" * 32, "status": "queued"})

        sms = TwilioSms(ACCOUNT_SID, AUTH_TOKEN, "+14155550100", httpx.MockTransport(fake_twilio))
        sid = sms.send(to_e164("98765 43210"), "Your order #1042 has shipped.")
        messages[sid] = {"status": "queued", "error_code": None}

        # Signed status callbacks, in the wrong order
        client = TestClient(app)


        def callback(fields: dict, signature: str | None = None):
            url = PUBLIC_BASE + "/webhooks/twilio/status"
            signature = signature or validator.compute_signature(url, fields)
            return client.post("/webhooks/twilio/status", data=fields, headers={"X-Twilio-Signature": signature})


        assert callback({"MessageSid": sid, "MessageStatus": "delivered"}).status_code == 204
        assert callback({"MessageSid": sid, "MessageStatus": "sent"}).status_code == 204       # arrived late
        assert messages[sid]["status"] == "delivered"
        assert callback({"MessageSid": sid, "MessageStatus": "failed"}, signature="forged").status_code == 403
        print(sid, messages[sid])
        ''',
        [
            question("Which is the E.164 form of the Indian mobile number 098765 43210?",
                     ["098765 43210", "+91 98765 43210", "+919876543210", "919876543210"], 2,
                     "E.164 is `+`, country code and national number with no spaces or trunk prefix (the leading 0)."),
            question("A 100-character order update includes one emoji. Roughly how is it billed compared with the plain version?",
                     ["The same: one segment", "Two segments, because the emoji forces UCS-2 with 70 characters per segment (67 when split)",
                      "It can't be sent", "Half price"], 1,
                     "One non-GSM-7 character switches the whole message to UCS-2, so 100 characters need two segments."),
            question("Your app runs behind a load balancer, and every Twilio signature check fails. What's the likely cause?",
                     ["The auth token expired", "You validate against the internal URL (http://10.0.0.5/...) instead of the public URL Twilio called",
                      "Twilio doesn't sign status callbacks", "Form fields must be JSON"], 1,
                     "The signature covers the exact public URL. Rebuild it (scheme, host and path) before validating."),
        ],
    ),
    "int-whatsapp-templates": lesson(
        "WhatsApp is the main messaging app in India, Brazil and much of the world, and the WhatsApp Business Platform lets your server message customers. Messages your business starts must use templates that Meta has approved; free-form messages are allowed only within 24 hours of the customer's last message. The Cloud API sends both with one HTTP call.",
        [
            section(
                "Set up the WhatsApp Cloud API",
                "The Cloud API is hosted by Meta and free to set up:\n\n"
                "1. Create an app at developers.facebook.com (type Business) and add the WhatsApp product.\n"
                "2. Meta gives you a test business number and a temporary access token (valid for 24 hours). Add up to five recipient numbers, such as your own, and confirm each with the code WhatsApp sends.\n"
                "3. Copy the **Phone number ID** (the sender) and the **WhatsApp Business Account ID** (which owns your templates).\n"
                "4. Send the pre-approved `hello_world` template to your own number, as below.\n"
                "5. For production, verify your business, register your real number, and create a **system user** token with the `whatsapp_business_messaging` and `whatsapp_business_management` permissions. It doesn't expire after a day.\n\n"
                "Business Solution Providers such as Twilio, Gupshup, 360dialog, Interakt and WATI resell the same platform with dashboards and support. Avoid unofficial libraries that automate WhatsApp Web: they break WhatsApp's terms and get numbers banned. Meta releases a new Graph API version every few months, so use the current version from its changelog in place of `v23.0`.",
                r'''
                curl -X POST "https://graph.facebook.com/v23.0/$WHATSAPP_PHONE_NUMBER_ID/messages" \
                  -H "Authorization: Bearer $WHATSAPP_TOKEN" \
                  -H "Content-Type: application/json" \
                  -d '{
                        "messaging_product": "whatsapp",
                        "to": "919876543210",
                        "type": "template",
                        "template": { "name": "hello_world", "language": { "code": "en_US" } }
                      }'
                ''',
                "shell",
            ),
            section(
                "Templates and the 24-hour window",
                "Customers must opt in before you message them. Then two rules decide what you can send:\n\n"
                "- **Business-initiated messages use templates.** A template is fixed text with placeholders (`{{1}}`, `{{2}}`), optionally with a header, footer and buttons, that Meta reviews before you can use it (usually within minutes to hours). It belongs to a category: **Utility** (order and account updates), **Authentication** (one-time passcodes, with a copy-code button) or **Marketing** (offers, which customers can turn off).\n"
                "- **The customer service window.** When a customer messages you, a 24-hour window opens. Within it you can send free-form text, images, documents and interactive buttons. After it closes, only templates get through.\n\n"
                "Meta charges per delivered template message, with prices by category and country. Replies inside the window are free. Prices and rules change, so check Meta's pricing page. If many people block or report your messages, Meta lowers the template's quality rating, can pause it, and can lower your daily messaging limit.",
                r'''
                {
                  "name": "order_shipped",
                  "language": "en",
                  "category": "UTILITY",
                  "components": [
                    { "type": "HEADER", "format": "TEXT", "text": "Order shipped" },
                    { "type": "BODY",
                      "text": "Hi {{1}}, your order #{{2}} has shipped and should arrive by {{3}}.",
                      "example": { "body_text": [["Asha", "1042", "12 Jan"]] } },
                    { "type": "FOOTER", "text": "Acme Store" },
                    { "type": "BUTTONS", "buttons": [
                      { "type": "URL", "text": "Track order",
                        "url": "https://acme.example/track/{{1}}", "example": ["https://acme.example/track/1042"] }
                    ] }
                  ]
                }
                ''',
                "json",
            ),
            section(
                "Send templates and text from Python",
                "Wrap the API in a small client. A successful send returns a WhatsApp message ID (`wamid...`); store it, because status webhooks refer to it. Errors come back in two ways:\n\n"
                "- **Immediately**, in the HTTP response's `error` object: `190` (expired or invalid token), `100` (invalid parameter), `132001` (template doesn't exist in that language), `131030` (recipient not on the test number's allowed list), `130429` (rate limit hit).\n"
                "- **Later**, as a `failed` status in the webhook: `131047` (the 24-hour window has closed, so re-engage with a template) and `131026` (undeliverable, for example the number isn't on WhatsApp).",
                r'''
                import httpx


                class WhatsAppError(Exception):
                    def __init__(self, code: int, message: str):
                        super().__init__(f"WhatsApp error {code}: {message}")
                        self.code = code


                class WhatsAppClient:
                    def __init__(self, token: str, phone_number_id: str, version: str = "v23.0", transport=None):
                        self.http = httpx.Client(base_url=f"https://graph.facebook.com/{version}/{phone_number_id}",
                                                 headers={"Authorization": f"Bearer {token}"}, timeout=10, transport=transport)

                    def _send(self, to: str, payload: dict) -> str:
                        body = {"messaging_product": "whatsapp", "recipient_type": "individual", "to": to.lstrip("+"), **payload}
                        response = self.http.post("/messages", json=body)
                        data = response.json()
                        if response.is_error:
                            error = data.get("error", {})
                            raise WhatsAppError(error.get("code", response.status_code), error.get("message", response.text))
                        return data["messages"][0]["id"]              # "wamid...": matches later status webhooks

                    def send_template(self, to: str, name: str, language: str = "en",
                                      body_params: list[str] = (), url_button_param: str | None = None) -> str:
                        components = []
                        if body_params:
                            components.append({"type": "body",
                                               "parameters": [{"type": "text", "text": str(value)} for value in body_params]})
                        if url_button_param is not None:
                            components.append({"type": "button", "sub_type": "url", "index": "0",
                                               "parameters": [{"type": "text", "text": str(url_button_param)}]})
                        return self._send(to, {"type": "template", "template": {
                            "name": name, "language": {"code": language}, "components": components}})

                    def send_text(self, to: str, body: str) -> str:
                        return self._send(to, {"type": "text", "text": {"preview_url": False, "body": body}})


                wa = WhatsAppClient(WHATSAPP_TOKEN, WHATSAPP_PHONE_NUMBER_ID)
                wamid = wa.send_template("+919876543210", "order_shipped", "en", ["Asha", "1042", "12 Jan"], url_button_param="1042")
                ''',
            ),
        ],
        [
            "The Cloud API needs a Meta app, a phone number ID, an access token and customers who opted in.",
            "Messages you start must use a Meta-approved template (Utility, Authentication or Marketing).",
            "Free-form messages are allowed only within 24 hours of the customer's last message.",
            "Store the returned `wamid`, because delivery and read statuses arrive later by webhook and refer to it.",
            "Some errors return immediately (bad token, unknown template); others arrive as `failed` statuses (131047: window closed).",
        ],
        r'''
        import json
        from datetime import datetime, timedelta, timezone

        import httpx

        WINDOW = timedelta(hours=24)


        class WhatsAppError(Exception):
            def __init__(self, code: int, message: str):
                super().__init__(f"WhatsApp error {code}: {message}")
                self.code = code


        class WhatsAppClient:
            def __init__(self, token: str, phone_number_id: str, version: str = "v23.0", transport=None):
                self.http = httpx.Client(base_url=f"https://graph.facebook.com/{version}/{phone_number_id}",
                                         headers={"Authorization": f"Bearer {token}"}, timeout=10, transport=transport)

            def _send(self, to: str, payload: dict) -> str:
                body = {"messaging_product": "whatsapp", "recipient_type": "individual", "to": to.lstrip("+"), **payload}
                response = self.http.post("/messages", json=body)
                data = response.json()
                if response.is_error:
                    error = data.get("error", {})
                    raise WhatsAppError(error.get("code", response.status_code), error.get("message", response.text))
                return data["messages"][0]["id"]

            def send_template(self, to, name, language="en", body_params=(), url_button_param=None) -> str:
                components = []
                if body_params:
                    components.append({"type": "body", "parameters": [{"type": "text", "text": str(v)} for v in body_params]})
                if url_button_param is not None:
                    components.append({"type": "button", "sub_type": "url", "index": "0",
                                       "parameters": [{"type": "text", "text": str(url_button_param)}]})
                return self._send(to, {"type": "template", "template": {
                    "name": name, "language": {"code": language}, "components": components}})

            def send_text(self, to: str, body: str) -> str:
                return self._send(to, {"type": "text", "text": {"preview_url": False, "body": body}})


        class OrderUpdates:
            """Free-form text inside the 24-hour window; the approved template outside it."""

            def __init__(self, client: WhatsAppClient):
                self.client = client
                self.last_inbound: dict[str, datetime] = {}     # filled from incoming-message webhooks

            def shipped(self, phone: str, name: str, order_id: int, eta: str, now: datetime) -> str:
                last = self.last_inbound.get(phone)
                if last and now - last < WINDOW:
                    return self.client.send_text(phone, f"Good news {name}! Order #{order_id} has shipped and should arrive by {eta}.")
                return self.client.send_template(phone, "order_shipped", "en", [name, order_id, eta], url_button_param=order_id)


        sent: list[dict] = []


        def fake_graph_api(request: httpx.Request) -> httpx.Response:
            assert request.url.path == "/v23.0/1234567890/messages"
            assert request.headers["Authorization"] == "Bearer test-token"
            body = json.loads(request.content)
            if body.get("template", {}).get("name") == "no_such_template":
                return httpx.Response(404, json={"error": {"message": "Template name does not exist in the translation",
                                                           "type": "OAuthException", "code": 132001}})
            sent.append(body)
            return httpx.Response(200, json={"messaging_product": "whatsapp",
                                             "contacts": [{"input": body["to"], "wa_id": body["to"]}],
                                             "messages": [{"id": f"wamid.TEST{len(sent)}"}]})


        client = WhatsAppClient("test-token", "1234567890", transport=httpx.MockTransport(fake_graph_api))
        updates = OrderUpdates(client)
        now = datetime(2026, 1, 10, 12, 0, tzinfo=timezone.utc)

        assert updates.shipped("+919876543210", "Asha", 1042, "12 Jan", now) == "wamid.TEST1"   # no window: template
        template = sent[0]["template"]
        assert sent[0]["to"] == "919876543210" and template["name"] == "order_shipped"
        assert [p["text"] for p in template["components"][0]["parameters"]] == ["Asha", "1042", "12 Jan"]
        assert template["components"][1] == {"type": "button", "sub_type": "url", "index": "0",
                                             "parameters": [{"type": "text", "text": "1042"}]}

        updates.last_inbound["+919876543210"] = now - timedelta(hours=3)                       # customer wrote earlier
        updates.shipped("+919876543210", "Asha", 1043, "14 Jan", now)
        assert sent[1]["type"] == "text" and "#1043" in sent[1]["text"]["body"]

        updates.last_inbound["+919876543210"] = now - timedelta(hours=25)                      # window closed again
        updates.shipped("+919876543210", "Asha", 1044, "15 Jan", now)
        assert sent[2]["type"] == "template"

        try:
            client.send_template("+919876543210", "no_such_template")
            raise AssertionError("expected WhatsAppError")
        except WhatsAppError as exc:
            assert exc.code == 132001
            print(exc)
        print("sent:", [message["type"] for message in sent])
        ''',
        [
            question("A customer last messaged your business three days ago. How can you tell them their order shipped?",
                     ["Send a free-form text", "Send an approved template message, such as a Utility template", "Call the Graph API with a marketing flag", "You can't contact them"], 1,
                     "Outside the 24-hour window only approved templates are delivered."),
            question("What does the Cloud API return when a message is accepted?",
                     ["The delivered status", "A WhatsApp message ID (wamid) to match against later status webhooks", "The customer's profile picture", "Nothing"], 1,
                     "Acceptance isn't delivery. Statuses (sent, delivered, read, failed) arrive later by webhook, keyed by the wamid."),
            question("Which template category suits a one-time passcode with a copy-code button?",
                     ["Marketing", "Utility", "Authentication", "Service"], 2,
                     "Authentication templates are designed for OTPs and support copy-code and one-tap buttons."),
        ],
    ),
    "int-whatsapp-chat": lesson(
        "To chat with customers, Meta calls your webhook for every incoming message and every status change (sent, delivered, read, failed). Answer the subscription handshake, verify the `X-Hub-Signature-256` header, parse the nested payload, and reply inside the 24-hour window with text, buttons or lists.",
        [
            section(
                "Subscribe: the verification handshake",
                "In your app's WhatsApp configuration, enter a callback URL and a **verify token** (any secret string you choose), then subscribe to the `messages` field. Meta first checks that the URL is yours with a GET request carrying `hub.mode=subscribe`, your `hub.verify_token` and a random `hub.challenge`. If the token matches, respond with the challenge as plain text; otherwise return 403.",
                r'''
                import hmac

                from fastapi import FastAPI, HTTPException, Query
                from fastapi.responses import PlainTextResponse

                app = FastAPI()


                @app.get("/webhooks/whatsapp", response_class=PlainTextResponse)
                def verify_subscription(
                    mode: str = Query(alias="hub.mode"),
                    token: str = Query(alias="hub.verify_token"),
                    challenge: str = Query(alias="hub.challenge"),
                ) -> str:
                    if mode == "subscribe" and hmac.compare_digest(token, WHATSAPP_VERIFY_TOKEN):
                        return challenge                        # echo it back, as plain text
                    raise HTTPException(status_code=403, detail="verification failed")
                ''',
            ),
            section(
                "Receive messages and statuses",
                "Every event arrives as a POST with the same nesting: `entry[] → changes[] → value`. Inside `value`, `messages` holds what customers sent (text, button and list replies, images, documents, locations), `contacts` holds their profile name and WhatsApp ID, and `statuses` reports your outgoing messages as `sent`, `delivered`, `read` or `failed` (with an `errors` list).\n\n"
                "Verify `X-Hub-Signature-256` (`sha256=` plus the hex HMAC-SHA256 of the raw body, keyed with your **app secret**) before trusting anything. Respond with 200 quickly: Meta retries failed deliveries for days, so also deduplicate on the message `id`. Media arrives as an ID. Fetch `GET /{media-id}` with your token to get a short-lived URL, then download it with the same `Authorization` header.",
                r'''
                {
                  "object": "whatsapp_business_account",
                  "entry": [{
                    "id": "WHATSAPP_BUSINESS_ACCOUNT_ID",
                    "changes": [{
                      "field": "messages",
                      "value": {
                        "messaging_product": "whatsapp",
                        "metadata": { "display_phone_number": "15550001111", "phone_number_id": "1234567890" },
                        "contacts": [{ "profile": { "name": "Asha" }, "wa_id": "919876543210" }],
                        "messages": [{
                          "from": "919876543210", "id": "wamid.HBgM...", "timestamp": "1767960000",
                          "type": "interactive",
                          "interactive": { "type": "button_reply", "button_reply": { "id": "track", "title": "Track order" } }
                        }]
                      }
                    }]
                  }]
                }
                ''',
                "json",
            ),
            section(
                "Reply with text, buttons and lists",
                "Inside the window you can reply freely. **Reply buttons** offer up to three choices (titles up to 20 characters), and **list messages** offer up to ten rows in sections. The customer's tap comes back as a `button_reply` or `list_reply` with the `id` you chose, so you never parse free text for menu choices. Marking a message as read shows blue ticks, which reassures customers that someone is handling their request.\n\n"
                "Keep the bot a small state machine keyed by the customer's WhatsApp ID, always offer a way to reach a person, and store the conversation so a support agent can take over with context.",
                r'''
                def reply_buttons(to: str, text: str, buttons: list[tuple[str, str]]) -> dict:
                    return {"messaging_product": "whatsapp", "to": to, "type": "interactive", "interactive": {
                        "type": "button",
                        "body": {"text": text},
                        "action": {"buttons": [{"type": "reply", "reply": {"id": id_, "title": title}} for id_, title in buttons]},
                    }}


                def reply_list(to: str, text: str, label: str, rows: list[tuple[str, str, str]]) -> dict:
                    return {"messaging_product": "whatsapp", "to": to, "type": "interactive", "interactive": {
                        "type": "list",
                        "body": {"text": text},
                        "action": {"button": label, "sections": [{
                            "title": "Your orders",
                            "rows": [{"id": id_, "title": title, "description": description} for id_, title, description in rows],
                        }]},
                    }}


                def mark_read(message_id: str) -> dict:
                    return {"messaging_product": "whatsapp", "status": "read", "message_id": message_id}


                # POST each payload to https://graph.facebook.com/v23.0/{PHONE_NUMBER_ID}/messages
                menu = reply_buttons("919876543210", "Hi Asha! How can we help?", [("track", "Track order"), ("agent", "Talk to us")])
                ''',
            ),
        ],
        [
            "Answer Meta's GET handshake by echoing `hub.challenge` when `hub.verify_token` matches.",
            "Verify `X-Hub-Signature-256` with your app secret over the raw body before processing any POST.",
            "Payloads nest as `entry → changes → value`, with `messages`, `contacts` and `statuses` inside.",
            "Deduplicate on message IDs and answer quickly, because Meta retries deliveries.",
            "Use reply buttons and lists for choices; keep a state machine per customer and offer a human handoff.",
        ],
        r'''
        import hashlib
        import hmac
        import json

        from fastapi import FastAPI, HTTPException, Query, Request
        from fastapi.responses import PlainTextResponse
        from fastapi.testclient import TestClient

        VERIFY_TOKEN, APP_SECRET = "my-verify-token", b"test-app-secret"
        ORDERS = {"1042": "out for delivery", "1043": "packed"}

        outbox: list[dict] = []                  # payloads we would POST to the Graph API
        seen_ids: set[str] = set()
        state: dict[str, str] = {}               # wa_id -> what the bot is waiting for
        statuses: dict[str, str] = {}            # wamid of our messages -> latest status
        app = FastAPI()


        def send(payload: dict) -> None:
            outbox.append(payload)


        def text(to: str, body: str) -> dict:
            return {"messaging_product": "whatsapp", "to": to, "type": "text", "text": {"body": body}}


        def menu(to: str) -> dict:
            buttons = [("track", "Track order"), ("agent", "Talk to us")]
            return {"messaging_product": "whatsapp", "to": to, "type": "interactive", "interactive": {
                "type": "button", "body": {"text": "Hi! How can we help?"},
                "action": {"buttons": [{"type": "reply", "reply": {"id": i, "title": t}} for i, t in buttons]}}}


        def handle_message(message: dict) -> None:
            customer = message["from"]
            send({"messaging_product": "whatsapp", "status": "read", "message_id": message["id"]})
            if message["type"] == "interactive":
                choice = message["interactive"]["button_reply"]["id"]
                if choice == "track":
                    state[customer] = "order_number"
                    send(text(customer, "Please send your order number."))
                else:
                    state[customer] = "agent"
                    send(text(customer, "A teammate will reply here shortly."))
            elif message["type"] == "text" and state.get(customer) == "order_number":
                number = message["text"]["body"].strip().lstrip("#")
                status = ORDERS.get(number)
                send(text(customer, f"Order #{number} is {status}." if status else "We couldn't find that order."))
                state.pop(customer)
            elif state.get(customer) != "agent":
                send(menu(customer))


        @app.get("/webhooks/whatsapp", response_class=PlainTextResponse)
        def verify_subscription(mode: str = Query(alias="hub.mode"), token: str = Query(alias="hub.verify_token"),
                                challenge: str = Query(alias="hub.challenge")) -> str:
            if mode == "subscribe" and hmac.compare_digest(token, VERIFY_TOKEN):
                return challenge
            raise HTTPException(403, "verification failed")


        @app.post("/webhooks/whatsapp")
        async def receive(request: Request) -> dict:
            body = await request.body()
            expected = "sha256=" + hmac.new(APP_SECRET, body, hashlib.sha256).hexdigest()
            if not hmac.compare_digest(expected, request.headers.get("X-Hub-Signature-256", "")):
                raise HTTPException(401, "invalid signature")
            for entry in json.loads(body).get("entry", []):
                for change in entry.get("changes", []):
                    value = change.get("value", {})
                    for message in value.get("messages", []):
                        if message["id"] not in seen_ids:          # Meta may deliver the same message again
                            seen_ids.add(message["id"])
                            handle_message(message)
                    for status in value.get("statuses", []):
                        statuses[status["id"]] = status["status"]
            return {"ok": True}


        client = TestClient(app)
        counter = iter(range(1, 100))


        def deliver(value: dict, secret: bytes = APP_SECRET):
            body = json.dumps({"object": "whatsapp_business_account",
                               "entry": [{"id": "WABA", "changes": [{"field": "messages", "value": value}]}]}).encode()
            signature = "sha256=" + hmac.new(secret, body, hashlib.sha256).hexdigest()
            return client.post("/webhooks/whatsapp", content=body,
                               headers={"X-Hub-Signature-256": signature, "Content-Type": "application/json"})


        def incoming(kind: str, content: dict, message_id: str | None = None) -> dict:
            return {"messages": [{"from": "919876543210", "id": message_id or f"wamid.IN{next(counter)}",
                                  "timestamp": "1767960000", "type": kind, kind: content}]}


        handshake = client.get("/webhooks/whatsapp", params={"hub.mode": "subscribe", "hub.verify_token": VERIFY_TOKEN,
                                                              "hub.challenge": "1158201444"})
        assert handshake.status_code == 200 and handshake.text == "1158201444"
        assert client.get("/webhooks/whatsapp", params={"hub.mode": "subscribe", "hub.verify_token": "guess",
                                                         "hub.challenge": "x"}).status_code == 403

        deliver(incoming("text", {"body": "hi"}, "wamid.FIRST"))
        deliver(incoming("text", {"body": "hi"}, "wamid.FIRST"))                       # a retried delivery
        assert outbox[-1]["type"] == "interactive" and len(outbox) == 2                # read receipt + menu, once
        deliver(incoming("interactive", {"type": "button_reply", "button_reply": {"id": "track", "title": "Track order"}}))
        deliver(incoming("text", {"body": "#1042"}))
        assert outbox[-1]["text"]["body"] == "Order #1042 is out for delivery."

        deliver({"statuses": [{"id": "wamid.OUT1", "status": "delivered", "timestamp": "1767960005", "recipient_id": "919876543210"}]})
        assert statuses == {"wamid.OUT1": "delivered"}
        assert deliver(incoming("text", {"body": "hi"}), secret=b"wrong").status_code == 401
        print([item.get("type", item.get("status")) for item in outbox])
        ''',
        [
            question("What must your endpoint return when Meta sends the GET verification request with a matching verify token?",
                     ["`{\"ok\": true}`", "The `hub.challenge` value as plain text", "An empty 204 response", "Your app secret"], 1,
                     "Echoing the challenge proves you control the URL and know the verify token."),
            question("Which secret is used to check `X-Hub-Signature-256` on WhatsApp webhooks?",
                     ["The access token", "The verify token", "The app secret", "The phone number ID"], 2,
                     "Meta signs payloads with your app's secret; the verify token is only for the subscription handshake."),
            question("Why use reply buttons with your own IDs instead of asking customers to type \"1\" or \"track\"?",
                     ["Buttons are cheaper", "The tap returns your exact `id`, so you don't have to parse free text", "Text replies aren't allowed", "Buttons work outside the 24-hour window"], 1,
                     "A `button_reply` carries the ID you defined, which makes the bot's logic reliable."),
        ],
    ),
    "int-otp-service": lesson(
        "One OTP service can deliver codes by SMS, WhatsApp or email. The React course built email OTP sign-in; here you build the multi-channel server side on Redis, with hashed codes that expire, attempt limits, resend cooldowns, rate limits per destination and per IP, and messages formatted so phones can fill in the code automatically.",
        [
            section(
                "Store codes in Redis with an expiry",
                "Redis suits OTPs: keys expire on their own (a TTL), and counters update atomically. Keep one key per purpose and destination, such as `otp:login:+919876543210`, holding the code's hash and an attempt counter, and let it expire after 5 minutes.\n\n"
                "Generate the code with `secrets`, never `random`. Store only an HMAC of the destination and code, keyed with a server-side secret (a \"pepper\"): a database leak then reveals no usable codes, and the six-digit space is too small to protect with a plain hash. Issuing a new code overwrites the old one.",
                r'''
                import hashlib
                import hmac
                import secrets

                import redis                                    # pip install redis

                r = redis.Redis.from_url(REDIS_URL, decode_responses=True)
                PEPPER = OTP_PEPPER.encode()                    # a long random secret from the environment
                TTL_SECONDS = 300


                def code_hash(destination: str, code: str) -> str:
                    return hmac.new(PEPPER, f"{destination}:{code}".encode(), hashlib.sha256).hexdigest()


                def issue_code(purpose: str, destination: str) -> str:
                    code = f"{secrets.randbelow(10**6):06d}"   # 000000-999999, cryptographically random
                    key = f"otp:{purpose}:{destination}"
                    with r.pipeline() as pipe:                  # MULTI/EXEC: both commands or neither
                        pipe.hset(key, mapping={"hash": code_hash(destination, code), "attempts": 0})
                        pipe.expire(key, TTL_SECONDS)
                        pipe.execute()
                    return code
                ''',
            ),
            section(
                "Rate limits and resend cooldowns",
                "Without limits, attackers use your send endpoint to flood a victim's phone, guess codes, or run up your SMS bill (see SMS pumping in the next lesson). Layer the limits:\n\n"
                "- A **cooldown** of about 60 seconds between sends to one destination (`SET key 1 NX EX 60`).\n"
                "- A cap per destination per hour (for example 5) and per client IP per hour (for example 20).\n"
                "- A daily spending alert for the whole service.\n\n"
                "Return `429 Too Many Requests` with a `Retry-After` header, and have the UI show a countdown before \"Resend code\" becomes active.",
                r'''
                class TooManyRequests(Exception):
                    def __init__(self, retry_after: int):
                        self.retry_after = retry_after


                def check_send_limits(destination: str, ip: str) -> None:
                    cooldown = f"otp:cooldown:{destination}"
                    if not r.set(cooldown, 1, nx=True, ex=60):           # only one send per minute
                        raise TooManyRequests(retry_after=r.ttl(cooldown))
                    for key, limit in ((f"otp:hourly:{destination}", 5), (f"otp:ip:{ip}", 20)):
                        count = r.incr(key)
                        if count == 1:
                            r.expire(key, 3600)                           # the window starts with the first send
                        if count > limit:
                            raise TooManyRequests(retry_after=r.ttl(key))
                ''',
            ),
            section(
                "Deliver on the chosen channel, formatted for autofill",
                "Send through the channel adapters from earlier lessons. In India, the SMS must match a DLT-registered template; on WhatsApp, use an **Authentication** template, whose copy-code button takes the code as a parameter. Let users pick a channel, and offer another one if a code doesn't arrive.\n\n"
                "Format messages so the code fills itself in. Browsers that support the WebOTP API, and iOS and Android keyboards, read an SMS whose last line is `@your-domain #code`; on the web page, add `autocomplete=\"one-time-code\"` to the input. Never write codes to logs or analytics.",
                r'''
                def sms_text(code: str) -> str:
                    return (f"{code} is your Acme verification code. It expires in 5 minutes. Never share it.\n\n"
                            f"@acme.example #{code}")           # WebOTP: lets the browser fill in the code


                def whatsapp_otp(to: str, code: str) -> dict:
                    return {"messaging_product": "whatsapp", "to": to, "type": "template", "template": {
                        "name": "login_code", "language": {"code": "en"}, "components": [
                            {"type": "body", "parameters": [{"type": "text", "text": code}]},
                            {"type": "button", "sub_type": "url", "index": "0",          # the copy-code button
                             "parameters": [{"type": "text", "text": code}]},
                        ]}}
                ''',
            ),
            section(
                "Verify: count first, compare in constant time, delete on success",
                "Increment the attempt counter *before* comparing, so that parallel guesses all count. After five wrong attempts, delete the key, which burns the code. Compare hashes with `hmac.compare_digest`. On success, delete the key so the code can't be used again; if two requests race, only the one whose `DELETE` removed the key wins.\n\n"
                "Return the same vague error (\"invalid or expired code\") for every failure, and the same response from the send endpoint whether or not an account exists, so attackers can't discover which numbers are registered.",
                r'''
                MAX_ATTEMPTS = 5


                def verify_code(purpose: str, destination: str, code: str) -> bool:
                    key = f"otp:{purpose}:{destination}"
                    attempts = r.hincrby(key, "attempts", 1)         # count first: parallel guesses all count
                    stored = r.hget(key, "hash")
                    if stored is None:                                # expired, used or never sent
                        r.delete(key)                                 # remove the counter HINCRBY just created
                        return False
                    if attempts > MAX_ATTEMPTS:
                        r.delete(key)                                 # too many guesses: the code is burned
                        return False
                    if not hmac.compare_digest(stored, code_hash(destination, code)):
                        return False
                    return r.delete(key) == 1                         # single use: only one request can win
                ''',
            ),
        ],
        [
            "Generate codes with `secrets`, store only a peppered HMAC, and let Redis expire them after a few minutes.",
            "Count the attempt before comparing, burn the code after about five failures, and delete it on success.",
            "Rate-limit sends with a per-destination cooldown plus hourly caps per destination and per IP.",
            "Use DLT-registered SMS templates in India and WhatsApp Authentication templates with a copy-code button.",
            "End SMS codes with `@domain #code` and use `autocomplete=\"one-time-code\"` so the code fills itself in.",
        ],
        r'''
        import hashlib
        import hmac
        import re
        import secrets
        from enum import Enum

        import fakeredis                       # pip install fakeredis fastapi   (production: redis.Redis.from_url(...))
        from fastapi import FastAPI, HTTPException, Request, Response
        from fastapi.testclient import TestClient
        from pydantic import BaseModel

        r = fakeredis.FakeRedis(decode_responses=True)
        PEPPER = b"test-only-pepper-use-a-long-random-secret"
        TTL, COOLDOWN, HOURLY_LIMIT, MAX_ATTEMPTS = 300, 60, 5, 5


        class Channel(str, Enum):
            sms = "sms"
            whatsapp = "whatsapp"
            email = "email"


        class SendRequest(BaseModel):
            destination: str
            channel: Channel


        class VerifyRequest(BaseModel):
            destination: str
            code: str


        delivered: list[tuple[str, str, str]] = []     # (channel, destination, message): fake adapters


        def deliver(channel: Channel, destination: str, code: str) -> None:
            if channel is Channel.sms:
                message = f"{code} is your Acme code. It expires in 5 minutes.\n\n@acme.example #{code}"
            elif channel is Channel.whatsapp:
                message = f"template login_code [{code}]"
            else:
                message = f"Your Acme sign-in code is {code}"
            delivered.append((channel.value, destination, message))


        def normalise(destination: str, channel: Channel) -> str:
            destination = destination.strip()
            if channel is Channel.email:
                if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", destination):
                    raise HTTPException(422, "invalid email address")
                return destination.lower()
            digits = re.sub(r"[\s()-]", "", destination)
            if not re.fullmatch(r"\+[1-9]\d{7,14}", digits):        # E.164 (use phonenumbers in production)
                raise HTTPException(422, "phone numbers must be in +countrycode format")
            return digits


        def code_hash(destination: str, code: str) -> str:
            return hmac.new(PEPPER, f"{destination}:{code}".encode(), hashlib.sha256).hexdigest()


        app = FastAPI()


        @app.post("/otp/send", status_code=202)
        def send_code(body: SendRequest, request: Request, response: Response) -> dict:
            destination = normalise(body.destination, body.channel)
            cooldown = f"otp:cooldown:{destination}"
            if not r.set(cooldown, 1, nx=True, ex=COOLDOWN):
                raise HTTPException(429, "wait before requesting another code", headers={"Retry-After": str(r.ttl(cooldown))})
            hourly = f"otp:hourly:{destination}"
            if r.incr(hourly) == 1:
                r.expire(hourly, 3600)
            if int(r.get(hourly)) > HOURLY_LIMIT:
                raise HTTPException(429, "too many codes requested", headers={"Retry-After": str(r.ttl(hourly))})
            code = f"{secrets.randbelow(10**6):06d}"
            key = f"otp:login:{destination}"
            with r.pipeline() as pipe:
                pipe.hset(key, mapping={"hash": code_hash(destination, code), "attempts": 0})
                pipe.expire(key, TTL)
                pipe.execute()
            deliver(body.channel, destination, code)
            return {"message": "If the destination can receive messages, a code is on its way.", "expires_in": TTL}


        @app.post("/otp/verify")
        def verify_code(body: VerifyRequest) -> dict:
            destination = body.destination.strip().lower()
            if "@" not in destination:
                destination = re.sub(r"[\s()-]", "", destination)
            key = f"otp:login:{destination}"
            attempts = r.hincrby(key, "attempts", 1)
            stored = r.hget(key, "hash")
            if stored is None or attempts > MAX_ATTEMPTS:
                r.delete(key)
                raise HTTPException(400, "invalid or expired code")
            if not hmac.compare_digest(stored, code_hash(destination, body.code.strip())):
                raise HTTPException(400, "invalid or expired code")
            if r.delete(key) != 1:                                    # someone else used it first
                raise HTTPException(400, "invalid or expired code")
            return {"verified": True, "destination": destination}    # next: create a session or JWT


        client = TestClient(app)


        def last_code() -> str:
            return re.search(r"\d{6}", delivered[-1][2]).group()


        # Happy path over SMS, then the code can't be reused
        assert client.post("/otp/send", json={"destination": "+91 98765 43210", "channel": "sms"}).status_code == 202
        assert delivered[-1][2].endswith(f"@acme.example #{last_code()}")
        code = last_code()
        assert client.post("/otp/verify", json={"destination": "+919876543210", "code": code}).json()["verified"]
        assert client.post("/otp/verify", json={"destination": "+919876543210", "code": code}).status_code == 400

        # A resend within the cooldown is refused, with Retry-After
        too_soon = client.post("/otp/send", json={"destination": "+919876543210", "channel": "whatsapp"})
        assert too_soon.status_code == 429 and 0 < int(too_soon.headers["Retry-After"]) <= COOLDOWN
        r.delete("otp:cooldown:+919876543210")                        # pretend a minute has passed

        # Five wrong guesses burn the code, even when the sixth guess is right
        client.post("/otp/send", json={"destination": "+919876543210", "channel": "whatsapp"})
        right = last_code()
        wrong = f"{(int(right) + 1) % 10**6:06d}"
        for _ in range(MAX_ATTEMPTS):
            assert client.post("/otp/verify", json={"destination": "+919876543210", "code": wrong}).status_code == 400
        assert client.post("/otp/verify", json={"destination": "+919876543210", "code": right}).status_code == 400

        # Email works the same way; secrets never appear in storage
        client.post("/otp/send", json={"destination": "Asha@Example.com", "channel": "email"})
        assert delivered[-1][:2] == ("email", "asha@example.com")
        assert last_code() not in str(r.hgetall("otp:login:asha@example.com"))
        assert client.post("/otp/send", json={"destination": "98765", "channel": "sms"}).status_code == 422
        print("channels used:", [item[0] for item in delivered])
        ''',
        [
            question("Why store an HMAC of the code with a server-side pepper instead of the code itself?",
                     ["HMACs are shorter", "A leaked database or Redis dump then reveals no usable codes", "Redis can't store numbers", "It makes codes expire"], 1,
                     "Without the pepper an attacker can't recompute the hashes, and a plain hash of a six-digit code could be brute-forced instantly."),
            question("Why increment the attempt counter before comparing the code?",
                     ["It's faster", "So that many parallel guesses are all counted and can't bypass the limit", "Redis requires it", "To reset the TTL"], 1,
                     "If you compared first and counted later, a burst of simultaneous requests could all be checked before any were counted."),
            question("What does the last line `@acme.example #123456` in an OTP SMS do?",
                     ["Nothing; it's a signature", "Lets supporting browsers (WebOTP) and phone keyboards fill in the code for that domain automatically",
                      "Registers the message with DLT", "Marks the SMS as urgent"], 1,
                     "The domain-bound format tells the browser which site the code is for, enabling safe autofill."),
        ],
    ),
    "int-otp-phone-binding": lesson(
        "Binding a phone number to an account means proving the user controls it, keeping each number on one account, and handling number changes and recycled numbers safely. You can build verification yourself or use a managed service such as Twilio Verify. Add authenticator-app TOTP as a stronger second factor, and block SMS pumping fraud.",
        [
            section(
                "Bind a verified number to an account",
                "The flow for a signed-in user: normalise the number to E.164, check it isn't already verified on another account, send a code for the purpose `bind_phone`, verify it, then save `phone_e164` and `phone_verified_at`. A **unique constraint** on the phone column is the real guarantee: if two accounts verify the same number at the same moment, the database rejects the second.\n\n"
                "Changing a number is a favourite trick of account hijackers, so ask the user to re-authenticate first, verify the new number, and notify the old number and the email address. Carriers also **recycle** numbers after months of inactivity, so the next owner of a number can receive your codes. Re-verify before sensitive actions, and never make the phone the only way to recover an account.",
                r'''
                from datetime import datetime, timezone

                from sqlalchemy import DateTime, String
                from sqlalchemy.exc import IntegrityError
                from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


                class Base(DeclarativeBase):
                    pass


                class User(Base):
                    __tablename__ = "users"
                    id: Mapped[int] = mapped_column(primary_key=True)
                    email: Mapped[str] = mapped_column(String(320), unique=True)
                    phone_e164: Mapped[str | None] = mapped_column(String(16), unique=True)   # one account per number
                    phone_verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


                class PhoneTaken(Exception):
                    pass


                def bind_phone(session: Session, user_id: int, phone_e164: str) -> None:
                    """Call only after the code sent to phone_e164 was verified for this user."""
                    user = session.get(User, user_id)
                    user.phone_e164 = phone_e164
                    user.phone_verified_at = datetime.now(timezone.utc)
                    try:
                        session.commit()
                    except IntegrityError:                    # another account verified this number first
                        session.rollback()
                        raise PhoneTaken(phone_e164)
                ''',
            ),
            section(
                "Managed verification: Twilio Verify",
                "A verification service generates the code, delivers it by SMS, WhatsApp, voice call or email, expires it (after 10 minutes by default), limits attempts and screens for fraud, and you only ask \"is this code right?\". Twilio Verify, Firebase phone authentication, MSG91 OTP, Vonage Verify and Amazon Cognito all work this way. You write far less security-critical code, in exchange for a per-verification fee and less control over the message.\n\n"
                "Create a Verify service in the Twilio console to get its `VA...` SID. A check that is wrong returns status `pending`; once the verification has expired, been approved or run out of attempts, Twilio answers 404.",
                r'''
                from twilio.base.exceptions import TwilioRestException
                from twilio.rest import Client

                client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
                verify = client.verify.v2.services(TWILIO_VERIFY_SERVICE_SID)          # "VA..."


                def send_code(phone_e164: str, channel: str = "sms") -> str:
                    verification = verify.verifications.create(to=phone_e164, channel=channel)   # "sms", "whatsapp", "call", "email"
                    return verification.status                                            # "pending"


                def check_code(phone_e164: str, code: str) -> bool:
                    try:
                        result = verify.verification_checks.create(to=phone_e164, code=code)
                    except TwilioRestException:          # 404: expired, already approved or too many attempts
                        return False
                    return result.status == "approved"
                ''',
            ),
            section(
                "Authenticator apps: TOTP",
                "SMS codes can be stolen through SIM swaps, network attacks on SS7, malware and phishing pages that relay the code in real time. **TOTP** (time-based one-time passwords, RFC 6238) is stronger: your server and the user's authenticator app (Google Authenticator, Microsoft Authenticator, 1Password...) share a random secret, and both compute a 6-digit code from it and the current 30-second time step. It works offline and costs nothing per code.\n\n"
                "To enrol, generate a secret, show it as a QR code of the provisioning URI, and turn TOTP on only after the user types a correct code. Store the secret encrypted, accept one step either side for clock drift, reject a code from a step that was already used, and give the user recovery codes. For sign-in itself, **passkeys** (WebAuthn) are the most phishing-resistant option.",
                r'''
                import pyotp                                      # pip install pyotp

                secret = pyotp.random_base32()                    # store encrypted, one per user
                totp = pyotp.TOTP(secret)
                uri = totp.provisioning_uri(name="asha@example.com", issuer_name="Acme")
                print(uri)            # otpauth://totp/Acme:asha%40example.com?secret=...&issuer=Acme  (show as a QR code)

                code_from_app = totp.now()                        # what the authenticator app shows right now
                print(totp.verify(code_from_app, valid_window=1)) # True: also accepts the previous or next step
                ''',
            ),
            section(
                "Stop SMS pumping fraud",
                "In **SMS pumping** (toll fraud), bots request thousands of codes to expensive number ranges, often with rogue carriers who share the fees. You pay for every message. The warning signs are spikes of sends to one country or number prefix, sequential numbers, and a falling **conversion rate** (codes sent but never verified).\n\n"
                "Defend in layers: only send to countries you serve, limit sends per number prefix and per IP, put a CAPTCHA or a sign-up step in front of the send button, alert when conversion drops, turn on your provider's fraud protection, and prefer WhatsApp or TOTP where you can.",
                r'''
                import phonenumbers

                ALLOWED_REGIONS = {"IN", "US", "GB"}
                PREFIX_LIMIT_PER_HOUR = 20


                def pumping_guard(phone_e164: str, sends_to_prefix_last_hour: int) -> None:
                    region = phonenumbers.region_code_for_number(phonenumbers.parse(phone_e164))
                    if region not in ALLOWED_REGIONS:
                        raise PermissionError("we don't send codes to this country")
                    if sends_to_prefix_last_hour >= PREFIX_LIMIT_PER_HOUR:     # prefix = first 8 characters, e.g. +9198765
                        raise PermissionError("unusual traffic to this number range; try again later")


                # Monitoring: alert when verified / sent drops below its usual level, e.g. under 30%.
                ''',
            ),
        ],
        [
            "Bind a number only after verifying a code sent to it, and enforce one account per number with a unique constraint.",
            "Require re-authentication to change a number, and notify the old number and email address.",
            "Managed services (Twilio Verify, Firebase, MSG91) handle codes, expiry, attempts and fraud for a per-verification fee.",
            "TOTP authenticator apps resist SIM swaps; accept one step of drift and reject reused steps.",
            "Block SMS pumping with country allow-lists, per-prefix and per-IP limits, CAPTCHAs and conversion-rate alerts.",
        ],
        r'''
        import hashlib
        import hmac
        import secrets
        from collections import Counter

        import phonenumbers                     # pip install phonenumbers pyotp
        import pyotp
        from phonenumbers import PhoneNumberFormat, PhoneNumberType

        PEPPER = b"test-only-pepper"
        ALLOWED_REGIONS = {"IN", "US"}
        PREFIX_LIMIT = 3


        class BindingError(Exception):
            pass


        class PhoneBinding:
            def __init__(self, clock):
                self.clock = clock
                self.sms: list[tuple[str, str]] = []              # a fake SMS adapter
                self.owner: dict[str, int] = {}                   # E.164 -> user id (a unique column in production)
                self.users: dict[int, dict] = {}
                self.pending: dict[int, dict] = {}
                self.prefix_sends: Counter = Counter()            # in production: Redis counters that expire hourly

            def _hash(self, user_id: int, phone: str, code: str) -> str:
                return hmac.new(PEPPER, f"{user_id}:{phone}:{code}".encode(), hashlib.sha256).hexdigest()

            def start(self, user_id: int, raw_phone: str) -> str:
                try:
                    number = phonenumbers.parse(raw_phone, "IN")
                except phonenumbers.NumberParseException:
                    raise BindingError("not a phone number")
                if not phonenumbers.is_valid_number(number):
                    raise BindingError("invalid number")
                if phonenumbers.region_code_for_number(number) not in ALLOWED_REGIONS:
                    raise BindingError("we don't send codes to this country")
                phone = phonenumbers.format_number(number, PhoneNumberFormat.E164)
                if self.owner.get(phone, user_id) != user_id:
                    raise BindingError("this number is linked to another account")
                self.prefix_sends[phone[:8]] += 1
                if self.prefix_sends[phone[:8]] > PREFIX_LIMIT:
                    raise BindingError("unusual traffic to this number range; try again later")
                code = f"{secrets.randbelow(10**6):06d}"
                self.pending[user_id] = {"phone": phone, "hash": self._hash(user_id, phone, code),
                                         "expires": self.clock() + 300, "attempts": 0}
                self.sms.append((phone, f"{code} is your Acme code to link this number. Didn't ask for it? Ignore this."))
                return phone

            def confirm(self, user_id: int, code: str) -> str:
                item = self.pending.get(user_id)
                if item is None or self.clock() > item["expires"]:
                    self.pending.pop(user_id, None)
                    raise BindingError("invalid or expired code")
                item["attempts"] += 1
                if item["attempts"] > 5:
                    del self.pending[user_id]
                    raise BindingError("invalid or expired code")
                if not hmac.compare_digest(item["hash"], self._hash(user_id, item["phone"], code)):
                    raise BindingError("invalid or expired code")
                del self.pending[user_id]
                phone = item["phone"]
                if self.owner.get(phone, user_id) != user_id:        # bound by someone else meanwhile
                    raise BindingError("this number is linked to another account")
                old = self.users.get(user_id, {}).get("phone")
                if old and old != phone:
                    del self.owner[old]
                    self.sms.append((old, "The phone number on your Acme account was changed. Not you? Contact support."))
                self.owner[phone] = user_id
                self.users[user_id] = {"phone": phone, "verified_at": self.clock()}
                return phone


        class TotpFactor:
            def __init__(self):
                self.secrets: dict[int, str] = {}
                self.last_step: dict[int, int] = {}

            def enrol(self, user_id: int, email: str) -> str:
                self.secrets[user_id] = pyotp.random_base32()
                return pyotp.TOTP(self.secrets[user_id]).provisioning_uri(name=email, issuer_name="Acme")

            def verify(self, user_id: int, code: str, now: float) -> bool:
                totp = pyotp.TOTP(self.secrets[user_id])
                for offset in (-1, 0, 1):                              # tolerate one step of clock drift
                    step = int(now // 30) + offset
                    if hmac.compare_digest(totp.at(step * 30), code):
                        if step <= self.last_step.get(user_id, -1):
                            return False                               # a code from a used step: replay
                        self.last_step[user_id] = step
                        return True
                return False


        now = [1_767_960_000.0]
        binding = PhoneBinding(clock=lambda: now[0])


        def code_sent_to(phone: str) -> str:
            return next(text for to, text in reversed(binding.sms) if to == phone)[:6]


        # Link a number, then make sure another account can't take it
        assert binding.start(1, "98765 43210") == "+919876543210"
        assert binding.confirm(1, code_sent_to("+919876543210")) == "+919876543210"
        try:
            binding.start(2, "+91 98765 43210")
            raise AssertionError("number reused")
        except BindingError as exc:
            assert "another account" in str(exc)

        # Change the number: the old one is told
        binding.start(1, "+91 81234 56789")
        binding.confirm(1, code_sent_to("+918123456789"))
        assert binding.owner == {"+918123456789": 1}
        assert binding.sms[-1] == ("+919876543210", "The phone number on your Acme account was changed. Not you? Contact support.")

        # Expired codes, other countries and number-range floods are refused
        binding.start(3, "+1 201 555 0123")
        now[0] += 301
        for action in (lambda: binding.confirm(3, code_sent_to("+12015550123")),
                       lambda: binding.start(4, phonenumbers.format_number(
                           phonenumbers.example_number_for_type("GB", PhoneNumberType.MOBILE), PhoneNumberFormat.E164))):
            try:
                action()
                raise AssertionError("should have failed")
            except BindingError as exc:
                print("refused:", exc)
        for user_id in (5, 6):
            binding.start(user_id, f"+91 81234 5679{user_id}")       # same +9181234 prefix as before
        try:
            binding.start(7, "+91 81234 56797")
            raise AssertionError("prefix limit not applied")
        except BindingError as exc:
            print("refused:", exc)

        # TOTP as a second factor
        totp = TotpFactor()
        uri = totp.enrol(1, "asha@example.com")
        assert uri.startswith("otpauth://totp/Acme:asha%40example.com?secret=")
        app_code = pyotp.TOTP(totp.secrets[1]).at(now[0])           # what the phone app would show
        assert totp.verify(1, app_code, now[0])
        assert not totp.verify(1, app_code, now[0] + 5)              # same code again: rejected
        assert totp.verify(1, pyotp.TOTP(totp.secrets[1]).at(now[0] + 30), now[0] + 30)
        assert not totp.verify(1, "000000" if app_code != "000000" else "111111", now[0] + 60)
        print("phone binding and TOTP tests passed")
        ''',
        [
            question("Two accounts verify the same phone number at the same moment. What reliably stops both from binding it?",
                     ["Checking in Python first", "A unique constraint on the phone column in the database", "Twilio Verify", "A longer code"], 1,
                     "Application checks can race; the database constraint rejects the second write no matter the timing."),
            question("Why is TOTP stronger than SMS codes for a second factor?",
                     ["It has more digits", "The code is computed on the user's device from a shared secret, so SIM swaps and SMS interception can't steal it",
                      "It never expires", "It's sent by email"], 1,
                     "Nothing travels over the phone network, which removes the most common attacks on SMS codes."),
            question("Your OTP sends to one country jumped tenfold overnight while verifications stayed flat. What's the likely cause?",
                     ["A marketing success", "SMS pumping fraud", "Clock drift", "A DKIM failure"], 1,
                     "Many sends with few completed verifications is the classic signature of SMS pumping."),
        ],
    ),
    "int-payments-gateway": lesson(
        "A payment gateway such as Razorpay, Stripe, PayU or Cashfree moves money from a customer's UPI app, card or bank to you, and card details never touch your server. The flow is always the same: create an order with the amount on your server, let the gateway's checkout collect the payment, then verify a signature before trusting the result.",
        [
            section(
                "How a gateway payment flows",
                "Amounts are always integers in the smallest currency unit: ₹499.00 is `49900` paise and $4.99 is `499` cents. Your server computes the amount from its own database; never accept a price from the browser. The gateway's hosted checkout collects payment details, which keeps your servers out of most PCI DSS card-security requirements.\n\n"
                "A payment moves through states: **created**, then **authorized** (the money is reserved), then **captured** (the money is yours, and most stores capture automatically) or **failed**. In India, UPI is the most popular method. Work in **test mode** (Razorpay keys start with `rzp_test_`) until everything works.",
                r'''
                Browser                          Your server                          Razorpay
                   | 1. "Pay for order 1042" ---->|                                      |
                   |                              |--- 2. POST /v1/orders (49900) ------->|
                   |                              |<-- order_id ---------------------------|
                   |<-- 3. key_id + order_id -----|                                      |
                   |--- 4. Checkout: the customer pays by UPI, card or netbanking ------>|
                   |<-- 5. payment_id, order_id, signature -------------------------------|
                   |--- 6. POST /payments/verify ->| 7. check the HMAC signature          |
                   |                              |<== 8. webhook: payment.captured ======|
                ''',
                "text",
            ),
            section(
                "Create the order on the server",
                "Create a gateway order for every checkout attempt and store its ID next to your own order. Pass your own order ID as the `receipt` and in `notes`, so you can match payments in the dashboard and in reports. The response to the browser contains only public values: the key ID, the order ID and the amount.",
                r'''
                import razorpay                                     # pip install razorpay
                from fastapi import FastAPI, HTTPException

                client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))
                app = FastAPI()


                @app.post("/orders/{order_id}/pay")
                def start_payment(order_id: int) -> dict:
                    order = load_order(order_id)                        # your database: items, prices, owner
                    if order.status != "pending":
                        raise HTTPException(409, "order already paid or cancelled")
                    gateway_order = client.order.create({
                        "amount": order.total_paise,                    # computed on the server, in paise
                        "currency": "INR",
                        "receipt": f"order_{order.id}",
                        "notes": {"order_id": str(order.id)},
                    })
                    save_gateway_order_id(order.id, gateway_order["id"])    # "order_..."
                    return {"key_id": RAZORPAY_KEY_ID, "razorpay_order_id": gateway_order["id"],
                            "amount": order.total_paise, "currency": "INR"}

                # Without the SDK: POST https://api.razorpay.com/v1/orders with HTTP Basic auth (key ID, key secret).
                ''',
            ),
            section(
                "Open Checkout in the browser",
                "Load Razorpay's `checkout.js`, pass the order details, and open the payment window. When the customer pays, your `handler` receives three values: `razorpay_payment_id`, `razorpay_order_id` and `razorpay_signature`. Send them to your server for verification. Listen for `payment.failed` to show a helpful message. In a React app, the same code goes in an event handler.",
                r'''
                <button id="pay">Pay ₹499</button>
                <script src="https://checkout.razorpay.com/v1/checkout.js"></script>
                <script>
                  document.getElementById("pay").onclick = async () => {
                    const order = await fetch("/orders/1042/pay", { method: "POST" }).then((r) => r.json());
                    const checkout = new Razorpay({
                      key: order.key_id,                      // the public key ID, never the secret
                      order_id: order.razorpay_order_id,
                      amount: order.amount,
                      currency: order.currency,
                      name: "Acme Store",
                      prefill: { email: "asha@example.com", contact: "+919876543210" },
                      handler: async (response) => {          // payment ID, order ID and signature
                        await fetch("/payments/verify", {
                          method: "POST",
                          headers: { "Content-Type": "application/json" },
                          body: JSON.stringify(response),
                        });
                        location.href = "/orders/1042";
                      },
                    });
                    checkout.on("payment.failed", (response) => alert(response.error.description));
                    checkout.open();
                  };
                </script>
                ''',
                "html",
            ),
            section(
                "Verify the signature on the server",
                "The three values come through the browser, so anyone could send fake ones. Razorpay signs them: the signature is the hex HMAC-SHA256 of `order_id|payment_id`, keyed with your **key secret**. Recompute it, compare in constant time, and check that the order ID is the one you created for this order. Only then mark the order paid.\n\n"
                "The customer might close the tab before the handler runs, so the webhook in the next lesson must be able to mark the order paid too. Make `mark_paid` idempotent, so whichever arrives second does nothing.",
                r'''
                import hashlib
                import hmac

                from pydantic import BaseModel


                class CheckoutResult(BaseModel):
                    razorpay_order_id: str
                    razorpay_payment_id: str
                    razorpay_signature: str


                def signature_is_valid(result: CheckoutResult) -> bool:
                    # The SDK does the same: client.utility.verify_payment_signature(result.model_dump())
                    # raises razorpay.errors.SignatureVerificationError on a mismatch.
                    message = f"{result.razorpay_order_id}|{result.razorpay_payment_id}".encode()
                    expected = hmac.new(RAZORPAY_KEY_SECRET.encode(), message, hashlib.sha256).hexdigest()
                    return hmac.compare_digest(expected, result.razorpay_signature)


                @app.post("/payments/verify")
                def verify_payment(result: CheckoutResult) -> dict:
                    order = find_order_by_gateway_id(result.razorpay_order_id)
                    if order is None or not signature_is_valid(result):
                        raise HTTPException(400, "payment verification failed")
                    mark_paid(order.id, result.razorpay_payment_id)     # idempotent: the webhook may get there first
                    return {"status": "paid", "order_id": order.id}
                ''',
            ),
        ],
        [
            "Amounts are integers in the smallest unit (paise, cents), and the server decides the amount.",
            "Create a gateway order per checkout on the server; only the key ID and order ID go to the browser.",
            "Hosted checkout collects card and UPI details, keeping card data off your servers.",
            "Verify `HMAC-SHA256(order_id|payment_id)` with the key secret before marking anything paid.",
            "Make `mark_paid` idempotent, because the checkout callback and the webhook can both arrive.",
        ],
        r'''
        import hashlib
        import hmac
        import json

        import httpx                             # pip install httpx fastapi razorpay
        import razorpay
        from fastapi import FastAPI, HTTPException
        from fastapi.testclient import TestClient
        from pydantic import BaseModel

        KEY_ID, KEY_SECRET = "rzp_test_1DP5mmOlF5G5ag", "test_key_secret"
        PRICES = {"notebook": 14950, "pen-set": 20000}                 # paise, from your database
        orders = {1042: {"items": {"notebook": 2, "pen-set": 1}, "status": "pending", "gateway_order_id": None, "payment_id": None}}


        class RazorpayGateway:
            def __init__(self, key_id: str, key_secret: str, transport=None):
                self.key_secret = key_secret
                self.http = httpx.Client(base_url="https://api.razorpay.com/v1", auth=(key_id, key_secret),
                                         timeout=10, transport=transport)

            def create_order(self, amount: int, currency: str, receipt: str, notes: dict) -> dict:
                response = self.http.post("/orders", json={"amount": amount, "currency": currency,
                                                           "receipt": receipt, "notes": notes})
                response.raise_for_status()
                return response.json()

            def signature_is_valid(self, order_id: str, payment_id: str, signature: str) -> bool:
                expected = hmac.new(self.key_secret.encode(), f"{order_id}|{payment_id}".encode(), hashlib.sha256).hexdigest()
                return hmac.compare_digest(expected, signature)


        def fake_razorpay(request: httpx.Request) -> httpx.Response:
            assert request.headers["Authorization"].startswith("Basic ")
            body = json.loads(request.content)
            return httpx.Response(200, json={"id": "order_RkY8Zt3nQx0aB1", "entity": "order", "amount": body["amount"],
                                             "currency": body["currency"], "receipt": body["receipt"], "status": "created"})


        gateway = RazorpayGateway(KEY_ID, KEY_SECRET, httpx.MockTransport(fake_razorpay))
        app = FastAPI()


        class CheckoutResult(BaseModel):
            razorpay_order_id: str
            razorpay_payment_id: str
            razorpay_signature: str


        @app.post("/orders/{order_id}/pay")
        def start_payment(order_id: int) -> dict:
            order = orders.get(order_id)
            if order is None:
                raise HTTPException(404, "no such order")
            if order["status"] != "pending":
                raise HTTPException(409, "order already paid")
            amount = sum(PRICES[sku] * qty for sku, qty in order["items"].items())     # never from the browser
            created = gateway.create_order(amount, "INR", f"order_{order_id}", {"order_id": str(order_id)})
            order["gateway_order_id"] = created["id"]
            return {"key_id": KEY_ID, "razorpay_order_id": created["id"], "amount": amount, "currency": "INR"}


        @app.post("/payments/verify")
        def verify_payment(result: CheckoutResult) -> dict:
            order_id, order = next(((i, o) for i, o in orders.items() if o["gateway_order_id"] == result.razorpay_order_id),
                                   (None, None))
            if order is None or not gateway.signature_is_valid(result.razorpay_order_id, result.razorpay_payment_id,
                                                                result.razorpay_signature):
                raise HTTPException(400, "payment verification failed")
            if order["status"] != "paid":                                   # idempotent
                order["status"], order["payment_id"] = "paid", result.razorpay_payment_id
            return {"status": order["status"], "order_id": order_id}


        client = TestClient(app)
        started = client.post("/orders/1042/pay").json()
        assert started == {"key_id": KEY_ID, "razorpay_order_id": "order_RkY8Zt3nQx0aB1", "amount": 49900, "currency": "INR"}


        def checkout_result(order_id: str, payment_id: str, secret: str = KEY_SECRET) -> dict:
            """What Razorpay Checkout hands the browser after a successful payment."""
            signature = hmac.new(secret.encode(), f"{order_id}|{payment_id}".encode(), hashlib.sha256).hexdigest()
            return {"razorpay_order_id": order_id, "razorpay_payment_id": payment_id, "razorpay_signature": signature}


        genuine = checkout_result("order_RkY8Zt3nQx0aB1", "pay_RkY9Ab1cD2eF3g")
        razorpay.Client(auth=(KEY_ID, KEY_SECRET)).utility.verify_payment_signature(genuine)   # the SDK agrees

        forged = dict(genuine, razorpay_payment_id="pay_SomeoneElses01")
        assert client.post("/payments/verify", json=forged).status_code == 400
        assert client.post("/payments/verify", json=checkout_result("order_RkY8Zt3nQx0aB1", "pay_X", "guessed")).status_code == 400
        assert client.post("/payments/verify", json=genuine).json() == {"status": "paid", "order_id": 1042}
        assert client.post("/payments/verify", json=genuine).json()["status"] == "paid"     # a repeat is harmless
        assert client.post("/orders/1042/pay").status_code == 409
        print(orders[1042])
        ''',
        [
            question("How should the amount for a Razorpay order be decided?",
                     ["Sent by the browser in the checkout request", "Computed on the server from your own prices, in paise",
                      "Typed by the customer", "Taken from the payment signature"], 1,
                     "Anything from the browser can be edited. The server prices the order and passes the amount to the gateway."),
            question("What does Razorpay's checkout signature cover?",
                     ["The amount only", "`order_id|payment_id`, as an HMAC-SHA256 keyed with your key secret", "The customer's card number", "The webhook body"], 1,
                     "Recompute the HMAC of `order_id|payment_id` with your key secret and compare in constant time."),
            question("Why should `mark_paid` be idempotent?",
                     ["It runs faster", "Both the checkout callback and the payment webhook may report the same payment", "Razorpay requires it", "To support refunds"], 1,
                     "Either can arrive first or both can arrive; the second must change nothing."),
        ],
    ),
    "int-payments-webhooks": lesson(
        "The checkout callback is lost if the customer closes the tab or their network drops, but the gateway's webhook eventually arrives. Treat webhooks as the source of truth: verify `X-Razorpay-Signature`, deduplicate by event ID, move each payment only through allowed states, and issue captures and refunds without ever doing them twice.",
        [
            section(
                "Webhooks are the source of truth",
                "In the Razorpay dashboard, add your webhook URL, set a **webhook secret** (different from your key secret), and choose events such as `payment.authorized`, `payment.captured`, `payment.failed`, `order.paid`, `refund.processed` and `refund.failed`. Each POST carries `X-Razorpay-Signature` (the hex HMAC-SHA256 of the raw body, keyed with the webhook secret) and `x-razorpay-event-id`, which is your deduplication key.\n\n"
                "Find your order through `payload.payment.entity.order_id`, check that the amount and currency match what you expected, and answer `200` quickly. Razorpay retries failed deliveries, so the same event can arrive more than once, and events can arrive out of order.",
                r'''
                {
                  "entity": "event",
                  "account_id": "acc_BFQ7uQEaa7j2z7",
                  "event": "payment.captured",
                  "contains": ["payment"],
                  "payload": {
                    "payment": {
                      "entity": {
                        "id": "pay_29QQoUBi66xm2f", "entity": "payment", "amount": 49900, "currency": "INR",
                        "status": "captured", "order_id": "order_9A33XWu170gUtm", "method": "upi",
                        "captured": true, "email": "asha@example.com", "contact": "+919876543210"
                      }
                    }
                  },
                  "created_at": 1767960000
                }
                ''',
                "json",
            ),
            section(
                "Authorise, capture and refund",
                "Authorisation reserves the customer's money; capture moves it to you. Most stores turn on automatic capture. Capture manually when you need a fraud check or ship later, and remember that authorised payments you never capture are released back to the customer after a few days.\n\n"
                "Refunds can be full or partial and complete asynchronously, which `refund.processed` tells you. Razorpay won't stop you sending the same refund request twice, so guard it yourself: record the refund in your database *before* calling the API, with a unique reference, and never refund more than the captured amount minus earlier refunds.",
                r'''
                import razorpay

                client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))

                # Manual capture (only when automatic capture is off): the amount must equal the authorised amount
                client.payment.capture("pay_29QQoUBi66xm2f", 49900, {"currency": "INR"})

                # A partial refund of ₹100 (10000 paise)
                refund = client.payment.refund("pay_29QQoUBi66xm2f", {
                    "amount": 10000,
                    "speed": "normal",
                    "receipt": "refund_1042_1",                  # your own unique reference
                    "notes": {"reason": "one item out of stock"},
                })
                print(refund["id"], refund["status"])             # rfnd_...  pending or processed
                ''',
            ),
            section(
                "The same pattern with Stripe",
                "Stripe uses the same ideas with different names. You create a **PaymentIntent** on the server, the browser confirms it with Stripe.js, and the `payment_intent.succeeded` webhook confirms it on the server. Stripe accepts an idempotency key on every POST, so retries can't create two payments or two refunds. The React course's payments lesson uses Stripe Checkout, Stripe's hosted payment page.\n\n"
                "If you support more than one gateway, put them behind one interface (create an order, verify a webhook into a common event, refund), so the rest of the app doesn't care which one took the money.",
                r'''
                import stripe                                       # pip install stripe

                stripe.api_key = STRIPE_SECRET_KEY

                intent = stripe.PaymentIntent.create(
                    amount=49900,
                    currency="inr",
                    metadata={"order_id": "1042"},
                    automatic_payment_methods={"enabled": True},
                    idempotency_key="order-1042-payment",           # a retry returns the same PaymentIntent
                )
                # Send intent.client_secret to the browser; Stripe.js confirms the payment there.


                def stripe_webhook(payload: bytes, signature_header: str) -> str:
                    event = stripe.Webhook.construct_event(payload, signature_header, STRIPE_WEBHOOK_SECRET)  # raises if forged
                    return event["type"]                            # "payment_intent.succeeded", "charge.refunded"...


                refund = stripe.Refund.create(payment_intent=intent.id, amount=10000, idempotency_key="order-1042-refund-1")
                ''',
            ),
        ],
        [
            "Webhooks, not the browser, are the source of truth for whether a payment succeeded.",
            "Verify `X-Razorpay-Signature` with the webhook secret and deduplicate on `x-razorpay-event-id`.",
            "Apply only forward state transitions, so late or repeated events can't undo a capture.",
            "Record each refund before calling the API, and never refund more than captured minus earlier refunds.",
            "Stripe has idempotency keys on every POST; a gateway interface hides each provider's differences.",
        ],
        r'''
        import hashlib
        import hmac
        import json

        from fastapi import FastAPI, HTTPException, Request
        from fastapi.testclient import TestClient

        WEBHOOK_SECRET = b"test_webhook_secret"
        # Allowed moves. Anything else (e.g. captured -> authorized) is a late or repeated event and is ignored.
        TRANSITIONS = {
            "created": {"authorized", "captured", "failed"},
            "authorized": {"captured", "failed"},
            "failed": {"authorized", "captured"},         # a customer can retry and succeed on the same order
            "captured": {"partially_refunded", "refunded"},
            "partially_refunded": {"partially_refunded", "refunded"},
            "refunded": set(),
        }
        payments = {"order_9A33XWu170gUtm": {"order_id": 1042, "amount": 49900, "status": "created",
                                             "payment_id": None, "refunded": 0, "refunds": {}}}
        seen_events: set[str] = set()
        gateway_refund_calls: list[tuple[str, int, str]] = []
        app = FastAPI()


        def move(payment: dict, new_status: str) -> bool:
            if new_status not in TRANSITIONS[payment["status"]]:
                return False
            payment["status"] = new_status
            return True


        @app.post("/webhooks/razorpay")
        async def razorpay_webhook(request: Request) -> dict:
            body = await request.body()
            expected = hmac.new(WEBHOOK_SECRET, body, hashlib.sha256).hexdigest()
            if not hmac.compare_digest(expected, request.headers.get("X-Razorpay-Signature", "")):
                raise HTTPException(400, "invalid signature")
            event_id = request.headers["x-razorpay-event-id"]
            if event_id in seen_events:                      # production: a table with a unique event_id
                return {"status": "duplicate"}
            seen_events.add(event_id)
            event = json.loads(body)
            if event["event"].startswith("payment."):
                entity = event["payload"]["payment"]["entity"]
                payment = payments.get(entity["order_id"])
                if payment is None or entity["amount"] != payment["amount"] or entity["currency"] != "INR":
                    return {"status": "ignored"}             # not ours, or the amount doesn't match: alert someone
                payment["payment_id"] = entity["id"]
                applied = move(payment, {"payment.authorized": "authorized", "payment.captured": "captured",
                                         "payment.failed": "failed"}[event["event"]])
                return {"status": "applied" if applied else "stale"}
            if event["event"] == "refund.processed":
                entity = event["payload"]["refund"]["entity"]
                for payment in payments.values():
                    if entity.get("receipt") in payment["refunds"]:
                        payment["refunds"][entity["receipt"]] = "processed"
            return {"status": "ok"}


        def refund(order_key: str, amount: int, reference: str) -> str:
            payment = payments[order_key]
            if reference in payment["refunds"]:
                return "already requested"                   # same reference: never refund twice
            if payment["status"] not in ("captured", "partially_refunded"):
                raise ValueError("only captured payments can be refunded")
            if amount <= 0 or payment["refunded"] + amount > payment["amount"]:
                raise ValueError("refund exceeds the captured amount")
            payment["refunds"][reference] = "pending"        # recorded before calling the gateway
            payment["refunded"] += amount
            gateway_refund_calls.append((payment["payment_id"], amount, reference))   # client.payment.refund(...)
            move(payment, "refunded" if payment["refunded"] == payment["amount"] else "partially_refunded")
            return "requested"


        client = TestClient(app)
        counter = iter(range(1, 100))


        def send(event_name: str, entity: dict, event_id: str | None = None, secret: bytes = WEBHOOK_SECRET):
            kind = event_name.split(".")[0]
            body = json.dumps({"entity": "event", "event": event_name, "contains": [kind],
                               "payload": {kind: {"entity": entity}}, "created_at": 1767960000}).encode()
            return client.post("/webhooks/razorpay", content=body, headers={
                "X-Razorpay-Signature": hmac.new(secret, body, hashlib.sha256).hexdigest(),
                "x-razorpay-event-id": event_id or f"evt_{next(counter)}", "Content-Type": "application/json"})


        def payment_entity(status: str, amount: int = 49900) -> dict:
            return {"id": "pay_29QQoUBi66xm2f", "entity": "payment", "amount": amount, "currency": "INR",
                    "status": status, "order_id": "order_9A33XWu170gUtm", "method": "upi"}


        order = payments["order_9A33XWu170gUtm"]
        assert send("payment.captured", payment_entity("captured"), "evt_A").json() == {"status": "applied"}
        assert send("payment.captured", payment_entity("captured"), "evt_A").json() == {"status": "duplicate"}
        assert send("payment.authorized", payment_entity("authorized")).json() == {"status": "stale"}   # arrived late
        assert order["status"] == "captured"
        assert send("payment.captured", payment_entity("captured", amount=100)).json() == {"status": "ignored"}
        assert send("payment.failed", payment_entity("failed"), secret=b"forged").status_code == 400

        assert refund("order_9A33XWu170gUtm", 10000, "refund_1042_1") == "requested"
        assert refund("order_9A33XWu170gUtm", 10000, "refund_1042_1") == "already requested"
        try:
            refund("order_9A33XWu170gUtm", 40000, "refund_1042_2")
            raise AssertionError("over-refund allowed")
        except ValueError as exc:
            print("refused:", exc)
        assert order["status"] == "partially_refunded" and len(gateway_refund_calls) == 1
        send("refund.processed", {"id": "rfnd_1", "entity": "refund", "amount": 10000, "receipt": "refund_1042_1",
                                  "payment_id": "pay_29QQoUBi66xm2f", "status": "processed"})
        assert order["refunds"] == {"refund_1042_1": "processed"}
        assert refund("order_9A33XWu170gUtm", 39900, "refund_1042_2") == "requested"
        assert order["status"] == "refunded" and order["refunded"] == 49900
        print(order)
        ''',
        [
            question("A customer pays, then closes the tab before your checkout handler runs. How does the order get marked paid?",
                     ["It doesn't; they must pay again", "The `payment.captured` (or `order.paid`) webhook marks it paid", "Razorpay emails you", "The next page load"], 1,
                     "This is why webhooks are the source of truth: they arrive even when the browser never reports back."),
            question("`payment.authorized` arrives after you already processed `payment.captured` for the same payment. What should happen?",
                     ["Set the status back to authorized", "Ignore it: captured -> authorized isn't an allowed transition", "Refund the payment", "Return 500"], 1,
                     "Events can arrive out of order. A state machine that only moves forward makes late events harmless."),
            question("How do you prevent issuing the same refund twice?",
                     ["Wait a minute between refunds", "Record the refund with a unique reference before calling the gateway, and check the remaining refundable amount",
                      "Only refund on weekdays", "Let the customer request it again"], 1,
                     "Your own record plus a limit on the refundable amount makes repeats and over-refunds impossible."),
        ],
    ),
    "int-payments-ledger": lesson(
        "Money code needs records you can audit years later. Store every payment as a row that moves through a strict state machine, record each movement of money as balanced double-entry ledger lines, and reconcile your records against the gateway's settlement report every day.",
        [
            section(
                "A payments table with a state machine",
                "Keep a row for every payment attempt with the gateway's IDs, the amount as an integer in the smallest unit (never a float), the currency and the status. Database constraints enforce the rules: the payment ID is unique, the status is one of a fixed set, and the refunded amount can't exceed the amount.\n\n"
                "Make each state change a single conditional `UPDATE` whose `WHERE` clause lists the states it may come from. If a concurrent request or a late event already moved the payment on, the update matches no rows and changes nothing, with no separate read and no race. Keep each raw webhook payload, too; you'll want it during disputes.",
                r'''
                CREATE TABLE payments (
                    id                  bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                    order_id            bigint  NOT NULL,
                    gateway             text    NOT NULL,                      -- 'razorpay', 'stripe'
                    gateway_order_id    text    NOT NULL,
                    gateway_payment_id  text    UNIQUE,                        -- set once the customer pays
                    amount              bigint  NOT NULL CHECK (amount > 0),   -- paise or cents, never a float
                    currency            char(3) NOT NULL,
                    status              text    NOT NULL DEFAULT 'created'
                        CHECK (status IN ('created', 'authorized', 'captured', 'failed', 'partially_refunded', 'refunded')),
                    refunded_amount     bigint  NOT NULL DEFAULT 0 CHECK (refunded_amount BETWEEN 0 AND amount),
                    created_at          timestamptz NOT NULL DEFAULT now(),
                    updated_at          timestamptz NOT NULL DEFAULT now()
                );

                -- Forward-only and atomic: a stale or concurrent event matches no rows
                UPDATE payments
                SET status = 'captured', gateway_payment_id = $2, updated_at = now()
                WHERE gateway_order_id = $1 AND status IN ('created', 'authorized', 'failed');
                ''',
                "sql",
            ),
            section(
                "Double-entry bookkeeping",
                "A balance column that you update in place can't explain itself. In **double-entry** bookkeeping, every movement of money is a set of entries across accounts that sums to zero (debits equal credits), and balances are just sums of entries. Entries are never edited; a mistake is corrected with a new, reversing entry.\n\n"
                "Follow ₹499 through a gateway that charges 2% plus 18% GST on the fee. When the payment is captured, the gateway owes you ₹499. When it settles, ₹487.22 reaches your bank and ₹11.78 is fees. A refund reverses part of the sale.",
                r'''
                from collections import defaultdict

                entries: list[tuple[str, str, int]] = []        # (transaction, account, amount): + debit, - credit


                def post(transaction: str, lines: dict[str, int]) -> None:
                    if sum(lines.values()) != 0:
                        raise ValueError(f"{transaction} doesn't balance: {lines}")
                    entries.extend((transaction, account, amount) for account, amount in lines.items())


                post("pay_29QQ captured", {"gateway_receivable": 49900, "sales": -49900})
                post("setl_DGlQ settled", {"bank": 48722, "gateway_fees": 1178, "gateway_receivable": -49900})
                post("rfnd_1 refunded", {"sales_returns": 10000, "bank": -10000})

                balances = defaultdict(int)
                for _, account, amount in entries:
                    balances[account] += amount
                print(dict(balances))   # bank 38722, gateway_fees 1178, gateway_receivable 0, sales -49900, sales_returns 10000
                ''',
            ),
            section(
                "Reconcile with the gateway every day",
                "Gateways pay out in batches a few days after capture (the **settlement**), minus fees and tax, so your database and your bank never line up on their own. Run a daily reconciliation job: download the gateway's settlement or payments report (from the dashboard or its API) and match it to your payments by gateway payment ID. Flag:\n\n"
                "- payments the gateway has but you don't (usually a lost webhook: fetch the payment and fix your record);\n"
                "- payments you marked paid that the gateway doesn't have (investigate at once);\n"
                "- amount, currency or status mismatches, and duplicates;\n"
                "- settlement totals that don't equal payments minus refunds, fees and tax.\n\n"
                "Store each run's results, alert a person about anything unmatched, and mind time zones: a payment at 23:59 IST can fall on a different day in a UTC report.",
                r'''
                def reconcile(ours: dict[str, dict], gateway_report: list[dict]) -> dict[str, list]:
                    """`ours` maps gateway payment IDs to our records; the report is the gateway's view."""
                    issues = {"missing_here": [], "missing_at_gateway": [], "amount_mismatch": [], "status_mismatch": []}
                    theirs = {row["payment_id"]: row for row in gateway_report}
                    for payment_id, row in theirs.items():
                        mine = ours.get(payment_id)
                        if mine is None:
                            issues["missing_here"].append(payment_id)          # lost webhook?
                        elif mine["amount"] != row["amount"]:
                            issues["amount_mismatch"].append(payment_id)
                        elif mine["status"] != row["status"]:
                            issues["status_mismatch"].append(payment_id)
                    issues["missing_at_gateway"] = [pid for pid, mine in ours.items()
                                                    if pid not in theirs and mine["status"] == "captured"]
                    return issues
                ''',
            ),
        ],
        [
            "Store amounts as integers in the smallest unit, with constraints on status, uniqueness and refund limits.",
            "Change state with one conditional `UPDATE ... WHERE status IN (...)`, which is atomic and ignores stale events.",
            "Record money movements as immutable, balanced double-entry lines; derive balances by summing.",
            "Settlements arrive days later minus fees and tax, so reconcile against the gateway's report daily.",
            "Investigate unmatched records: missing webhooks, phantom payments, amount or status mismatches.",
        ],
        r'''
        import sqlite3
        from collections import defaultdict

        db = sqlite3.connect(":memory:")
        db.executescript("""
            CREATE TABLE payments (
                id INTEGER PRIMARY KEY,
                gateway_order_id TEXT NOT NULL UNIQUE,
                gateway_payment_id TEXT UNIQUE,
                amount INTEGER NOT NULL CHECK (amount > 0),
                status TEXT NOT NULL DEFAULT 'created'
                    CHECK (status IN ('created', 'authorized', 'captured', 'failed', 'partially_refunded', 'refunded')),
                refunded INTEGER NOT NULL DEFAULT 0 CHECK (refunded BETWEEN 0 AND amount)
            );
            CREATE TABLE ledger (
                id INTEGER PRIMARY KEY,
                txn TEXT NOT NULL,
                account TEXT NOT NULL,
                amount INTEGER NOT NULL              -- positive = debit, negative = credit
            );
        """)

        ALLOWED_FROM = {"authorized": ("created", "failed"), "captured": ("created", "authorized", "failed"),
                        "failed": ("created", "authorized")}


        def post(txn: str, lines: dict[str, int]) -> None:
            if sum(lines.values()) != 0:
                raise ValueError(f"{txn} doesn't balance")
            db.executemany("INSERT INTO ledger (txn, account, amount) VALUES (?, ?, ?)",
                           [(txn, account, amount) for account, amount in lines.items()])


        def apply_event(order_id: str, payment_id: str, status: str) -> bool:
            sources = ALLOWED_FROM[status]
            with db:                                                   # one transaction: state + ledger together
                changed = db.execute(
                    f"UPDATE payments SET status = ?, gateway_payment_id = ? "
                    f"WHERE gateway_order_id = ? AND status IN ({','.join('?' * len(sources))})",
                    (status, payment_id, order_id, *sources)).rowcount
                if changed and status == "captured":
                    amount = db.execute("SELECT amount FROM payments WHERE gateway_order_id = ?", (order_id,)).fetchone()[0]
                    post(f"{payment_id} captured", {"gateway_receivable": amount, "sales": -amount})
            return changed == 1


        def refund(payment_id: str, amount: int, refund_id: str) -> None:
            with db:
                db.execute("UPDATE payments SET refunded = refunded + ?, "
                           "status = CASE WHEN refunded + ? = amount THEN 'refunded' ELSE 'partially_refunded' END "
                           "WHERE gateway_payment_id = ? AND status IN ('captured', 'partially_refunded')",
                           (amount, amount, payment_id))                # the CHECK stops over-refunds
                post(f"{refund_id} refunded", {"sales_returns": amount, "gateway_receivable": -amount})


        def settle(settlement_id: str, gross: int, fees: int) -> None:
            with db:
                post(f"{settlement_id} settled", {"bank": gross - fees, "gateway_fees": fees, "gateway_receivable": -gross})


        def balances() -> dict[str, int]:
            return dict(db.execute("SELECT account, SUM(amount) FROM ledger GROUP BY account ORDER BY account"))


        def reconcile(report: list[dict]) -> dict[str, list]:
            ours = {pid: {"amount": amount, "status": status} for pid, amount, status in
                    db.execute("SELECT gateway_payment_id, amount, status FROM payments WHERE gateway_payment_id IS NOT NULL")}
            theirs = {row["payment_id"]: row for row in report}
            issues = defaultdict(list)
            for pid, row in theirs.items():
                mine = ours.get(pid)
                if mine is None:
                    issues["missing_here"].append(pid)
                elif mine["amount"] != row["amount"]:
                    issues["amount_mismatch"].append(pid)
                elif mine["status"] != row["status"]:
                    issues["status_mismatch"].append(pid)
            issues["missing_at_gateway"] = [pid for pid, mine in ours.items() if pid not in theirs
                                            and mine["status"] in ("captured", "partially_refunded", "refunded")]
            return {kind: found for kind, found in issues.items() if found}


        with db:
            db.executemany("INSERT INTO payments (gateway_order_id, amount) VALUES (?, ?)",
                           [("order_A", 49900), ("order_B", 120000), ("order_C", 25000)])

        assert apply_event("order_A", "pay_A", "captured")
        assert not apply_event("order_A", "pay_A", "authorized")                 # late event: no change
        assert not apply_event("order_A", "pay_A", "captured")                   # repeat: no second ledger entry
        assert apply_event("order_B", "pay_B", "captured")
        assert apply_event("order_C", "pay_C", "failed")

        refund("pay_A", 10000, "rfnd_1")
        try:
            refund("pay_A", 40000, "rfnd_2")                                     # 10000 + 40000 > 49900
            raise AssertionError("over-refund allowed")
        except sqlite3.IntegrityError:
            print("over-refund blocked by the CHECK constraint")

        fees = round((49900 + 120000) * 0.02 * 1.18)                            # 2% fee plus 18% GST on it
        settle("setl_1", 49900 + 120000, fees)
        assert sum(balances().values()) == 0                                     # the books always balance
        assert balances()["bank"] == 169900 - fees and balances()["gateway_receivable"] == -10000

        with db:                                                                 # a capture the gateway never saw
            db.execute("INSERT INTO payments (gateway_order_id, amount) VALUES ('order_E', 5000)")
        apply_event("order_E", "pay_E", "captured")

        report = [{"payment_id": "pay_A", "amount": 49900, "status": "partially_refunded"},
                  {"payment_id": "pay_B", "amount": 120000, "status": "captured"},
                  {"payment_id": "pay_D", "amount": 9900, "status": "captured"}]   # we never heard about pay_D
        issues = reconcile(report)
        assert issues == {"missing_here": ["pay_D"], "missing_at_gateway": ["pay_E"]}   # failed pay_C isn't flagged
        print(balances())
        print(issues)
        ''',
        [
            question("Why store ₹499.00 as the integer 49900 rather than the float 499.0?",
                     ["Integers use less disk", "Floats can't represent many decimal amounts exactly, so sums and comparisons drift",
                      "Gateways reject decimals in JSON", "It's faster to display"], 1,
                     "Binary floats can't store values like 0.1 exactly; integers in the smallest unit (or Decimal) are exact."),
            question("In double-entry bookkeeping, what must be true of every transaction's entries?",
                     ["They must be positive", "Debits must equal credits, so the entries sum to zero", "There must be exactly two", "They can be edited later"], 1,
                     "Balanced entries make every movement traceable, and errors show up as books that don't balance."),
            question("Reconciliation finds a captured payment in the gateway's report that isn't in your database. What's the most likely cause?",
                     ["A bank holiday", "A webhook that was lost or failed, so your system never recorded the payment", "A DMARC failure", "Normal rounding"], 1,
                     "Fetch the payment from the gateway, fix your record (and fulfil the order), then find out why the webhook was missed."),
        ],
    ),
    "int-notifications": lesson(
        "Business code shouldn't know about WhatsApp, Twilio or SES. It should call `notify(user, \"order_shipped\", data)`, and one notification handler decides who gets what, on which channel, in which words, and what happens when a channel fails. That handler owns templates, preferences, consent, quiet hours, deduplication and fallback.",
        [
            section(
                "One entry point for every notification",
                "Give the whole app a single `notify()` call. Behind it, the notification service owns everything channel-specific: the templates for each event and channel, users' preferences and consent, which channels to try and in what order, deduplication, quiet hours, and a log of every attempt. Adding push notifications later then changes one service, not fifty call sites.\n\n"
                "Group notifications into **categories**, because the rules differ:\n\n"
                "- **Security** (OTPs, password resets, new-device alerts): always sent, immediately; users can't turn them off.\n"
                "- **Transactional** (receipts, shipping updates): on by default; users choose the channels.\n"
                "- **Marketing** (offers, newsletters): only with explicit opt-in, never during quiet hours, with frequency caps.",
                r'''
                from dataclasses import dataclass
                from enum import Enum


                class Category(str, Enum):
                    SECURITY = "security"              # OTPs, password resets: always sent
                    TRANSACTIONAL = "transactional"    # receipts, shipping updates
                    MARKETING = "marketing"            # offers: explicit opt-in only


                @dataclass(frozen=True)
                class Notification:
                    user_id: int
                    event: str                         # "order_shipped"
                    data: dict                         # {"order_id": 1042, "eta": "12 Jan"}
                    dedup_key: str                     # "order_shipped:1042": the same event is never sent twice


                # Business code, anywhere in the app:
                notifications.notify(Notification(user_id=7, event="order_shipped",
                                                  data={"order_id": 1042, "eta": "12 Jan"}, dedup_key="order_shipped:1042"))
                ''',
            ),
            section(
                "Templates per event and channel",
                "Each event has content for each channel it can use: a subject and body for email, a short text for SMS (with its DLT template ID in India), an approved template name and parameter order for WhatsApp, and a title and body for push. Keep them in one registry, translate them per user language, and check at startup that every event has a template for each of its channels.",
                r'''
                TEMPLATES = {
                    "order_shipped": {
                        "category": Category.TRANSACTIONAL,
                        "channels": ["whatsapp", "sms", "email"],                 # in order of preference
                        "whatsapp": {"template": "order_shipped", "params": ["name", "order_id", "eta"]},
                        "sms": {"text": "Acme: order #{order_id} has shipped, arriving {eta}.", "dlt_template_id": "1107160000000000001"},
                        "email": {"subject": "Order #{order_id} has shipped", "text": "Hi {name}, order #{order_id} arrives {eta}."},
                    },
                    "login_code": {
                        "category": Category.SECURITY,
                        "channels": ["whatsapp", "sms"],
                        "whatsapp": {"template": "login_code", "params": ["code"]},
                        "sms": {"text": "{code} is your Acme code. Never share it.", "dlt_template_id": "1107160000000000002"},
                    },
                }


                def render(event: str, channel: str, data: dict) -> dict:
                    spec = TEMPLATES[event][channel]
                    if channel == "whatsapp":
                        return {"template": spec["template"], "params": [str(data[name]) for name in spec["params"]]}
                    return {key: value.format(**data) for key, value in spec.items() if key != "dlt_template_id"}
                ''',
            ),
            section(
                "Preferences, consent and quiet hours",
                "Store preferences per user, category and channel, and record consent with when and how it was given: WhatsApp requires opt-in, and marketing needs consent on every channel. Unsubscribe links and SMS `STOP` replies update the same table.\n\n"
                "Hold non-urgent messages during the user's night instead of dropping them: compute the next allowed time in the *user's* time zone with `zoneinfo` and schedule the send for then. Security messages ignore quiet hours. On Windows, `pip install tzdata` provides the time zone database.",
                r'''
                from datetime import datetime, time, timedelta, timezone
                from zoneinfo import ZoneInfo                     # on Windows: pip install tzdata

                QUIET_START, QUIET_END = time(21, 0), time(9, 0)


                def next_allowed_time(now_utc: datetime, user_tz: str, category: Category) -> datetime:
                    """Security and transactional messages go now; marketing waits until 09:00 local time."""
                    if category is not Category.MARKETING:
                        return now_utc
                    local = now_utc.astimezone(ZoneInfo(user_tz))
                    if QUIET_END <= local.time() < QUIET_START:
                        return now_utc
                    morning = local.replace(hour=9, minute=0, second=0, microsecond=0)
                    if local.time() >= QUIET_START:
                        morning += timedelta(days=1)                 # after 21:00: tomorrow morning
                    return morning.astimezone(timezone.utc)
                ''',
            ),
            section(
                "Route to a channel and fall back",
                "The channels to try are the event's preferred order, filtered by what the user can receive (a verified phone, a WhatsApp opt-in, a verified email) and by their preferences, except that security messages ignore preferences. Send on the first channel. If it fails *permanently* (the number isn't on WhatsApp, the email hard-bounced), try the next one. A *temporary* failure retries the same channel later (next lesson).\n\n"
                "Check the deduplication key before sending (a unique database column or a Redis `SET NX` with an expiry), so a retried job or a repeated event never notifies someone twice. Some events go to several channels on purpose, such as a receipt by both email and WhatsApp.",
                r'''
                def choose_channels(event: str, user: dict) -> list[str]:
                    spec = TEMPLATES[event]
                    reachable = {
                        "whatsapp": bool(user.get("whatsapp_opt_in") and user.get("phone")),
                        "sms": bool(user.get("phone_verified")),
                        "email": bool(user.get("email_verified")),
                    }
                    channels = [channel for channel in spec["channels"] if reachable.get(channel)]
                    if spec["category"] is not Category.SECURITY:             # security ignores preferences
                        channels = [c for c in channels if user["preferences"].get((spec["category"].value, c), True)]
                    return channels
                ''',
            ),
        ],
        [
            "Expose one `notify()` entry point; only the notification service knows about providers.",
            "Treat security, transactional and marketing notifications differently: security is always sent, marketing needs opt-in.",
            "Keep templates per event and channel in one registry, and check them at startup.",
            "Respect preferences, consent and quiet hours in the user's time zone, delaying non-urgent messages rather than dropping them.",
            "Fall back to the next channel on permanent failures, and deduplicate every notification with a key.",
        ],
        r'''
        from dataclasses import dataclass
        from datetime import datetime, time, timedelta, timezone
        from enum import Enum
        from zoneinfo import ZoneInfo                    # on Windows: pip install tzdata


        class Category(str, Enum):
            SECURITY = "security"
            TRANSACTIONAL = "transactional"
            MARKETING = "marketing"


        class PermanentFailure(Exception):
            """The channel can never deliver this (not on WhatsApp, bounced, unsubscribed)."""


        @dataclass(frozen=True)
        class Notification:
            user_id: int
            event: str
            data: dict
            dedup_key: str


        TEMPLATES = {
            "order_shipped": {"category": Category.TRANSACTIONAL, "channels": ["whatsapp", "sms", "email"],
                              "whatsapp": "order_shipped({name}, {order_id}, {eta})",
                              "sms": "Acme: order #{order_id} has shipped, arriving {eta}.",
                              "email": "Hi {name}, order #{order_id} arrives {eta}."},
            "login_code": {"category": Category.SECURITY, "channels": ["whatsapp", "sms"],
                           "whatsapp": "login_code({code})", "sms": "{code} is your Acme code. Never share it."},
            "weekend_sale": {"category": Category.MARKETING, "channels": ["email", "whatsapp"],
                             "email": "Hi {name}, 20% off this weekend.", "whatsapp": "weekend_sale({name})"},
        }


        class FakeChannel:
            def __init__(self, name: str, unreachable: set[str] = frozenset()):
                self.name, self.unreachable, self.sent = name, unreachable, []

            def send(self, address: str, text: str) -> str:
                if address in self.unreachable:
                    raise PermanentFailure(f"{self.name} can't reach {address}")
                self.sent.append((address, text))
                return f"{self.name}-{len(self.sent)}"


        class NotificationService:
            QUIET_START, QUIET_END = time(21, 0), time(9, 0)

            def __init__(self, users: dict, channels: dict, clock):
                self.users, self.channels, self.clock = users, channels, clock
                self.sent_keys: set[str] = set()          # production: a unique column or Redis SET NX
                self.scheduled: list[tuple[datetime, Notification]] = []
                self.log: list[tuple] = []

            def _address(self, user: dict, channel: str) -> str | None:
                if channel == "whatsapp" and user.get("whatsapp_opt_in"):
                    return user.get("phone")
                if channel == "sms" and user.get("phone_verified"):
                    return user.get("phone")
                if channel == "email" and user.get("email_verified"):
                    return user.get("email")
                return None

            def _send_after(self, user: dict, category: Category) -> datetime | None:
                if category is not Category.MARKETING:
                    return None
                local = self.clock().astimezone(ZoneInfo(user["tz"]))
                if self.QUIET_END <= local.time() < self.QUIET_START:
                    return None
                morning = local.replace(hour=9, minute=0, second=0, microsecond=0)
                if local.time() >= self.QUIET_START:
                    morning += timedelta(days=1)
                return morning.astimezone(timezone.utc)

            def notify(self, notification: Notification) -> str:
                if notification.dedup_key in self.sent_keys:
                    return "duplicate"
                spec, user = TEMPLATES[notification.event], self.users[notification.user_id]
                category = spec["category"]
                wait_until = self._send_after(user, category)
                if wait_until is not None:
                    self.scheduled.append((wait_until, notification))
                    return f"scheduled for {wait_until:%Y-%m-%d %H:%M} UTC"
                for channel in spec["channels"]:
                    if category is not Category.SECURITY and not user["prefs"].get((category.value, channel), True):
                        continue                          # the user turned this off
                    if category is Category.MARKETING and not user["prefs"].get((category.value, channel), False):
                        continue                          # marketing needs an explicit opt-in
                    address = self._address(user, channel)
                    if address is None:
                        continue
                    text = spec[channel].format(**{"name": user["name"], **notification.data})
                    try:
                        message_id = self.channels[channel].send(address, text)
                    except PermanentFailure as exc:
                        self.log.append((notification.dedup_key, channel, "failed", str(exc)))
                        continue                          # fall back to the next channel
                    self.log.append((notification.dedup_key, channel, "sent", message_id))
                    self.sent_keys.add(notification.dedup_key)
                    return channel
                self.log.append((notification.dedup_key, None, "undeliverable", ""))
                return "undeliverable"


        now = [datetime(2026, 1, 10, 17, 30, tzinfo=timezone.utc)]                # 23:00 in India
        users = {
            1: {"name": "Asha", "phone": "+919876543210", "email": "asha@example.com", "tz": "Asia/Kolkata",
                "whatsapp_opt_in": True, "phone_verified": True, "email_verified": True,
                "prefs": {("marketing", "email"): True}},
            2: {"name": "Ben", "phone": "+14155550100", "email": "ben@example.com", "tz": "America/Los_Angeles",
                "whatsapp_opt_in": False, "phone_verified": True, "email_verified": True,
                "prefs": {("transactional", "sms"): False}},
        }
        whatsapp = FakeChannel("whatsapp", unreachable={"+919999999999"})
        channels = {"whatsapp": whatsapp, "sms": FakeChannel("sms"), "email": FakeChannel("email")}
        service = NotificationService(users, channels, clock=lambda: now[0])

        shipped = Notification(1, "order_shipped", {"order_id": 1042, "eta": "12 Jan"}, "order_shipped:1042")
        assert service.notify(shipped) == "whatsapp"
        assert service.notify(shipped) == "duplicate"                             # a retried job sends nothing
        assert service.notify(Notification(2, "order_shipped", {"order_id": 77, "eta": "Friday"}, "order_shipped:77")) == "email"
        # Ben has no WhatsApp opt-in and turned off shipping SMS, so email is the only channel left

        users[1]["phone"] = "+919999999999"                                        # not on WhatsApp
        assert service.notify(Notification(1, "login_code", {"code": "482913"}, "login_code:1:a")) == "sms"
        assert ("login_code:1:a", "whatsapp", "failed", "whatsapp can't reach +919999999999") in service.log

        sale = Notification(1, "weekend_sale", {}, "weekend_sale:2026-01:1")
        assert service.notify(sale) == "scheduled for 2026-01-11 03:30 UTC"         # 09:00 in Kolkata tomorrow
        now[0] = datetime(2026, 1, 11, 3, 30, tzinfo=timezone.utc)
        assert service.notify(sale) == "email"                                      # opted in to marketing email only
        assert service.notify(Notification(2, "weekend_sale", {}, "weekend_sale:2026-01:2")) == "undeliverable"
        for entry in service.log:
            print(entry)
        ''',
        [
            question("Where should the decision \"send this on WhatsApp, else SMS\" live?",
                     ["In every controller that sends a message", "In one notification service behind a `notify()` call", "In the database", "In the frontend"], 1,
                     "Centralising routing, templates and preferences means one place to change and test them."),
            question("A marketing message is triggered at 23:00 in the user's time zone. What should happen?",
                     ["Send it now", "Schedule it for the morning in the user's time zone", "Send it by SMS instead", "Drop it permanently"], 1,
                     "Quiet hours delay non-urgent messages; they shouldn't wake people up or be lost."),
            question("A WhatsApp send fails because the number isn't on WhatsApp. What should the handler do with an OTP?",
                     ["Retry WhatsApp every minute", "Treat it as permanent and fall back to SMS", "Give up silently", "Email the support team"], 1,
                     "Permanent failures move to the next channel; only temporary failures retry the same one."),
        ],
    ),
    "int-notification-delivery": lesson(
        "Calling providers directly from a request handler loses messages when the process crashes, sends messages about transactions that rolled back, and keeps users waiting while a provider is slow. Write notifications to an outbox table in the same transaction as the business change, deliver them from workers with retries and a dead-letter state, and track delivery from provider webhooks.",
        [
            section(
                "The transactional outbox",
                "Updating the database and calling a provider are two separate actions that can't share a transaction (the **dual-write problem**). Commit, then send, and a crash in between loses the message. Send, then commit, and a rollback leaves a \"your order shipped\" message for an order that never shipped.\n\n"
                "The **outbox pattern** fixes it: insert the notification as a row in the *same* transaction as the business change. Both commit or neither does. A separate dispatcher reads pending rows and sends them, so delivery is at least once and never \"maybe\". A unique deduplication key stops the same event from queuing twice.",
                r'''
                CREATE TABLE notifications (
                    id                   bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                    user_id              bigint NOT NULL,
                    event                text   NOT NULL,
                    channel              text   NOT NULL,                     -- whatsapp, sms, email, push
                    payload              jsonb  NOT NULL,
                    dedup_key            text   NOT NULL UNIQUE,               -- 'order_shipped:1042:whatsapp'
                    status               text   NOT NULL DEFAULT 'pending',    -- pending, sending, sent, delivered, read, failed, dead
                    attempts             int    NOT NULL DEFAULT 0,
                    next_attempt_at      timestamptz NOT NULL DEFAULT now(),
                    provider_message_id  text   UNIQUE,                        -- wamid, Twilio SID, SES message ID
                    last_error           text,
                    created_at           timestamptz NOT NULL DEFAULT now()
                );
                CREATE INDEX notifications_due ON notifications (next_attempt_at) WHERE status = 'pending';

                -- The business change and the notification commit together
                BEGIN;
                UPDATE orders SET status = 'shipped' WHERE id = 1042;
                INSERT INTO notifications (user_id, event, channel, payload, dedup_key)
                VALUES (7, 'order_shipped', 'whatsapp', '{"order_id": 1042, "eta": "12 Jan"}', 'order_shipped:1042:whatsapp');
                COMMIT;
                ''',
                "sql",
            ),
            section(
                "Workers: claim, send, retry, dead-letter",
                "Workers claim due rows in batches. In PostgreSQL, `FOR UPDATE SKIP LOCKED` lets many workers run at once without grabbing the same row. You can also enqueue a Celery job right after the commit for speed and keep the outbox as the safety net. Each claim acts as a **lease**: a sweeper puts rows stuck in `sending` for more than a few minutes (a crashed worker) back to `pending`.\n\n"
                "Classify every error:\n\n"
                "- **Temporary** (timeout, 429, 5xx): add an attempt and set `next_attempt_at` with exponential backoff.\n"
                "- **Permanent** (invalid number, unsubscribed, template rejected): mark `failed` and let the notification service fall back to another channel.\n"
                "- **Too many attempts**: mark `dead` and alert a person.\n\n"
                "Use separate queues or priorities so an OTP never waits behind a million-message marketing campaign.",
                r'''
                -- Each worker claims a batch; SKIP LOCKED makes concurrent workers take different rows
                UPDATE notifications
                SET status = 'sending', attempts = attempts + 1
                WHERE id IN (
                    SELECT id FROM notifications
                    WHERE status = 'pending' AND next_attempt_at <= now()
                    ORDER BY next_attempt_at
                    LIMIT 50
                    FOR UPDATE SKIP LOCKED
                )
                RETURNING id, channel, payload, attempts;

                -- A temporary failure: back to pending with exponential backoff (30 s, 60 s, 120 s...)
                UPDATE notifications
                SET status = 'pending', last_error = $2,
                    next_attempt_at = now() + interval '30 seconds' * power(2, attempts - 1)
                WHERE id = $1;
                ''',
                "sql",
            ),
            section(
                "Track delivery from provider webhooks",
                "Save the provider's message ID when a send succeeds; every status webhook refers to it. WhatsApp reports `sent`, `delivered`, `read` and `failed`; Twilio reports `delivered` and `undelivered`; email providers report deliveries, bounces and complaints. Apply statuses only forward, because they arrive out of order. A very fast provider can even report a status before you've saved the ID, so keep unmatched statuses briefly and apply them again.\n\n"
                "The table now answers operational questions: delivery rate per channel and provider, median time to deliver, the most common error codes, and cost. For an in-app notification centre, store the notification and push it to open browsers over server-sent events or WebSockets.",
                r'''
                RANK = {"pending": 0, "sending": 1, "sent": 2, "delivered": 3, "read": 4, "failed": 5, "bounced": 5}


                def on_provider_status(db, provider_message_id: str, status: str, error: str | None = None) -> bool:
                    row = db.execute("SELECT id, status FROM notifications WHERE provider_message_id = ?",
                                     (provider_message_id,)).fetchone()
                    if row is None:
                        return False                       # unknown yet: keep it and apply it again shortly
                    if RANK[status] > RANK[row[1]]:        # only move forward
                        db.execute("UPDATE notifications SET status = ?, last_error = ? WHERE id = ?", (status, error, row[0]))
                    return True
                ''',
            ),
        ],
        [
            "Never call providers inside the business transaction: insert an outbox row in the same transaction instead.",
            "Dispatch from workers that claim rows safely (`FOR UPDATE SKIP LOCKED`) and recover rows from crashed workers.",
            "Retry temporary errors with backoff, fall back on permanent ones, and dead-letter after too many attempts.",
            "Keep OTPs and other urgent messages in a higher-priority queue than bulk campaigns.",
            "Store provider message IDs, apply status webhooks only forward, and measure delivery rate, latency and cost.",
        ],
        r'''
        import json
        import sqlite3


        class TemporaryError(Exception):
            pass


        class PermanentError(Exception):
            pass


        db = sqlite3.connect(":memory:")
        db.executescript("""
            CREATE TABLE orders (id INTEGER PRIMARY KEY, status TEXT NOT NULL);
            CREATE TABLE notifications (
                id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL,
                channel TEXT NOT NULL,
                payload TEXT NOT NULL,
                dedup_key TEXT NOT NULL UNIQUE,
                status TEXT NOT NULL DEFAULT 'pending',
                attempts INTEGER NOT NULL DEFAULT 0,
                next_attempt_at REAL NOT NULL DEFAULT 0,
                provider_message_id TEXT UNIQUE,
                last_error TEXT
            );
            INSERT INTO orders VALUES (1042, 'paid'), (1043, 'paid');
        """)
        now = [1000.0]
        FALLBACK = {"whatsapp": "sms", "sms": "email"}
        MAX_ATTEMPTS = 4
        RANK = {"pending": 0, "sending": 1, "sent": 2, "delivered": 3, "read": 4, "failed": 5, "dead": 5}


        def ship(order_id: int, user_id: int, fail_after_insert: bool = False) -> None:
            with db:                                       # one transaction: both writes or neither
                db.execute("UPDATE orders SET status = 'shipped' WHERE id = ?", (order_id,))
                db.execute("INSERT OR IGNORE INTO notifications (user_id, channel, payload, dedup_key) VALUES (?, ?, ?, ?)",
                           (user_id, "whatsapp", json.dumps({"order_id": order_id}), f"order_shipped:{order_id}:whatsapp"))
                if fail_after_insert:
                    raise RuntimeError("the warehouse API failed; roll everything back")


        class FakeProviders:
            def __init__(self):
                self.plan: dict[str, list] = {}            # channel -> outcomes to replay, then success
                self.sent: list[tuple[str, dict]] = []

            def send(self, channel: str, payload: dict) -> str:
                outcomes = self.plan.get(channel, [])
                if outcomes:
                    outcome = outcomes.pop(0)
                    if outcome == "temporary":
                        raise TemporaryError(f"{channel} timed out")
                    raise PermanentError(f"{channel} can't reach this user")
                self.sent.append((channel, payload))
                return f"{channel}-msg-{len(self.sent)}"


        def dispatch(providers: FakeProviders) -> None:
            with db:
                due = db.execute("SELECT id, user_id, channel, payload, dedup_key, attempts FROM notifications "
                                 "WHERE status = 'pending' AND next_attempt_at <= ? ORDER BY id", (now[0],)).fetchall()
                db.executemany("UPDATE notifications SET status = 'sending', attempts = attempts + 1 WHERE id = ?",
                               [(row[0],) for row in due])
            for row_id, user_id, channel, payload, dedup_key, attempts in due:
                attempts += 1
                try:
                    message_id = providers.send(channel, json.loads(payload))
                except TemporaryError as exc:
                    status = "dead" if attempts >= MAX_ATTEMPTS else "pending"
                    with db:
                        db.execute("UPDATE notifications SET status = ?, last_error = ?, next_attempt_at = ? WHERE id = ?",
                                   (status, str(exc), now[0] + 30 * 2 ** (attempts - 1), row_id))
                except PermanentError as exc:
                    with db:
                        db.execute("UPDATE notifications SET status = 'failed', last_error = ? WHERE id = ?", (str(exc), row_id))
                        if channel in FALLBACK:            # try the next channel as a new outbox row
                            fallback = FALLBACK[channel]
                            db.execute("INSERT OR IGNORE INTO notifications (user_id, channel, payload, dedup_key) "
                                       "VALUES (?, ?, ?, ?)", (user_id, fallback, payload,
                                                               dedup_key.rsplit(":", 1)[0] + ":" + fallback))
                else:
                    with db:
                        db.execute("UPDATE notifications SET status = 'sent', provider_message_id = ? WHERE id = ?",
                                   (message_id, row_id))


        def on_status(provider_message_id: str, status: str) -> None:
            with db:
                row = db.execute("SELECT id, status FROM notifications WHERE provider_message_id = ?",
                                 (provider_message_id,)).fetchone()
                if row and RANK[status] > RANK[row[1]]:
                    db.execute("UPDATE notifications SET status = ? WHERE id = ?", (status, row[0]))


        def rows() -> list[tuple]:
            return db.execute("SELECT dedup_key, status, attempts FROM notifications ORDER BY id").fetchall()


        # A rolled-back transaction leaves no order change and no message
        try:
            ship(1043, 8, fail_after_insert=True)
        except RuntimeError:
            pass
        assert db.execute("SELECT status FROM orders WHERE id = 1043").fetchone() == ("paid",) and rows() == []

        # Ship twice (a retried request): one notification. WhatsApp times out once, then succeeds.
        ship(1042, 7)
        ship(1042, 7)
        providers = FakeProviders()
        providers.plan["whatsapp"] = ["temporary"]
        dispatch(providers)
        assert rows() == [("order_shipped:1042:whatsapp", "pending", 1)]
        dispatch(providers)                               # not due yet: backoff
        assert providers.sent == []
        now[0] += 30
        dispatch(providers)
        assert rows() == [("order_shipped:1042:whatsapp", "sent", 2)]

        # Statuses arrive out of order and only move forward
        on_status("whatsapp-msg-1", "read")
        on_status("whatsapp-msg-1", "delivered")
        assert rows()[0][1] == "read"

        # A permanent failure falls back to SMS; an SMS that keeps timing out is dead-lettered
        ship(1043, 8)
        providers.plan.update(whatsapp=["permanent"], sms=["temporary"] * 10)
        for _ in range(6):
            dispatch(providers)
            now[0] += 1000
        assert rows()[1:] == [("order_shipped:1043:whatsapp", "failed", 1), ("order_shipped:1043:sms", "dead", MAX_ATTEMPTS)]
        for row in rows():
            print(row)
        ''',
        [
            question("Why insert the notification in the same database transaction as the order update?",
                     ["It's faster", "So both commit or neither does: no lost messages, and no messages about rolled-back changes",
                      "Providers require it", "To encrypt the message"], 1,
                     "That is the outbox pattern's guarantee, which a direct provider call inside the request can't give."),
            question("What does `FOR UPDATE SKIP LOCKED` give a pool of notification workers?",
                     ["Faster sending", "Each worker claims different rows without blocking or double-sending", "Automatic retries", "Encryption"], 1,
                     "Rows locked by one worker are skipped by the others, so the work spreads safely."),
            question("A WhatsApp `delivered` status arrives after you recorded `read`. What should happen?",
                     ["Overwrite it with delivered", "Ignore it: statuses only move forward", "Resend the message", "Mark it failed"], 1,
                     "Webhooks arrive out of order; ranking statuses keeps the most advanced one."),
        ],
    ),
    "int-testing": lesson(
        "Tests must never send real messages or charge real cards, yet they must prove your code speaks each provider's API correctly. Mock HTTP at the boundary with respx, use fakes in business-logic tests, sign webhook fixtures with test secrets, and run a few smoke tests against provider sandboxes.",
        [
            section(
                "Mock HTTP at the boundary with respx",
                "`respx` intercepts httpx requests. Declare a route with the URL and method, choose the response, then assert what your adapter sent. Adapter tests check three things: the **request shape** (URL, auth header, body), **response parsing**, and **error mapping** (a 400 becomes a clear exception; a 503 is retried). `httpx.MockTransport`, used in the earlier lessons, does the same job without an extra package.",
                r'''
                # pip install pytest respx
                import json

                import httpx
                import pytest
                import respx

                GRAPH = "https://graph.facebook.com/v23.0/1234567890/messages"


                @respx.mock
                def test_send_template_posts_the_right_payload():
                    route = respx.post(GRAPH).mock(return_value=httpx.Response(200, json={"messages": [{"id": "wamid.T1"}]}))
                    client = WhatsAppClient("test-token", "1234567890")

                    assert client.send_template("+919876543210", "order_shipped", "en", ["Asha", "1042", "12 Jan"]) == "wamid.T1"

                    request = route.calls.last.request
                    assert request.headers["Authorization"] == "Bearer test-token"
                    body = json.loads(request.content)
                    assert body["to"] == "919876543210" and body["template"]["name"] == "order_shipped"


                @respx.mock
                def test_unknown_template_raises_a_clear_error():
                    respx.post(GRAPH).mock(return_value=httpx.Response(
                        404, json={"error": {"code": 132001, "message": "Template name does not exist in the translation"}}))
                    with pytest.raises(WhatsAppError) as error:
                        WhatsAppClient("test-token", "1234567890").send_template("+919876543210", "nope")
                    assert error.value.code == 132001
                ''',
            ),
            section(
                "Fakes for business logic, signed fixtures for webhooks",
                "Tests of business rules (notification routing, OTP limits, refunds) shouldn't care about HTTP. Give them an in-memory fake that implements the same interface, records what was sent and can be told to fail. In FastAPI, swap it in with `app.dependency_overrides`.\n\n"
                "For webhooks, save real payloads from a sandbox as fixture files, sign them with a test secret using the provider's algorithm, and POST them with `TestClient`. Cover a valid event, a bad signature, a duplicate and an out-of-order event.",
                r'''
                import hashlib
                import hmac
                from pathlib import Path

                from fastapi.testclient import TestClient


                class FakeSms:
                    def __init__(self, fail_with: Exception | None = None):
                        self.sent, self.fail_with = [], fail_with

                    def send(self, to: str, text: str) -> str:
                        if self.fail_with:
                            raise self.fail_with
                        self.sent.append((to, text))
                        return f"SM-fake-{len(self.sent)}"


                def test_otp_is_sent_by_sms():
                    fake = FakeSms()
                    app.dependency_overrides[get_sms_sender] = lambda: fake     # replaces the real Twilio adapter
                    try:
                        response = TestClient(app).post("/otp/send", json={"destination": "+919876543210", "channel": "sms"})
                    finally:
                        app.dependency_overrides.clear()
                    assert response.status_code == 202 and fake.sent[0][0] == "+919876543210"


                def test_captured_webhook_marks_the_order_paid():
                    body = Path("tests/fixtures/razorpay_payment_captured.json").read_bytes()   # saved from the sandbox
                    signature = hmac.new(b"test_webhook_secret", body, hashlib.sha256).hexdigest()
                    response = TestClient(app).post("/webhooks/razorpay", content=body, headers={
                        "X-Razorpay-Signature": signature, "x-razorpay-event-id": "evt_test_1",
                        "Content-Type": "application/json"})
                    assert response.status_code == 200
                ''',
            ),
            section(
                "Sandboxes and test modes",
                "Every provider offers a safe environment; use it for manual testing and a few automated smoke tests:\n\n"
                "- **Razorpay**: test-mode keys (`rzp_test_...`), test cards, and the UPI IDs `success@razorpay` and `failure@razorpay`. Webhooks fire in test mode too.\n"
                "- **Stripe**: `sk_test_` keys, the card `4242 4242 4242 4242`, and the CLI: `stripe listen --forward-to localhost:8000/webhooks/stripe` and `stripe trigger payment_intent.succeeded`.\n"
                "- **Twilio**: test credentials send nothing and accept magic numbers such as `+15005550006`; trial accounts only text verified numbers.\n"
                "- **WhatsApp**: the free test number messages up to five verified recipients.\n"
                "- **Email**: Mailpit locally; Amazon SES's mailbox simulator (`success@simulator.amazonses.com`, `bounce@simulator.amazonses.com`).\n\n"
                "Run sandbox tests nightly or before a release, not on every commit, and skip them when credentials aren't set.",
                r'''
                import os

                import pytest

                sandbox = pytest.mark.skipif(not os.environ.get("RAZORPAY_TEST_KEY_ID"), reason="sandbox credentials not set")


                @sandbox
                def test_razorpay_sandbox_creates_an_order():
                    import razorpay

                    client = razorpay.Client(auth=(os.environ["RAZORPAY_TEST_KEY_ID"], os.environ["RAZORPAY_TEST_KEY_SECRET"]))
                    order = client.order.create({"amount": 100, "currency": "INR", "receipt": "smoke-test"})
                    assert order["status"] == "created" and order["amount"] == 100
                ''',
            ),
        ],
        [
            "Never call real providers from unit tests; mock HTTP at the adapter boundary with respx or `MockTransport`.",
            "Test adapters for request shape, response parsing and error mapping.",
            "Use in-memory fakes (swapped in with `dependency_overrides`) when testing business rules.",
            "Test webhooks with saved payloads signed by a test secret: valid, forged, duplicate and out of order.",
            "Smoke-test against sandboxes (Razorpay test mode, Stripe CLI, Twilio test credentials) nightly, skipping when keys are absent.",
        ],
        r'''
        import hashlib
        import hmac
        import json

        import httpx                     # pip install httpx respx fastapi
        import respx
        from fastapi import Depends, FastAPI, HTTPException, Request
        from fastapi.testclient import TestClient


        # --- The code under test -------------------------------------------------------------
        class SmsError(Exception):
            def __init__(self, status: int, code: int | None):
                super().__init__(f"SMS failed with {status} (code {code})")
                self.status, self.code = status, code


        class TwilioSms:
            def __init__(self, sid: str, token: str, sender: str):
                self.sender = sender
                self.http = httpx.Client(base_url=f"https://api.twilio.com/2010-04-01/Accounts/{sid}", auth=(sid, token))

            def send(self, to: str, text: str) -> str:
                response = self.http.post("/Messages.json", data={"To": to, "From": self.sender, "Body": text})
                if response.is_error:
                    raise SmsError(response.status_code, response.json().get("code"))
                return response.json()["sid"]


        def get_sms():                                   # the production dependency
            return TwilioSms("AC" + "0" * 32, "token", "+14155550100")


        WEBHOOK_SECRET = b"test_webhook_secret"
        paid_orders: set[str] = set()
        app = FastAPI()


        @app.post("/orders/{order_id}/shipped")
        def order_shipped(order_id: int, sms=Depends(get_sms)) -> dict:
            return {"sid": sms.send("+919876543210", f"Order #{order_id} has shipped.")}


        @app.post("/webhooks/razorpay")
        async def razorpay_webhook(request: Request) -> dict:
            body = await request.body()
            expected = hmac.new(WEBHOOK_SECRET, body, hashlib.sha256).hexdigest()
            if not hmac.compare_digest(expected, request.headers.get("X-Razorpay-Signature", "")):
                raise HTTPException(400, "invalid signature")
            event = json.loads(body)
            if event["event"] == "payment.captured":
                paid_orders.add(event["payload"]["payment"]["entity"]["order_id"])
            return {"ok": True}


        # --- Tests (they also run under pytest) ------------------------------------------------
        TWILIO_URL = "https://api.twilio.com/2010-04-01/Accounts/" + "AC" + "0" * 32 + "/Messages.json"


        @respx.mock
        def test_twilio_adapter_sends_form_fields_with_basic_auth():
            route = respx.post(TWILIO_URL).mock(return_value=httpx.Response(201, json={"sid": "SM123", "status": "queued"}))
            assert get_sms().send("+919876543210", "Hi") == "SM123"
            request = route.calls.last.request
            assert request.headers["Authorization"].startswith("Basic ")
            assert dict(httpx.QueryParams(request.content.decode())) == {"To": "+919876543210", "From": "+14155550100", "Body": "Hi"}


        @respx.mock
        def test_twilio_errors_become_sms_errors():
            respx.post(TWILIO_URL).mock(return_value=httpx.Response(400, json={"code": 21211, "message": "Invalid 'To' Phone Number"}))
            try:
                get_sms().send("+91123", "Hi")
                raise AssertionError("expected SmsError")
            except SmsError as exc:
                assert exc.status == 400 and exc.code == 21211


        class FakeSms:
            def __init__(self):
                self.sent = []

            def send(self, to: str, text: str) -> str:
                self.sent.append((to, text))
                return f"fake-{len(self.sent)}"


        def test_shipping_uses_the_sms_dependency():
            fake = FakeSms()
            app.dependency_overrides[get_sms] = lambda: fake
            try:
                response = TestClient(app).post("/orders/1042/shipped")
            finally:
                app.dependency_overrides.clear()
            assert response.json() == {"sid": "fake-1"} and fake.sent == [("+919876543210", "Order #1042 has shipped.")]


        FIXTURE = json.dumps({"entity": "event", "event": "payment.captured", "contains": ["payment"],
                              "payload": {"payment": {"entity": {"id": "pay_T1", "order_id": "order_T1", "amount": 100,
                                                                 "currency": "INR", "status": "captured"}}}}).encode()


        def test_signed_webhook_is_accepted_and_forged_one_rejected():
            client = TestClient(app)
            good = hmac.new(WEBHOOK_SECRET, FIXTURE, hashlib.sha256).hexdigest()
            assert client.post("/webhooks/razorpay", content=FIXTURE, headers={"X-Razorpay-Signature": good}).status_code == 200
            assert "order_T1" in paid_orders
            forged = hmac.new(b"guess", FIXTURE, hashlib.sha256).hexdigest()
            assert client.post("/webhooks/razorpay", content=FIXTURE, headers={"X-Razorpay-Signature": forged}).status_code == 400


        @respx.mock
        def test_no_real_http_escapes():
            try:
                httpx.get("https://api.razorpay.com/v1/orders")          # no route defined: respx blocks it
                raise AssertionError("a real request got through")
            except respx.models.AllMockedAssertionError:
                pass


        tests = [value for name, value in list(globals().items()) if name.startswith("test_")]
        for test in tests:
            test()
            print("passed:", test.__name__)
        ''',
        [
            question("What should a unit test for your WhatsApp adapter check?",
                     ["That a real message arrives on your phone", "The request it sends (URL, auth, body), how it parses responses, and how it maps errors",
                      "Meta's uptime", "Only that it doesn't crash"], 1,
                     "With HTTP mocked, you can check exactly what the adapter sends and how it handles each kind of response."),
            question("How do you replace the real SMS adapter with a fake in a FastAPI test?",
                     ["Edit the production code", "Set `app.dependency_overrides[get_sms] = lambda: fake`", "Unset the API key", "Use a different port"], 1,
                     "Dependency overrides swap a dependency for the duration of the test without touching the app's code."),
            question("When should tests run against provider sandboxes?",
                     ["On every commit, for every test", "In a few smoke tests, nightly or before release, skipped when credentials aren't set",
                      "Never", "Only in production"], 1,
                     "Sandbox calls are slow and can be flaky; keep most tests offline and use sandboxes to confirm the real integration."),
        ],
    ),
    "int-production": lesson(
        "In production, providers have outages, rate limits and price changes, keys leak, and regulators have rules. Protect yourself with circuit breakers and failover, throttle outbound traffic, measure delivery and cost, keep personal data out of logs, and keep a checklist for secrets, consent and compliance.",
        [
            section(
                "Circuit breakers and failover",
                "When a provider goes down, every call waits for its timeout and retries pile up, slowing your whole system. A **circuit breaker** counts consecutive failures. After a threshold it **opens** and fails fast without calling the provider. After a cooldown it goes **half-open** and lets one trial call through; success **closes** it again, failure re-opens it.\n\n"
                "Pair breakers with **failover** to a second provider: Amazon SES to Resend, Twilio to MSG91, WhatsApp to SMS. That only works because each provider sits behind the same interface.",
                r'''
                import time


                class CircuitOpen(Exception):
                    pass


                class CircuitBreaker:
                    def __init__(self, threshold: int = 5, cooldown: float = 30.0, clock=time.monotonic):
                        self.threshold, self.cooldown, self.clock = threshold, cooldown, clock
                        self.failures, self.opened_at = 0, None

                    def call(self, func, *args, **kwargs):
                        if self.opened_at is not None:
                            if self.clock() - self.opened_at < self.cooldown:
                                raise CircuitOpen("provider unavailable, failing fast")
                            self.opened_at = None                  # half-open: allow one trial call
                            self.failures = self.threshold - 1     # a single failure re-opens it
                        try:
                            result = func(*args, **kwargs)
                        except Exception:
                            self.failures += 1
                            if self.failures >= self.threshold:
                                self.opened_at = self.clock()
                            raise
                        self.failures = 0
                        return result
                ''',
            ),
            section(
                "Rate limits, cost and observability",
                "Providers limit throughput. The WhatsApp Cloud API allows about 80 messages per second per business number by default, Twilio queues messages per sender, and SES has a per-second sending rate. Throttle outbound traffic per provider with a token bucket, especially for campaigns.\n\n"
                "Measure everything: messages sent, delivered and failed per channel and provider, time to deliver, error codes, webhook lag, cost per message, and cost per *verified* OTP. Alert on a falling delivery rate, a spending spike or an open circuit. Log with message IDs, but mask phone numbers and email addresses, and never log OTPs, access tokens or card data.",
                r'''
                import re
                import time


                class TokenBucket:
                    """Allow `rate` sends per second on average, with bursts up to `capacity`."""

                    def __init__(self, rate: float, capacity: int, clock=time.monotonic):
                        self.rate, self.capacity, self.clock = rate, capacity, clock
                        self.tokens, self.updated = float(capacity), clock()

                    def try_acquire(self) -> bool:
                        now = self.clock()
                        self.tokens = min(self.capacity, self.tokens + (now - self.updated) * self.rate)
                        self.updated = now
                        if self.tokens >= 1:
                            self.tokens -= 1
                            return True
                        return False                          # wait, or requeue the message


                def mask(text: str) -> str:
                    text = re.sub(r"\+?\d[\d\s-]{5,}(\d{4})", r"******\1", text)                  # phone: keep last 4
                    return re.sub(r"([A-Za-z0-9._%+-])[A-Za-z0-9._%+-]*@", r"\1***@", text)     # email: keep first letter


                print(mask("sent OTP to +91 98765 43210 and asha@example.com"))   # sent OTP to ******3210 and a***@example.com
                ''',
            ),
            section(
                "Security and compliance checklist",
                "Before going live with real customers and real money:\n\n"
                "- **Secrets**: kept in a secrets manager or your host's environment settings, with separate test and live keys, least-privilege tokens (a WhatsApp system user, Stripe restricted keys), rotation after leaks or staff changes, and secret scanning on the repository.\n"
                "- **Webhooks**: HTTPS only, every signature verified, every event deduplicated, every handler idempotent.\n"
                "- **Payments**: hosted checkout so card data never touches your servers (the lightest PCI DSS scope), no stored card numbers (in India, RBI rules allow only network tokens), amounts decided on the server, and daily reconciliation.\n"
                "- **Messaging consent**: WhatsApp opt-in recorded, STOP and unsubscribe honoured quickly, DLT templates in India, 10DLC registration in the US, and marketing only with consent and within allowed hours.\n"
                "- **Personal data**: under India's DPDP Act 2023 and the EU's GDPR, collect only what you need, say why, honour deletion requests, sign data-processing agreements with providers, and delete message bodies after a set period while keeping IDs and statuses.\n"
                "- **Operations**: subscribe to providers' status pages, write runbooks for outages, and set budgets with spending alerts.",
                r'''
                def check_production_config(env: dict[str, str]) -> list[str]:
                    """Run at startup; refuse to start in production if anything is wrong."""
                    problems = []
                    if env.get("APP_ENV") == "production":
                        if env.get("RAZORPAY_KEY_ID", "").startswith("rzp_test_"):
                            problems.append("a Razorpay test key is configured in production")
                        if env.get("STRIPE_SECRET_KEY", "").startswith("sk_test_"):
                            problems.append("a Stripe test key is configured in production")
                        for name in ("RAZORPAY_WEBHOOK_SECRET", "WHATSAPP_APP_SECRET", "OTP_PEPPER"):
                            if len(env.get(name, "")) < 16:
                                problems.append(f"{name} is missing or too short")
                    return problems
                ''',
            ),
        ],
        [
            "Wrap each provider in a circuit breaker so outages fail fast instead of piling up timeouts.",
            "Fail over to a second provider or channel, which is easy when each provider sits behind one interface.",
            "Throttle outbound traffic per provider with a token bucket, especially for campaigns.",
            "Track delivery rate, latency, error codes and cost, and mask phone numbers and emails in logs; never log OTPs or tokens.",
            "Keep secrets, webhooks, payments, consent (DLT, opt-in, STOP) and personal data (DPDP, GDPR) on a go-live checklist.",
        ],
        r'''
        import re


        class CircuitOpen(Exception):
            pass


        class ProviderDown(Exception):
            pass


        class CircuitBreaker:
            def __init__(self, threshold: int, cooldown: float, clock):
                self.threshold, self.cooldown, self.clock = threshold, cooldown, clock
                self.failures, self.opened_at = 0, None

            @property
            def state(self) -> str:
                if self.opened_at is None:
                    return "closed"
                return "open" if self.clock() - self.opened_at < self.cooldown else "half-open"

            def call(self, func, *args):
                if self.state == "open":
                    raise CircuitOpen("failing fast")
                if self.state == "half-open":
                    self.opened_at, self.failures = None, self.threshold - 1
                try:
                    result = func(*args)
                except Exception:
                    self.failures += 1
                    if self.failures >= self.threshold:
                        self.opened_at = self.clock()
                    raise
                self.failures = 0
                return result


        class TokenBucket:
            def __init__(self, rate: float, capacity: int, clock):
                self.rate, self.capacity, self.clock = rate, capacity, clock
                self.tokens, self.updated = float(capacity), clock()

            def try_acquire(self) -> bool:
                now = self.clock()
                self.tokens = min(self.capacity, self.tokens + (now - self.updated) * self.rate)
                self.updated = now
                if self.tokens >= 1:
                    self.tokens -= 1
                    return True
                return False


        def mask(text: str) -> str:
            text = re.sub(r"\+?\d[\d\s-]{5,}(\d{4})", r"******\1", text)
            return re.sub(r"([A-Za-z0-9._%+-])[A-Za-z0-9._%+-]*@", r"\1***@", text)


        class FakeEmailProvider:
            def __init__(self, name: str):
                self.name, self.down, self.calls = name, False, 0

            def send(self, to: str, subject: str) -> str:
                self.calls += 1
                if self.down:
                    raise ProviderDown(f"{self.name} returned 503")
                return f"{self.name}-{self.calls}"


        class FailoverSender:
            """Try providers in order, skipping any whose circuit is open."""

            def __init__(self, providers: list, clock, logs: list):
                self.providers = [(provider, CircuitBreaker(3, 60, clock)) for provider in providers]
                self.logs = logs

            def send(self, to: str, subject: str) -> str:
                for provider, breaker in self.providers:
                    try:
                        message_id = breaker.call(provider.send, to, subject)
                    except (CircuitOpen, ProviderDown) as exc:
                        self.logs.append(mask(f"{provider.name} skipped for {to}: {exc}"))
                        continue
                    self.logs.append(mask(f"sent {message_id} to {to}"))
                    return message_id
                raise ProviderDown("all email providers are down")


        now = [0.0]
        logs: list[str] = []
        ses, resend = FakeEmailProvider("ses"), FakeEmailProvider("resend")
        sender = FailoverSender([ses, resend], clock=lambda: now[0], logs=logs)

        assert sender.send("asha@example.com", "Receipt") == "ses-1"
        ses.down = True
        for _ in range(3):
            assert sender.send("asha@example.com", "Receipt").startswith("resend-")   # failover while SES fails
        assert ses.calls == 4 and sender.providers[0][1].state == "open"

        sender.send("asha@example.com", "Receipt")
        assert ses.calls == 4                                       # open circuit: SES isn't even called

        now[0] += 61
        ses.down = False
        assert sender.providers[0][1].state == "half-open"
        assert sender.send("asha@example.com", "Receipt") == "ses-5"                # the trial call succeeds
        assert sender.providers[0][1].state == "closed"

        bucket = TokenBucket(rate=80, capacity=80, clock=lambda: now[0])           # about 80 messages per second
        assert sum(bucket.try_acquire() for _ in range(100)) == 80                 # the burst is capped
        now[0] += 0.5
        assert sum(bucket.try_acquire() for _ in range(100)) == 40                 # refilled at 80 per second

        assert mask("OTP sent to +91 98765 43210") == "OTP sent to ******3210"
        assert all("asha@" not in line for line in logs)
        for line in logs:
            print(line)
        ''',
        [
            question("What does an open circuit breaker do when your code tries to call the provider?",
                     ["Retries ten times", "Fails immediately without calling the provider, until the cooldown passes", "Calls a random provider", "Queues the call forever"], 1,
                     "Failing fast protects your system from piling up timeouts while the provider recovers."),
            question("Which is safe to write to your application logs?",
                     ["The OTP you sent", "The provider's message ID and a masked phone number such as ******3210", "The full card number", "The WhatsApp access token"], 1,
                     "Message IDs and masked contact details are enough to debug; secrets and full personal data don't belong in logs."),
            question("Why does a token bucket suit sending a large WhatsApp campaign?",
                     ["It encrypts messages", "It keeps the send rate under the provider's throughput limit while allowing short bursts", "It removes the need for templates", "It makes messages free"], 1,
                     "Throttling avoids rate-limit errors and keeps your number's quality and limits healthy."),
        ],
    ),
}

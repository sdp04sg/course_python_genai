"""Backend coding interview problems for Third-Party Integrations.

Each solution is standard-library Python followed by its tests (plain asserts), so it runs anywhere
and in this app's test suite.
"""

from app.content._build import problem, section

WEBHOOKS = "Webhooks"
RELIABILITY = "Reliability"
MESSAGING = "Messaging"
OTP = "OTP and verification"
PAYMENTS = "Payments"
NOTIFICATIONS = "Notifications"


def build(
    id: str,
    title: str,
    difficulty: str,
    category: str,
    tags: list[str],
    lessons: list[str],
    prompt: str,
    hints: list[str],
    approach: str,
    code: str,
    look_for: str,
    follow_ups: str,
    examples: str | None = None,
) -> dict:
    return problem(
        id,
        title,
        difficulty,
        category,
        prompt,
        hints,
        [
            section("Approach", approach),
            section("Python solution and tests", "The solution first, then its tests as plain asserts. Run it with `python solution.py`.", code),
            section("What interviewers look for", look_for),
            section("Follow-up questions", follow_ups),
        ],
        lessons,
        examples=examples,
        tags=tags,
    )


PROBLEMS = [
    build(
        "int-verify-signed-webhook", "Verify a Signed Webhook with Secret Rotation", "Easy", WEBHOOKS,
        ["HMAC", "Security"], ["int-webhooks", "int-payments-webhooks"],
        "A payment provider signs each webhook with a header such as `t=1767960000,v1=5257a8...`. The signature is the hex HMAC-SHA256 of `\"{t}.\"` followed by the raw body, keyed with your webhook secret. During secret rotation the provider may send several `v1=` signatures, and you may have two active secrets.\n\n"
        "Write `verify_webhook(payload, header, secrets, now, tolerance=300) -> bool`. Return `True` only when the header is well formed, the timestamp is within `tolerance` seconds of `now`, and any `v1` signature matches any active secret. Ignore unknown schemes such as `v0`. Never raise on malformed input.",
        [
            "Parse the header into one timestamp and a list of signatures; reject a missing or repeated `t`.",
            "Compute the expected signature for each secret and compare with `hmac.compare_digest` on bytes.",
            "Check the timestamp before comparing signatures, so old replayed requests fail.",
        ],
        "Split the header on commas and each part on the first `=`. Keep exactly one numeric `t`, collect every `v1`, and ignore other schemes so the provider can add new ones. Reject the request when the timestamp is outside the tolerance window, which blocks replays of captured requests. Then compute the HMAC of `t.` plus the raw payload for every active secret and compare each against every received signature in constant time. Compare *bytes*: `hmac.compare_digest` raises `TypeError` on non-ASCII strings, and that would turn attacker input into a 500 error.",
        r'''
        import hashlib
        import hmac


        def sign(payload: bytes, secret: str, timestamp: int) -> str:
            return hmac.new(secret.encode(), f"{timestamp}.".encode() + payload, hashlib.sha256).hexdigest()


        def verify_webhook(payload: bytes, header: str | None, secrets: list[str], now: int, tolerance: int = 300) -> bool:
            if not header or not secrets:
                return False
            timestamp, signatures = None, []
            for part in header.split(","):
                key, sep, value = part.strip().partition("=")
                if not sep:
                    return False
                if key == "t":
                    if timestamp is not None or not value.isdigit():
                        return False
                    timestamp = int(value)
                elif key == "v1":
                    signatures.append(value.encode())
                # Other schemes (v0, v2...) are ignored, so the provider can introduce new ones.
            if timestamp is None or not signatures or abs(now - timestamp) > tolerance:
                return False
            expected = [sign(payload, secret, timestamp).encode() for secret in secrets]
            return any(hmac.compare_digest(e, s) for e in expected for s in signatures)


        payload = b'{"id":"evt_1","type":"payment.captured"}'
        now = 1_767_960_000
        good = sign(payload, "whsec_new", now)

        assert verify_webhook(payload, f"t={now},v1={good}", ["whsec_new"], now)
        old = sign(payload, "whsec_old", now)
        assert verify_webhook(payload, f"t={now},v1={old}", ["whsec_new", "whsec_old"], now)   # both secrets active
        assert verify_webhook(payload, f"t={now},v1={'0' * 64},v1={good}", ["whsec_new"], now)   # two signatures
        assert verify_webhook(payload, f"t={now},v0=legacy,v1={good}", ["whsec_new"], now)      # unknown scheme

        assert not verify_webhook(payload + b" ", f"t={now},v1={good}", ["whsec_new"], now)      # body changed
        assert not verify_webhook(payload, f"t={now},v1={good}", ["whsec_new"], now + 301)       # too old
        stale = now - 301
        assert not verify_webhook(payload, f"t={stale},v1={sign(payload, 'whsec_new', stale)}", ["whsec_new"], now)
        assert not verify_webhook(payload, f"t={now},v1={good}", ["whsec_rotated_out"], now)
        for header in [None, "", "garbage", f"t=abc,v1={good}", f"v1={good}", f"t={now}",
                       f"t={now},t={now},v1={good}", f"t={now},v1=ü{good}"]:
            assert not verify_webhook(payload, header, ["whsec_new"], now), header
        print("all webhook signature checks pass")
        ''',
        "Signing the raw bytes rather than parsed JSON, constant-time comparison, replay protection with a timestamp window, and support for secret rotation with several signatures and secrets. Strong candidates treat every malformed header as a clean `False` rather than an exception, and know that `compare_digest` rejects non-ASCII strings.",
        "- How would you rotate the webhook secret with zero downtime?\n"
        "- Why is a timestamp window not enough on its own to prevent replays? (Add event-ID deduplication.)\n"
        "- How does Twilio's signature scheme differ (URL plus sorted form fields, HMAC-SHA1)?\n"
        "- Where should verification live in a FastAPI app: middleware, a dependency, or the handler?",
        examples=r"""
        verify_webhook(b'{"id":"evt_1"}', "t=1767960000,v1=<hex>", ["whsec_new"], now=1767960100)   -> True
        verify_webhook(b'{"id":"evt_1"}', "t=1767960000,v1=<hex>", ["whsec_new"], now=1767960400)   -> False (stale)
        verify_webhook(b'{"id":"evt_1"}', "garbage", ["whsec_new"], now=1767960000)                 -> False
        """,
    ),
    build(
        "int-retry-policy", "Retry a Flaky Provider with Backoff and Retry-After", "Medium", RELIABILITY,
        ["Backoff", "HTTP"], ["int-api-clients"],
        "Write `call_with_retries(send, *, now, sleep, rand, max_attempts=5, base=0.5, cap=20.0, budget=30.0)`. `send()` returns a response with `status` and `headers`, or raises `TimeoutError` or `ConnectionError`.\n\n"
        "- Return any response below 400 immediately, and return non-retryable 4xx responses without retrying.\n"
        "- Retry timeouts, connection errors and 408, 429, 500, 502, 503 and 504.\n"
        "- Wait `Retry-After` when present, as seconds or an HTTP date relative to `now()`; otherwise wait `rand(0, min(cap, base * 2**(attempt - 1)))` (full jitter).\n"
        "- Never sleep beyond a total of `budget` seconds. Raise `GaveUp(attempts, last)` when out of attempts or budget.\n\n"
        "`sleep`, `rand` and `now` are injected so the function is testable without waiting.",
        [
            "Keep the attempt loop simple: try, classify the outcome, decide the delay, check the budget, sleep.",
            "`email.utils.parsedate_to_datetime` parses HTTP dates such as `Sat, 10 Jan 2026 12:00:07 GMT`.",
            "Inject time and randomness so the tests are deterministic.",
        ],
        "Loop over attempts. A successful or non-retryable response is returned to the caller, which knows whether a 404 or 422 is an error. For retryable outcomes, compute the delay: the server's `Retry-After` wins, because it knows when it will recover. Otherwise use exponential backoff with full jitter, capped so delays don't grow without bound. Before sleeping, check the remaining budget, since a caller with a 30-second deadline gains nothing from a 2-minute wait. Injecting `sleep`, `rand` and `now` makes every path testable in milliseconds.",
        r'''
        import random
        from dataclasses import dataclass, field
        from datetime import datetime, timezone
        from email.utils import parsedate_to_datetime

        RETRYABLE = {408, 429, 500, 502, 503, 504}


        @dataclass
        class Response:
            status: int
            headers: dict = field(default_factory=dict)


        class GaveUp(Exception):
            def __init__(self, attempts: int, last):
                super().__init__(f"gave up after {attempts} attempts: {last!r}")
                self.attempts, self.last = attempts, last


        def retry_after_seconds(value: str | None, now: datetime) -> float | None:
            if value is None:
                return None
            value = value.strip()
            if value.isdigit():
                return float(value)
            try:
                when = parsedate_to_datetime(value)
            except (TypeError, ValueError):
                return None                                   # unparseable: fall back to backoff
            if when.tzinfo is None:
                when = when.replace(tzinfo=timezone.utc)
            return max(0.0, (when - now).total_seconds())


        def call_with_retries(send, *, now, sleep, rand=random.uniform, max_attempts=5, base=0.5, cap=20.0, budget=30.0):
            slept, last, attempt = 0.0, None, 0
            for attempt in range(1, max_attempts + 1):
                retry_after = None
                try:
                    response = send()
                except (TimeoutError, ConnectionError) as exc:
                    last = exc
                else:
                    if response.status < 400 or response.status not in RETRYABLE:
                        return response                       # success, or a permanent error for the caller
                    last = response
                    retry_after = retry_after_seconds(response.headers.get("Retry-After"), now())
                if attempt == max_attempts:
                    break
                delay = retry_after if retry_after is not None else rand(0, min(cap, base * 2 ** (attempt - 1)))
                if slept + delay > budget:
                    break                                     # waiting would blow the caller's deadline
                sleep(delay)
                slept += delay
            raise GaveUp(attempt, last)


        def scripted(*outcomes):
            remaining = iter(outcomes)

            def send():
                outcome = next(remaining)
                if isinstance(outcome, Exception):
                    raise outcome
                return outcome
            return send


        clock = lambda: datetime(2026, 1, 10, 12, 0, 0, tzinfo=timezone.utc)
        highest = lambda low, high: high                      # deterministic "jitter"

        sleeps = []
        result = call_with_retries(scripted(TimeoutError(), Response(503),
                                            Response(429, {"Retry-After": "Sat, 10 Jan 2026 12:00:07 GMT"}), Response(200)),
                                   now=clock, sleep=sleeps.append, rand=highest)
        assert result.status == 200 and sleeps == [0.5, 1.0, 7.0]

        sleeps.clear()
        assert call_with_retries(scripted(Response(422)), now=clock, sleep=sleeps.append).status == 422 and sleeps == []

        sleeps.clear()
        try:
            call_with_retries(scripted(*[Response(500)] * 10), now=clock, sleep=sleeps.append, rand=highest,
                              max_attempts=8, base=1, cap=4, budget=100)
            raise AssertionError("expected GaveUp")
        except GaveUp as exc:
            assert exc.attempts == 8 and sleeps == [1, 2, 4, 4, 4, 4, 4]      # capped at 4 seconds

        sleeps.clear()
        try:
            call_with_retries(scripted(Response(503, {"Retry-After": "120"})), now=clock, sleep=sleeps.append, budget=30)
            raise AssertionError("expected GaveUp")
        except GaveUp as exc:
            assert exc.attempts == 1 and sleeps == [] and exc.last.status == 503

        sleeps.clear()
        assert call_with_retries(scripted(ConnectionError(), Response(201)), now=clock, sleep=sleeps.append,
                                 rand=lambda low, high: 0.25).status == 201 and sleeps == [0.25]
        assert retry_after_seconds("not a date", clock()) is None
        print("retry policy tests pass")
        ''',
        "Correct classification (which errors are retryable, and why 4xx usually aren't), respect for `Retry-After`, capped exponential backoff with jitter, and a total time budget. Injecting the clock, sleep and randomness shows testing maturity. Good candidates also mention idempotency keys for retried POSTs.",
        "- Why full jitter rather than plain exponential backoff? (It spreads retries from many clients.)\n"
        "- How would you make retried POSTs safe? (Idempotency keys reused on every attempt.)\n"
        "- How would you combine this with a circuit breaker?\n"
        "- What changes for an async client using `asyncio.sleep`?",
    ),
    build(
        "int-e164-normaliser", "Normalise Phone Numbers to E.164", "Easy", MESSAGING,
        ["Parsing", "Validation"], ["int-sms", "int-otp-phone-binding"],
        "Users type phone numbers in many formats. Without a library, write `to_e164(raw, default_region=\"IN\")` for two countries:\n\n"
        "- **India** (`+91`): 10-digit mobile numbers starting with 6, 7, 8 or 9; users may add the trunk prefix `0` or type `91` without the plus.\n"
        "- **United States** (`+1`): 10 digits where neither the area code nor the exchange starts with 0 or 1; users may type a leading `1`.\n\n"
        "Accept spaces, dashes, dots, parentheses, a leading `+`, or `00` as the international prefix (which overrides the default region). Raise `ValueError` for anything else. (In production, use the `phonenumbers` library, which knows every country's rules.)",
        [
            "Reject unexpected characters first, then strip everything except digits, remembering whether there was a `+`.",
            "With `+` or `00`, the country code comes from the number; otherwise use the default region.",
            "Validate the national part with one regex per country.",
        ],
        "First reject anything other than one optional leading `+` followed by digits, spaces, `-`, `.` and parentheses, so letters such as `O` (or a doubled `++`) can't slip through. Strip formatting, and treat a leading `+` or `00` as international, in which case the country comes from the number itself. Otherwise apply the default region and remove that country's optional prefixes (India's trunk `0` or a bare `91`, the US `1`). Finally validate the national number with a per-country regex and return `+` plus the country code plus the national number.",
        r'''
        import re

        COUNTRY_CODES = {"IN": "91", "US": "1"}
        NATIONAL = {
            "IN": re.compile(r"[6-9]\d{9}"),                 # Indian mobile numbers
            "US": re.compile(r"[2-9]\d{2}[2-9]\d{6}"),       # area code + exchange can't start with 0 or 1
        }


        def to_e164(raw: str, default_region: str = "IN") -> str:
            text = raw.strip()
            if not re.fullmatch(r"\+?[\d\s().-]+", text):           # at most one leading +
                raise ValueError(f"unexpected characters in {raw!r}")
            international = text.startswith("+")
            digits = re.sub(r"\D", "", text)
            if not international and digits.startswith("00"):
                international, digits = True, digits[2:]
            if international:
                for country, code in COUNTRY_CODES.items():
                    if digits.startswith(code) and NATIONAL[country].fullmatch(digits[len(code):]):
                        return f"+{digits}"
                raise ValueError(f"unsupported or invalid number: {raw!r}")
            country = default_region
            if country == "IN" and len(digits) == 11 and digits.startswith("0"):
                digits = digits[1:]                           # trunk prefix
            elif country == "IN" and len(digits) == 12 and digits.startswith("91"):
                digits = digits[2:]                           # country code typed without the +
            elif country == "US" and len(digits) == 11 and digits.startswith("1"):
                digits = digits[1:]
            if not NATIONAL[country].fullmatch(digits):
                raise ValueError(f"invalid {country} number: {raw!r}")
            return f"+{COUNTRY_CODES[country]}{digits}"


        cases = {
            ("98765 43210", "IN"): "+919876543210",
            ("098765-43210", "IN"): "+919876543210",
            ("+91 (98765) 43210", "IN"): "+919876543210",
            ("919876543210", "IN"): "+919876543210",
            ("0091 98765 43210", "US"): "+919876543210",      # the international prefix beats the default region
            ("(415) 555-0100", "US"): "+14155550100",
            ("1-415-555-0100", "US"): "+14155550100",
            ("+1 415.555.0100", "IN"): "+14155550100",
        }
        for (raw, region), expected in cases.items():
            assert to_e164(raw, region) == expected, (raw, region)

        for raw, region in [("12345", "IN"), ("58765 43210", "IN"), ("+44 7700 900123", "IN"),
                            ("(415) 055-0100", "US"), ("98765 4321O", "IN"), ("", "IN"), ("++91 98765 43210", "IN")]:
            try:
                to_e164(raw, region)
                raise AssertionError(f"accepted {raw!r}")
            except ValueError:
                pass
        print("normalised:", sorted(set(cases.values())))
        ''',
        "Careful input handling (reject before stripping, so `O` isn't silently dropped), clear separation between international and national parsing, and testing tricky cases. The best answers note that real numbering plans are far more complex, and that production code should use `phonenumbers` and store E.164 in a unique column.",
        "- Why store E.164 rather than what the user typed?\n"
        "- How would you support every country? (libphonenumber metadata; don't hand-write rules.)\n"
        "- How do you handle numbers that can't receive SMS, such as landlines or VoIP?\n"
        "- What changes for WhatsApp's API, which expects the number without the `+`?",
        examples=r"""
        to_e164("098765-43210")           -> "+919876543210"
        to_e164("(415) 555-0100", "US")   -> "+14155550100"
        to_e164("0091 98765 43210", "US") -> "+919876543210"
        to_e164("58765 43210")            -> ValueError
        """,
    ),
    build(
        "int-sms-segments", "Count SMS Segments and Cut the Cost", "Medium", MESSAGING,
        ["Encoding", "Strings"], ["int-sms"],
        "SMS is billed per segment. If every character is in the GSM-7 alphabet, one segment holds 160 septets (153 per segment when the message is split); characters from the GSM-7 extension table (`^ { } \\ [ ~ ] | €` and form feed) take two septets each. If any character is outside GSM-7, the whole message uses UCS-2: 70 UTF-16 code units per segment (67 when split), and emoji outside the Basic Multilingual Plane take two units.\n\n"
        "Write `sms_segments(text)` returning `{\"encoding\", \"units\", \"segments\"}`, and `gsm7_friendly(text)`, which replaces common look-alikes (curly quotes, dashes, the ellipsis, a non-breaking space and `₹`) so a message can stay in GSM-7.",
        [
            "Build the 127-character GSM-7 basic set and the extension set; check every character.",
            "For UCS-2, count UTF-16 code units with `len(text.encode(\"utf-16-le\")) // 2`.",
            "One segment if the units fit the single-segment limit; otherwise ceil(units / per-part limit).",
        ],
        "Decide the encoding first: GSM-7 only if every character is in the basic or extension table. For GSM-7, count one septet per basic character and two per extension character; for UCS-2, count UTF-16 code units, so a surrogate-pair emoji counts twice. A message that fits the single-segment limit is one segment; longer messages need a 6- or 7-byte header in each part, so they get 153 or 67 units per segment. The helper maps typographic characters to plain equivalents, which often moves a message back to GSM-7 and halves its cost.",
        r'''
        import math

        GSM7_BASIC = set(
            "@£$¥èéùìòÇ\nØø\rÅåΔ_ΦΓΛΩΠΨΣΘΞÆæßÉ !\"#¤%&'()*+,-./0123456789:;<=>?"
            "¡ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÑÜ§¿abcdefghijklmnopqrstuvwxyzäöñüà"
        )
        GSM7_EXTENDED = set("^{}\\[~]|€\f")                    # escape character + code: two septets each
        LOOK_ALIKES = {"“": '"', "”": '"', "‘": "'", "’": "'", "–": "-", "—": "-", "…": "...", " ": " ", "₹": "Rs "}


        def sms_segments(text: str) -> dict:
            if all(ch in GSM7_BASIC or ch in GSM7_EXTENDED for ch in text):
                units = sum(2 if ch in GSM7_EXTENDED else 1 for ch in text)
                single, per_part, encoding = 160, 153, "GSM-7"
            else:
                units = len(text.encode("utf-16-le")) // 2     # emoji outside the BMP count twice
                single, per_part, encoding = 70, 67, "UCS-2"
            segments = 1 if units <= single else math.ceil(units / per_part)
            return {"encoding": encoding, "units": units, "segments": segments}


        def gsm7_friendly(text: str) -> str:
            return "".join(LOOK_ALIKES.get(ch, ch) for ch in text)


        assert len(GSM7_BASIC) == 127
        assert sms_segments("A" * 160) == {"encoding": "GSM-7", "units": 160, "segments": 1}
        assert sms_segments("A" * 161)["segments"] == 2
        assert sms_segments("A" * 306)["segments"] == 2 and sms_segments("A" * 307)["segments"] == 3
        assert sms_segments("Price: 5€")["units"] == 10                         # € takes two septets
        assert sms_segments("[" * 80)["segments"] == 1 and sms_segments("[" * 81)["segments"] == 2

        otp = "482913 is your Acme code. It expires in 5 minutes. Never share it."
        assert sms_segments(otp) == {"encoding": "GSM-7", "units": len(otp), "segments": 1}
        with_emoji = sms_segments(otp + " 🙂")
        assert with_emoji["encoding"] == "UCS-2" and with_emoji["units"] == len(otp) + 3   # the emoji is 2 units
        assert sms_segments("नमस्ते" * 11)["segments"] == 1 and sms_segments("नमस्ते" * 12)["segments"] == 2

        fancy = "“Hi” – it’s ₹499…"
        assert sms_segments(fancy)["encoding"] == "UCS-2"
        assert gsm7_friendly(fancy) == '"Hi" - it\'s Rs 499...'
        assert sms_segments(gsm7_friendly(fancy))["encoding"] == "GSM-7"
        long_update = "Your order “1042” has shipped – track it at https://acme.example/t/1042 … " * 2
        print(sms_segments(long_update), "->", sms_segments(gsm7_friendly(long_update)))
        ''',
        "Knowing that one character changes the encoding of the whole message, counting extension characters as two septets and emoji as two UTF-16 units, and getting the split limits (153 and 67) right. Candidates who connect this to cost, such as removing emoji from OTP templates or transliterating, show product sense.",
        "- Should a multi-part message split in the middle of an extension character's escape sequence? (No; carriers keep the pair together.)\n"
        "- How would you warn content editors when a template exceeds one segment?\n"
        "- When is UCS-2 unavoidable, as for messages in Hindi or Tamil, and how do you budget for it?\n"
        "- How does WhatsApp pricing differ from per-segment SMS pricing?",
    ),
    build(
        "int-otp-manager", "Build an OTP Manager with Limits", "Medium", OTP,
        ["Security", "Rate limiting"], ["int-otp-service", "int-otp-phone-binding"],
        "Implement `OtpManager(pepper, clock, generate)` with two methods:\n\n"
        "- `request(destination)` returns `(\"sent\", code)` or `(\"wait\", seconds)`. Allow at most one code per 60 seconds and five per rolling hour for each destination. A new code replaces the old one.\n"
        "- `verify(destination, code)` returns `\"ok\"`, `\"invalid\"`, `\"expired\"` or `\"locked\"`. Codes expire after 300 seconds and are single use. After five wrong attempts, the next attempt returns `\"locked\"` and burns the code, even if it's right.\n\n"
        "Store only an HMAC of the code. `clock` and `generate` are injected for testing.",
        [
            "Keep a deque of send times per destination and drop entries older than an hour.",
            "Count the attempt before comparing, and delete the entry on success, expiry or lockout.",
            "Round waits up with `math.ceil`, so users never retry a second too early.",
        ],
        "For sending, keep each destination's recent send times in a deque. Pop times older than an hour (a rolling window), refuse if the last send was under 60 seconds ago or the window already holds five sends, and report how long to wait. Generate the code, store its peppered HMAC with an expiry and an attempt count, and return the code to the caller, which delivers it. For verifying, check existence and expiry, increment attempts *before* comparing, lock out after the limit, compare HMACs in constant time, and delete the entry on success. In an API, all failures look the same to the user; the distinct results are for metrics and tests.",
        r'''
        import hashlib
        import hmac
        import math
        import secrets
        from collections import deque


        class OtpManager:
            TTL, COOLDOWN, WINDOW, MAX_PER_WINDOW, MAX_ATTEMPTS = 300, 60, 3600, 5, 5

            def __init__(self, pepper: bytes, clock, generate=lambda: f"{secrets.randbelow(10**6):06d}"):
                self.pepper, self.clock, self.generate = pepper, clock, generate
                self.codes: dict[str, dict] = {}
                self.sends: dict[str, deque] = {}

            def _hash(self, destination: str, code: str) -> str:
                return hmac.new(self.pepper, f"{destination}:{code}".encode(), hashlib.sha256).hexdigest()

            def request(self, destination: str):
                now = self.clock()
                history = self.sends.setdefault(destination, deque())
                while history and now - history[0] >= self.WINDOW:
                    history.popleft()                                   # rolling one-hour window
                if history and now - history[-1] < self.COOLDOWN:
                    return "wait", math.ceil(self.COOLDOWN - (now - history[-1]))
                if len(history) >= self.MAX_PER_WINDOW:
                    return "wait", math.ceil(self.WINDOW - (now - history[0]))
                code = self.generate()
                history.append(now)
                self.codes[destination] = {"hash": self._hash(destination, code), "expires": now + self.TTL, "attempts": 0}
                return "sent", code

            def verify(self, destination: str, code: str) -> str:
                entry = self.codes.get(destination)
                if entry is None:
                    return "expired"
                if self.clock() >= entry["expires"]:
                    del self.codes[destination]
                    return "expired"
                entry["attempts"] += 1                                  # count first
                if entry["attempts"] > self.MAX_ATTEMPTS:
                    del self.codes[destination]
                    return "locked"
                if not hmac.compare_digest(entry["hash"], self._hash(destination, code)):
                    return "invalid"
                del self.codes[destination]                             # single use
                return "ok"


        now = [0.0]
        issued = iter(["111111", "222222", "333333", "444444", "555555", "666666", "777777"])
        otp = OtpManager(b"test-pepper", clock=lambda: now[0], generate=lambda: next(issued))
        phone = "+919876543210"

        assert otp.request(phone) == ("sent", "111111")
        assert otp.request(phone) == ("wait", 60)
        now[0] = 30.5
        assert otp.request(phone) == ("wait", 30)                       # 29.5 s rounded up
        assert otp.verify(phone, "000000") == "invalid"
        assert otp.verify(phone, "111111") == "ok"
        assert otp.verify(phone, "111111") == "expired"                 # single use

        now[0] = 100
        assert otp.request(phone) == ("sent", "222222")
        now[0] = 400
        assert otp.verify(phone, "222222") == "expired"

        now[0] = 500
        assert otp.request(phone) == ("sent", "333333")
        for _ in range(5):
            assert otp.verify(phone, "999999") == "invalid"
        assert otp.verify(phone, "333333") == "locked"                  # right code, but too late
        assert otp.verify(phone, "333333") == "expired"

        now[0] = 600
        assert otp.request(phone) == ("sent", "444444")
        now[0] = 700
        assert otp.request(phone) == ("sent", "555555")
        now[0] = 800
        assert otp.request(phone) == ("wait", 2800)                     # five sends since t=0
        now[0] = 3600
        assert otp.request(phone) == ("sent", "666666")                 # the t=0 send left the window
        assert otp.request("+14155550100")[0] == "sent"                 # limits are per destination
        assert all("666666" not in str(entry) for entry in otp.codes.values())
        print("OTP manager tests pass")
        ''',
        "Secure randomness, hashed storage, expiry, single use, counting attempts before comparing, constant-time comparison, and rate limits with a rolling window and a cooldown. Injected time keeps the tests deterministic. Interviewers also listen for account-enumeration concerns and the generic user-facing error.",
        "- How would you move this to Redis so it works across many servers? (TTL keys, HINCRBY, SET NX EX.)\n"
        "- How do you stop SMS pumping on top of these per-destination limits?\n"
        "- Should a new code invalidate the previous one? What are the UX trade-offs?\n"
        "- How would you add per-IP and global limits without blocking real users behind a shared IP?",
    ),
    build(
        "int-whatsapp-window", "Track the WhatsApp 24-Hour Window", "Medium", MESSAGING,
        ["Webhooks", "State"], ["int-whatsapp-templates", "int-whatsapp-chat"],
        "Build `Conversations`, which consumes WhatsApp Cloud API webhook payloads (`entry → changes → value`) in arrival order:\n\n"
        "- `ingest(payload)` records each customer's latest inbound message time (deliveries can be duplicated or out of order), queues `(wa_id, content)` for the bot, where content is the text body or the `id` of a button or list reply, and tracks outbound message statuses (`sent < delivered < read`, with `failed` terminal) that only move forward.\n"
        "- `plan(wa_id, now, text, template, params)` returns the Cloud API payload to send: free-form text if the customer wrote within the last 24 hours, otherwise the approved template with body parameters.",
        [
            "Deduplicate on the message `id` before doing anything else.",
            "Take the maximum timestamp per customer, so an old message arriving late doesn't shrink the window.",
            "Statuses need a rank, so a late `delivered` can't overwrite `read`.",
        ],
        "Walk the nested payload defensively with `.get(..., [])`, since a payload can carry messages, statuses or both. Deduplicate messages by ID, because Meta retries. Store the *latest* inbound timestamp per customer, so deliveries that arrive out of order can't close the window early. Extract content by type, with button and list replies reduced to the ID you defined. Apply statuses through a rank. Planning compares `now` with the last inbound time and returns either a text payload or a template payload in the Cloud API's shape.",
        r'''
        from datetime import datetime, timedelta, timezone

        WINDOW = timedelta(hours=24)
        STATUS_RANK = {"sent": 1, "delivered": 2, "read": 3, "failed": 4}


        class Conversations:
            def __init__(self):
                self.last_inbound: dict[str, datetime] = {}
                self.seen: set[str] = set()
                self.status: dict[str, str] = {}
                self.inbox: list[tuple[str, str]] = []

            def ingest(self, payload: dict) -> None:
                for entry in payload.get("entry", []):
                    for change in entry.get("changes", []):
                        value = change.get("value", {})
                        for message in value.get("messages", []):
                            if message["id"] in self.seen:
                                continue
                            self.seen.add(message["id"])
                            wa_id = message["from"]
                            sent_at = datetime.fromtimestamp(int(message["timestamp"]), timezone.utc)
                            if wa_id not in self.last_inbound or sent_at > self.last_inbound[wa_id]:
                                self.last_inbound[wa_id] = sent_at
                            self.inbox.append((wa_id, self._content(message)))
                        for status in value.get("statuses", []):
                            current = self.status.get(status["id"])
                            if current is None or STATUS_RANK[status["status"]] > STATUS_RANK[current]:
                                self.status[status["id"]] = status["status"]

            @staticmethod
            def _content(message: dict) -> str:
                if message["type"] == "text":
                    return message["text"]["body"]
                if message["type"] == "interactive":
                    reply = message["interactive"]
                    return reply[reply["type"]]["id"]                # button_reply or list_reply
                return f"<{message['type']}>"

            def plan(self, wa_id: str, now: datetime, text: str, template: str, params: list[str]) -> dict:
                base = {"messaging_product": "whatsapp", "to": wa_id}
                last = self.last_inbound.get(wa_id)
                if last is not None and now - last < WINDOW:
                    return {**base, "type": "text", "text": {"body": text}}
                return {**base, "type": "template", "template": {
                    "name": template, "language": {"code": "en"},
                    "components": [{"type": "body", "parameters": [{"type": "text", "text": p} for p in params]}]}}


        def webhook(messages=(), statuses=()) -> dict:
            return {"object": "whatsapp_business_account", "entry": [{"id": "WABA", "changes": [
                {"field": "messages", "value": {"messages": list(messages), "statuses": list(statuses)}}]}]}


        def text(message_id: str, wa_id: str, at: datetime, body: str) -> dict:
            return {"id": message_id, "from": wa_id, "timestamp": str(int(at.timestamp())), "type": "text", "text": {"body": body}}


        t0 = datetime(2026, 1, 10, 9, 0, tzinfo=timezone.utc)
        chats = Conversations()
        chats.ingest(webhook([text("wamid.2", "919876543210", t0 + timedelta(hours=2), "where is my order?")]))
        chats.ingest(webhook([text("wamid.1", "919876543210", t0, "hi")]))                    # older, arrives late
        chats.ingest(webhook([text("wamid.2", "919876543210", t0 + timedelta(hours=2), "where is my order?")]))   # retry
        assert chats.last_inbound["919876543210"] == t0 + timedelta(hours=2)
        assert chats.inbox == [("919876543210", "where is my order?"), ("919876543210", "hi")]

        button = {"id": "wamid.3", "from": "919876543210", "timestamp": str(int((t0 + timedelta(hours=3)).timestamp())),
                  "type": "interactive", "interactive": {"type": "button_reply", "button_reply": {"id": "track", "title": "Track order"}}}
        chats.ingest(webhook([button]))
        assert chats.inbox[-1] == ("919876543210", "track")

        inside = chats.plan("919876543210", t0 + timedelta(hours=26), "Shipped! Arriving Friday.", "order_shipped", ["Asha", "1042"])
        assert inside["type"] == "text"                                  # 23 hours after the last message
        outside = chats.plan("919876543210", t0 + timedelta(hours=27, minutes=1), "Shipped!", "order_shipped", ["Asha", "1042"])
        assert outside["type"] == "template" and outside["template"]["components"][0]["parameters"][1] == {"type": "text", "text": "1042"}
        assert chats.plan("14155550100", t0, "Hi", "welcome", [])["type"] == "template"      # never wrote to us

        chats.ingest(webhook(statuses=[{"id": "wamid.OUT1", "status": "read"}]))
        chats.ingest(webhook(statuses=[{"id": "wamid.OUT1", "status": "delivered"}, {"id": "wamid.OUT2", "status": "sent"}]))
        assert chats.status == {"wamid.OUT1": "read", "wamid.OUT2": "sent"}
        print("window and status tracking tests pass")
        ''',
        "Correct handling of the nested payload, deduplication by message ID, keeping the maximum timestamp so reordering can't break the 24-hour window, forward-only status tracking, and payloads in the real Cloud API shape. Discussing what happens at exactly 24 hours, or when a template is rejected, earns extra credit.",
        "- What should happen when a free-form send fails with error 131047 because your clock and Meta's disagree?\n"
        "- How would you persist this state across many servers?\n"
        "- How do media messages (images, documents) change the content extraction?\n"
        "- How would you hand a conversation over to a human agent?",
    ),
    build(
        "int-payment-events", "Process Payment Webhooks Idempotently", "Medium", PAYMENTS,
        ["State machine", "Idempotency"], ["int-payments-webhooks", "int-payments-ledger"],
        "Write `PaymentProcessor(expected)`, where `expected` maps payment IDs to amounts in paise. `handle(event)` receives gateway events of the form `{\"id\", \"type\", \"payment_id\", \"amount\", \"refund_id\"?}`, with the types `payment.authorized`, `payment.captured`, `payment.failed` and `refund.processed`. Return `\"applied\"`, `\"duplicate\"`, `\"stale\"`, `\"deferred\"`, `\"rejected\"` or `\"unknown\"`.\n\n"
        "- Event IDs and refund IDs may repeat (duplicates).\n"
        "- Events may arrive out of order: a late `authorized` must not undo `captured`, and a refund that arrives before its capture is applied once the capture arrives.\n"
        "- A payment amount that differs from the expected amount, or a refund that would exceed the captured amount, is rejected and raises an alert.",
        [
            "A transitions table makes \"stale\" a lookup: if the move isn't allowed, ignore it.",
            "Deduplicate on event ID first, and on refund ID for refunds.",
            "Buffer early refunds per payment and replay them right after the capture.",
        ],
        "Keep a set of processed event IDs and skip repeats. Look up the payment, raising an alert for unknown IDs. For payment events, check the amount against what you expected (which defends against tampering and bugs), then apply the transition only if the table allows it, so late events become harmless `stale` no-ops. Refunds are deduplicated by refund ID. A refund for a payment that isn't captured yet is buffered, then replayed right after the capture. Over-refunds are rejected with an alert. The caller acknowledges every event with 200, whatever the result.",
        r'''
        from dataclasses import dataclass, field

        TRANSITIONS = {
            "created": {"authorized", "captured", "failed"},
            "authorized": {"captured", "failed"},
            "failed": {"authorized", "captured"},                # a retry on the same order can succeed
            "captured": set(),
        }


        @dataclass
        class Payment:
            amount: int
            status: str = "created"
            refunded: int = 0
            refund_ids: set = field(default_factory=set)


        class PaymentProcessor:
            def __init__(self, expected: dict[str, int]):
                self.payments = {pid: Payment(amount) for pid, amount in expected.items()}
                self.seen_events: set[str] = set()
                self.early_refunds: dict[str, list[dict]] = {}
                self.alerts: list[str] = []

            def handle(self, event: dict) -> str:
                if event["id"] in self.seen_events:
                    return "duplicate"
                self.seen_events.add(event["id"])
                payment_id = event["payment_id"]
                payment = self.payments.get(payment_id)
                if payment is None:
                    self.alerts.append(f"unknown payment {payment_id}")
                    return "unknown"
                if event["type"] == "refund.processed":
                    return self._refund(payment_id, payment, event)
                if event["amount"] != payment.amount:
                    self.alerts.append(f"amount mismatch on {payment_id}: {event['amount']} != {payment.amount}")
                    return "rejected"
                new_status = event["type"].split(".", 1)[1]
                if new_status not in TRANSITIONS[payment.status]:
                    return "stale"
                payment.status = new_status
                if new_status == "captured":
                    for refund in self.early_refunds.pop(payment_id, []):
                        self._refund(payment_id, payment, refund)
                return "applied"

            def _refund(self, payment_id: str, payment: Payment, event: dict) -> str:
                if event["refund_id"] in payment.refund_ids:
                    return "duplicate"
                if payment.status != "captured":
                    self.early_refunds.setdefault(payment_id, []).append(event)
                    return "deferred"
                if payment.refunded + event["amount"] > payment.amount:
                    self.alerts.append(f"over-refund on {payment_id}")
                    return "rejected"
                payment.refund_ids.add(event["refund_id"])
                payment.refunded += event["amount"]
                return "applied"


        processor = PaymentProcessor({"pay_A": 49900, "pay_B": 120000})
        events = [
            ({"id": "evt_1", "type": "payment.authorized", "payment_id": "pay_A", "amount": 49900}, "applied"),
            ({"id": "evt_3", "type": "payment.captured", "payment_id": "pay_A", "amount": 49900}, "applied"),
            ({"id": "evt_2", "type": "payment.authorized", "payment_id": "pay_A", "amount": 49900}, "stale"),
            ({"id": "evt_3", "type": "payment.captured", "payment_id": "pay_A", "amount": 49900}, "duplicate"),
            ({"id": "evt_4", "type": "refund.processed", "payment_id": "pay_A", "amount": 10000, "refund_id": "rfnd_1"}, "applied"),
            ({"id": "evt_5", "type": "refund.processed", "payment_id": "pay_A", "amount": 10000, "refund_id": "rfnd_1"}, "duplicate"),
            ({"id": "evt_6", "type": "refund.processed", "payment_id": "pay_A", "amount": 40000, "refund_id": "rfnd_2"}, "rejected"),
            ({"id": "evt_7", "type": "refund.processed", "payment_id": "pay_B", "amount": 20000, "refund_id": "rfnd_3"}, "deferred"),
            ({"id": "evt_8", "type": "payment.captured", "payment_id": "pay_B", "amount": 100}, "rejected"),
            ({"id": "evt_9", "type": "payment.captured", "payment_id": "pay_B", "amount": 120000}, "applied"),
            ({"id": "evt_10", "type": "payment.failed", "payment_id": "pay_B", "amount": 120000}, "stale"),
            ({"id": "evt_11", "type": "payment.captured", "payment_id": "pay_Z", "amount": 500}, "unknown"),
        ]
        for event, expected in events:
            assert processor.handle(event) == expected, (event, expected)

        a, b = processor.payments["pay_A"], processor.payments["pay_B"]
        assert (a.status, a.refunded) == ("captured", 10000)
        assert (b.status, b.refunded) == ("captured", 20000)              # the early refund was replayed
        assert len(processor.alerts) == 3
        for alert in processor.alerts:
            print("alert:", alert)
        ''',
        "Idempotency at two levels (event and refund), a transition table that makes out-of-order events safe, amount checks, and a sensible answer for refunds that arrive early. Strong candidates explain that the HTTP handler still returns 200 for duplicates and stale events, and how this maps to database constraints and conditional updates.",
        "- How would you implement this with PostgreSQL so two workers can't apply the same event concurrently?\n"
        "- What would you do about an amount mismatch in production: refund, hold, or alert?\n"
        "- How does a chargeback (dispute) fit into the state machine?\n"
        "- How would reconciliation catch an event that never arrived?",
    ),
    build(
        "int-notification-router", "Route Notifications with Preferences and Quiet Hours", "Medium", NOTIFICATIONS,
        ["Routing", "Time zones"], ["int-notifications"],
        "Write `Router.route(user, category, dedup_key, now)` for a notification service. Each `user` has a UTC offset in minutes, a map of reachable channels, a set of `(category, channel)` opt-outs, and the set of channels they explicitly opted into for marketing.\n\n"
        "- Channel priority: `security` uses WhatsApp then SMS; `transactional` uses WhatsApp, email, SMS; `marketing` uses email, then WhatsApp.\n"
        "- Security ignores opt-outs. Marketing needs an explicit opt-in per channel.\n"
        "- Marketing never goes out between 21:00 and 09:00 in the user's local time; schedule it for 09:00 instead.\n"
        "- The same `dedup_key` within 24 hours is skipped.\n\n"
        "Return `{\"action\": \"send\" | \"schedule\" | \"skip\", ...}` with the channels in fallback order and the send time.",
        [
            "Filter the priority list step by step: reachable, then opt-in for marketing, then opt-outs (unless security).",
            "Convert `now` to the user's local time with `timezone(timedelta(minutes=offset))`.",
            "Record the dedup key only when you actually plan a send.",
        ],
        "Check deduplication first; it's the cheapest check and protects against retried jobs. Build the candidate channels by filtering the category's priority list: reachable channels only, then explicit marketing opt-ins, then the user's opt-outs, except for security messages, which must always go out. If nothing is left, skip with a reason. For marketing, convert the current time to the user's offset; inside quiet hours, compute the next 09:00 local time (tomorrow if it's already after 21:00) and convert it back to UTC. Return the plan with channels in fallback order, so the sender can move down the list on permanent failures.",
        r'''
        from dataclasses import dataclass, field
        from datetime import datetime, time, timedelta, timezone

        PRIORITY = {"security": ["whatsapp", "sms"],
                    "transactional": ["whatsapp", "email", "sms"],
                    "marketing": ["email", "whatsapp"]}
        QUIET_START, QUIET_END = time(21, 0), time(9, 0)


        @dataclass
        class User:
            utc_offset_minutes: int
            reachable: dict[str, bool]
            opted_out: set = field(default_factory=set)
            marketing_opt_in: set = field(default_factory=set)


        class Router:
            def __init__(self, dedup_window: timedelta = timedelta(hours=24)):
                self.recent: dict[str, datetime] = {}
                self.dedup_window = dedup_window

            def route(self, user: User, category: str, dedup_key: str, now: datetime) -> dict:
                last = self.recent.get(dedup_key)
                if last is not None and now - last < self.dedup_window:
                    return {"action": "skip", "reason": "duplicate"}
                channels = [c for c in PRIORITY[category] if user.reachable.get(c)]
                if category == "marketing":
                    channels = [c for c in channels if c in user.marketing_opt_in]
                if category != "security":
                    channels = [c for c in channels if (category, c) not in user.opted_out]
                if not channels:
                    return {"action": "skip", "reason": "no channel"}
                send_at = now
                if category == "marketing":
                    local = now.astimezone(timezone(timedelta(minutes=user.utc_offset_minutes)))
                    if not (QUIET_END <= local.time() < QUIET_START):
                        morning = local.replace(hour=9, minute=0, second=0, microsecond=0)
                        if local.time() >= QUIET_START:
                            morning += timedelta(days=1)
                        send_at = morning.astimezone(timezone.utc)
                self.recent[dedup_key] = now
                return {"action": "send" if send_at == now else "schedule", "at": send_at, "channels": channels}


        utc = timezone.utc
        asha = User(330, {"whatsapp": True, "sms": True, "email": True},
                    opted_out={("transactional", "whatsapp")}, marketing_opt_in={"email"})
        ben = User(-480, {"whatsapp": False, "sms": True, "email": False}, opted_out={("security", "sms")})
        router = Router()
        late_evening = datetime(2026, 1, 10, 17, 30, tzinfo=utc)              # 23:00 in India (UTC+5:30)

        plan = router.route(asha, "transactional", "shipped:1042", late_evening)
        assert plan == {"action": "send", "at": late_evening, "channels": ["email", "sms"]}   # WhatsApp opted out
        assert router.route(asha, "transactional", "shipped:1042", late_evening + timedelta(hours=1)) == \
            {"action": "skip", "reason": "duplicate"}
        assert router.route(asha, "transactional", "shipped:1042", late_evening + timedelta(hours=25))["action"] == "send"

        promo = router.route(asha, "marketing", "sale:jan:asha", late_evening)
        assert promo == {"action": "schedule", "at": datetime(2026, 1, 11, 3, 30, tzinfo=utc), "channels": ["email"]}
        early = router.route(asha, "marketing", "sale:feb:asha", datetime(2026, 2, 1, 0, 0, tzinfo=utc))   # 05:30 local
        assert early["at"] == datetime(2026, 2, 1, 3, 30, tzinfo=utc)
        daytime = router.route(asha, "marketing", "sale:mar:asha", datetime(2026, 3, 1, 6, 0, tzinfo=utc))
        assert daytime["action"] == "send"

        assert router.route(ben, "security", "otp:ben:1", late_evening)["channels"] == ["sms"]   # security ignores opt-outs
        assert router.route(ben, "marketing", "sale:jan:ben", late_evening) == {"action": "skip", "reason": "no channel"}
        print("router tests pass:", promo)
        ''',
        "Clear, ordered filtering rules, security messages that bypass preferences, explicit marketing opt-in, correct time-zone arithmetic including the after-21:00 rollover, and deduplication with a window. Candidates who mention storing IANA time zone names (not fixed offsets, which break with daylight saving time) and consent records stand out.",
        "- Why are fixed UTC offsets risky, and what would you store instead?\n"
        "- How would you add frequency caps, such as at most two marketing messages a week?\n"
        "- Where should the dedup state live when many router instances run in parallel?\n"
        "- How would you let product teams add new events and categories without code changes?",
    ),
    build(
        "int-outbox-dispatcher", "Build an Outbox Dispatcher with Leases", "Hard", RELIABILITY,
        ["Outbox", "At-least-once"], ["int-notification-delivery"],
        "Implement an `Outbox` for notifications that many workers process concurrently:\n\n"
        "- `enqueue(dedup_key, payload, now)` adds a message (the same key twice returns the existing ID).\n"
        "- `claim(worker, now, limit)` leases due `pending` messages to one worker for `lease_seconds`, incrementing their attempt count.\n"
        "- `complete(id, worker)` and `fail(id, worker, error, now, permanent=False)` succeed only for the current lease owner. Temporary failures back off `base_delay * 2**(attempts - 1)`; permanent failures, or reaching `max_attempts`, mark the message `dead`.\n"
        "- `reap(now)` returns expired leases (crashed workers) to `pending`, or `dead` after too many attempts.\n\n"
        "Then show, with a fake provider that deduplicates on the key, that a worker crashing after sending causes a redelivery but not a second message.",
        [
            "Store each message's status, attempts, available-at time, lease owner and lease expiry.",
            "Ownership checks in `complete` and `fail` stop a slow worker from overwriting another worker's result.",
            "At-least-once delivery plus an idempotent consumer gives effectively-once messages.",
        ],
        "Model each message with a status (`pending`, `leased`, `sent`, `dead`), an attempt count, the time it becomes available, and its lease. `claim` picks due pending messages in order, marks them leased to that worker until `now + lease_seconds`, and counts the attempt; in PostgreSQL this is `UPDATE ... WHERE id IN (SELECT ... FOR UPDATE SKIP LOCKED)`. `complete` and `fail` check that the caller still owns the lease, so a worker that stalled past its lease can't clobber the new owner's result. `reap` recovers leases from crashed workers. Because a crash can happen after the provider accepted the message, delivery is at least once, so the provider call carries the dedup key as an idempotency key and the customer receives one message.",
        r'''
        from dataclasses import dataclass


        class TemporaryError(Exception):
            pass


        class PermanentError(Exception):
            pass


        @dataclass
        class Message:
            id: int
            dedup_key: str
            payload: dict
            status: str = "pending"            # pending, leased, sent, dead
            attempts: int = 0
            available_at: float = 0.0
            lease_owner: str | None = None
            lease_until: float = 0.0
            last_error: str | None = None


        class Outbox:
            def __init__(self, max_attempts: int = 5, base_delay: float = 10.0, lease_seconds: float = 30.0):
                self.max_attempts, self.base_delay, self.lease_seconds = max_attempts, base_delay, lease_seconds
                self.messages: dict[int, Message] = {}
                self.by_key: dict[str, int] = {}

            def enqueue(self, dedup_key: str, payload: dict, now: float) -> int:
                if dedup_key in self.by_key:
                    return self.by_key[dedup_key]
                message = Message(len(self.messages) + 1, dedup_key, payload, available_at=now)
                self.messages[message.id] = message
                self.by_key[dedup_key] = message.id
                return message.id

            def claim(self, worker: str, now: float, limit: int = 10) -> list[Message]:
                due = sorted((m for m in self.messages.values() if m.status == "pending" and m.available_at <= now),
                             key=lambda m: (m.available_at, m.id))[:limit]
                for message in due:
                    message.status, message.lease_owner, message.lease_until = "leased", worker, now + self.lease_seconds
                    message.attempts += 1
                return due

            def _owned(self, message_id: int, worker: str) -> Message | None:
                message = self.messages[message_id]
                return message if message.status == "leased" and message.lease_owner == worker else None

            def complete(self, message_id: int, worker: str) -> bool:
                message = self._owned(message_id, worker)
                if message is None:
                    return False                              # our lease expired; someone else owns it
                message.status, message.lease_owner = "sent", None
                return True

            def fail(self, message_id: int, worker: str, error: str, now: float, permanent: bool = False) -> str:
                message = self._owned(message_id, worker)
                if message is None:
                    return "lost lease"
                message.last_error, message.lease_owner = error, None
                if permanent or message.attempts >= self.max_attempts:
                    message.status = "dead"
                else:
                    message.status = "pending"
                    message.available_at = now + self.base_delay * 2 ** (message.attempts - 1)
                return message.status

            def reap(self, now: float) -> int:
                expired = [m for m in self.messages.values() if m.status == "leased" and m.lease_until <= now]
                for message in expired:
                    message.lease_owner = None
                    message.status = "dead" if message.attempts >= self.max_attempts else "pending"
                    message.available_at = now
                return len(expired)


        class IdempotentProvider:
            """Like a provider that honours idempotency keys: a repeated key isn't delivered again."""

            def __init__(self):
                self.delivered: dict[str, dict] = {}
                self.calls = 0
                self.fail_next: list[Exception] = []

            def send(self, key: str, payload: dict) -> str:
                self.calls += 1
                if self.fail_next:
                    raise self.fail_next.pop(0)
                self.delivered.setdefault(key, payload)
                return f"msg-{key}"


        def run_worker(outbox: Outbox, provider: IdempotentProvider, worker: str, now: float, crash_after_send=False):
            for message in outbox.claim(worker, now):
                try:
                    provider.send(message.dedup_key, message.payload)
                except TemporaryError as exc:
                    outbox.fail(message.id, worker, str(exc), now)
                    continue
                except PermanentError as exc:
                    outbox.fail(message.id, worker, str(exc), now, permanent=True)
                    continue
                if crash_after_send:
                    return                                    # the process died before recording success
                outbox.complete(message.id, worker)


        outbox, provider = Outbox(max_attempts=3, base_delay=10, lease_seconds=30), IdempotentProvider()
        first = outbox.enqueue("shipped:1042:whatsapp", {"order": 1042}, now=0)
        assert outbox.enqueue("shipped:1042:whatsapp", {"order": 1042}, now=1) == first          # deduplicated

        # Worker A sends, then crashes before marking the message sent
        run_worker(outbox, provider, "A", now=0, crash_after_send=True)
        assert outbox.messages[first].status == "leased" and outbox.claim("B", now=5) == []   # still leased to A
        assert outbox.reap(now=10) == 0 and outbox.reap(now=30) == 1                           # the lease expired
        run_worker(outbox, provider, "B", now=31)
        assert outbox.messages[first].status == "sent" and provider.calls == 2
        assert list(provider.delivered) == ["shipped:1042:whatsapp"]                           # one real message
        assert outbox.complete(first, "A") is False                                            # A's late result is ignored

        # Temporary failures back off, then dead-letter after max_attempts
        flaky = outbox.enqueue("otp:7:sms", {"code": "hidden"}, now=100)
        provider.fail_next = [TemporaryError("503"), TemporaryError("timeout"), TemporaryError("503")]
        run_worker(outbox, provider, "A", now=100)
        assert outbox.messages[flaky].available_at == 110
        run_worker(outbox, provider, "A", now=105)                                             # not due yet
        assert outbox.messages[flaky].attempts == 1
        run_worker(outbox, provider, "A", now=110)
        assert outbox.messages[flaky].available_at == 130                                      # 10, then 20 seconds
        run_worker(outbox, provider, "A", now=130)
        assert outbox.messages[flaky].status == "dead" and outbox.messages[flaky].last_error == "503"

        # A permanent failure is dead at once; claims never overlap between workers
        bad = outbox.enqueue("receipt:9:email", {}, now=200)
        provider.fail_next = [PermanentError("hard bounce")]
        run_worker(outbox, provider, "A", now=200)
        assert outbox.messages[bad].status == "dead" and outbox.messages[bad].attempts == 1
        ids = [outbox.enqueue(f"bulk:{n}", {}, now=300) for n in range(5)]
        claimed_a = {m.id for m in outbox.claim("A", now=300, limit=3)}
        claimed_b = {m.id for m in outbox.claim("B", now=300, limit=3)}
        assert claimed_a.isdisjoint(claimed_b) and claimed_a | claimed_b == set(ids)
        print({m.dedup_key: m.status for m in outbox.messages.values()})
        ''',
        "A clear lease model, ownership checks that prevent lost updates, crash recovery with a reaper, backoff with a dead-letter state, and the key insight that at-least-once delivery needs an idempotent consumer (or provider idempotency keys). Mapping it to PostgreSQL (`FOR UPDATE SKIP LOCKED`, conditional updates) shows production experience.",
        "- How would you implement `claim` in PostgreSQL, and what index makes it fast?\n"
        "- Why not just publish to Kafka or RabbitMQ directly from the request handler?\n"
        "- How do you choose the lease length relative to provider timeouts?\n"
        "- How would you prioritise OTPs over a large marketing backlog?",
    ),
    build(
        "int-failover-breaker", "Fail Over Between Providers with Circuit Breakers", "Hard", RELIABILITY,
        ["Circuit breaker", "Failover"], ["int-production", "int-email-providers"],
        "Write `ResilientSender(providers, threshold, cooldown, clock)`, where `providers` is a list of `(name, send_function)` in priority order. `send(message)` returns `(provider_name, result)` from the first provider that succeeds, or raises `AllProvidersFailed` listing every error.\n\n"
        "Give each provider a circuit breaker. It **opens** after `threshold` consecutive failures and is skipped while open. After `cooldown` seconds it's **half-open** and allows exactly one trial call at a time. A successful trial closes it; a failed trial re-opens it with a fresh cooldown. A success while closed resets the failure count.",
        [
            "Derive the state from `opened_at` and the clock, rather than storing it separately.",
            "Track whether a half-open trial is in flight, so only one request probes a recovering provider.",
            "A failed trial must restart the cooldown from now, not from the original opening.",
        ],
        "Separate the breaker (state and rules) from the sender (iteration and error collection). The breaker's state is computed: closed with no `opened_at`, open while within the cooldown, half-open after it. `allow()` lets one trial through in half-open by setting a flag. `record_failure()` re-opens with a fresh `opened_at` after a failed trial, or counts towards the threshold when closed. `record_success()` resets everything. The sender walks providers in priority order, skipping any whose breaker refuses, records each failure, and returns the first success. That's failover, and it means a dead primary costs nothing once its breaker is open.",
        r'''
        class AllProvidersFailed(Exception):
            def __init__(self, errors: list[str]):
                super().__init__("; ".join(errors))
                self.errors = errors


        class Breaker:
            def __init__(self, threshold: int, cooldown: float):
                self.threshold, self.cooldown = threshold, cooldown
                self.failures, self.opened_at, self.trial_in_flight = 0, None, False

            def state(self, now: float) -> str:
                if self.opened_at is None:
                    return "closed"
                return "open" if now - self.opened_at < self.cooldown else "half-open"

            def allow(self, now: float) -> bool:
                state = self.state(now)
                if state == "closed":
                    return True
                if state == "half-open" and not self.trial_in_flight:
                    self.trial_in_flight = True               # exactly one probe at a time
                    return True
                return False

            def record_success(self) -> None:
                self.failures, self.opened_at, self.trial_in_flight = 0, None, False

            def record_failure(self, now: float) -> None:
                if self.opened_at is not None:                # a failed trial: re-open with a fresh cooldown
                    self.opened_at, self.trial_in_flight = now, False
                    return
                self.failures += 1
                if self.failures >= self.threshold:
                    self.opened_at = now


        class ResilientSender:
            def __init__(self, providers, threshold: int = 3, cooldown: float = 30.0, clock=None):
                self.providers = [(name, send, Breaker(threshold, cooldown)) for name, send in providers]
                self.clock = clock

            def send(self, message):
                errors = []
                for name, send, breaker in self.providers:
                    if not breaker.allow(self.clock()):
                        errors.append(f"{name}: circuit open")
                        continue
                    try:
                        result = send(message)
                    except Exception as exc:                  # noqa: BLE001 - any provider failure counts
                        breaker.record_failure(self.clock())
                        errors.append(f"{name}: {exc}")
                        continue
                    breaker.record_success()
                    return name, result
                raise AllProvidersFailed(errors)


        class FakeProvider:
            def __init__(self, name: str):
                self.name, self.up, self.calls = name, True, 0

            def __call__(self, message: str) -> str:
                self.calls += 1
                if not self.up:
                    raise ConnectionError(f"{self.name} 503")
                return f"{self.name}:{message}"


        now = [0.0]
        ses, resend = FakeProvider("ses"), FakeProvider("resend")
        sender = ResilientSender([("ses", ses), ("resend", resend)], threshold=3, cooldown=30, clock=lambda: now[0])
        breaker = sender.providers[0][2]

        assert sender.send("m1") == ("ses", "ses:m1")
        ses.up = False
        for n in range(3):
            assert sender.send(f"f{n}")[0] == "resend"                  # failover on each failure
        assert breaker.state(now[0]) == "open" and ses.calls == 4
        sender.send("m5")
        assert ses.calls == 4                                            # open: the primary isn't called

        now[0] = 30
        assert breaker.state(now[0]) == "half-open"
        assert sender.send("m6")[0] == "resend" and ses.calls == 5       # the trial failed...
        assert breaker.state(now[0]) == "open" and breaker.opened_at == 30   # ...so a fresh cooldown starts
        now[0] = 59
        sender.send("m7")
        assert ses.calls == 5

        now[0] = 60
        ses.up = True
        assert sender.send("m8") == ("ses", "ses:m8") and breaker.state(now[0]) == "closed"

        probe = Breaker(threshold=1, cooldown=10)
        probe.record_failure(0)
        assert probe.allow(10) and not probe.allow(10)                   # only one trial at a time
        probe.record_success()
        assert probe.allow(11) and probe.allow(11)                       # closed again

        ses.up = resend.up = False
        try:
            sender.send("m9")
            raise AssertionError("expected AllProvidersFailed")
        except AllProvidersFailed as exc:
            assert exc.errors == ["ses: ses 503", "resend: resend 503"]
        print("failover and breaker tests pass")
        ''',
        "A correct three-state breaker, including the fresh cooldown after a failed trial and a single probe in half-open, plus clean separation between breaker and failover logic, with deterministic tests through an injected clock. Discussion of shared breaker state across instances, and of which exceptions should count as failures, shows depth.",
        "- Should a 400 error (bad request) count towards opening the breaker? Why not?\n"
        "- How would breakers coordinate across many servers (local state versus shared state in Redis)?\n"
        "- How do you avoid sending the same email through both providers when the first one timed out but actually succeeded?\n"
        "- What metrics and alerts would you attach to breaker state changes?",
    ),
]

# Build & Learn

A standalone, step-by-step learning app for Python (beginner to advanced), data structures and algorithms, FastAPI, server-side fundamentals, third-party integrations (WhatsApp, email, SMS, OTP verification and payment gateways), PostgreSQL, MongoDB, TypeScript, React, Linux and the command line, Docker, system design, generative AI, and MCP agents, with interview preparation for every topic, including hands-on coding and system design problems. The course tracker and optional AI tutor use a FastAPI backend; lesson completion is saved in a local SQLite database.

## What is included

- Fifteen practical courses with 207 short lessons, from beginner to advanced, and a build-it-yourself exercise in each lesson:

  | # | Course | Level | Lessons |
  | --- | --- | --- | --- |
  | 1 | Python Foundations | Beginner | 10 |
  | 2 | Data Structures and Algorithms with Python (including math for coding interviews and a method for the coding round) | Beginner to advanced | 21 |
  | 3 | Advanced Python | Advanced | 14 |
  | 4 | FastAPI in Practice (including JWT auth and SQLAlchemy) | Beginner to intermediate | 10 |
  | 5 | Server-Side Fundamentals (HTTP, REST, auth, security, Redis, background jobs, real time, concurrency, observability) | Intermediate | 11 |
  | 6 | Third-Party Integrations (WhatsApp Cloud API templates and chatbots, email with SMTP and providers, SMS with Twilio, OTP verification and phone binding, Razorpay and Stripe payments, webhooks, ledgers and a notification handler) | Intermediate to advanced | 16 |
  | 7 | PostgreSQL and SQL | Beginner to advanced | 16 |
  | 8 | MongoDB and NoSQL | Beginner to advanced | 11 |
  | 9 | TypeScript for Applications | Beginner | 10 |
  | 10 | React from Basics to Advanced (an online store with Redux Toolkit and Zustand, TanStack Query, email OTP sign-in, Stripe payments, React 19 and Next.js) | Beginner to advanced | 18 |
  | 11 | Linux and the Command Line (files, grep/sed/awk, pipes, permissions, processes, systemd, networking, SSH, disks, troubleshooting, Bash scripting, deploying a server) | Beginner to advanced | 16 |
  | 12 | Docker for Developers (and an introduction to Kubernetes) | Beginner to advanced | 14 |
  | 13 | System Design (scaling, caching, sharding, consensus, object storage, streaming, queues, reliability, case studies) | Intermediate to advanced | 16 |
  | 14 | Generative AI with Python (including RAG: chunking, pgvector, hybrid search, reranking and RAG evaluation) | Intermediate | 13 |
  | 15 | Agents and MCP (including serving RAG over MCP) | Intermediate | 11 |

- Interview preparation: 526 interview questions, each with a model answer and an "In practice" note on where the idea is used in real systems. Every lesson has at least two, and most have three. Each course also has an **Interview prep** page that collects all of its questions for revision.

- Problem solving: 113 interview problems with hints you reveal one at a time and full worked answers, on a **Problem solving** page for each course that has them:
  - **DSA**: 64 LeetCode-style coding problems (12 easy, 44 medium, 8 hard) across 14 patterns, from hashing and sliding windows to graphs, dynamic programming, bit manipulation and 18 math and logic problems (primes, modular power, combinatorics, Roman numerals, a calculator, spiral matrices and more). Each has an approach, a runnable Python solution with tests, its complexity, and follow-up questions, and you can **solve every one in the browser**.
  - **System design**: 16 design problems (rate limiter, key-value store, web crawler, video streaming, payments, collaborative editor and more), answered with requirements, estimates, a high-level design, deep dives and trade-offs, plus 3 object-oriented (low-level) design problems with Python code.
  - **React**: 10 frontend machine-coding problems (cart totals, star rating, OTP input, debounced search, `useFetch`, undo/redo, autocomplete, a store built on `useSyncExternalStore` and more), each with a solution and Testing Library tests.
  - **Third-Party Integrations**: 10 backend coding problems (signed webhooks with secret rotation, retries with `Retry-After`, E.164 phone numbers, SMS segment counting, an OTP manager, the WhatsApp 24-hour window, idempotent payment webhooks, notification routing with quiet hours, an outbox dispatcher with leases, and provider failover with circuit breakers), each with a runnable Python solution and tests.
  - **Linux**: 10 command-line and shell-scripting problems (top IPs in a log, status-code reports, safe cleanup with find, replacing config values across files, slowest endpoints, freeing a busy port, diagnosing a full disk, error spikes per minute, a self-healing health check and duplicate files), each a Bash script with its own tests.
  - Mark problems as solved to track them; lesson pages link to the problems that practise them.

- **In-browser Python practice**: every DSA problem has a **Solve it in the browser** page with a code editor, **Run tests** (each test case shown as passed or failed, with the value your code returned and the expected one), **Run**, and a Python terminal that shares your code's variables. There is also a free **Python playground**. Python runs on your own device with Pyodide (WebAssembly) in a background worker, so nothing runs on the server, an infinite loop is stopped after 10 seconds, and your code is saved in your browser.
- A persistent progress tracker, with course and overall completion percentages.
- A TypeScript/Vite web app that talks to the FastAPI service.
- A full tutorial page for every lesson: explanations with code examples, key points, a worked solution to the practice exercise, and a short quiz with answers and explanations.
- An optional AI learning coach powered by Claude (through the official Anthropic SDK), which knows which lesson you're reading. The API key stays on the Python server.
- API documentation at `/docs` and focused tests for the course and progress APIs.

The coach needs your own provider API key and may incur provider charges. Without it, the learning tracker still works and the chat endpoint explains how to configure one. The coach does not currently have MCP tools; connecting a local course-search tool is a hands-on exercise in the Agents and MCP course.

## Requirements

- Python 3.10 or later
- Node.js 20.19 or later

## Run on Windows

Open this standalone project folder in VS Code, then open two PowerShell terminals with their working directory set to the project folder.

### Terminal 1: FastAPI backend

```powershell
cd api
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -m uvicorn app.main:app --reload
```

The API is at `http://localhost:8000`. Browse `http://localhost:8000/docs` to explore its endpoints. Progress is stored in `api/data/progress.sqlite3`.

To enable the AI learning coach, edit `api/.env` and set `ANTHROPIC_API_KEY` to your own key from the Claude Console; the account needs API credits. `ANTHROPIC_MODEL` defaults to `claude-opus-5-5`. (Alternatively, leave it empty and set `OPENAI_API_KEY`, `OPENAI_MODEL` and `OPENAI_BASE_URL` for an OpenAI-compatible provider.) Restart the backend after changing the settings. Keep `.env` private; never add a real key to source control.

### Terminal 2: TypeScript web app

```powershell
cd web
npm install
npm run dev
```

Open the local URL printed by Vite (usually `http://localhost:5173`).

## Learn and track progress

1. Choose a course and click **Start lesson** on its first lesson.
2. Read the tutorial, try the practice exercise yourself, then compare with **Show a solution** and answer the quiz.
3. Use **Mark done** to update your progress. It is saved in SQLite and remains after a restart.
4. Choose **Continue learning** to jump to the next incomplete lesson.
5. Ask the learning coach for an explanation or hint after configuring an AI provider.
6. Follow the courses in order to finish with a Python MCP server and an AI study-assistant capstone.

## Send yourself a test notification

The Third-Party Integrations course teaches with fake providers, so nothing is sent while you learn. To see a real WhatsApp message, email and SMS arrive on your own phone, fill in the provider settings in `api/.env` (git-ignored; `.env.example` lists them all) and run `scripts/send_test_notifications.py`.

1. **Your details**: set `NOTIFY_WHATSAPP_TO` and `NOTIFY_SMS_TO` to your number with the country code (for example `919876543210`), and `NOTIFY_EMAIL_TO` to your email address.
2. **WhatsApp** (free test number): at developers.facebook.com, create an app of type Business and add the **WhatsApp** product. Under **WhatsApp > API Setup**, add your own number to the "To" list and confirm it with the code WhatsApp sends. Then copy the **temporary access token** into `WHATSAPP_TOKEN` and the **Phone number ID** into `WHATSAPP_PHONE_NUMBER_ID`. The temporary token expires after 24 hours; generate a new one, or create a system user token for longer use.
3. **Email** (Gmail): turn on 2-Step Verification for your Google account, create an app password at myaccount.google.com/apppasswords, and set `SMTP_USERNAME` to your Gmail address and `SMTP_PASSWORD` to the 16-character app password.
4. **SMS** (optional, Twilio): a trial account at console.twilio.com gives you `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN` and a trial number for `TWILIO_FROM`. Trial accounts can only text verified numbers, and SMS to Indian numbers may need DLT registration.

Then, from the `api` folder:

```powershell
.\.venv\Scripts\python.exe scripts\send_test_notifications.py --dry-run         # check the settings
.\.venv\Scripts\python.exe scripts\send_test_notifications.py                   # send on every configured channel
.\.venv\Scripts\python.exe scripts\send_test_notifications.py --only whatsapp
```

WhatsApp first delivers the `hello_world` template. Reply to it from your phone, and for the next 24 hours you can also send free-form text with `--only whatsapp --text "Hello"`. Channels that aren't configured are skipped, and errors come with a hint, such as how to fix "number not in allowed list".

## Verify the projects

```powershell
cd api
python -m pip install -r requirements-dev.txt
python -m pytest
```

In another terminal:

```powershell
cd web
npm run typecheck
npm run build
```

## Deploy to Render

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/sdp04sg/course_python_genai)

The site runs as one Docker service on Render: FastAPI serves the web app and the API from the same URL, and progress is saved on a persistent disk. Because progress is shared, the whole site is protected by a password (`APP_PASSWORD`).

In short: create a Blueprint from this repository in Render, set `APP_PASSWORD` (and optionally `ANTHROPIC_API_KEY`), and open the URL Render gives you. Every push to `main` redeploys the site.

See **[DEPLOYMENT.md](DEPLOYMENT.md)** for the full step-by-step guide, including cost, custom domains, the free-plan option, and troubleshooting.

## API endpoints

- `GET /api/health` — service status
- `GET /api/courses` — course, module, lesson, and exercise content
- `GET /api/progress` — saved lesson-completion state
- `PUT /api/progress/{lesson_id}` — mark a lesson (or an interview problem) complete or incomplete
- `GET /api/lessons/{lesson_id}` — the tutorial, key points, solution, quiz, and interview questions for one lesson
- `GET /api/courses/{course_id}/interview` — every interview question in a course, grouped by lesson
- `GET /api/courses/{course_id}/problems` — the course's interview problems, with hints, worked answers and (for Python problems) practice starter code and tests
- `GET /api/practice/runner.py` — the Python test runner that the browser loads into Pyodide
- `POST /api/chat` — send tutor messages (and optionally the current `lesson_id`) to Claude

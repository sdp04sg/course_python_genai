COURSES = [
    {
        "id": "python",
        "title": "Python Foundations",
        "subtitle": "Learn the language by building useful programs.",
        "level": "Beginner",
        "modules": [
            {
                "title": "Getting started",
                "lessons": [
                    {
                        "id": "python-setup",
                        "title": "Install Python and run your first script",
                        "practice": "Create hello.py, run it from a terminal, and print your name.",
                        "minutes": 20,
                    },
                    {
                        "id": "python-variables",
                        "title": "Variables, values, and basic types",
                        "practice": "Store a book title, page count, and reading status; print a summary.",
                        "minutes": 25,
                    },
                ],
            },
            {
                "title": "Decisions and repetition",
                "lessons": [
                    {
                        "id": "python-conditionals",
                        "title": "Make decisions with if, elif, and else",
                        "practice": "Write a grade checker that handles invalid scores.",
                        "minutes": 30,
                    },
                    {
                        "id": "python-loops",
                        "title": "Repeat work with for and while loops",
                        "practice": "Build a number-guessing game with a limited number of turns.",
                        "minutes": 35,
                    },
                ],
            },
            {
                "title": "Functions and collections",
                "lessons": [
                    {
                        "id": "python-functions",
                        "title": "Write reusable functions",
                        "practice": "Refactor the grade checker into functions with clear inputs and outputs.",
                        "minutes": 35,
                    },
                    {
                        "id": "python-strings",
                        "title": "Process text with string methods and f-strings",
                        "practice": "Write `clean_names()` that trims spaces, fixes capitalisation and drops blank entries from a list of names, then print them as an aligned, numbered table with f-strings.",
                        "minutes": 35,
                    },
                    {
                        "id": "python-collections",
                        "title": "Work with lists, dictionaries, and sets",
                        "practice": "Build a small contact book with add, find, and list operations.",
                        "minutes": 40,
                    },
                    {
                        "id": "python-comprehensions",
                        "title": "Write comprehensions and use built-in helpers",
                        "practice": "From a list of order dictionaries, build a list of totals, each customer's spending, the set of products and the top three orders, using comprehensions, `sorted`, `zip`, `any` and `all`.",
                        "minutes": 35,
                    },
                ],
            },
            {
                "title": "Real-world Python",
                "lessons": [
                    {
                        "id": "python-files-errors",
                        "title": "Read files and handle errors",
                        "practice": "Load a text file and report a helpful message when it is missing.",
                        "minutes": 40,
                    },
                    {
                        "id": "python-classes-tests",
                        "title": "Use classes, modules, and tests",
                        "practice": "Model a task list and write unit tests for adding and completing tasks.",
                        "minutes": 50,
                    },
                ],
            },
        ],
    },
    {
        "id": "dsa",
        "title": "Data Structures and Algorithms with Python",
        "subtitle": "Solve problems efficiently, from Big-O basics to dynamic programming.",
        "level": "Beginner to advanced",
        "modules": [
            {
                "title": "Thinking about efficiency",
                "lessons": [
                    {
                        "id": "dsa-big-o",
                        "title": "Measure and reason about Big-O complexity",
                        "practice": "Time three ways to find duplicates in a list with timeit, then explain the Big-O of each.",
                        "minutes": 35,
                    },
                    {
                        "id": "dsa-builtins",
                        "title": "Know the cost of lists, dicts, sets, and deques",
                        "practice": "Benchmark membership tests and front insertions on a list, a set, and a deque, and explain the results.",
                        "minutes": 35,
                    },
                ],
            },
            {
                "title": "Linear data structures",
                "lessons": [
                    {
                        "id": "dsa-arrays",
                        "title": "Solve array problems with two pointers and sliding windows",
                        "practice": "Find a pair with a target sum in a sorted list, then the longest substring without repeating characters.",
                        "minutes": 45,
                    },
                    {
                        "id": "dsa-stacks-queues",
                        "title": "Use stacks and queues",
                        "practice": "Check balanced brackets with a stack, and simulate a print queue with collections.deque.",
                        "minutes": 40,
                    },
                    {
                        "id": "dsa-linked-lists",
                        "title": "Build and manipulate linked lists",
                        "practice": "Implement a singly linked list with append, delete, and reverse, and write a test for each method.",
                        "minutes": 50,
                    },
                    {
                        "id": "dsa-prefix-monotonic",
                        "title": "Use prefix sums and monotonic stacks",
                        "practice": "Answer many 'total sales from day i to day j' queries in O(1) with a prefix-sum array, then find how many days each day waits for higher sales, using a monotonic stack.",
                        "minutes": 45,
                    },
                ],
            },
            {
                "title": "Recursion, searching, and sorting",
                "lessons": [
                    {
                        "id": "dsa-recursion",
                        "title": "Think recursively and backtrack",
                        "practice": "Generate every subset and permutation of a small list, then place 4 queens on a 4x4 board.",
                        "minutes": 50,
                    },
                    {
                        "id": "dsa-binary-search",
                        "title": "Search sorted data with binary search",
                        "practice": "Implement binary search, then find the first and last position of a value; test empty and one-item lists.",
                        "minutes": 40,
                    },
                    {
                        "id": "dsa-sorting",
                        "title": "Implement merge sort and quicksort",
                        "practice": "Write both sorts, compare their speed with sorted() on 10,000 random numbers, and note which are stable.",
                        "minutes": 55,
                    },
                ],
            },
            {
                "title": "Hashing, trees, and heaps",
                "lessons": [
                    {
                        "id": "dsa-hashing",
                        "title": "Solve problems with hash maps and sets",
                        "practice": "Solve two-sum, group anagrams, and find the first non-repeating character with dict and Counter.",
                        "minutes": 45,
                    },
                    {
                        "id": "dsa-trees",
                        "title": "Traverse binary trees and binary search trees",
                        "practice": "Build a binary search tree with insert and search, then write in-order and level-order traversals.",
                        "minutes": 55,
                    },
                    {
                        "id": "dsa-heaps",
                        "title": "Use heaps and priority queues",
                        "practice": "Keep the k largest numbers from a stream and merge k sorted lists with heapq.",
                        "minutes": 45,
                    },
                ],
            },
            {
                "title": "Graphs",
                "lessons": [
                    {
                        "id": "dsa-graph-traversal",
                        "title": "Represent graphs and explore them with BFS and DFS",
                        "practice": "Count the islands in a grid with DFS, then find the shortest path through a maze with BFS.",
                        "minutes": 55,
                    },
                    {
                        "id": "dsa-shortest-paths",
                        "title": "Find weighted shortest paths with Dijkstra's algorithm",
                        "practice": "Compute the fastest travel time between cities from a weighted adjacency list using heapq.",
                        "minutes": 55,
                    },
                    {
                        "id": "dsa-topo-union-find",
                        "title": "Order tasks with topological sort and union-find",
                        "practice": "Decide whether a set of course prerequisites can be completed, and detect cycles with union-find.",
                        "minutes": 55,
                    },
                ],
            },
            {
                "title": "Advanced problem solving",
                "lessons": [
                    {
                        "id": "dsa-dynamic-programming",
                        "title": "Solve problems with dynamic programming",
                        "practice": "Solve coin change and longest common subsequence, first with memoization, then with a table.",
                        "minutes": 60,
                    },
                    {
                        "id": "dsa-greedy",
                        "title": "Apply greedy algorithms and interval patterns",
                        "practice": "Schedule the most non-overlapping meetings, merge overlapping intervals, and explain why greedy works.",
                        "minutes": 45,
                    },
                    {
                        "id": "dsa-bit-manipulation",
                        "title": "Use bit manipulation",
                        "practice": "Write functions that grant, revoke and check permission bits in an integer, count the set bits, and list every subset of a small list with a bitmask.",
                        "minutes": 40,
                    },
                    {
                        "id": "dsa-tries-practice",
                        "title": "Build a trie and practice timed problem solving",
                        "practice": "Build a trie-based autocomplete, then solve three mixed problems in 60 minutes and review their complexity.",
                        "minutes": 75,
                    },
                ],
            },
            {
                "title": "Math and the coding round",
                "lessons": [
                    {
                        "id": "dsa-math",
                        "title": "Math for coding interviews: digits, primes, GCD, modular arithmetic and counting",
                        "practice": "Build a math toolkit (GCD, a primality test, a sieve, modular power and n-choose-k modulo a prime) and test it against Python's built-ins.",
                        "minutes": 50,
                    },
                    {
                        "id": "dsa-coding-round",
                        "title": "Ace the coding round: clarify, brute force, optimise, test and explain",
                        "practice": "Solve a new problem with the five-step method, test the fast solution against the brute force on random inputs, then solve three problems in the browser with Run tests.",
                        "minutes": 45,
                    },
                ],
            },
        ],
    },
    {
        "id": "python-advanced",
        "title": "Advanced Python",
        "subtitle": "Write idiomatic, typed, concurrent, production-ready Python.",
        "level": "Advanced",
        "modules": [
            {
                "title": "Functions and iteration in depth",
                "lessons": [
                    {
                        "id": "pyadv-generators",
                        "title": "Build lazy pipelines with iterators and generators",
                        "practice": "Stream a large log file with generators, keep only error lines, and count them without loading the whole file.",
                        "minutes": 45,
                    },
                    {
                        "id": "pyadv-decorators",
                        "title": "Write decorators and closures",
                        "practice": "Write @timer and @retry(times=3) decorators that keep the wrapped function's name with functools.wraps.",
                        "minutes": 50,
                    },
                    {
                        "id": "pyadv-context-managers",
                        "title": "Manage resources with context managers",
                        "practice": "Write a timing context manager as a class and with contextlib, and check cleanup still runs after an exception.",
                        "minutes": 40,
                    },
                ],
            },
            {
                "title": "Types and the data model",
                "lessons": [
                    {
                        "id": "pyadv-typing",
                        "title": "Use type hints, generics, and protocols with mypy",
                        "practice": "Type the task-list project, define a Protocol for its storage, and make mypy --strict pass.",
                        "minutes": 50,
                    },
                    {
                        "id": "pyadv-dataclasses",
                        "title": "Model data with dataclasses and enums",
                        "practice": "Rewrite the contact book with frozen dataclasses and an Enum for the contact type; compare equality and sorting.",
                        "minutes": 40,
                    },
                    {
                        "id": "pyadv-pattern-matching",
                        "title": "Use structural pattern matching",
                        "practice": "Write a function that handles JSON-like commands such as `{\"action\": \"move\", \"x\": 1, \"y\": 2}` with `match`, including guards and a default case for unknown commands.",
                        "minutes": 40,
                    },
                    {
                        "id": "pyadv-data-model",
                        "title": "Make classes feel built-in with special methods",
                        "practice": "Build a Vector class that supports +, ==, len(), iteration, and a helpful repr.",
                        "minutes": 45,
                    },
                    {
                        "id": "pyadv-descriptors",
                        "title": "Control attributes with descriptors, __slots__ and metaclasses",
                        "practice": "Write a `Positive` descriptor that rejects zero, negative and non-numeric values, use it for a product's price and stock, and add `__slots__` to the class.",
                        "minutes": 45,
                    },
                ],
            },
            {
                "title": "Concurrency and performance",
                "lessons": [
                    {
                        "id": "pyadv-asyncio",
                        "title": "Run concurrent I/O with asyncio",
                        "practice": "Fetch five URLs at once with httpx.AsyncClient and asyncio.gather, with a timeout on each request.",
                        "minutes": 55,
                    },
                    {
                        "id": "pyadv-threads-processes",
                        "title": "Choose threads or processes with concurrent.futures",
                        "practice": "Compare thread and process pools on a download task and a number-crunching task, and explain the GIL's role.",
                        "minutes": 50,
                    },
                    {
                        "id": "pyadv-performance",
                        "title": "Profile and optimize slow code",
                        "practice": "Profile a slow script with cProfile, speed up its slowest function, and cache a pure function with functools.cache.",
                        "minutes": 45,
                    },
                ],
            },
            {
                "title": "Production-grade Python",
                "lessons": [
                    {
                        "id": "pyadv-packaging",
                        "title": "Package a project with pyproject.toml",
                        "practice": "Make the task list an installable package with a command-line entry point, and install it in a fresh virtual environment.",
                        "minutes": 50,
                    },
                    {
                        "id": "pyadv-testing",
                        "title": "Test in depth with fixtures, parametrize, and mocks",
                        "practice": "Test the task-list package with a temporary-file fixture, parametrized edge cases, and a mocked clock.",
                        "minutes": 55,
                    },
                    {
                        "id": "pyadv-logging-errors",
                        "title": "Design logging, configuration, and custom exceptions",
                        "practice": "Add logging, settings from environment variables, and a small custom exception hierarchy to the task-list CLI.",
                        "minutes": 45,
                    },
                ],
            },
        ],
    },
    {
        "id": "fastapi",
        "title": "FastAPI in Practice",
        "subtitle": "Turn Python skills into tested web APIs.",
        "level": "Beginner to intermediate",
        "modules": [
            {
                "title": "Your first API",
                "lessons": [
                    {
                        "id": "fastapi-first-app",
                        "title": "Create an app and explore interactive docs",
                        "practice": "Build a health endpoint and try it in Swagger UI at /docs.",
                        "minutes": 30,
                    },
                    {
                        "id": "fastapi-path-query",
                        "title": "Path parameters, query parameters, and responses",
                        "practice": "Add a searchable books endpoint with pagination parameters.",
                        "minutes": 35,
                    },
                ],
            },
            {
                "title": "Validate and structure data",
                "lessons": [
                    {
                        "id": "fastapi-pydantic",
                        "title": "Validate requests with Pydantic models",
                        "practice": "Create a request model that rejects empty task names.",
                        "minutes": 40,
                    },
                    {
                        "id": "fastapi-crud",
                        "title": "Build create, read, update, and delete routes",
                        "practice": "Implement an in-memory tasks API and verify each HTTP method.",
                        "minutes": 50,
                    },
                ],
            },
            {
                "title": "Persistence and dependencies",
                "lessons": [
                    {
                        "id": "fastapi-sqlite",
                        "title": "Persist data with SQLite",
                        "practice": "Move the tasks API to SQLite and confirm data survives a restart.",
                        "minutes": 55,
                    },
                    {
                        "id": "fastapi-sqlalchemy",
                        "title": "Use SQLAlchemy and Alembic migrations",
                        "practice": "Model authors and books with SQLAlchemy 2.0, add `POST /books` and `GET /authors/{id}/books` with a session dependency, and write an Alembic migration that adds a `published_year` column.",
                        "minutes": 50,
                    },
                    {
                        "id": "fastapi-dependencies",
                        "title": "Reuse logic with dependency injection",
                        "practice": "Provide a database session through a FastAPI dependency.",
                        "minutes": 40,
                    },
                ],
            },
            {
                "title": "Reliable APIs",
                "lessons": [
                    {
                        "id": "fastapi-auth",
                        "title": "Secure endpoints with OAuth2 and JWT",
                        "practice": "Add a `/token` login route that checks a hashed password and returns a JWT, protect `/me` and an admin-only route with dependencies, and test both with TestClient.",
                        "minutes": 50,
                    },
                    {
                        "id": "fastapi-errors",
                        "title": "Handle errors, status codes, and configuration",
                        "practice": "Return useful 404 and 409 responses for task operations.",
                        "minutes": 35,
                    },
                    {
                        "id": "fastapi-testing",
                        "title": "Test endpoints and prepare a deployment",
                        "practice": "Write API tests with a temporary database and document startup steps.",
                        "minutes": 50,
                    },
                ],
            },
        ],
    },
    {
        "id": "backend",
        "title": "Server-Side Fundamentals",
        "subtitle": "How HTTP, APIs, authentication, security and production servers work.",
        "level": "Intermediate",
        "modules": [
            {
                "title": "HTTP and APIs",
                "lessons": [
                    {
                        "id": "be-http",
                        "title": "How HTTP works: requests, responses and status codes",
                        "practice": "Send requests to this app's API from Python, print the status codes and headers, and explain each status-code class.",
                        "minutes": 35,
                    },
                    {
                        "id": "be-rest",
                        "title": "Design clean REST APIs",
                        "practice": "Design versioned, paginated endpoints for a library API with one consistent error format.",
                        "minutes": 40,
                    },
                    {
                        "id": "be-browser-rules",
                        "title": "CORS, cookies and HTTP caching",
                        "practice": "Allow your frontend's origin with CORS and add an ETag so repeat requests get 304 Not Modified.",
                        "minutes": 40,
                    },
                ],
            },
            {
                "title": "Authentication and security",
                "lessons": [
                    {
                        "id": "be-auth",
                        "title": "Authentication: passwords, sessions and tokens",
                        "practice": "Hash and verify passwords with scrypt, then issue and verify a signed token that expires.",
                        "minutes": 50,
                    },
                    {
                        "id": "be-authz",
                        "title": "Authorization, roles and OAuth 2.0",
                        "practice": "Let only admins delete orders, and let customers read only their own orders.",
                        "minutes": 45,
                    },
                    {
                        "id": "be-security",
                        "title": "Web security essentials: injection, XSS, CSRF and SSRF",
                        "practice": "Find and fix an SQL injection, an XSS bug and an SSRF bug in a small app.",
                        "minutes": 50,
                    },
                ],
            },
            {
                "title": "Caching, jobs and real time",
                "lessons": [
                    {
                        "id": "be-redis",
                        "title": "Cache and coordinate with Redis",
                        "practice": "Add cache-aside caching with a TTL to a slow lookup, a per-user rate limit, and a lock that only its owner can release, testing them with fakeredis.",
                        "minutes": 45,
                    },
                    {
                        "id": "be-jobs",
                        "title": "Run background jobs with task queues",
                        "practice": "Move a welcome email out of the signup request into a background job with retries, exponential backoff, idempotency and a dead-letter queue.",
                        "minutes": 45,
                    },
                    {
                        "id": "be-realtime",
                        "title": "Push updates in real time: WebSockets and server-sent events",
                        "practice": "Build a FastAPI chat room that broadcasts each message over WebSockets and an endpoint that streams a job's progress as server-sent events, then test both with TestClient.",
                        "minutes": 45,
                    },
                ],
            },
            {
                "title": "Servers in production",
                "lessons": [
                    {
                        "id": "be-concurrency",
                        "title": "Concurrency: processes, threads, async and the GIL",
                        "practice": "Time sequential and concurrent I/O with asyncio, then move a blocking call off the event loop.",
                        "minutes": 45,
                    },
                    {
                        "id": "be-observability",
                        "title": "Logging, metrics, tracing and health checks",
                        "practice": "Add middleware that logs each request as JSON with a request ID, status and duration.",
                        "minutes": 40,
                    },
                ],
            },
        ],
    },
    {
        "id": "integrations",
        "title": "Third-Party Integrations",
        "subtitle": "Send WhatsApp, email and SMS notifications, verify OTPs and take payments through provider APIs.",
        "level": "Intermediate to advanced",
        "modules": [
            {
                "title": "Integration foundations",
                "lessons": [
                    {
                        "id": "int-api-clients",
                        "title": "Call third-party APIs reliably",
                        "practice": "Wrap a provider API in an `httpx` client with secrets from the environment, timeouts, retries that honour `Retry-After` and an idempotency key, then test it with `httpx.MockTransport`.",
                        "minutes": 45,
                    },
                    {
                        "id": "int-webhooks",
                        "title": "Receive and verify webhooks",
                        "practice": "Build a FastAPI webhook endpoint that verifies an HMAC signature over the raw body, rejects stale timestamps, ignores duplicate event IDs and queues the work.",
                        "minutes": 45,
                    },
                ],
            },
            {
                "title": "Email notifications",
                "lessons": [
                    {
                        "id": "int-email-smtp",
                        "title": "Send email with SMTP and templates",
                        "practice": "Send an order-confirmation email with HTML and plain-text parts rendered from Jinja2 templates, and capture it with a local SMTP server.",
                        "minutes": 40,
                    },
                    {
                        "id": "int-email-providers",
                        "title": "Transactional email providers and deliverability",
                        "practice": "Put an HTTP email API behind an `EmailSender` interface, add one-click unsubscribe headers, and keep a suppression list fed by bounces and complaints.",
                        "minutes": 45,
                    },
                ],
            },
            {
                "title": "SMS and phone numbers",
                "lessons": [
                    {
                        "id": "int-sms",
                        "title": "Validate phone numbers and send SMS",
                        "practice": "Normalise phone numbers to E.164, send an SMS through Twilio's API, and update the message's status from a signed status callback.",
                        "minutes": 45,
                    },
                ],
            },
            {
                "title": "WhatsApp Business",
                "lessons": [
                    {
                        "id": "int-whatsapp-templates",
                        "title": "Send WhatsApp template messages",
                        "practice": "Send an approved order-update template with body parameters through the WhatsApp Cloud API, and send free-form text only inside the 24-hour window.",
                        "minutes": 45,
                    },
                    {
                        "id": "int-whatsapp-chat",
                        "title": "Build a WhatsApp chatbot with webhooks",
                        "practice": "Answer Meta's webhook handshake, verify signatures, reply to incoming messages with interactive buttons, and record delivery and read statuses.",
                        "minutes": 50,
                    },
                ],
            },
            {
                "title": "OTP verification",
                "lessons": [
                    {
                        "id": "int-otp-service",
                        "title": "Send and verify OTPs over SMS, WhatsApp and email",
                        "practice": "Build `/otp/send` and `/otp/verify` endpoints on Redis with hashed codes, expiry, attempt limits, resend cooldowns and a choice of channel.",
                        "minutes": 50,
                    },
                    {
                        "id": "int-otp-phone-binding",
                        "title": "Bind phone numbers to accounts, with managed verification and TOTP",
                        "practice": "Link a verified phone number to an account, notify the old number when it changes, add authenticator-app TOTP, and block SMS pumping with country and prefix limits.",
                        "minutes": 45,
                    },
                ],
            },
            {
                "title": "Payment gateways",
                "lessons": [
                    {
                        "id": "int-payments-gateway",
                        "title": "Accept payments with a gateway: orders, checkout and signatures",
                        "practice": "Create a Razorpay order on the server, open Checkout in the browser, and verify the payment signature before marking the order paid.",
                        "minutes": 50,
                    },
                    {
                        "id": "int-payments-webhooks",
                        "title": "Payment webhooks, captures and refunds",
                        "practice": "Handle `payment.captured`, `payment.failed` and `refund.processed` webhooks idempotently, and issue partial refunds that can never exceed the captured amount.",
                        "minutes": 45,
                    },
                    {
                        "id": "int-payments-ledger",
                        "title": "Transactions, ledgers and reconciliation",
                        "practice": "Record payments with a state machine and a double-entry ledger, then reconcile them against the gateway's settlement report.",
                        "minutes": 50,
                    },
                ],
            },
            {
                "title": "Notification handler",
                "lessons": [
                    {
                        "id": "int-notifications",
                        "title": "Build one notification handler for every channel",
                        "practice": "Write a `NotificationService` that picks channels from user preferences, renders a template per channel, skips duplicates, respects quiet hours and falls back from WhatsApp to SMS to email.",
                        "minutes": 50,
                    },
                    {
                        "id": "int-notification-delivery",
                        "title": "Deliver notifications reliably: outbox, queues and status tracking",
                        "practice": "Save notifications with a transactional outbox, dispatch them from a worker with retries and a dead-letter state, and update delivery status from provider webhooks.",
                        "minutes": 50,
                    },
                ],
            },
            {
                "title": "Test and ship",
                "lessons": [
                    {
                        "id": "int-testing",
                        "title": "Test integrations without calling real providers",
                        "practice": "Test SMS, WhatsApp and payment code with `respx`, fakes and signed webhook fixtures, and write a sandbox smoke test that skips when credentials aren't set.",
                        "minutes": 40,
                    },
                    {
                        "id": "int-production",
                        "title": "Run integrations in production",
                        "practice": "Add circuit breakers with provider failover, an outbound rate limit and masked logging, and check the go-live list for secrets, consent and compliance.",
                        "minutes": 45,
                    },
                ],
            },
        ],
    },
    {
        "id": "postgres",
        "title": "PostgreSQL and SQL",
        "subtitle": "Store, query and protect data with the leading open-source database.",
        "level": "Beginner to advanced",
        "modules": [
            {
                "title": "Getting started",
                "lessons": [
                    {
                        "id": "pg-setup",
                        "title": "Install PostgreSQL and connect with psql",
                        "practice": "Start PostgreSQL (installer or Docker), connect with psql, create a database called learning and list its tables.",
                        "minutes": 30,
                    },
                    {
                        "id": "pg-tables",
                        "title": "Create tables with the right types and constraints",
                        "practice": "Create a students table with an identity primary key, a unique email and a CHECK on age, then try to insert invalid rows.",
                        "minutes": 40,
                    },
                ],
            },
            {
                "title": "Querying data",
                "lessons": [
                    {
                        "id": "pg-select",
                        "title": "Query rows with SELECT, WHERE, ORDER BY and LIMIT",
                        "practice": "Find the five newest students whose email ends in @example.com, sorted by signup date.",
                        "minutes": 35,
                    },
                    {
                        "id": "pg-modify",
                        "title": "Insert, update and delete safely with RETURNING",
                        "practice": "Insert three courses, raise one course's price by 10%, delete another, and return the changed rows each time.",
                        "minutes": 35,
                    },
                    {
                        "id": "pg-aggregate",
                        "title": "Summarise data with GROUP BY and HAVING",
                        "practice": "Count enrolments and average scores per course, and keep only courses with more than two students.",
                        "minutes": 40,
                    },
                ],
            },
            {
                "title": "Relationships",
                "lessons": [
                    {
                        "id": "pg-joins",
                        "title": "Combine tables with joins",
                        "practice": "List every student with their courses, including students who haven't enrolled in anything.",
                        "minutes": 45,
                    },
                    {
                        "id": "pg-schema-design",
                        "title": "Design a normalized schema with foreign keys",
                        "practice": "Model students, courses and enrolments (many-to-many) with foreign keys and sensible ON DELETE rules.",
                        "minutes": 50,
                    },
                ],
            },
            {
                "title": "Advanced SQL",
                "lessons": [
                    {
                        "id": "pg-ctes",
                        "title": "Break down queries with subqueries and CTEs",
                        "practice": "Find students who scored above their course's average with a CTE, then walk a category tree with WITH RECURSIVE.",
                        "minutes": 50,
                    },
                    {
                        "id": "pg-window",
                        "title": "Rank and compare rows with window functions",
                        "practice": "Rank students within each course by score, keep the top three, and compute a running total of daily signups.",
                        "minutes": 50,
                    },
                    {
                        "id": "pg-jsonb",
                        "title": "Store flexible data with JSONB and arrays",
                        "practice": "Store lesson metadata in a JSONB column, query a nested key and add a GIN index for containment queries.",
                        "minutes": 45,
                    },
                    {
                        "id": "pg-views-functions",
                        "title": "Reuse logic with views, functions and triggers",
                        "practice": "Create a view of customer totals, a materialized daily sales report, a lifetime-value function and a trigger that keeps `updated_at` current.",
                        "minutes": 45,
                    },
                    {
                        "id": "pg-full-text",
                        "title": "Search text with full-text search and trigram indexes",
                        "practice": "Add ranked, highlighted search to an articles table with a weighted, generated `tsvector` column and a GIN index, plus typo-tolerant title search with `pg_trgm`.",
                        "minutes": 45,
                    },
                ],
            },
            {
                "title": "Performance and reliability",
                "lessons": [
                    {
                        "id": "pg-indexes",
                        "title": "Speed up queries with indexes and EXPLAIN",
                        "practice": "Load 100,000 rows, compare EXPLAIN ANALYZE before and after adding an index, and explain the difference.",
                        "minutes": 55,
                    },
                    {
                        "id": "pg-transactions",
                        "title": "Keep data correct with transactions and locking",
                        "practice": "Transfer credits between two accounts in a transaction, then show that a failing statement leaves both balances unchanged.",
                        "minutes": 50,
                    },
                ],
            },
            {
                "title": "PostgreSQL in applications",
                "lessons": [
                    {
                        "id": "pg-python",
                        "title": "Use PostgreSQL from Python with psycopg",
                        "practice": "Connect with psycopg 3, run parameterized queries and move the FastAPI tasks API from SQLite to PostgreSQL.",
                        "minutes": 55,
                    },
                    {
                        "id": "pg-operations",
                        "title": "Run PostgreSQL in production: roles, backups and migrations",
                        "practice": "Create a least-privilege app role, back up with pg_dump, restore into a new database and write a migration.",
                        "minutes": 50,
                    },
                ],
            },
        ],
    },
    {
        "id": "mongodb",
        "title": "MongoDB and NoSQL",
        "subtitle": "Model, query and scale document data with MongoDB and Python.",
        "level": "Beginner to advanced",
        "modules": [
            {
                "title": "Getting started",
                "lessons": [
                    {
                        "id": "mongo-intro",
                        "title": "Documents, collections and running MongoDB",
                        "practice": "Start MongoDB in Docker, connect with mongosh and insert your first document.",
                        "minutes": 30,
                    },
                    {
                        "id": "mongo-crud",
                        "title": "Create, read, update and delete documents",
                        "practice": "Insert students, find them with filters, update them with $set and $inc, then delete one.",
                        "minutes": 40,
                    },
                    {
                        "id": "mongo-queries",
                        "title": "Query operators, arrays and embedded documents",
                        "practice": "Query courses by nested fields and array contents, with sorting and projection.",
                        "minutes": 40,
                    },
                ],
            },
            {
                "title": "Modelling and performance",
                "lessons": [
                    {
                        "id": "mongo-modeling",
                        "title": "Model data: embed or reference",
                        "practice": "Design a blog schema (authors, posts, comments) and justify each embed-or-reference choice.",
                        "minutes": 45,
                    },
                    {
                        "id": "mongo-indexes",
                        "title": "Speed up queries with indexes and explain()",
                        "practice": "Index a slow query and compare the explain() output before and after.",
                        "minutes": 40,
                    },
                    {
                        "id": "mongo-aggregation",
                        "title": "Analyze data with the aggregation pipeline",
                        "practice": "Compute each course's average score and its top three students with one pipeline.",
                        "minutes": 45,
                    },
                    {
                        "id": "mongo-search",
                        "title": "Text, geospatial and vector search",
                        "practice": "Create a weighted text index and run a relevance-sorted search, find the three stores nearest a customer with `$geoNear`, and sketch an Atlas `$vectorSearch` pipeline.",
                        "minutes": 45,
                    },
                ],
            },
            {
                "title": "Applications and scale",
                "lessons": [
                    {
                        "id": "mongo-python",
                        "title": "Use MongoDB from Python with PyMongo",
                        "practice": "Write a StudentRepository class with create, get-by-id and search methods.",
                        "minutes": 45,
                    },
                    {
                        "id": "mongo-validation-streams",
                        "title": "Schema validation, TTL indexes and change streams",
                        "practice": "Add a `$jsonSchema` validator to orders and watch an invalid insert fail, expire sessions with a TTL index, and print paid orders from a change stream.",
                        "minutes": 45,
                    },
                    {
                        "id": "mongo-transactions",
                        "title": "Transactions, write concern and consistency",
                        "practice": "Move credits between two accounts atomically with a multi-document transaction.",
                        "minutes": 40,
                    },
                    {
                        "id": "mongo-scale",
                        "title": "Replica sets, sharding and production",
                        "practice": "Choose a shard key for an orders collection and explain the trade-offs.",
                        "minutes": 45,
                    },
                ],
            },
        ],
    },
    {
        "id": "typescript",
        "title": "TypeScript for Applications",
        "subtitle": "Build safer frontends that talk to your Python API.",
        "level": "Beginner",
        "modules": [
            {
                "title": "Language essentials",
                "lessons": [
                    {
                        "id": "ts-setup",
                        "title": "Set up TypeScript and compile your first file",
                        "practice": "Create a small script and run the TypeScript compiler in strict mode.",
                        "minutes": 25,
                    },
                    {
                        "id": "ts-types",
                        "title": "Understand primitives, arrays, and object types",
                        "practice": "Define typed course and lesson objects for a study planner.",
                        "minutes": 35,
                    },
                ],
            },
            {
                "title": "Model application data",
                "lessons": [
                    {
                        "id": "ts-unions",
                        "title": "Use unions, narrowing, and interfaces",
                        "practice": "Model loading, success, and error states without unsafe casts.",
                        "minutes": 40,
                    },
                    {
                        "id": "ts-functions",
                        "title": "Type functions, generics, and reusable helpers",
                        "practice": "Write a typed helper that groups lessons by module.",
                        "minutes": 45,
                    },
                    {
                        "id": "ts-advanced-types",
                        "title": "Use utility, mapped and conditional types",
                        "practice": "From a `User` type, derive `PublicUser` and `UserUpdate`, write a type-safe `pick` helper, and write a conditional type that extracts an array's element type.",
                        "minutes": 45,
                    },
                ],
            },
            {
                "title": "Web and API skills",
                "lessons": [
                    {
                        "id": "ts-dom",
                        "title": "Use the DOM safely from TypeScript",
                        "practice": "Render a list of lessons and respond to a button click.",
                        "minutes": 45,
                    },
                    {
                        "id": "ts-fetch",
                        "title": "Call an API with fetch and handle failures",
                        "practice": "Load tasks from your FastAPI service and display loading and error states.",
                        "minutes": 45,
                    },
                ],
            },
            {
                "title": "Ship a frontend",
                "lessons": [
                    {
                        "id": "ts-async",
                        "title": "Work with promises and async/await",
                        "practice": "Submit a form and disable it while the API request is in progress.",
                        "minutes": 40,
                    },
                    {
                        "id": "ts-testing",
                        "title": "Test TypeScript with Vitest and validate API data",
                        "practice": "Write Vitest tests for a price formatter and an async `loadCourses` function with a mocked `fetch`, and add a type guard that rejects malformed API responses.",
                        "minutes": 45,
                    },
                    {
                        "id": "ts-build",
                        "title": "Configure strict checks and build for production",
                        "practice": "Add a type-check command and fix all errors before creating a build.",
                        "minutes": 35,
                    },
                ],
            },
        ],
    },
    {
        "id": "react",
        "title": "React from Basics to Advanced",
        "subtitle": "Build an online store with a cart store, email OTP sign-in and payments.",
        "level": "Beginner to advanced",
        "modules": [
            {
                "title": "React fundamentals",
                "lessons": [
                    {
                        "id": "react-setup",
                        "title": "Set up React with Vite and write your first components",
                        "practice": "Create a Vite React + TypeScript app and build a `ProductCard` component that shows a name, a price and a stock badge.",
                        "minutes": 30,
                    },
                    {
                        "id": "react-components",
                        "title": "Components, props, lists and conditional rendering",
                        "practice": "Render a product grid from an array with stable keys, an empty state and a reusable `Card` component that takes `children`.",
                        "minutes": 35,
                    },
                    {
                        "id": "react-state",
                        "title": "State, events and forms",
                        "practice": "Build a searchable catalogue with a controlled search box and a quantity picker capped at the stock level, lifting the search text up to the parent.",
                        "minutes": 40,
                    },
                ],
            },
            {
                "title": "Hooks in depth",
                "lessons": [
                    {
                        "id": "react-effects",
                        "title": "Side effects with useEffect: fetching, subscriptions and cleanup",
                        "practice": "Load products by category in an effect with loading and error states, aborting stale requests so an old response can't overwrite a new one.",
                        "minutes": 45,
                    },
                    {
                        "id": "react-hooks",
                        "title": "useRef, useMemo, useCallback and custom hooks",
                        "practice": "Write and test `useDebouncedValue` and `useLocalStorage` custom hooks, and focus a search box on mount with a ref.",
                        "minutes": 45,
                    },
                    {
                        "id": "react-context-reducer",
                        "title": "Share state with Context and useReducer",
                        "practice": "Model the cart with a reducer (add, change quantity, clear), provide it with Context, and read it from a badge and an add button.",
                        "minutes": 45,
                    },
                ],
            },
            {
                "title": "Build the store",
                "lessons": [
                    {
                        "id": "react-router",
                        "title": "Pages and navigation with React Router",
                        "practice": "Add routes for products (with a `?q=` search), product details at `/products/:id`, a protected `/account` page and a 404 page.",
                        "minutes": 45,
                    },
                    {
                        "id": "react-server-state",
                        "title": "Fetch and cache server data with TanStack Query",
                        "practice": "Load products with `useQuery`, add a review with `useMutation` that invalidates the product query, and write an optimistic wishlist toggle.",
                        "minutes": 50,
                    },
                    {
                        "id": "react-redux-store",
                        "title": "Global state with Redux Toolkit and Zustand",
                        "practice": "Build the cart as a Redux Toolkit slice with memoised selectors and localStorage persistence, then write the same cart in Zustand.",
                        "minutes": 55,
                    },
                    {
                        "id": "react-forms",
                        "title": "Forms and validation with React Hook Form and Zod",
                        "practice": "Build the checkout form with a Zod schema, accessible field errors and a disabled submit button, and map FastAPI 422 errors back onto fields.",
                        "minutes": 50,
                    },
                ],
            },
            {
                "title": "Sign-in and payments",
                "lessons": [
                    {
                        "id": "react-email-otp",
                        "title": "Email OTP sign-in: FastAPI backend and React screens",
                        "practice": "Build passwordless sign-in: email a hashed, expiring 6-digit code with attempt and rate limits, verify it into an HttpOnly session cookie, and build the two-step React form.",
                        "minutes": 60,
                    },
                    {
                        "id": "react-payments",
                        "title": "Take payments with Stripe Checkout and webhooks",
                        "practice": "Create a Stripe Checkout Session from server-side prices, redirect to it from a React button, and mark orders paid only from a signature-verified, idempotent webhook.",
                        "minutes": 60,
                    },
                ],
            },
            {
                "title": "Advanced React",
                "lessons": [
                    {
                        "id": "react-performance",
                        "title": "Performance: re-renders, code splitting and long lists",
                        "practice": "Stop a slow chart from re-rendering while typing, lazy-load the admin page, and virtualise a 10,000-row list.",
                        "minutes": 50,
                    },
                    {
                        "id": "react-patterns",
                        "title": "Advanced patterns: compound components, portals, error boundaries and refs",
                        "practice": "Build accessible compound `Tabs`, a portal `Modal` that closes on Escape, and an error boundary that contains a crashing widget.",
                        "minutes": 50,
                    },
                    {
                        "id": "react-concurrent",
                        "title": "Concurrent React: transitions, Suspense and React 19 actions",
                        "practice": "Keep search responsive with `useDeferredValue`, and build a review form with `useActionState`, `useFormStatus` and `useOptimistic`.",
                        "minutes": 50,
                    },
                    {
                        "id": "react-nextjs",
                        "title": "Server rendering with Next.js: Server Components and Server Actions",
                        "practice": "Sketch the store in the Next.js App Router: a statically generated product page as a Server Component, a client add-to-cart button, and a Server Action that updates the cart.",
                        "minutes": 55,
                    },
                ],
            },
            {
                "title": "Test and ship",
                "lessons": [
                    {
                        "id": "react-testing",
                        "title": "Test React apps with Testing Library, Vitest and MSW",
                        "practice": "Set up Vitest with jsdom, test components the way users use them, and mock the API with MSW to cover success and error states.",
                        "minutes": 50,
                    },
                    {
                        "id": "react-production",
                        "title": "Ship to production: accessibility, security and deployment",
                        "practice": "Make a product card accessible, sanitise untrusted HTML and links, keep secrets out of the bundle, and deploy with the right caching headers.",
                        "minutes": 45,
                    },
                ],
            },
        ],
    },
    {
        "id": "linux",
        "title": "Linux and the Command Line",
        "subtitle": "Master the commands, shell scripting and server skills every backend developer is asked about.",
        "level": "Beginner to advanced",
        "modules": [
            {
                "title": "Getting started",
                "lessons": [
                    {
                        "id": "linux-basics",
                        "title": "What Linux is, and how to get a terminal",
                        "practice": "Open a Linux shell (WSL on Windows), find your distribution, kernel, user and shell, and explore `/etc`, `/var/log` and `/proc`.",
                        "minutes": 30,
                    },
                    {
                        "id": "linux-files",
                        "title": "Navigate the file system and manage files",
                        "practice": "Create a project tree with brace expansion, copy and rename files with wildcards, make a symbolic link, and find files by name, size and age.",
                        "minutes": 35,
                    },
                ],
            },
            {
                "title": "Text and pipelines",
                "lessons": [
                    {
                        "id": "linux-text",
                        "title": "View and slice text: less, tail, sort, uniq and cut",
                        "practice": "From a web server access log, show the last requests, count requests per status code and find the busiest paths.",
                        "minutes": 35,
                    },
                    {
                        "id": "linux-grep-sed-awk",
                        "title": "Search and transform text with grep, sed, awk and jq",
                        "practice": "Find errors across a directory of logs, change config values in place with sed, and total bytes per endpoint with awk.",
                        "minutes": 45,
                    },
                    {
                        "id": "linux-pipes",
                        "title": "Redirection, pipes, exit codes and xargs",
                        "practice": "Send output and errors to different files, total values across files in one pipeline, and process file names with spaces safely.",
                        "minutes": 40,
                    },
                ],
            },
            {
                "title": "Users, permissions and software",
                "lessons": [
                    {
                        "id": "linux-permissions",
                        "title": "Users, groups and file permissions",
                        "practice": "Make a script executable, protect a secrets file, set up a shared setgid directory, and explain each file's octal mode.",
                        "minutes": 40,
                    },
                    {
                        "id": "linux-env-packages",
                        "title": "Environment variables, shell startup files and packages",
                        "practice": "Add a directory to PATH permanently and idempotently, create aliases in `~/.bashrc`, and install, inspect and remove a package with apt.",
                        "minutes": 35,
                    },
                ],
            },
            {
                "title": "Processes and services",
                "lessons": [
                    {
                        "id": "linux-processes",
                        "title": "Processes, signals and background jobs",
                        "practice": "Find processes with ps and pgrep, stop one gracefully with SIGTERM and fall back to SIGKILL, and keep a job running after logout.",
                        "minutes": 40,
                    },
                    {
                        "id": "linux-systemd",
                        "title": "Services, logs and scheduled jobs with systemd and cron",
                        "practice": "Write a systemd unit for a FastAPI app and a timer for a nightly backup, check them with `systemd-analyze`, and read logs with journalctl.",
                        "minutes": 45,
                    },
                ],
            },
            {
                "title": "Networking and remote access",
                "lessons": [
                    {
                        "id": "linux-networking",
                        "title": "Networking commands: ip, ss, curl and dig",
                        "practice": "Find which process listens on a port, time an HTTP request with curl, test open ports, and resolve names.",
                        "minutes": 40,
                    },
                    {
                        "id": "linux-ssh",
                        "title": "SSH keys, tunnels, rsync and tmux",
                        "practice": "Create an Ed25519 key, add host aliases with a jump host to `~/.ssh/config`, sync a directory with rsync, and keep a session alive with tmux.",
                        "minutes": 40,
                    },
                ],
            },
            {
                "title": "Storage and troubleshooting",
                "lessons": [
                    {
                        "id": "linux-disks",
                        "title": "Disks, space and archives",
                        "practice": "Find what fills a disk with df and du, check inodes, and create, verify and restore a compressed tar backup.",
                        "minutes": 35,
                    },
                    {
                        "id": "linux-troubleshooting",
                        "title": "Troubleshoot a slow or broken server",
                        "practice": "Run a triage of load, memory, processes, disks and logs, then find and release a deleted log file that still fills the disk.",
                        "minutes": 45,
                    },
                ],
            },
            {
                "title": "Shell scripting",
                "lessons": [
                    {
                        "id": "linux-bash-basics",
                        "title": "Bash scripting: variables, conditions, loops and functions",
                        "practice": "Write a script that validates its arguments and reports the largest files in a directory using a loop and functions.",
                        "minutes": 45,
                    },
                    {
                        "id": "linux-bash-robust",
                        "title": "Robust Bash: strict mode, getopts, traps and locks",
                        "practice": "Build a backup script with `set -euo pipefail`, getopts options, a cleanup trap, a flock lock, timestamped logs and backup rotation.",
                        "minutes": 50,
                    },
                ],
            },
            {
                "title": "Linux servers in practice",
                "lessons": [
                    {
                        "id": "linux-deploy",
                        "title": "Deploy a FastAPI app on a Linux server",
                        "practice": "Provision an Ubuntu server: a sudo user, key-only SSH, a firewall, the app under systemd, Nginx as a reverse proxy with HTTPS, and a deploy script with rollback.",
                        "minutes": 60,
                    },
                ],
            },
        ],
    },
    {
        "id": "docker",
        "title": "Docker for Developers",
        "subtitle": "Package, run, and ship your apps in containers.",
        "level": "Beginner to advanced",
        "modules": [
            {
                "title": "Container fundamentals",
                "lessons": [
                    {
                        "id": "docker-intro",
                        "title": "Understand containers and install Docker",
                        "practice": "Install Docker Desktop (with WSL 2 on Windows), run hello-world, and explain how a container differs from a VM.",
                        "minutes": 30,
                    },
                    {
                        "id": "docker-run",
                        "title": "Run and manage containers",
                        "practice": "Run nginx on port 8080, read its logs, open a shell in it with docker exec, then stop and remove it.",
                        "minutes": 35,
                    },
                    {
                        "id": "docker-images",
                        "title": "Work with images, tags, and registries",
                        "practice": "Pull two tags of the python image, compare their sizes, and inspect their layers with docker image history.",
                        "minutes": 30,
                    },
                ],
            },
            {
                "title": "Build your own images",
                "lessons": [
                    {
                        "id": "docker-dockerfile",
                        "title": "Write your first Dockerfile",
                        "practice": "Containerize the number-guessing game with FROM, WORKDIR, COPY, and CMD, and play it with docker run -it.",
                        "minutes": 40,
                    },
                    {
                        "id": "docker-layers",
                        "title": "Speed up builds with layers, caching, and .dockerignore",
                        "practice": "Reorder a Dockerfile so dependency installs are cached, add a .dockerignore, and measure the rebuild time.",
                        "minutes": 40,
                    },
                ],
            },
            {
                "title": "Containerize a web app",
                "lessons": [
                    {
                        "id": "docker-fastapi",
                        "title": "Run a FastAPI app in a container",
                        "practice": "Containerize your FastAPI project, configure it with environment variables, publish its port, and add a HEALTHCHECK.",
                        "minutes": 50,
                    },
                    {
                        "id": "docker-volumes",
                        "title": "Persist data with volumes and bind mounts",
                        "practice": "Store the SQLite database in a named volume, recreate the container, and confirm the data survives.",
                        "minutes": 40,
                    },
                ],
            },
            {
                "title": "Multi-container apps with Compose",
                "lessons": [
                    {
                        "id": "docker-compose",
                        "title": "Define multi-container apps with Docker Compose",
                        "practice": "Write a compose.yaml that runs your API with PostgreSQL, connecting them by service name.",
                        "minutes": 55,
                    },
                    {
                        "id": "docker-compose-dev",
                        "title": "Develop with Compose: health checks, networks, and live reload",
                        "practice": "Make the API wait for a healthy database, and reload code changes with a bind mount or compose watch.",
                        "minutes": 50,
                    },
                ],
            },
            {
                "title": "Production-ready containers",
                "lessons": [
                    {
                        "id": "docker-multistage",
                        "title": "Build small, secure images with multi-stage builds",
                        "practice": "Study this app's Dockerfile, then give your API a multi-stage build that runs as a non-root user; compare image sizes.",
                        "minutes": 50,
                    },
                    {
                        "id": "docker-security",
                        "title": "Handle secrets and scan images for vulnerabilities",
                        "practice": "Move secrets out of the image into runtime settings, then scan it with docker scout and fix one finding.",
                        "minutes": 45,
                    },
                    {
                        "id": "docker-production",
                        "title": "Run containers in production: limits, restarts and logs",
                        "practice": "Run your API with memory and CPU limits, a restart policy, a health check, a read-only filesystem and log rotation, then watch a restart policy and an out-of-memory kill in action.",
                        "minutes": 45,
                    },
                    {
                        "id": "docker-ci-deploy",
                        "title": "Build in CI, push to a registry, and deploy",
                        "practice": "Build and push your image to GitHub Container Registry with GitHub Actions, then deploy it to a container host.",
                        "minutes": 60,
                    },
                ],
            },
            {
                "title": "Orchestration",
                "lessons": [
                    {
                        "id": "docker-kubernetes",
                        "title": "From Compose to Kubernetes: pods, deployments and services",
                        "practice": "On a local cluster, deploy your API as a 3-replica Deployment behind a Service with probes, then roll out a new image version and roll it back.",
                        "minutes": 60,
                    },
                ],
            },
        ],
    },
    {
        "id": "system-design",
        "title": "System Design",
        "subtitle": "Design scalable, reliable systems and explain the trade-offs.",
        "level": "Intermediate to advanced",
        "modules": [
            {
                "title": "Foundations",
                "lessons": [
                    {
                        "id": "sd-approach",
                        "title": "Approach a system design problem",
                        "practice": "Write the requirements and a one-page high-level design for a pastebin service.",
                        "minutes": 35,
                    },
                    {
                        "id": "sd-estimation",
                        "title": "Back-of-the-envelope estimates",
                        "practice": "Estimate requests per second, five-year storage and bandwidth for a photo-sharing app.",
                        "minutes": 35,
                    },
                ],
            },
            {
                "title": "Scaling the request path",
                "lessons": [
                    {
                        "id": "sd-load-balancing",
                        "title": "Scale out with load balancers",
                        "practice": "Simulate several balancing algorithms and compare their waiting times.",
                        "minutes": 40,
                    },
                    {
                        "id": "sd-caching",
                        "title": "Caching, eviction and CDNs",
                        "practice": "Implement an LRU cache with expiry and use it in a cache-aside lookup.",
                        "minutes": 45,
                    },
                    {
                        "id": "sd-rate-limiting",
                        "title": "Rate limiting and API gateways",
                        "practice": "Implement a token bucket and a sliding-window limiter and test them with a fake clock.",
                        "minutes": 40,
                    },
                ],
            },
            {
                "title": "Data at scale",
                "lessons": [
                    {
                        "id": "sd-databases",
                        "title": "Replication, consistency and the CAP theorem",
                        "practice": "Route reads to replicas while keeping read-your-writes for users who just wrote.",
                        "minutes": 45,
                    },
                    {
                        "id": "sd-sharding",
                        "title": "Partitioning and consistent hashing",
                        "practice": "Build a hash ring with virtual nodes and measure how many keys move when a node is added.",
                        "minutes": 45,
                    },
                    {
                        "id": "sd-consensus",
                        "title": "Leader election, consensus and distributed locks",
                        "practice": "Explain how a 5-node Raft cluster elects a leader and commits a write, then implement a lease-based lock with fencing tokens that rejects a stale holder's writes.",
                        "minutes": 50,
                    },
                    {
                        "id": "sd-object-storage",
                        "title": "Store files with object storage and CDNs",
                        "practice": "Design photo uploads with presigned URLs, background thumbnail processing and CDN delivery, and implement how a presigned URL is signed and checked.",
                        "minutes": 45,
                    },
                ],
            },
            {
                "title": "Asynchronous and reliable systems",
                "lessons": [
                    {
                        "id": "sd-queues",
                        "title": "Message queues, events and idempotent consumers",
                        "practice": "Build a worker that applies each order once, even when messages are delivered twice.",
                        "minutes": 45,
                    },
                    {
                        "id": "sd-streaming",
                        "title": "Event streaming and stream processing",
                        "practice": "Design a page-view analytics pipeline on a partitioned log, and implement windowed counting that ignores duplicates and drops events behind the watermark.",
                        "minutes": 50,
                    },
                    {
                        "id": "sd-reliability",
                        "title": "Timeouts, retries, circuit breakers and SLOs",
                        "practice": "Wrap a flaky dependency with retries, exponential backoff with jitter and a circuit breaker.",
                        "minutes": 45,
                    },
                    {
                        "id": "sd-microservices",
                        "title": "Monoliths, microservices and sagas",
                        "practice": "Model an order saga (stock, payment, shipping) with compensating actions.",
                        "minutes": 45,
                    },
                ],
            },
            {
                "title": "Case studies",
                "lessons": [
                    {
                        "id": "sd-url-shortener",
                        "title": "Design a URL shortener",
                        "practice": "Design a URL shortener and code its core: base62 codes, storage and a cache.",
                        "minutes": 50,
                    },
                    {
                        "id": "sd-news-feed",
                        "title": "Design a news feed",
                        "practice": "Build a hybrid feed: fan-out on write for most accounts, fan-out on read for celebrities.",
                        "minutes": 50,
                    },
                    {
                        "id": "sd-chat",
                        "title": "Design a chat system",
                        "practice": "Build an in-memory chat core with rooms, ordered message IDs and offline catch-up.",
                        "minutes": 50,
                    },
                ],
            },
        ],
    },
    {
        "id": "genai",
        "title": "Generative AI with Python",
        "subtitle": "Learn LLM fundamentals by building and evaluating features.",
        "level": "Intermediate",
        "modules": [
            {
                "title": "LLM foundations",
                "lessons": [
                    {
                        "id": "ai-llm-basics",
                        "title": "Understand tokens, context windows, and model APIs",
                        "practice": "Call a chat-completions API from a small Python script without exposing its key.",
                        "minutes": 40,
                    },
                    {
                        "id": "ai-prompts",
                        "title": "Write prompts with roles, constraints, and examples",
                        "practice": "Design a tutor prompt and compare its answers on three lesson questions.",
                        "minutes": 40,
                    },
                ],
            },
            {
                "title": "Useful AI features",
                "lessons": [
                    {
                        "id": "ai-structured",
                        "title": "Request structured output and validate it",
                        "practice": "Ask a model for a quiz question and validate the result with Pydantic.",
                        "minutes": 50,
                    },
                    {
                        "id": "ai-streaming",
                        "title": "Stream model responses to users",
                        "practice": "Stream an answer token by token from an OpenAI-compatible API with httpx, forward it to the browser from FastAPI as server-sent events, and test it with a mock transport.",
                        "minutes": 45,
                    },
                    {
                        "id": "ai-embeddings",
                        "title": "Explore embeddings and semantic search",
                        "practice": "Find the most relevant lesson for a learner's free-text question.",
                        "minutes": 55,
                    },
                ],
            },
            {
                "title": "Retrieval-augmented generation (RAG)",
                "lessons": [
                    {
                        "id": "ai-rag",
                        "title": "Build a small retrieval-augmented generation flow",
                        "practice": "Answer questions from your own lesson notes and cite the retrieved text.",
                        "minutes": 60,
                    },
                    {
                        "id": "ai-rag-ingest",
                        "title": "Prepare documents for RAG: chunking, metadata and pgvector",
                        "practice": "Split Markdown notes by heading into chunks with metadata, store them in PostgreSQL with pgvector, and re-embed only the chunks whose text changed.",
                        "minutes": 55,
                    },
                    {
                        "id": "ai-rag-advanced",
                        "title": "Improve retrieval: hybrid search, reranking and query rewriting",
                        "practice": "Fuse keyword and vector results with reciprocal rank fusion, rerank the top candidates, and rewrite follow-up questions into standalone search queries.",
                        "minutes": 55,
                    },
                ],
            },
            {
                "title": "Measure quality",
                "lessons": [
                    {
                        "id": "ai-evaluations",
                        "title": "Evaluate answers, latency, and cost",
                        "practice": "Create a tiny evaluation set and compare two prompt versions.",
                        "minutes": 50,
                    },
                    {
                        "id": "ai-rag-eval",
                        "title": "Evaluate a RAG system: retrieval recall and grounded answers",
                        "practice": "Label ten questions with the chunks that answer them, compare recall@5 and MRR for two chunk sizes, and flag answers whose citations aren't in the retrieved context.",
                        "minutes": 50,
                    },
                ],
            },
            {
                "title": "Responsible AI engineering",
                "lessons": [
                    {
                        "id": "ai-safety",
                        "title": "Add validation, privacy, and safety boundaries",
                        "practice": "Reject oversized inputs and ensure credentials never appear in responses.",
                        "minutes": 45,
                    },
                    {
                        "id": "ai-production",
                        "title": "Add retries, timeouts, and observability",
                        "practice": "Handle provider timeouts clearly and record latency without logging prompts.",
                        "minutes": 50,
                    },
                    {
                        "id": "ai-cost",
                        "title": "Cut cost and latency: caching, batching and model routing",
                        "practice": "Wrap a model call with an exact-match cache, route simple questions to a cheaper model, and estimate the monthly cost before and after for a given traffic profile.",
                        "minutes": 40,
                    },
                ],
            },
        ],
    },
    {
        "id": "agents-mcp",
        "title": "Agents and MCP",
        "subtitle": "Give AI assistants tools through clear, controlled interfaces.",
        "level": "Intermediate",
        "modules": [
            {
                "title": "Agent building blocks",
                "lessons": [
                    {
                        "id": "agent-tools",
                        "title": "Understand tools, schemas, and agent loops",
                        "practice": "Let a model choose between two read-only study-planner tools.",
                        "minutes": 45,
                    },
                    {
                        "id": "agent-control",
                        "title": "Limit tool access and validate every call",
                        "practice": "Add input validation and a tool allowlist to a toy agent.",
                        "minutes": 45,
                    },
                    {
                        "id": "agent-memory",
                        "title": "Manage context and memory in agents",
                        "practice": "Give a chat agent a token budget: keep recent turns, fold older ones into a running summary, and inject relevant long-term facts from a small memory store.",
                        "minutes": 45,
                    },
                    {
                        "id": "agent-multi",
                        "title": "Coordinate multiple agents: orchestrator and workers",
                        "practice": "Build an orchestrator that splits a question into sub-questions, runs workers in parallel with timeouts and a call budget, and has a reviewer report unanswered parts.",
                        "minutes": 50,
                    },
                ],
            },
            {
                "title": "Model Context Protocol",
                "lessons": [
                    {
                        "id": "mcp-concepts",
                        "title": "Learn MCP servers, clients, tools, and resources",
                        "practice": "Sketch which course actions belong in tools and which belong in resources.",
                        "minutes": 40,
                    },
                    {
                        "id": "mcp-server",
                        "title": "Create a local MCP server in Python",
                        "practice": "Expose a read-only course search tool and test it with an MCP client.",
                        "minutes": 60,
                    },
                ],
            },
            {
                "title": "Connect and verify tools",
                "lessons": [
                    {
                        "id": "mcp-client",
                        "title": "Connect an MCP client to the server",
                        "practice": "List available tools and call the course search tool locally.",
                        "minutes": 55,
                    },
                    {
                        "id": "mcp-rag",
                        "title": "Serve RAG over MCP: a search tool, note resources and a prompt",
                        "practice": "Wrap your retriever in an MCP server with a `search_notes` tool, a `note://{id}` resource and an answer-with-citations prompt, then call all three from a client.",
                        "minutes": 55,
                    },
                    {
                        "id": "mcp-security",
                        "title": "Apply least privilege and inspect tool inputs",
                        "practice": "Keep the server local and verify it cannot modify progress without approval.",
                        "minutes": 45,
                    },
                ],
            },
            {
                "title": "Capstone",
                "lessons": [
                    {
                        "id": "agent-capstone",
                        "title": "Build a study assistant with one approved tool",
                        "practice": "Combine a chat model, a course-search tool, and an evaluation checklist.",
                        "minutes": 75,
                    },
                    {
                        "id": "agent-reflection",
                        "title": "Review, test, and document your agent",
                        "practice": "Test normal and invalid tool calls and document what the agent cannot do.",
                        "minutes": 40,
                    },
                ],
            },
        ],
    },
]

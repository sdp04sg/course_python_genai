"""System design interview problems, including object-oriented (low-level) design.

Each answer follows the usual interview structure: requirements, estimates, API and data
model, a high-level design, deep dives, and trade-offs. Python sketches are runnable; their
asserts are the tests.
"""

from app.content._build import problem, section

BLOCKS = "Building blocks"
PRODUCTS = "Product and platform designs"
OOD = "Object-oriented (low-level) design"

PROBLEMS = [
    # ------------------------------------------------------------------ building blocks
    problem(
        "design-rate-limiter",
        "Design a distributed rate limiter",
        "Medium",
        BLOCKS,
        "Design a rate limiter for a public API with 10 million users. Each API key may make at most a configured number of requests per time window (for example 100 per minute). Requests over the limit get HTTP 429. The API runs on many servers, so the limit must hold across all of them.",
        [
            "Decide where the limiter runs: in each server, in an API gateway, or as its own service. Where do the counters live so that every server sees them?",
            "Compare fixed window, sliding-window log, sliding-window counter and token bucket. Which allow bursts, and what does each cost in memory?",
            "With counters in Redis, how do you read, update and write atomically? And what happens to your API if Redis is down?",
        ],
        [
            section(
                "Requirements",
                "Functional:\n"
                "- Limit requests per API key (and per IP for anonymous traffic), with rules per endpoint, such as 100/min for search and 10/min for login.\n"
                "- Rejected requests get `429 Too Many Requests` with `Retry-After`; every response carries `X-RateLimit-Remaining`.\n\n"
                "Non-functional:\n"
                "- Adds well under a millisecond of latency at p50 and a few milliseconds at p99.\n"
                "- The limit is shared by all API servers. A small overshoot is acceptable; exact global precision is not required.\n"
                "- Highly available: if the limiter fails, most endpoints fail open (allow traffic) instead of taking the API down.",
            ),
            section(
                "Estimates",
                "Assume 1 million keys active at peak and 50,000 requests per second.\n\n"
                "- Memory: a token bucket needs a key plus two numbers, about 100 bytes with overhead, so 1 million keys × 100 B ≈ 100 MB. That fits in one Redis node.\n"
                "- Throughput: one Redis node handles roughly 100,000 simple operations per second, so 50,000/s fits; shard by key across a small cluster for headroom and availability.",
            ),
            section(
                "High-level design",
                "Run the check in the API gateway (or as middleware in each service) before any real work happens. Rules come from a config service and are cached in memory on each gateway. Counters live in a Redis cluster, sharded by key, so every gateway sees the same counts.",
                r"""
                client -> load balancer -> API gateway [rate-limit check] -> services
                                                |  \
                                    Redis cluster   rules cache (refreshed from config service)
                                 (counters by key)
                """,
                "text",
            ),
            section(
                "Deep dive: choosing the algorithm",
                "- **Fixed window** (INCR a counter per minute, with EXPIRE): cheapest, but it allows a double burst at the window edge, such as 100 requests at 0:59 and 100 more at 1:00.\n"
                "- **Sliding-window log** (a sorted set of timestamps): exact, but stores every request, so memory grows with traffic.\n"
                "- **Sliding-window counter**: blends the current and previous fixed windows by overlap. Nearly exact with two counters per key.\n"
                "- **Token bucket**: tokens refill at a steady rate up to a capacity, and each request takes one. It allows short bursts, and it's what most public APIs use. It needs two values per key: tokens and last refill time.\n\n"
                "Here is a token bucket with an injectable clock so it can be tested:",
                r'''
                import time


                class TokenBucket:
                    """Allow `rate` requests per second on average, with bursts up to `capacity`."""

                    def __init__(self, rate: float, capacity: int, clock=time.monotonic):
                        self.rate, self.capacity, self.clock = rate, capacity, clock
                        self.tokens = float(capacity)
                        self.updated = clock()

                    def allow(self) -> bool:
                        now = self.clock()
                        # Refill for the time that has passed, never above capacity.
                        self.tokens = min(self.capacity, self.tokens + (now - self.updated) * self.rate)
                        self.updated = now
                        if self.tokens >= 1:
                            self.tokens -= 1
                            return True
                        return False


                class FakeClock:
                    def __init__(self):
                        self.now = 0.0

                    def __call__(self):
                        return self.now


                clock = FakeClock()
                bucket = TokenBucket(rate=1, capacity=3, clock=clock)    # 1 request/s, bursts of 3
                assert [bucket.allow() for _ in range(4)] == [True, True, True, False]
                clock.now = 2.0                                         # 2 seconds later: 2 tokens back
                assert [bucket.allow() for _ in range(3)] == [True, True, False]
                ''',
            ),
            section(
                "Deep dive: making it atomic in Redis",
                "Two gateways reading a counter, adding one and writing it back would lose updates. Run the whole read-refill-take-write step inside Redis as a Lua script, which executes atomically. Pass the current time in milliseconds as an argument; better still, read it with Redis `TIME` inside the script, so clock differences between gateways don't matter.",
                r"""
                -- KEYS[1] = bucket key; ARGV = rate per second, capacity, now in ms
                local rate, capacity, now = tonumber(ARGV[1]), tonumber(ARGV[2]), tonumber(ARGV[3])
                local bucket = redis.call("HMGET", KEYS[1], "tokens", "ts")
                local tokens = tonumber(bucket[1]) or capacity
                local ts = tonumber(bucket[2]) or now
                tokens = math.min(capacity, tokens + (now - ts) / 1000 * rate)
                local allowed = 0
                if tokens >= 1 then
                  tokens = tokens - 1
                  allowed = 1
                end
                redis.call("HSET", KEYS[1], "tokens", tokens, "ts", now)
                redis.call("PEXPIRE", KEYS[1], math.ceil(capacity / rate * 1000))
                return allowed
                """,
                "lua",
            ),
            section(
                "Trade-offs and bottlenecks",
                "- **Latency**: every request makes a round trip to Redis. Pipeline calls, keep Redis in the same zone, or let each gateway take tokens in small batches and count locally in between.\n"
                "- **Failure mode**: if Redis is unreachable, fail open for normal endpoints, and fail closed for sensitive ones such as login and password reset.\n"
                "- **Hot keys**: one abusive key hammers one shard. Add a small local pre-limit in each gateway to drop obvious floods before they reach Redis.\n"
                "- **Multi-region**: global exact limits need cross-region coordination. Usually each region enforces its share of the limit, which is simple and good enough.",
            ),
            section(
                "Follow-up questions",
                "- How do you give paying customers higher limits? Rules are keyed by plan, and the API key's plan is cached with the key.\n"
                "- How do you protect a login form from password guessing? Limit per account and per IP, use exponential delays, and add a CAPTCHA after repeated failures.\n"
                "- Can you rate-limit without a central store? Yes, approximately: give each of N servers limit/N, which works when the load balancer spreads traffic evenly.",
            ),
        ],
        ["sd-rate-limiting", "be-redis", "sd-reliability"],
        tags=["Redis", "Token bucket", "API gateway"],
    ),
    problem(
        "design-unique-id-generator",
        "Design a unique ID generator",
        "Easy",
        BLOCKS,
        "Design a way to generate unique 64-bit IDs across a distributed system. It must produce at least 10,000 IDs per second, IDs should be roughly sortable by creation time, and there must be no single point of failure.",
        [
            "List the options: database auto-increment, UUIDs, a central ticket server, and IDs built from a timestamp. What's wrong with each for this brief?",
            "Split 64 bits into fields: some for time, some for which machine made the ID, and some for a per-millisecond counter. How many of each?",
        ],
        [
            section(
                "Requirements",
                "- IDs are unique across all machines, forever.\n"
                "- 64-bit integers, so they fit in a `BIGINT` column and index well.\n"
                "- Roughly ordered by time, so 'newest first' queries and B-tree inserts stay efficient.\n"
                "- More than 10,000 IDs per second, with no coordination on each request and no single point of failure.",
            ),
            section(
                "Options",
                "- **Database auto-increment**: simple, but one database is a bottleneck and a single point of failure. Several databases stepping by N (1, 4, 7... and 2, 5, 8...) are hard to resize.\n"
                "- **UUID v4**: no coordination at all, but 128 bits and random, which fragments B-tree indexes and isn't time-ordered. UUID v7 adds a timestamp prefix and is a good choice when 128 bits is acceptable.\n"
                "- **Ticket server**: a central service hands out ranges; it's simple, but it must be made highly available.\n"
                "- **Snowflake-style IDs**: each machine builds IDs from time, its own ID and a counter. There's no coordination per request, and the result is 64 bits and time-ordered. This fits the brief.",
            ),
            section(
                "Estimates",
                "Snowflake layout: 1 sign bit, 41 bits of milliseconds since a custom epoch, 10 bits of machine ID and 12 bits of sequence.\n\n"
                "- 2⁴¹ ms ≈ 69 years of timestamps from the chosen epoch.\n"
                "- 2¹⁰ = 1,024 machines.\n"
                "- 2¹² = 4,096 IDs per millisecond per machine, about 4 million per second each, far above the requirement.",
            ),
            section(
                "Deep dive: a Snowflake generator",
                "The tricky parts are running out of sequence numbers within one millisecond (wait for the next millisecond) and the clock moving backwards, for example after an NTP correction. Refuse to issue IDs, or wait, rather than risk duplicates.",
                r'''
                import threading
                import time

                EPOCH_MS = 1_704_067_200_000      # 2024-01-01 UTC: a recent custom epoch extends the range


                class Snowflake:
                    """64-bit IDs: 41 bits of milliseconds | 10 bits of machine id | 12 bits of sequence."""

                    def __init__(self, machine_id: int, clock=lambda: int(time.time() * 1000)):
                        if not 0 <= machine_id < 1024:
                            raise ValueError("machine_id must fit in 10 bits")
                        self.machine_id, self.clock = machine_id, clock
                        self.last_ms, self.sequence = -1, 0
                        self.lock = threading.Lock()

                    def next_id(self) -> int:
                        with self.lock:
                            now = self.clock()
                            if now < self.last_ms:
                                raise RuntimeError("clock moved backwards; refusing to risk duplicate ids")
                            if now == self.last_ms:
                                self.sequence = (self.sequence + 1) & 0xFFF     # 12 bits: 0..4095
                                if self.sequence == 0:                         # used up this millisecond
                                    while now <= self.last_ms:
                                        now = self.clock()
                            else:
                                self.sequence = 0
                            self.last_ms = now
                            return ((now - EPOCH_MS) << 22) | (self.machine_id << 12) | self.sequence


                def decode(snowflake_id: int) -> tuple[int, int, int]:
                    return (snowflake_id >> 22) + EPOCH_MS, (snowflake_id >> 12) & 0x3FF, snowflake_id & 0xFFF


                ticks = iter([1_750_000_000_000] * 4097 + [1_750_000_000_001] * 5)     # a fake clock
                generator = Snowflake(machine_id=7, clock=lambda: next(ticks))
                ids = [generator.next_id() for _ in range(4097)]
                assert len(set(ids)) == 4097 and ids == sorted(ids)       # unique and increasing
                assert decode(ids[0]) == (1_750_000_000_000, 7, 0)
                assert decode(ids[-1]) == (1_750_000_000_001, 7, 0)       # waited for the next millisecond
                ''',
            ),
            section(
                "Trade-offs and bottlenecks",
                "- **Assigning machine IDs**: use static config, or lease them from a coordination service (ZooKeeper, etcd) or a database table at start-up so that no two live processes share one.\n"
                "- **Ordering**: IDs are only roughly time-ordered across machines, because clocks differ by a few milliseconds. Don't use them for strict global ordering.\n"
                "- **Information leak**: IDs reveal creation time and volume. If that matters for public IDs, expose an opaque or encrypted form.",
            ),
            section(
                "Follow-up questions",
                "- What if you need more than 4,096 IDs per millisecond on one machine? Give that machine several worker IDs, or trade machine bits for sequence bits.\n"
                "- Would you choose UUID v7 instead? Yes, when 128-bit keys are acceptable: it needs no machine-ID assignment at all.",
            ),
        ],
        ["sd-databases", "sd-consensus", "sd-sharding"],
        tags=["Snowflake", "UUID", "Clocks"],
    ),
    problem(
        "design-key-value-store",
        "Design a distributed key-value store",
        "Hard",
        BLOCKS,
        "Design a distributed key-value store with `put(key, value)` and `get(key)`, in the style of Dynamo or Cassandra. It must hold 100 TB, scale horizontally by adding machines, stay available when machines fail, and let clients choose between stronger and weaker consistency.",
        [
            "How do you spread keys across machines so that adding a machine moves only a fraction of the keys?",
            "Keep N copies of each key. How many replicas must confirm a write or answer a read so that reads see the latest write?",
            "Which component detects failed nodes, and how do replicas that missed writes catch up?",
        ],
        [
            section(
                "Requirements",
                "- `put(key, value)` and `get(key)`; values up to about 1 MB.\n"
                "- 100 TB of data, growing; add nodes without downtime.\n"
                "- Always writable, even during node failures or network partitions (an AP system), with per-request consistency settings.\n"
                "- Low latency: single-digit milliseconds at p99 within a region.",
            ),
            section(
                "Estimates",
                "100 TB × 3 replicas = 300 TB. At about 4 TB of usable disk per node, that's about 75 nodes, so plan for roughly 100 to leave room for growth and compaction.",
            ),
            section(
                "High-level design",
                "Every node is equal (no leader). A client sends a request to any node, which acts as the coordinator for that key: it hashes the key onto a ring, finds the N replica nodes, and forwards the request to them.",
                r"""
                         hash(key) -> position on the ring
                     node A ---- node B ---- node C ---- node D ---- (back to A)
                key k lands between A and B -> replicas: B, C, D (the next 3 distinct nodes)

                write: coordinator -> B, C, D; success after W acknowledgements
                read:  coordinator -> B, C, D; answer after R replies, newest version wins
                """,
                "text",
            ),
            section(
                "Deep dive: partitioning with consistent hashing",
                "Hash nodes and keys onto the same ring; a key belongs to the next nodes clockwise. Adding a node only takes keys from its neighbours, roughly 1/N of the data, instead of reshuffling everything as `hash(key) % N` would. Giving each node many virtual positions (vnodes) evens out the load and lets bigger machines take more.",
                r'''
                import bisect
                import hashlib


                def _hash(text: str) -> int:
                    return int.from_bytes(hashlib.md5(text.encode()).digest()[:8], "big")


                class HashRing:
                    def __init__(self, nodes: list[str], vnodes: int = 100):
                        self.vnodes = vnodes
                        self.ring: list[tuple[int, str]] = []
                        for node in nodes:
                            self.add(node)

                    def add(self, node: str) -> None:
                        for i in range(self.vnodes):             # many points per node spread the load
                            bisect.insort(self.ring, (_hash(f"{node}#{i}"), node))

                    def replicas(self, key: str, n: int = 3) -> list[str]:
                        """The first n distinct nodes clockwise from the key's position."""
                        start = bisect.bisect(self.ring, (_hash(key), ""))
                        chosen: list[str] = []
                        for offset in range(len(self.ring)):
                            node = self.ring[(start + offset) % len(self.ring)][1]
                            if node not in chosen:
                                chosen.append(node)
                                if len(chosen) == n:
                                    break
                        return chosen


                ring = HashRing(["node-a", "node-b", "node-c", "node-d"])
                keys = [f"user:{i}" for i in range(10_000)]
                before = {key: ring.replicas(key, 1)[0] for key in keys}
                assert all(len(set(ring.replicas(key))) == 3 for key in keys[:100])

                ring.add("node-e")
                moved = [key for key in keys if before[key] != ring.replicas(key, 1)[0]]
                assert 0.1 < len(moved) / len(keys) < 0.3                 # about 1/5 move, not all
                assert all(ring.replicas(key, 1)[0] == "node-e" for key in moved)   # only to the new node
                ''',
            ),
            section(
                "Deep dive: replication, quorums and conflicts",
                "- Keep N = 3 replicas. With W write acknowledgements and R read replies, choosing `R + W > N` (for example W = 2, R = 2) means every read overlaps at least one replica that has the latest write. `W = 1, R = 1` is fastest but only eventually consistent.\n"
                "- Concurrent writes to the same key can conflict. Last-write-wins by timestamp is simple but can silently drop a write. Vector clocks detect concurrent versions so the application (or a CRDT) can merge them.\n"
                "- **Sloppy quorum and hinted handoff**: if a replica is down, another node accepts the write with a 'hint' and passes it on when the replica returns, so writes stay available.\n"
                "- **Read repair and anti-entropy**: reads that see stale replicas fix them, and a background job compares replicas cheaply using Merkle trees (hashes of key ranges), transferring only the ranges that differ.\n"
                "- **Membership**: nodes gossip their state to random peers every second, so failures are detected without a central master.",
            ),
            section(
                "Deep dive: the storage engine on each node",
                "Use a log-structured merge tree (LSM tree), which suits write-heavy workloads:\n\n"
                "1. Append each write to a commit log on disk (for durability), then put it in an in-memory sorted table (memtable).\n"
                "2. When the memtable is full, flush it to disk as an immutable sorted file (an SSTable).\n"
                "3. Reads check the memtable, then the SSTables from newest to oldest. A Bloom filter per SSTable skips files that can't contain the key.\n"
                "4. Background compaction merges SSTables and drops overwritten and deleted values (deletes are written as tombstones).",
            ),
            section(
                "Trade-offs and bottlenecks",
                "- AP rather than CP: during a partition both sides accept writes and reconcile later. A system that needs strong consistency (such as a bank ledger) should use a consensus-based store instead (etcd, Spanner, CockroachDB).\n"
                "- Hot keys still overload their replicas. Cache them, or split them by adding a suffix to the key.\n"
                "- Compaction competes with live traffic for disk I/O; throttle it, and size disks for temporary space amplification.",
            ),
            section(
                "Follow-up questions",
                "- How would you support range scans? Use order-preserving partitioning (range-based sharding) instead of hashing, at the risk of hot ranges.\n"
                "- How would you add a TTL? Store an expiry with each value, filter expired values on read, and drop them during compaction.",
            ),
        ],
        ["sd-sharding", "sd-databases", "sd-consensus"],
        tags=["Consistent hashing", "Quorum", "LSM tree"],
    ),
    problem(
        "design-distributed-cache",
        "Design a distributed cache",
        "Medium",
        BLOCKS,
        "Design a distributed in-memory cache, like a Redis or Memcached cluster, that sits in front of a database for a large web app. It holds 1 TB of data, serves 1 million reads per second at sub-millisecond latency, and must not let a cache failure or a popular key overload the database.",
        [
            "How do clients find which cache node holds a key, and what happens when a node is added or dies?",
            "Thousands of requests miss the same popular key at the same moment. How do you stop them all from hitting the database?",
            "When the database row changes, how does the cache find out? What staleness is acceptable?",
        ],
        [
            section(
                "Requirements",
                "- `get`, `set` with TTL, and `delete`; values up to about 1 MB.\n"
                "- 1 TB of cached data, 1 million reads per second, p99 below 1 ms inside the data centre.\n"
                "- Survive a node failure without a flood of database traffic. Data may be lost, since the database is the source of truth.",
            ),
            section(
                "Estimates",
                "- Memory: at about 64 GB usable per node, 1 TB needs about 16 shards. With one replica each, that's 32 nodes.\n"
                "- Throughput: about 100,000 operations per second per node means 1 million per second needs about 10 nodes, so memory, not CPU, decides the size.",
            ),
            section(
                "High-level design",
                "Applications use cache-aside: read from the cache, and on a miss read the database and fill the cache. Keys are spread over shards by consistent hashing, either in a smart client library or a proxy (such as twemproxy or Envoy). Each shard has a replica for failover.",
                r"""
                app servers (client library: consistent hashing + local L1 cache)
                     |  get/set
                [shard 1 primary]-[replica]   [shard 2 primary]-[replica]   ...   [shard 16]
                     | miss
                  database (source of truth)
                """,
                "text",
            ),
            section(
                "Deep dive: stampedes, hot keys and penetration",
                "- **Cache stampede**: when a popular key expires, every request misses at once. Let one request load the value while others wait (request coalescing), and add random jitter to TTLs so that keys don't all expire together.\n"
                "- **Hot keys**: one key with 100,000 reads per second can saturate one node. Keep a small local in-process cache for a few seconds, or copy the key under several names and read a random copy.\n"
                "- **Cache penetration**: requests for IDs that don't exist always miss. Cache the 'not found' result briefly, or check a Bloom filter first.\n\n"
                "Request coalescing with jittered TTLs looks like this:",
                r'''
                import random
                import threading
                import time


                class Cache:
                    """Cache-aside with jittered TTLs and request coalescing (one loader per key)."""

                    def __init__(self, ttl: float, clock=time.monotonic):
                        self.ttl, self.clock = ttl, clock
                        self.data: dict[str, tuple[object, float]] = {}    # key -> (value, expires_at)
                        self.locks: dict[str, threading.Lock] = {}
                        self.guard = threading.Lock()

                    def get_or_load(self, key: str, loader):
                        hit = self.data.get(key)
                        if hit and hit[1] > self.clock():
                            return hit[0]
                        with self.guard:
                            lock = self.locks.setdefault(key, threading.Lock())
                        with lock:                                 # one caller loads; the rest wait
                            hit = self.data.get(key)
                            if hit and hit[1] > self.clock():
                                return hit[0]                      # loaded while we waited
                            value = loader(key)
                            jitter = random.uniform(0.9, 1.1)      # spread out expiry times
                            self.data[key] = (value, self.clock() + self.ttl * jitter)
                            return value


                calls = []


                def slow_database_read(key):
                    calls.append(key)
                    time.sleep(0.05)
                    return f"value-of-{key}"


                cache = Cache(ttl=60)
                threads = [threading.Thread(target=cache.get_or_load, args=("user:1", slow_database_read))
                           for _ in range(20)]
                for thread in threads:
                    thread.start()
                for thread in threads:
                    thread.join()
                assert calls == ["user:1"]                        # 20 concurrent misses, one database read
                assert cache.get_or_load("user:1", slow_database_read) == "value-of-user:1"
                ''',
            ),
            section(
                "Deep dive: consistency and eviction",
                "- On a database write, delete the cache key rather than updating it. Deleting is idempotent and avoids racing writers storing values in the wrong order. TTLs bound any staleness that slips through.\n"
                "- For stronger guarantees, publish change events from the database (change data capture) and invalidate from those.\n"
                "- When memory is full, evict with LRU or LFU. LFU protects popular keys from a one-off scan that touches many cold keys.",
            ),
            section(
                "Trade-offs and bottlenecks",
                "- Client-side hashing avoids an extra hop but needs a library in every language; a proxy is simpler to operate but adds latency.\n"
                "- When a shard dies, its keys miss until the replica is promoted. Warm caches before shifting traffic, and protect the database with rate limits and circuit breakers.\n"
                "- Write-through (write to the cache and the database together) keeps the cache warm but slows writes; write-behind is fast but can lose data.",
            ),
            section(
                "Follow-up questions",
                "- What would you cache per user versus globally? Global data, such as product details, has a high hit rate; per-user data needs keys that include the user ID and shorter TTLs.\n"
                "- How do you measure success? Watch the hit ratio, p99 latency, evictions per second and the database load the cache saves.",
            ),
        ],
        ["sd-caching", "be-redis", "sd-sharding"],
        tags=["Cache-aside", "Redis", "Hot keys"],
    ),
    problem(
        "design-job-scheduler",
        "Design a distributed job scheduler",
        "Hard",
        BLOCKS,
        "Design a service that runs scheduled and recurring jobs, a distributed cron. Users register jobs with a cron expression or a run-at time. There are 10 million jobs and up to 50,000 executions per minute at peak. Every job must run close to its scheduled time, and at least once, even when machines fail.",
        [
            "Separate deciding *when* a job is due from *running* it. Which component does each, and how do they communicate?",
            "Several scheduler instances look for due jobs at the same time. How do you stop two of them from enqueuing the same run?",
            "A worker crashes halfway through a job. How does the system notice and retry, and what must the job itself do so that a retry is safe?",
        ],
        [
            section(
                "Requirements",
                "Functional:\n"
                "- Create, pause and delete jobs, each with a schedule (cron expression or one-off time), a payload and a target (an HTTP endpoint or a task type).\n"
                "- See execution history with status, duration and errors; retry failed runs with backoff.\n\n"
                "Non-functional:\n"
                "- Runs start within a few seconds of the scheduled time.\n"
                "- At-least-once execution; no run is lost when a machine dies.\n"
                "- Scales to 10 million jobs and 50,000 executions per minute.",
            ),
            section(
                "Estimates",
                "- 50,000 executions per minute ≈ 830 per second at peak.\n"
                "- History: 50,000 × 1,440 minutes ≈ 72 million rows per day; at about 200 bytes each, about 14 GB per day. Partition by day and keep 30 days.\n"
                "- Job definitions: 10 million × about 1 KB = 10 GB, which fits comfortably in one well-indexed relational database.",
            ),
            section(
                "High-level design",
                "The API writes job definitions with a `next_run_at` column. Scheduler instances repeatedly claim jobs that are due, push one message per run onto a queue, and advance `next_run_at`. A pool of workers consumes the queue, runs each job with a timeout, and records the result. Workers scale independently of schedulers.",
                r"""
                API -> jobs table (next_run_at indexed)
                          ^   |
                 schedulers (several instances) -- claim due jobs --> queue (one message per run)
                                                                        |
                                                               workers (autoscaled)
                                                                        |
                                                     executions table (job_id, scheduled_for, status)
                """,
                "text",
            ),
            section(
                "Deep dive: claiming due jobs safely",
                "With several schedulers polling, two could pick the same job. In PostgreSQL, `FOR UPDATE SKIP LOCKED` lets each scheduler lock a different batch of due rows without waiting for the others. A unique constraint on `(job_id, scheduled_for)` in the executions table makes enqueuing idempotent, so even a duplicate claim can't create a second run.",
                r"""
                BEGIN;
                SELECT job_id, schedule, payload, next_run_at
                FROM jobs
                WHERE status = 'active' AND next_run_at <= now()
                ORDER BY next_run_at
                LIMIT 500
                FOR UPDATE SKIP LOCKED;          -- other scheduler instances skip these rows

                -- For each row: insert into executions (job_id, scheduled_for) ON CONFLICT DO NOTHING,
                -- publish it to the queue, then move the job to its next occurrence:
                UPDATE jobs SET next_run_at = $2 WHERE job_id = $1;   -- computed from the cron expression
                COMMIT;
                """,
                "sql",
            ),
            section(
                "Deep dive: reliable execution",
                "- A worker takes a message with a visibility timeout (a lease). If it crashes, the lease expires and another worker gets the message, giving at-least-once delivery. Long jobs extend the lease with heartbeats.\n"
                "- Because a run can happen twice, give each run an idempotency key, `job_id + scheduled_for`, and have job targets ignore keys they've already processed.\n"
                "- Retry failures with exponential backoff and jitter, up to a limit, then move the run to a dead-letter queue and alert the job's owner.\n"
                "- Publishing to the queue inside the database transaction isn't possible; use the outbox pattern (write the run to the executions table, and have a relay publish it) so a crash can't lose a run.",
            ),
            section(
                "Trade-offs and bottlenecks",
                "- Polling the database every second is simple and works at this scale. At much larger scale, load the next few minutes of runs into an in-memory timing wheel or a delay queue (Redis sorted set by time).\n"
                "- A burst at the top of each hour (everyone schedules `0 * * * *`) creates a spike; spread start times with optional jitter, and autoscale workers on queue depth.\n"
                "- Exactly-once execution isn't achievable across failures; at-least-once delivery plus idempotent jobs is the practical guarantee.",
            ),
            section(
                "Follow-up questions",
                "- How do you handle time zones and daylight saving time? Store cron schedules with a time zone and compute `next_run_at` in that zone, then store it in UTC.\n"
                "- What if a job must never overlap with its previous run? Take a lock per job (a database row lock or a lease) and skip or queue the run if the previous one is still active.",
            ),
        ],
        ["sd-queues", "be-jobs", "sd-reliability"],
        tags=["Queues", "Leases", "Idempotency"],
    ),
    problem(
        "design-notification-system",
        "Design a notification system",
        "Medium",
        BLOCKS,
        "Design a system that sends notifications by mobile push, SMS and email for many product teams. It sends 10 million notifications per day with large marketing bursts, and transactional messages such as password resets must arrive within seconds. Respect user preferences, never send the same notification twice, and survive provider outages.",
        [
            "Other services shouldn't call SMS or email providers directly. What does the notification service own, and what flows through queues?",
            "How do you keep a marketing blast of a million emails from delaying a password-reset email?",
            "Producers retry and providers time out. Where do duplicates come from, and how do you stop them?",
        ],
        [
            section(
                "Requirements",
                "- One API for every channel: push (through APNs and FCM), SMS and email, with templates and localisation.\n"
                "- Per-user preferences (opt-outs per channel and category), quiet hours and frequency caps.\n"
                "- Transactional messages are delivered within seconds; bulk messages can take minutes.\n"
                "- No duplicate sends; delivery status is tracked (sent, delivered, opened, failed).",
            ),
            section(
                "Estimates",
                "- 10 million per day ≈ 115 per second on average. A marketing blast of 1 million in 10 minutes ≈ 1,700 per second.\n"
                "- Notification log: about 500 bytes each → about 5 GB per day.\n"
                "- Third-party providers enforce their own rate limits, which are usually the real bottleneck.",
            ),
            section(
                "High-level design",
                "Services call the notification API with an idempotency key. The API validates the request, checks preferences, renders the template, and puts the message on a per-channel queue, with separate queues for transactional and bulk traffic. Channel workers send through providers, retry with backoff, and fail over to a second provider. Provider callbacks (webhooks) update the delivery status.",
                r"""
                services --> notification API --(dedupe, preferences, templates)--> queues
                                                         push: transactional | bulk
                                                         sms:  transactional | bulk
                                                         email: transactional | bulk
                                                               |
                                      channel workers (retries, rate limits, circuit breakers)
                                                               |
                                        providers (APNs/FCM, SMS gateway, email service)
                                                               |  webhooks: delivered / bounced
                                                      status store + notification log
                """,
                "text",
            ),
            section(
                "Deep dive: never sending twice",
                "Duplicates come from producers retrying, workers crashing after sending but before acknowledging, and events being delivered twice. Record each idempotency key once, using a unique constraint, before queueing; a retry with the same key then becomes a no-op. Workers also pass the key to providers that support idempotency.",
                r'''
                import sqlite3

                db = sqlite3.connect(":memory:")
                db.execute("CREATE TABLE notifications (idempotency_key TEXT PRIMARY KEY, user_id TEXT, channel TEXT)")


                def enqueue_once(key: str, user_id: str, channel: str) -> bool:
                    """Record the notification once; return False for a duplicate request."""
                    try:
                        with db:
                            db.execute("INSERT INTO notifications VALUES (?, ?, ?)", (key, user_id, channel))
                    except sqlite3.IntegrityError:
                        return False                   # a retry or a duplicate event
                    # ...publish to the channel's queue here...
                    return True


                assert enqueue_once("order-42-shipped", "user-1", "push")
                assert not enqueue_once("order-42-shipped", "user-1", "push")
                assert enqueue_once("order-43-shipped", "user-1", "push")
                ''',
            ),
            section(
                "Trade-offs and bottlenecks",
                "- Separate queues and worker pools per channel and priority stop bulk traffic from delaying critical messages and isolate a slow provider.\n"
                "- Rate-limit per provider to stay within its quotas, and per user so that a bug can't spam someone.\n"
                "- Invalid device tokens and bounced emails must be removed promptly, or they waste capacity and hurt sender reputation.",
            ),
            section(
                "Follow-up questions",
                "- How do you schedule notifications for 9 a.m. in each user's time zone? Store the send time per user in UTC and let a scheduler release the messages when they're due.\n"
                "- How do you test templates safely? Render previews, and send to internal accounts with a dry-run flag before a campaign goes out.",
            ),
        ],
        ["sd-queues", "be-jobs", "sd-reliability", "int-notifications", "int-notification-delivery"],
        tags=["Queues", "Idempotency", "Fan-out"],
    ),
    # ------------------------------------------------------------------ product and platform designs
    problem(
        "design-web-crawler",
        "Design a web crawler",
        "Medium",
        PRODUCTS,
        "Design a crawler that downloads 1 billion web pages per month for a search engine. It must be polite to websites, avoid downloading duplicate pages, handle crawler traps, and keep pages reasonably fresh.",
        [
            "Draw the loop: which URLs to fetch next, fetching, parsing, finding new links, and deciding which links are new.",
            "Politeness means one request at a time per host, with a delay. How does the URL frontier enforce that while staying fast overall?",
            "How do you recognise a URL you've seen before, and a page whose content you already have under another URL?",
        ],
        [
            section(
                "Requirements",
                "- Crawl 1 billion pages per month, starting from seed URLs and following links.\n"
                "- Respect `robots.txt` and crawl delays; never overload a single site.\n"
                "- Skip duplicate URLs and duplicate content; avoid traps such as infinite calendars.\n"
                "- Recrawl pages that change often more frequently than static ones.",
            ),
            section(
                "Estimates",
                "- 1 billion / (30 × 86,400 s) ≈ 385 pages per second on average; plan for about 1,000 per second at peak.\n"
                "- At about 100 KB per page, that's 100 TB per month raw, roughly 25 TB compressed.\n"
                "- The seen-URL set for 10 billion URLs at 8-byte hashes is 80 GB: shard it, or use a Bloom filter that accepts a small false-positive rate.",
            ),
            section(
                "High-level design",
                "Crawler machines are partitioned by host (hash of the host name), so that one machine owns all of a site's URLs and can enforce politeness locally without coordination.",
                r"""
                seed URLs -> URL frontier (priority + per-host politeness queues)
                                  |
                  fetchers (DNS cache, robots.txt cache, timeouts, size limits)
                                  |
                  parser -> content dedupe (hash / SimHash) -> object storage (raw pages)
                                  |
                  link extractor -> normalise URL -> URL filter -> seen? -> frontier
                """,
                "text",
            ),
            section(
                "Deep dive: a polite URL frontier",
                "Keep a FIFO queue per host and a min-heap of hosts ordered by the earliest time each may be fetched again. A fetcher takes the host at the top of the heap only once its time has come, so thousands of hosts are crawled in parallel while each host gets at most one request per delay.",
                r'''
                import heapq
                from collections import defaultdict, deque
                from urllib.parse import urlsplit


                class Frontier:
                    """Hands out URLs so that each host is fetched at most once every `delay` seconds."""

                    def __init__(self, delay: float):
                        self.delay = delay
                        self.queues: dict[str, deque[str]] = defaultdict(deque)   # host -> URLs waiting
                        self.ready: list[tuple[float, str]] = []                  # (allowed at, host)
                        self.last_fetch: dict[str, float] = {}
                        self.seen: set[str] = set()

                    def add(self, url: str, now: float) -> None:
                        if url in self.seen:
                            return
                        self.seen.add(url)
                        host = urlsplit(url).hostname or ""
                        if not self.queues[host]:                  # the host becomes active again
                            allowed = max(now, self.last_fetch.get(host, -self.delay) + self.delay)
                            heapq.heappush(self.ready, (allowed, host))
                        self.queues[host].append(url)

                    def next_url(self, now: float) -> str | None:
                        if not self.ready or self.ready[0][0] > now:
                            return None                            # every host is cooling down
                        _, host = heapq.heappop(self.ready)
                        url = self.queues[host].popleft()
                        self.last_fetch[host] = now
                        if self.queues[host]:
                            heapq.heappush(self.ready, (now + self.delay, host))
                        return url


                frontier = Frontier(delay=1.0)
                for url in ["https://a.com/1", "https://a.com/2", "https://b.com/1", "https://a.com/1"]:
                    frontier.add(url, now=0.0)
                assert frontier.next_url(0.0) == "https://a.com/1"
                assert frontier.next_url(0.0) == "https://b.com/1"    # a.com is cooling down
                assert frontier.next_url(0.5) is None
                assert frontier.next_url(1.0) == "https://a.com/2"
                frontier.add("https://b.com/2", now=0.5)
                assert frontier.next_url(0.6) is None                 # b.com was fetched at 0.0
                assert frontier.next_url(1.0) == "https://b.com/2"
                ''',
            ),
            section(
                "Deep dive: duplicates, traps and freshness",
                "- Normalise URLs before checking them (lowercase the host, remove default ports, fragments and tracking parameters).\n"
                "- Detect exact duplicate content with a hash of the page, and near-duplicates with SimHash or MinHash.\n"
                "- Avoid traps with a maximum depth, a maximum number of pages per host, and URL-length limits.\n"
                "- Freshness: track how often each page changes and schedule recrawls accordingly; use `If-Modified-Since` and ETags to skip unchanged pages cheaply.",
            ),
            section(
                "Trade-offs and bottlenecks",
                "- DNS lookups are slow; cache them aggressively in each fetcher.\n"
                "- A Bloom filter for seen URLs saves a lot of memory but occasionally skips a new URL as a false positive, which is acceptable for a crawler.\n"
                "- JavaScript-heavy sites need a headless browser to render, which costs about 10 times more; reserve it for important sites.",
            ),
            section(
                "Follow-up questions",
                "- How would you prioritise which pages to crawl first? Score URLs by link popularity (PageRank-like), site importance and expected change rate, and keep several priority queues.\n"
                "- How do you stop the crawler being blocked? Identify it with a clear user agent and contact URL, obey robots.txt, and back off on 429 and 503 responses.",
            ),
        ],
        ["sd-queues", "dsa-graph-traversal", "sd-object-storage"],
        tags=["BFS", "Politeness", "Deduplication"],
    ),
    problem(
        "design-typeahead",
        "Design search autocomplete (typeahead)",
        "Medium",
        PRODUCTS,
        "Design the autocomplete for a search box: as the user types, show the 5 most popular queries that start with what they've typed. There are 10 million daily users, suggestions must appear within 100 ms, and popularity should update at least daily.",
        [
            "Separate the read path (answer a prefix fast) from the write path (count what people search for). Which needs to be real-time?",
            "Instead of searching at request time, what could you precompute for every prefix?",
            "Many keystrokes produce requests. How do the client and caches cut the load?",
        ],
        [
            section(
                "Requirements",
                "- Return the top 5 suggestions for a prefix within 100 ms end to end.\n"
                "- Rank by popularity, updated daily (hourly for trending topics).\n"
                "- Filter offensive or unsafe suggestions; support several languages.",
            ),
            section(
                "Estimates",
                "- 10 million users × 10 searches × about 6 requests per search (after debouncing) ≈ 600 million requests per day ≈ 7,000 per second on average, about 20,000 at peak.\n"
                "- Popular prefixes are few: the top-5 lists for all prefixes up to 10 characters of the top 100 million queries fit in tens of GB, which can be replicated in memory.",
            ),
            section(
                "High-level design",
                "Searches are logged to a stream. An aggregation job counts query frequencies (with time decay so that old queries fade) and builds a table from every prefix to its top 5 queries, which is loaded into an in-memory store on the suggestion servers. The read path is then one lookup.",
                r"""
                write path:  search logs -> stream (Kafka) -> aggregator (daily batch + hourly trends)
                                 -> build prefix -> top-5 table -> publish a new version to suggestion servers
                read path:   browser (debounce 150 ms, cache) -> CDN (short prefixes) -> suggestion service
                                 -> in-memory prefix table (trie or key-value map)
                """,
                "text",
            ),
            section(
                "Deep dive: precomputing the top suggestions",
                "Storing the top-k list at every prefix makes each lookup O(1). Building it offline is a simple aggregation:",
                r'''
                from collections import defaultdict


                def build_suggestions(query_counts: dict[str, int], k: int = 5, max_prefix: int = 10) -> dict[str, list[str]]:
                    """Precompute the top-k queries for every prefix (offline), to serve with one lookup."""
                    by_prefix: dict[str, list[tuple[int, str]]] = defaultdict(list)
                    for query, count in query_counts.items():
                        for end in range(1, min(len(query), max_prefix) + 1):
                            by_prefix[query[:end]].append((count, query))
                    return {
                        prefix: [query for _, query in sorted(items, key=lambda item: (-item[0], item[1]))[:k]]
                        for prefix, items in by_prefix.items()
                    }


                counts = {"python": 900, "pytest": 300, "pandas": 500, "pydantic": 300, "pip install": 50}
                table = build_suggestions(counts, k=3)
                assert table["p"] == ["python", "pandas", "pydantic"]
                assert table["py"] == ["python", "pydantic", "pytest"]
                assert "x" not in table
                ''',
            ),
            section(
                "Trade-offs and bottlenecks",
                "- Precomputation makes reads trivial but freshness depends on the build frequency; add a small real-time 'trending' layer merged at query time.\n"
                "- Sharding by first letter is uneven (many words start with 's'); shard by a hash of the prefix, or by measured traffic ranges.\n"
                "- Client debouncing and browser caching cut request volume dramatically; one-character prefixes can be served from a CDN.",
            ),
            section(
                "Follow-up questions",
                "- How do you personalise suggestions? Blend the global list with the user's own recent searches at query time.\n"
                "- How do you handle typos? Add fuzzy matching (edit distance 1) for longer prefixes, or index common misspellings.",
            ),
        ],
        ["dsa-tries-practice", "sd-caching", "sd-streaming"],
        tags=["Trie", "Precomputation", "Caching"],
    ),
    problem(
        "design-video-streaming",
        "Design a video streaming platform",
        "Hard",
        PRODUCTS,
        "Design a video platform where creators upload videos and viewers watch them on phones, laptops and TVs. Assume 500,000 uploads per day and 100 million daily viewers who each watch about 5 videos. Playback must start quickly and adapt to slow networks.",
        [
            "Split the problem into the upload and processing pipeline and the playback path. Which one dominates cost?",
            "Viewers have different devices and network speeds. What do you produce from each upload so that playback can adapt?",
            "Where are the video bytes served from? Estimate the egress bandwidth to see why.",
        ],
        [
            section(
                "Requirements",
                "- Upload large files reliably (resumable), then process them into streamable formats.\n"
                "- Smooth playback on any device: fast start, adaptive quality, seeking.\n"
                "- Metadata: titles, channels, search, view counts and likes.\n"
                "- Highly available for watching; processing can take minutes.",
            ),
            section(
                "Estimates",
                "- Uploads: 500,000 × about 300 MB ≈ 150 TB of originals per day, plus transcoded copies at several bitrates.\n"
                "- Views: 100 million × 5 = 500 million per day. At 5 minutes and 3 Mbit/s each, that's 112.5 MB per view, so about 56 PB per day, an average of roughly 5 Tbit/s.\n"
                "- That egress is far beyond any origin server, so a CDN serving cached segments from close to viewers is mandatory.",
            ),
            section(
                "High-level design",
                "Uploads go straight to object storage with presigned URLs, so API servers never handle the bytes. Transcoding runs in parallel on segments of the video, which makes even long videos finish quickly.",
                r"""
                upload:   app -> presigned URL -> object storage (originals, multipart/resumable)
                              -> 'uploaded' event -> queue -> transcoding workers (split into segments,
                                 encode 240p..4K in H.264/AV1, thumbnails, safety checks)
                              -> object storage (segments + HLS/DASH manifests) -> metadata DB: 'ready'
                playback: app -> API (metadata, signed URLs) -> CDN edge -> regional cache -> origin storage
                """,
                "text",
            ),
            section(
                "Deep dive: adaptive bitrate streaming",
                "Each rendition is cut into segments of 2 to 6 seconds. A master playlist lists the renditions, and the player measures its throughput and switches rendition between segments: a slow network gets 360p instead of stalling.",
                r"""
                #EXTM3U
                #EXT-X-STREAM-INF:BANDWIDTH=800000,RESOLUTION=640x360
                360p/index.m3u8
                #EXT-X-STREAM-INF:BANDWIDTH=2800000,RESOLUTION=1280x720
                720p/index.m3u8
                #EXT-X-STREAM-INF:BANDWIDTH=5000000,RESOLUTION=1920x1080
                1080p/index.m3u8
                """,
                "text",
            ),
            section(
                "Deep dive: metadata and counters",
                "- Video and channel metadata live in a sharded relational database (or a wide-column store), cached heavily, since reads vastly outnumber writes.\n"
                "- View counts are write-hot: count events in a stream processor, aggregate per minute, and update the stored count in batches. Approximate, slightly delayed counts are fine.\n"
                "- Search uses a separate search index fed by change events.",
            ),
            section(
                "Trade-offs and bottlenecks",
                "- Encoding every upload into every format is expensive. Encode popular videos into efficient codecs such as AV1, and keep fewer renditions for the long tail of rarely watched videos.\n"
                "- CDN cost dominates; push the most popular content to edge caches in advance, and serve the long tail from regional caches.\n"
                "- Copyright and safety checks add delay before a video is public; run them in parallel with transcoding.",
            ),
            section(
                "Follow-up questions",
                "- How would you support live streaming? Ingest over RTMP or SRT, transcode in real time, and use short segments (low-latency HLS) for a few seconds of delay.\n"
                "- How do you resume watching on another device? Store the playback position per user and video every few seconds.",
            ),
        ],
        ["sd-object-storage", "sd-caching", "sd-queues"],
        tags=["CDN", "Object storage", "Transcoding"],
    ),
    problem(
        "design-file-sync",
        "Design a file storage and sync service",
        "Hard",
        PRODUCTS,
        "Design a cloud file service where users store files and keep them in sync across their laptop, phone and the web. There are 50 million users, files up to 10 GB, changes should appear on other devices within seconds, and it must work over unreliable networks.",
        [
            "Uploading a whole 2 GB file again after a small edit is wasteful. What unit of data do you upload and store?",
            "Separate file contents (blocks) from metadata (names, folders, versions). Which needs strong consistency?",
            "How does a laptop learn that a file changed on the phone, and what happens if both edit it while offline?",
        ],
        [
            section(
                "Requirements",
                "- Upload, download, rename, move and delete files and folders; share them with others.\n"
                "- Sync changes to the user's other devices within seconds; work offline and catch up later.\n"
                "- Keep version history; never lose data; handle files up to 10 GB with resumable transfers.",
            ),
            section(
                "Estimates",
                "- 50 million users × about 2 GB used on average = 100 PB before deduplication.\n"
                "- With 10 million daily active users each changing a few files, metadata writes are a few thousand per second, while block uploads are measured in GB per second.",
            ),
            section(
                "High-level design",
                "Files are split into chunks identified by their hash. Metadata (which chunks make up which version of which file) lives in a strongly consistent database, sharded by user or shared folder. A change journal per namespace lets clients ask 'what changed since cursor X?'.",
                r"""
                client (watcher, chunker, local database)
                   |-- block service: upload/download chunks by hash --> object storage (content-addressed)
                   |-- metadata service: files, versions, chunk lists --> sharded SQL (by namespace)
                   |-- notification service (long poll / WebSocket): 'namespace changed, new cursor'
                """,
                "text",
            ),
            section(
                "Deep dive: chunking and deduplication",
                "Split files into chunks of about 4 MB and name each chunk by its SHA-256 hash. Before uploading, the client asks which hashes the server lacks and sends only those, so an edit re-uploads only the chunks that changed. The same chunk is stored once, even across users.",
                r'''
                import hashlib


                def chunk_hashes(data: bytes, size: int = 4 * 1024 * 1024) -> list[str]:
                    return [hashlib.sha256(data[i:i + size]).hexdigest() for i in range(0, len(data), size)]


                def chunks_to_upload(new_hashes: list[str], stored: set[str]) -> list[int]:
                    """Indexes of chunks the server doesn't have yet (from any file or user)."""
                    return [i for i, digest in enumerate(new_hashes) if digest not in stored]


                stored: set[str] = set()
                version_1 = chunk_hashes(b"aaaabbbbccccdddd", size=4)
                assert chunks_to_upload(version_1, stored) == [0, 1, 2, 3]    # first upload: everything
                stored.update(version_1)

                version_2 = chunk_hashes(b"aaaabbbbXXXXdddd", size=4)         # one chunk edited
                assert chunks_to_upload(version_2, stored) == [2]              # only the changed chunk
                ''',
            ),
            section(
                "Deep dive: sync and conflicts",
                "- Each namespace has an append-only change journal. Clients store a cursor and ask for changes since it. A notification service (long polling or WebSockets) only says 'something changed', and the client then pulls.\n"
                "- Commits are conditional: 'update this file from version 7 to 8'. If the server is already at version 8 from another device, the commit fails and the client saves its copy as a 'conflicted copy' instead of overwriting.\n"
                "- Fixed-size chunks shift when bytes are inserted near the start of a file. Content-defined chunking, which cuts where a rolling hash matches a pattern, keeps most chunks unchanged.",
            ),
            section(
                "Trade-offs and bottlenecks",
                "- Cross-user deduplication saves storage but can leak information (whether someone already has a file). Restrict it to within one account if that matters, or when files are encrypted client-side.\n"
                "- Metadata must be strongly consistent; block storage can be eventually consistent, because blocks are immutable and addressed by hash.\n"
                "- Hot shared folders with thousands of members create notification storms; batch and rate-limit notifications.",
            ),
            section(
                "Follow-up questions",
                "- How do you delete data that's deduplicated? Reference-count chunks, and garbage-collect chunks no version refers to after a grace period.\n"
                "- How would you add end-to-end encryption? Encrypt chunks on the client with per-file keys; the server then can't deduplicate across users or build search indexes.",
            ),
        ],
        ["sd-object-storage", "be-realtime", "sd-databases"],
        tags=["Chunking", "Deduplication", "Sync"],
    ),
    problem(
        "design-ride-hailing",
        "Design a ride-hailing service",
        "Hard",
        PRODUCTS,
        "Design the backend for a ride-hailing app: riders request a ride, a nearby driver is matched within seconds, and both see each other's live location. There are 10 million rides per day and 1 million active drivers, each sending their location every 4 seconds.",
        [
            "Location updates and ride bookings have very different volumes and durability needs. Should they be stored the same way?",
            "How do you find the available drivers within 2 km of a rider without scanning every driver?",
            "Two riders are matched to the same driver at the same moment. How do you prevent a double booking?",
        ],
        [
            section(
                "Requirements",
                "- Drivers stream their location; riders see nearby cars and their driver's approach in real time.\n"
                "- Match a rider to a good nearby driver within a few seconds.\n"
                "- A trip moves through states: requested, matched, driver arriving, in progress, completed, paid.\n"
                "- Prices may rise when demand outstrips supply in an area (surge pricing).",
            ),
            section(
                "Estimates",
                "- Location updates: 1 million drivers / 4 s = 250,000 writes per second. They're only useful for seconds, so keep them in memory and don't write each one to the main database.\n"
                "- Rides: 10 million per day ≈ 115 per second on average, a few hundred at peak; that's modest for a relational database.\n"
                "- Location history for analytics: 250,000 × about 50 bytes ≈ 12.5 MB/s ≈ 1 TB per day, streamed to cheap storage.",
            ),
            section(
                "High-level design",
                "Location updates flow through a dedicated location service into an in-memory geospatial index, and into a stream for history and pricing. Ride requests go to the ride service, which stores each trip as a state machine in a relational database and asks the matching service for a driver.",
                r"""
                driver app --(WebSocket, every 4 s)--> location service --> in-memory geo index (by city/region)
                                                             \--> stream (Kafka) --> history storage, surge pricing
                rider app --> ride service --> matching service --(nearby available drivers)--> geo index
                                   |                   \--> offer to best driver (accept within 10 s, else next)
                              trips DB (state machine)  --> notifications / WebSocket updates to both apps
                """,
                "text",
            ),
            section(
                "Deep dive: finding nearby drivers",
                "Divide the map into cells with a geohash (or Uber's H3 hexagons) and index available drivers by cell. A nearby search looks up the rider's cell and its 8 neighbours, which handles riders near a cell edge, and then ranks the candidates by estimated time of arrival on the road network, not straight-line distance. A geohash interleaves longitude and latitude bits, so nearby points usually share a prefix:",
                r'''
                BASE32 = "0123456789bcdefghjkmnpqrstuvwxyz"


                def geohash(lat: float, lon: float, precision: int = 7) -> str:
                    """Interleave longitude and latitude bits, 5 bits per base-32 character."""
                    lat_range, lon_range = [-90.0, 90.0], [-180.0, 180.0]
                    bits, value, use_lon, out = 0, 0, True, []
                    while len(out) < precision:
                        rng, coord = (lon_range, lon) if use_lon else (lat_range, lat)
                        mid = (rng[0] + rng[1]) / 2
                        if coord >= mid:
                            value, rng[0] = value * 2 + 1, mid
                        else:
                            value, rng[1] = value * 2, mid
                        use_lon = not use_lon
                        bits += 1
                        if bits == 5:
                            out.append(BASE32[value])
                            bits, value = 0, 0
                    return "".join(out)


                assert geohash(57.64911, 10.40744, 11) == "u4pruydqqvj"       # the classic reference point
                big_ben, palace = geohash(51.5007, -0.1246), geohash(51.5014, -0.1419)   # ~1.2 km apart
                new_york = geohash(40.7484, -73.9857)
                assert big_ben[:4] == palace[:4]                               # same ~20 km cell
                assert big_ben[0] != new_york[0]
                ''',
            ),
            section(
                "Deep dive: matching without double booking",
                "- The matching service picks candidates, then claims a driver with an atomic conditional update: set the driver to `offered` only if they are still `available` (in Redis with a Lua script or `SET ... NX` on a driver lock key, or in SQL with `WHERE status = 'available'`). If the claim fails, try the next driver.\n"
                "- Offer the ride to one driver at a time with a short timeout, or batch requests every few seconds to optimise matching across a whole area.\n"
                "- Partition matching by city or region: rides never cross regions, so each region scales independently.",
            ),
            section(
                "Trade-offs and bottlenecks",
                "- Keeping locations in memory loses at most a few seconds of data in a crash, because drivers resend every 4 seconds.\n"
                "- Busy areas such as an airport create hot cells; use finer cells there, or split by cell and time.\n"
                "- WebSocket connections need sticky routing and a way to find which gateway holds a user's connection (a connection registry in Redis).",
            ),
            section(
                "Follow-up questions",
                "- How do you compute the ETA? Use a routing engine over the road graph with live traffic, with cached travel times between cells.\n"
                "- How is surge pricing calculated? Stream ride requests and available drivers per cell, compute the demand/supply ratio every minute, and smooth it to avoid jumpy prices.",
            ),
        ],
        ["be-realtime", "sd-sharding", "sd-streaming"],
        tags=["Geohash", "WebSockets", "Matching"],
    ),
    problem(
        "design-ticket-booking",
        "Design a ticket booking system",
        "Medium",
        PRODUCTS,
        "Design a system for booking concert seats. Popular events sell out in minutes with a million users trying at once. A seat must never be sold twice, and a user who picks seats gets 10 minutes to pay before the seats are released.",
        [
            "Most traffic is people looking at seat maps, not booking. How do you keep reads from swamping the booking database?",
            "Two users click the same seat at the same moment. What single database operation decides who wins?",
            "How do held seats get released when a user abandons checkout, and what if payment succeeds after the hold expired?",
        ],
        [
            section(
                "Requirements",
                "- Browse events and seat maps; choose specific seats; hold them for 10 minutes while paying; get a confirmed ticket.\n"
                "- No seat is ever sold twice; held seats are released automatically.\n"
                "- Survive flash sales: 1 million users at once for an event with 50,000 seats.",
            ),
            section(
                "Estimates",
                "- A flash sale of 1 million users refreshing seat maps could mean 100,000+ reads per second, but only around 50,000 successful bookings.\n"
                "- Seat state per event is tiny (50,000 rows), so correctness, not storage, is the hard part.",
            ),
            section(
                "High-level design",
                "A virtual waiting room admits users at a rate the booking system can handle and gives everyone a fair place in the queue. Seat maps are served from a cache refreshed every second or two, so slightly stale availability is fine: the booking step re-checks.",
                r"""
                users -> CDN (event pages) -> virtual waiting room (admits N users/second)
                      -> booking API -> seats table (source of truth, row per seat)
                                     -> payment service (idempotent) -> confirm or release
                      seat-map reads -> cache (refreshed every 1-2 s)
                      sweeper job -> releases expired holds
                """,
                "text",
            ),
            section(
                "Deep dive: holding a seat atomically",
                "Make the hold a single conditional update that succeeds only if the seat is free or its previous hold has expired. The database's row lock decides the winner, and the loser sees 0 rows updated. Confirmation is conditional too, so a payment that arrives after the hold expired can't steal a seat someone else now holds.",
                r'''
                import sqlite3

                db = sqlite3.connect(":memory:")
                db.execute("""CREATE TABLE seats (
                    event_id INTEGER, seat TEXT, status TEXT NOT NULL DEFAULT 'available',
                    held_by TEXT, hold_expires REAL, PRIMARY KEY (event_id, seat))""")
                db.executemany("INSERT INTO seats (event_id, seat) VALUES (1, ?)", [("A1",), ("A2",)])


                def hold_seat(event_id: int, seat: str, user: str, now: float, hold_seconds: float = 600) -> bool:
                    """Atomically hold a seat if it's free or its previous hold has expired."""
                    with db:
                        cursor = db.execute(
                            """UPDATE seats SET status = 'held', held_by = ?, hold_expires = ?
                               WHERE event_id = ? AND seat = ?
                                 AND (status = 'available' OR (status = 'held' AND hold_expires < ?))""",
                            (user, now + hold_seconds, event_id, seat, now),
                        )
                    return cursor.rowcount == 1          # 0 rows changed: someone else has it


                def confirm(event_id: int, seat: str, user: str, now: float) -> bool:
                    """Mark the seat sold, but only if this user's hold is still valid."""
                    with db:
                        cursor = db.execute(
                            """UPDATE seats SET status = 'sold'
                               WHERE event_id = ? AND seat = ? AND status = 'held'
                                 AND held_by = ? AND hold_expires >= ?""",
                            (event_id, seat, user, now),
                        )
                    return cursor.rowcount == 1


                assert hold_seat(1, "A1", "alice", now=0)
                assert not hold_seat(1, "A1", "bob", now=10)         # alice holds it
                assert hold_seat(1, "A1", "bob", now=700)            # alice's hold expired at 600
                assert not confirm(1, "A1", "alice", now=701)        # too late for alice: refund her
                assert confirm(1, "A1", "bob", now=701)
                assert not hold_seat(1, "A1", "carol", now=5000)     # sold seats stay sold
                ''',
            ),
            section(
                "Trade-offs and bottlenecks",
                "- One popular event concentrates every write on one table partition. The waiting room limits the arrival rate, and per-section partitioning spreads row locks.\n"
                "- Holds in Redis (`SET seat:A1 alice NX EX 600`) are faster, but the database must remain the source of truth for sold seats; if you use both, confirm in the database.\n"
                "- 'Best available' seat selection is easier on the system than letting everyone fight over the same front-row seats.",
            ),
            section(
                "Follow-up questions",
                "- How do you stop bots? Use the waiting room with verification, per-account purchase limits, and rate limits per IP and account.\n"
                "- What if payment succeeds but the confirm step fails? The payment is idempotent, and a reconciliation job either confirms the seat or refunds automatically.",
            ),
        ],
        ["pg-transactions", "sd-databases", "be-redis"],
        tags=["Concurrency", "Transactions", "Flash sales"],
    ),
    problem(
        "design-payment-system",
        "Design a payment system",
        "Hard",
        PRODUCTS,
        "Design the payment backend for an e-commerce site: customers pay for orders by card through an external payment provider. Money must never be charged twice or lost, the system must reconcile with the provider daily, and it processes 1 million payments per day.",
        [
            "Clients and networks retry. What makes a 'charge this order' request safe to send twice?",
            "The call to the provider times out: did the charge happen or not? What state do you record, and how do you find out?",
            "How do you record money movements so that they always balance and can be audited later?",
        ],
        [
            section(
                "Requirements",
                "- Create payments for orders, charge cards through a provider, issue refunds, and show payment status.\n"
                "- Never double-charge; never lose track of money; keep a full audit trail.\n"
                "- Reconcile every day against the provider's settlement reports.\n"
                "- Don't store card numbers (keep PCI DSS scope small).",
            ),
            section(
                "Estimates",
                "1 million per day ≈ 12 per second on average and perhaps 120 at peak. The volume is easy for one relational database; the difficulty is correctness under retries, timeouts and partial failures.",
            ),
            section(
                "High-level design",
                "Card details go straight from the browser to the provider's hosted fields, and you receive only a token, so card numbers never touch your servers.",
                r"""
                checkout -> payment API (idempotency key) -> payments table (state machine)
                                |                              created -> processing -> succeeded | failed
                                |--> provider (tokenised card, idempotency key) <-- webhooks (signed)
                                |--> ledger (double-entry, append-only)
                                |--> outbox -> events (order paid) -> order service, emails
                daily: reconciliation job compares the ledger with provider settlement files
                """,
                "text",
            ),
            section(
                "Deep dive: idempotency and a double-entry ledger",
                "Every request carries an idempotency key, stored with a unique constraint, so a retry returns the original payment instead of creating another. Every money movement is written to the ledger as entries that sum to zero (debit one account, credit another) in the same transaction as the status change, and duplicate webhooks have no effect because the status change is conditional.",
                r'''
                import sqlite3
                import uuid

                db = sqlite3.connect(":memory:")
                db.executescript("""
                CREATE TABLE payments (
                    id TEXT PRIMARY KEY, idempotency_key TEXT UNIQUE NOT NULL,
                    order_id TEXT NOT NULL, amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
                    status TEXT NOT NULL);
                CREATE TABLE ledger (
                    entry_id INTEGER PRIMARY KEY, payment_id TEXT NOT NULL,
                    account TEXT NOT NULL, amount_cents INTEGER NOT NULL);   -- debits < 0, credits > 0
                """)


                def create_payment(idempotency_key: str, order_id: str, amount_cents: int) -> str:
                    """Safe to retry: the same key always returns the same payment."""
                    payment_id = str(uuid.uuid4())
                    try:
                        with db:
                            db.execute("INSERT INTO payments VALUES (?, ?, ?, ?, 'processing')",
                                       (payment_id, idempotency_key, order_id, amount_cents))
                        return payment_id
                    except sqlite3.IntegrityError:            # this key was used before: return that payment
                        return db.execute("SELECT id FROM payments WHERE idempotency_key = ?",
                                          (idempotency_key,)).fetchone()[0]


                def record_success(payment_id: str) -> None:
                    """Apply a 'payment succeeded' webhook; duplicates change nothing."""
                    with db:                                  # one transaction: status and entries together
                        updated = db.execute("UPDATE payments SET status = 'succeeded' "
                                             "WHERE id = ? AND status = 'processing'", (payment_id,))
                        if updated.rowcount == 0:
                            return                            # already applied
                        amount = db.execute("SELECT amount_cents FROM payments WHERE id = ?",
                                            (payment_id,)).fetchone()[0]
                        db.executemany("INSERT INTO ledger (payment_id, account, amount_cents) VALUES (?, ?, ?)", [
                            (payment_id, "customer_card", -amount),
                            (payment_id, "merchant_balance", amount),
                        ])


                first = create_payment("checkout-123", "order-9", 2_500)
                assert create_payment("checkout-123", "order-9", 2_500) == first     # a retry, not a second charge
                record_success(first)
                record_success(first)                                                  # duplicate webhook
                assert db.execute("SELECT COUNT(*), SUM(amount_cents) FROM ledger").fetchone() == (2, 0)   # balanced
                ''',
            ),
            section(
                "Deep dive: timeouts and unknown outcomes",
                "- If the provider call times out, the payment stays in `processing`; it is neither failed nor succeeded. Don't retry with a new charge. Retry with the same idempotency key, query the provider's status API, or wait for its webhook.\n"
                "- Publish 'order paid' events through the outbox pattern: write the event to an outbox table in the same transaction as the status change, and let a relay publish it. That way the order service is never told about a payment that rolled back, and never misses one that committed.\n"
                "- Verify webhook signatures, and treat webhooks as hints: confirm important state with the provider's API.",
            ),
            section(
                "Trade-offs and bottlenecks",
                "- Correctness beats latency: synchronous, strongly consistent writes in one relational database are the right default at this scale.\n"
                "- The ledger is append-only: corrections are new entries (a refund is a reversing entry), never edits, which keeps the audit trail intact.\n"
                "- Daily reconciliation catches what everything else misses: payments the provider settled that you marked failed, and vice versa.",
            ),
            section(
                "Follow-up questions",
                "- How do you support several payment providers? Put a common interface in front of them, route by country, cost and success rate, and record which provider handled each payment.\n"
                "- How do you handle currencies? Store integer minor units with a currency code, never floats, and record the exchange rate used.",
            ),
        ],
        ["pg-transactions", "sd-reliability", "sd-microservices", "int-payments-webhooks", "int-payments-ledger"],
        tags=["Idempotency", "Ledger", "Outbox"],
    ),
    problem(
        "design-leaderboard",
        "Design a real-time game leaderboard",
        "Easy",
        PRODUCTS,
        "Design the leaderboard for an online game with 50 million players. Show the global top 100, and each player's own rank and score, updated in real time as matches finish (about 5,000 score updates per second).",
        [
            "A SQL `ORDER BY score LIMIT 100` is easy; 'what is my rank among 50 million?' is the hard query. Which data structure answers both in O(log n)?",
            "Check whether everything fits in memory on one machine before you shard anything.",
        ],
        [
            section(
                "Requirements",
                "- Update a player's score after each match.\n"
                "- Read the top 100, a player's rank, and the players around them, all in real time.\n"
                "- Daily and weekly leaderboards as well as an all-time one.",
            ),
            section(
                "Estimates",
                "- 50 million players × about 100 bytes per entry ≈ 5 GB, which fits in one Redis node; use a replica for availability.\n"
                "- 5,000 updates per second plus reads is well within a single Redis node's capacity.",
            ),
            section(
                "High-level design",
                "A Redis sorted set keeps members ordered by score in a skip list, so updates and rank queries are O(log n). The game service updates the database (the source of truth) and the sorted set when a match ends; the leaderboard API reads from Redis, caching the top 100 for a second because everyone requests it.",
                r"""
                ZINCRBY leaderboard:global 30 "player:42"        # a match adds 30 points
                ZREVRANGE leaderboard:global 0 99 WITHSCORES     # the top 100
                ZREVRANK leaderboard:global "player:42"          # 0-based rank of one player
                ZSCORE leaderboard:global "player:42"
                ZREVRANGE leaderboard:global 40 60 WITHSCORES    # the players around rank 50
                """,
                "redis",
            ),
            section(
                "Deep dives",
                "- **Ties**: equal scores are ordered by member name in Redis. To rank earlier achievers first, encode time into the score, for example `score × 10¹⁰ + (max_time - achieved_at)`.\n"
                "- **Periodic boards**: write to `leaderboard:daily:2026-12-06` as well, with a TTL of a few days, so that old boards disappear on their own.\n"
                "- **Recovery**: if Redis is lost, rebuild the sorted set from the scores in the database.",
            ),
            section(
                "Trade-offs and bottlenecks",
                "- Beyond one node (billions of players), shard by score range so that the top shard holds the leaders, or give non-top players an approximate rank such as 'top 12%'.\n"
                "- Writing the database and Redis separately can drift; update Redis from a change stream of the database, or reconcile periodically.",
            ),
            section(
                "Follow-up questions",
                "- How would you show a leaderboard among friends? Fetch the friends' scores with `ZMSCORE` and sort them; friend lists are small.\n"
                "- How would you stop cheating? Validate scores on the server from match results; never accept a score from the client.",
            ),
        ],
        ["be-redis", "dsa-heaps", "sd-caching"],
        tags=["Redis sorted sets", "Ranking"],
    ),
    problem(
        "design-metrics-monitoring",
        "Design a metrics and monitoring system",
        "Hard",
        PRODUCTS,
        "Design a system that collects metrics such as CPU use, request latency and error counts from 100,000 servers every 10 seconds. It stores them, draws dashboards, and fires alerts within a minute when something breaks.",
        [
            "Estimate the data points per second. What makes time-series data different from ordinary rows?",
            "Should servers push metrics, or should the system pull (scrape) them? What are the trade-offs?",
            "Dashboards query months of data. How do you keep long-range queries fast and storage affordable?",
        ],
        [
            section(
                "Requirements",
                "- Ingest numeric metrics with labels (`host`, `service`, `region`) from 100,000 servers every 10 seconds.\n"
                "- Query recent data for dashboards in under a second, and older data in a few seconds.\n"
                "- Evaluate alert rules continuously; notify the on-call engineer within a minute.\n"
                "- Keep raw data for 15 days, 1-minute summaries for a year, and hourly summaries indefinitely.",
            ),
            section(
                "Estimates",
                "- 100,000 servers × 100 metrics / 10 s = 1 million data points per second.\n"
                "- A raw point is about 16 bytes (timestamp and value); time-series compression (delta-of-delta timestamps and XOR-encoded values) brings that to about 1.5 bytes.\n"
                "- 1 million × 86,400 s × about 2 bytes ≈ 170 GB per day compressed, versus about 1.4 TB uncompressed.",
            ),
            section(
                "High-level design",
                "The stream decouples ingestion from storage, so a slow database doesn't make agents drop data, and lets the alert evaluator read recent data without querying the database.",
                r"""
                servers (agents) -> collectors -> stream (Kafka) -> time-series DB (sharded by series)
                                                         |               |-> rollup jobs (1 min, 1 h)
                                                         |               |-> query service (+ cache) -> dashboards
                                                         |-> alert evaluator (rules on recent windows)
                                                                     -> deduplicate, group, route -> pager / chat
                """,
                "text",
            ),
            section(
                "Deep dive: downsampling",
                "Long-range queries read pre-aggregated rollups instead of raw points. Keep more than the average: averages hide spikes, so store the max (and count, for correct re-aggregation). Percentiles can't be averaged, so store histograms or sketches for latency.",
                r'''
                from collections import defaultdict


                def rollup(points: list[tuple[float, float]], bucket_seconds: int = 60) -> list[tuple[int, float, float, int]]:
                    """Downsample (timestamp, value) points into (bucket_start, avg, max, count) rows."""
                    buckets: dict[int, list[float]] = defaultdict(list)
                    for ts, value in points:
                        buckets[int(ts // bucket_seconds) * bucket_seconds].append(value)
                    return [(start, sum(vals) / len(vals), max(vals), len(vals))
                            for start, vals in sorted(buckets.items())]


                points = [(0, 10.0), (10, 30.0), (50, 20.0), (60, 5.0), (125, 7.0)]
                assert rollup(points) == [(0, 20.0, 30.0, 3), (60, 5.0, 5.0, 1), (120, 7.0, 7.0, 1)]
                ''',
            ),
            section(
                "Deep dive: push or pull, cardinality and alerting",
                "- **Pull** (Prometheus scraping): the monitoring system controls the load and knows when a target is down. **Push** suits short-lived jobs and servers behind firewalls. Many systems support both.\n"
                "- **Cardinality**: each unique set of labels is a separate series. A label such as `user_id` creates millions of series and breaks the database; limit labels to bounded values.\n"
                "- **Alerting**: evaluate rules every 15 to 30 seconds over a window ('error rate above 2% for 5 minutes'), deduplicate and group related alerts, and route them by service and severity.",
            ),
            section(
                "Trade-offs and bottlenecks",
                "- Monitor the monitoring system from outside it (a separate, simpler system or a 'dead man's switch' alert), or you won't hear about its own outage.\n"
                "- Keep alerting on a separate path from heavy dashboard queries, so a large query can't delay alerts.\n"
                "- Sharding by series spreads writes evenly, but a query across all hosts must fan out to every shard.",
            ),
            section(
                "Follow-up questions",
                "- How would you add logs and traces? Store them in systems built for them (a log index, a trace store), and link them by trace ID and labels.\n"
                "- How do you reduce alert fatigue? Alert on user-facing symptoms and SLO burn rates rather than every cause, and review noisy alerts regularly.",
            ),
        ],
        ["be-observability", "sd-streaming", "sd-reliability"],
        tags=["Time series", "Alerting", "Downsampling"],
    ),
    problem(
        "design-collaborative-editor",
        "Design a collaborative document editor",
        "Hard",
        PRODUCTS,
        "Design a document editor where several people edit the same document at once and see each other's changes within a fraction of a second, as in a shared online document. There are 10 million documents, with up to 50 simultaneous editors in one document.",
        [
            "Each client must apply its own typing instantly, without waiting for the server. What happens when two people type at the same position at the same time?",
            "Compare operational transformation (OT) and CRDTs. Which needs a central server?",
            "How do you store a document so that loading it is fast but the full edit history is still available?",
        ],
        [
            section(
                "Requirements",
                "- Real-time concurrent editing; every editor ends up with the same document.\n"
                "- Local edits appear instantly; others' edits arrive within about 200 ms.\n"
                "- Show presence and cursors; keep version history; allow offline editing that merges later.",
            ),
            section(
                "Estimates",
                "- Typing produces a few operations per second per editor; even 50 editors in one document is only about 250 operations per second, so each document is small, but there are millions of them.\n"
                "- An operation is about 100 bytes, so storage comes mainly from snapshots plus the operation log.",
            ),
            section(
                "High-level design",
                "Routing every editor of a document to one session server gives each document a single place where operations are ordered, which keeps OT simple. If that server fails, another takes over the document by loading the latest snapshot and replaying the log.",
                r"""
                editors (local copy, apply own edits immediately)
                     | WebSocket: send ops, receive others' ops
                document session server (one owner per document: chosen by consistent hashing)
                     |-- orders/transforms ops, broadcasts to the other editors
                     |-- appends ops to the operation log, snapshots every N ops
                     |-- presence (cursors) kept in memory only
                storage: snapshots + operation log (version history) ; permissions service
                """,
                "text",
            ),
            section(
                "Deep dive: operational transformation",
                "When two edits happen concurrently, each side applies its own edit first. The other edit must then be transformed so that it still means the same thing: an insert made earlier in the text shifts later positions. A deterministic tie-breaker (such as a site ID) settles inserts at the same position. With transformation, both sides converge on the same text:",
                r'''
                from dataclasses import dataclass


                @dataclass
                class Insert:
                    pos: int
                    text: str
                    site: int            # tie-breaker: which client made the edit


                def apply(doc: str, op: Insert) -> str:
                    return doc[:op.pos] + op.text + doc[op.pos:]


                def transform(op: Insert, against: Insert) -> Insert:
                    """Shift `op` so it keeps its meaning after `against` has been applied."""
                    if against.pos < op.pos or (against.pos == op.pos and against.site < op.site):
                        return Insert(op.pos + len(against.text), op.text, op.site)
                    return op


                doc = "helo"
                alice = Insert(3, "l", site=1)      # fixes the typo: "hello"
                bob = Insert(4, "!", site=2)        # concurrently adds "!" at the end
                at_alice = apply(apply(doc, alice), transform(bob, alice))
                at_bob = apply(apply(doc, bob), transform(alice, bob))
                assert at_alice == at_bob == "hello!"

                x, y = Insert(0, "A", site=1), Insert(0, "B", site=2)   # same position
                assert apply(apply("", x), transform(y, x)) == apply(apply("", y), transform(x, y)) == "AB"
                ''',
            ),
            section(
                "Deep dive: OT or CRDT",
                "- **OT** needs a central server to order operations, and transformation functions for every pair of operation types (insert, delete, formatting), which are notoriously hard to get right. Google Docs uses OT.\n"
                "- **CRDTs** (such as RGA, Yjs or Automerge) give every character a unique, ordered ID, so concurrent edits merge in any order without a central server. They suit offline and peer-to-peer editing but use more memory per character.\n"
                "- Either way, the server stores operations plus periodic snapshots: loading a document reads the latest snapshot and replays the operations after it.",
            ),
            section(
                "Trade-offs and bottlenecks",
                "- One session server per document is simple, but a failover must not create two owners; use leases from a coordination service.\n"
                "- Large documents and long histories grow the log; snapshot regularly and compact old history into periodic versions.\n"
                "- Cursor and presence updates are frequent and disposable: never persist them.",
            ),
            section(
                "Follow-up questions",
                "- How do comments stay attached to the right text as it changes? Anchor them to positions that are transformed like any other operation (or to CRDT IDs).\n"
                "- How do you enforce permissions? Check edit rights when a client joins the session and on every operation; viewers receive ops but can't send them.",
            ),
        ],
        ["be-realtime", "sd-consensus", "sd-databases"],
        tags=["WebSockets", "OT", "CRDT"],
    ),
    # ------------------------------------------------------------------ object-oriented (low-level) design
    problem(
        "ood-parking-lot",
        "Design a parking lot (object-oriented design)",
        "Easy",
        OOD,
        "Design the classes for a parking lot. It has several floors with spots of different sizes (motorcycle, compact and large). A vehicle parks in the smallest free spot that fits it, gets a ticket when it enters, and pays by the hour when it leaves.",
        [
            "List the nouns (lot, floor, spot, vehicle, ticket) and decide which deserve classes and which are just data.",
            "How do you express 'a vehicle fits any spot at least its size' without a chain of if-statements?",
        ],
        [
            section(
                "Requirements and clarifying questions",
                "Ask before designing:\n"
                "- Which vehicle sizes exist, and which spots can each use? (A motorcycle fits anywhere; a car fits compact or large; a van needs large.)\n"
                "- How is the fee calculated? (Here, per started hour, by vehicle size.)\n"
                "- Is there more than one entrance? (If so, two cars might grab the same spot, which is a concurrency question.)",
            ),
            section(
                "Classes and responsibilities",
                "- `Size`: an ordered enum, so 'fits' is a simple comparison.\n"
                "- `Spot`: floor, number, size and the plate currently parked there.\n"
                "- `Ticket`: ID, plate, vehicle size, spot and entry time.\n"
                "- `ParkingLot`: owns the spots and the open tickets; `park` finds the smallest free spot that fits and issues a ticket; `leave` frees the spot and returns the fee.",
            ),
            section(
                "Python implementation",
                "Run it as a script: the asserts at the end are the tests.",
                r'''
                import math
                from dataclasses import dataclass
                from enum import IntEnum
                from itertools import count


                class Size(IntEnum):          # ordered: a vehicle fits any spot at least its size
                    MOTORCYCLE = 1
                    COMPACT = 2
                    LARGE = 3


                @dataclass
                class Spot:
                    floor: int
                    number: int
                    size: Size
                    plate: str | None = None


                @dataclass
                class Ticket:
                    id: int
                    plate: str
                    vehicle: Size
                    spot: Spot
                    entered_at: float


                class ParkingLot:
                    HOURLY_RATE = {Size.MOTORCYCLE: 1.0, Size.COMPACT: 2.5, Size.LARGE: 4.0}

                    def __init__(self, floors: list[dict[Size, int]]):
                        self.spots: list[Spot] = []
                        for floor, layout in enumerate(floors):
                            for size, amount in layout.items():
                                for _ in range(amount):
                                    self.spots.append(Spot(floor, len(self.spots) + 1, size))
                        self.tickets: dict[int, Ticket] = {}
                        self._ids = count(1)

                    def park(self, plate: str, vehicle: Size, now: float) -> Ticket | None:
                        free = [s for s in self.spots if s.plate is None and s.size >= vehicle]
                        if not free:
                            return None                                       # full for this vehicle
                        spot = min(free, key=lambda s: (s.size, s.floor, s.number))   # smallest that fits
                        spot.plate = plate
                        ticket = Ticket(next(self._ids), plate, vehicle, spot, now)
                        self.tickets[ticket.id] = ticket
                        return ticket

                    def leave(self, ticket_id: int, now: float) -> float:
                        ticket = self.tickets.pop(ticket_id)
                        ticket.spot.plate = None
                        hours = max(1, math.ceil((now - ticket.entered_at) / 3600))   # every started hour
                        return hours * self.HOURLY_RATE[ticket.vehicle]


                lot = ParkingLot([{Size.MOTORCYCLE: 1, Size.COMPACT: 1}, {Size.LARGE: 1}])
                bike = lot.park("BIKE-1", Size.MOTORCYCLE, now=0)
                car = lot.park("CAR-1", Size.COMPACT, now=0)
                car2 = lot.park("CAR-2", Size.COMPACT, now=0)       # compact is full: takes the large spot
                assert (bike.spot.size, car.spot.size, car2.spot.size) == (Size.MOTORCYCLE, Size.COMPACT, Size.LARGE)
                assert lot.park("VAN-1", Size.LARGE, now=0) is None  # no large spot left
                assert lot.leave(car2.id, now=2.5 * 3600) == 3 * 2.5  # 3 started hours at the compact rate
                assert lot.park("VAN-1", Size.LARGE, now=10_000).spot.size == Size.LARGE
                ''',
            ),
            section(
                "Extensions interviewers ask about",
                "- **Faster spot search**: keep a min-heap or a free list per size instead of scanning every spot, making `park` O(log n).\n"
                "- **Concurrency**: with several entrances, guard `park` with a lock, or claim spots with an atomic database update.\n"
                "- **Pricing rules**: move the fee calculation into a `PricingStrategy` interface (hourly, flat night rate, monthly pass) so new rules don't change `ParkingLot`.\n"
                "- **Display boards**: notify observers of free-spot counts per floor when spots change.",
            ),
        ],
        ["python-classes-tests", "pyadv-dataclasses"],
        tags=["Classes", "Enums", "Dataclasses"],
    ),
    problem(
        "ood-elevator",
        "Design an elevator system (object-oriented design)",
        "Medium",
        OOD,
        "Design the classes and scheduling logic for a building's elevators. Passengers press a hall button on a floor (a hall call) or a floor button inside the car. Each elevator should serve requests efficiently without bouncing back and forth, and the controller should assign each hall call to a sensible elevator.",
        [
            "Model one elevator first: its floor, its direction and the set of floors it must stop at. How should it choose where to go next?",
            "The LOOK algorithm keeps going in one direction while there are stops ahead, then reverses. How would you pick which elevator answers a hall call?",
        ],
        [
            section(
                "Requirements and clarifying questions",
                "- How many elevators and floors? (Here, a few elevators and up to about 50 floors.)\n"
                "- Do hall calls include a direction (up or down buttons)? (Here, simplified to the floor only.)\n"
                "- Are there capacity limits, express elevators or maintenance mode? (Mention them as extensions.)",
            ),
            section(
                "Classes and responsibilities",
                "- `Elevator`: current floor, direction (1 up, -1 down, 0 idle) and a set of stops. `step()` advances one tick: open the doors if this floor is a stop, otherwise move one floor using LOOK.\n"
                "- `Controller`: owns the elevators and assigns hall calls by a cost function: the distance, plus a penalty if the elevator is moving away from the caller.\n"
                "- Floor buttons inside a car simply add a stop to that elevator.",
            ),
            section(
                "Python implementation",
                "Run it as a script: the asserts at the end are the tests.",
                r'''
                from dataclasses import dataclass, field


                @dataclass
                class Elevator:
                    id: int
                    floor: int = 0
                    direction: int = 0                        # 1 up, -1 down, 0 idle
                    stops: set[int] = field(default_factory=set)

                    def step(self) -> int | None:
                        """Advance one tick (LOOK); return the floor when the doors open."""
                        if self.floor in self.stops:
                            self.stops.discard(self.floor)
                            return self.floor
                        if not self.stops:
                            self.direction = 0
                            return None
                        ahead = any((f - self.floor) * self.direction > 0 for f in self.stops)
                        if not ahead:                         # nothing further this way: reverse
                            self.direction = 1 if max(self.stops) > self.floor else -1
                        self.floor += self.direction
                        return None


                class Controller:
                    def __init__(self, elevators: int, top_floor: int):
                        self.elevators = [Elevator(i) for i in range(elevators)]
                        self.top_floor = top_floor

                    def call(self, floor: int) -> Elevator:
                        """Hall call: choose the elevator with the lowest cost and add a stop."""
                        def cost(e: Elevator) -> int:
                            distance = abs(e.floor - floor)
                            approaching = e.direction == 0 or (floor - e.floor) * e.direction >= 0
                            return distance if approaching else distance + 2 * self.top_floor
                        best = min(self.elevators, key=cost)
                        best.stops.add(floor)
                        return best


                lift = Elevator(0)
                lift.stops |= {5, 2}
                assert [f for f in (lift.step() for _ in range(12)) if f is not None] == [2, 5]
                lift.stops |= {7, 1}                         # at floor 5: goes up to 7 first, then down to 1
                assert [f for f in (lift.step() for _ in range(15)) if f is not None] == [7, 1]

                building = Controller(elevators=2, top_floor=10)
                down = building.elevators[0]
                down.floor, down.direction, down.stops = 8, -1, {0}
                up = building.elevators[1]
                up.floor, up.direction, up.stops = 3, 1, {9}
                assert building.call(4) is up                # close and moving towards floor 4
                assert building.call(2) is down              # 'up' would have to turn around
                ''',
            ),
            section(
                "Extensions interviewers ask about",
                "- **Direction-aware hall calls**: separate up and down requests, so an elevator going up doesn't stop for someone who wants to go down.\n"
                "- **States**: model door states (opening, open, closing) and maintenance mode with a small state machine.\n"
                "- **Strategies**: make the assignment policy pluggable (nearest car, zoning, destination dispatch) using the strategy pattern.\n"
                "- **Concurrency**: in a real controller, button presses arrive on other threads; protect `stops` with a lock or route all events through one queue.",
            ),
        ],
        ["python-classes-tests", "pyadv-dataclasses"],
        tags=["State", "Scheduling", "Strategy pattern"],
    ),
    problem(
        "ood-expense-sharing",
        "Design an expense-sharing app (object-oriented design)",
        "Medium",
        OOD,
        "Design the core of an app where friends record shared expenses: who paid, and how the cost is split (equally or by exact amounts). It shows who owes whom, and settles up with as few payments as possible.",
        [
            "Instead of storing who owes whom for every expense, keep one net balance per person. Why does that make settling simpler?",
            "Money must add up exactly. How do you split 100 cents three ways without losing a cent?",
            "To settle, repeatedly match the person who owes the most with the person who is owed the most.",
        ],
        [
            section(
                "Requirements and clarifying questions",
                "- Expenses have a payer, an amount and a split: equal among some people, or exact amounts per person (percentages are an extension).\n"
                "- Show each person's net balance, and a list of payments that settles everyone.\n"
                "- Use integer cents, never floats, so the books always balance.",
            ),
            section(
                "Classes and responsibilities",
                "- `Group`: holds each member's net balance in cents (positive means they are owed money).\n"
                "- `add_expense`: credits the payer and debits each participant's share; equal splits spread leftover cents over the first participants.\n"
                "- `settle_up`: greedily pairs the biggest debtor with the biggest creditor using two heaps. This needs at most n - 1 payments. (Finding the true minimum is NP-hard, so greedy is the standard answer.)",
            ),
            section(
                "Python implementation",
                "Run it as a script: the asserts at the end are the tests.",
                r'''
                import heapq
                from collections import defaultdict


                class Group:
                    def __init__(self) -> None:
                        self.balance: dict[str, int] = defaultdict(int)   # cents; positive = is owed money

                    def add_expense(self, paid_by: str, amount_cents: int, split: dict[str, int] | list[str]) -> None:
                        if isinstance(split, list):                       # equal split; spread leftover cents
                            share, extra = divmod(amount_cents, len(split))
                            split = {person: share + (1 if i < extra else 0) for i, person in enumerate(split)}
                        if sum(split.values()) != amount_cents:
                            raise ValueError("the shares must add up to the amount")
                        self.balance[paid_by] += amount_cents
                        for person, share in split.items():
                            self.balance[person] -= share

                    def settle_up(self) -> list[tuple[str, str, int]]:
                        """(debtor, creditor, cents) payments: biggest debtor pays biggest creditor."""
                        creditors = [(-amount, person) for person, amount in self.balance.items() if amount > 0]
                        debtors = [(amount, person) for person, amount in self.balance.items() if amount < 0]
                        heapq.heapify(creditors)
                        heapq.heapify(debtors)
                        payments = []
                        while creditors and debtors:
                            credit, creditor = heapq.heappop(creditors)
                            debt, debtor = heapq.heappop(debtors)
                            amount = min(-credit, -debt)
                            payments.append((debtor, creditor, amount))
                            if -credit > amount:
                                heapq.heappush(creditors, (credit + amount, creditor))
                            if -debt > amount:
                                heapq.heappush(debtors, (debt + amount, debtor))
                        return payments


                trip = Group()
                trip.add_expense("asha", 9_000, ["asha", "ben", "chen"])          # dinner: 30.00 each
                trip.add_expense("ben", 3_000, {"asha": 1_000, "chen": 2_000})    # taxi, exact split
                assert dict(trip.balance) == {"asha": 5_000, "ben": 0, "chen": -5_000}
                assert trip.settle_up() == [("chen", "asha", 5_000)]

                odd = Group()
                odd.add_expense("x", 100, ["x", "y", "z"])                        # 100 cents three ways
                assert sum(odd.balance.values()) == 0                             # no cent lost
                assert sorted(odd.settle_up()) == [("y", "x", 33), ("z", "x", 33)]
                ''',
            ),
            section(
                "Extensions interviewers ask about",
                "- **Persistence**: store expenses as immutable records and derive balances from them, so edits and deletions are auditable.\n"
                "- **More split types**: percentages and shares as separate `SplitStrategy` classes, all producing exact cents.\n"
                "- **Multiple currencies**: keep balances per currency, or convert at the expense date's rate and record the rate.\n"
                "- **Concurrency**: two people adding expenses at once must not lose an update; use transactions or append-only records.",
            ),
        ],
        ["python-collections", "dsa-heaps", "dsa-greedy"],
        tags=["Heaps", "Greedy", "Money in cents"],
    ),
]

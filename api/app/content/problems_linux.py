"""Linux command-line and shell-scripting interview problems.

Each solution is one Bash script: the solution function first, then tests that build sample data in a
temporary directory and check the output. Run it with `bash solution.sh` on Linux (or WSL).
"""

from app.content._build import problem, section

TEXT = "Text processing"
FILES = "Files"
PROCESSES = "Processes and ports"
SCRIPTING = "Scripting"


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
            section("Solution and tests", "The solution first, then tests that build their own sample data. Run it with `bash solution.sh` on Linux or WSL.", code, "bash"),
            section("What interviewers look for", look_for),
            section("Follow-up questions", follow_ups),
        ],
        lessons,
        examples=examples,
        tags=tags,
    )


PROBLEMS = [
    build(
        "linux-top-ips", "Top Client IPs in an Access Log", "Easy", TEXT,
        ["awk", "sort", "uniq"], ["linux-text", "linux-grep-sed-awk"],
        "A web server writes logs in the common format, where the first field is the client IP:\n\n"
        "`203.0.113.7 - - [10/Jan/2026:12:00:01 +0000] \"GET /api/orders HTTP/1.1\" 200 512`\n\n"
        "Write `top_ips LOG [N]` that prints the N busiest client IPs (default 10) as `count ip`, most requests first, breaking ties by IP so the output is stable. It must work on multi-gigabyte logs, and print nothing for an empty log.",
        [
            "Extract the first field, then count with the `sort | uniq -c` idiom.",
            "Sort by count descending (`-k1,1nr`), then by IP (`-k2,2`) for ties.",
            "Under `set -o pipefail`, `sort | head` can fail with SIGPIPE on big inputs; `awk 'NR <= n'` reads everything and avoids it.",
        ],
        "Extract the IP with `awk '{ print $1 }'`, group identical values with `sort`, count them with `uniq -c`, then sort by count descending with IP as a tie-breaker. To take the first N lines, use `awk 'NR <= n'` rather than `head`: head exits early, and on large outputs the upstream `sort` then dies of SIGPIPE, which `pipefail` reports as a failure. awk also reformats `uniq -c`'s padded output into `count ip`. The pipeline streams, so memory use stays small apart from sort's temporary files.",
        r'''
        #!/usr/bin/env bash
        set -euo pipefail

        top_ips() {                    # usage: top_ips LOG [N]
          local log=$1 n=${2:-10}
          awk '{ print $1 }' "$log" | sort | uniq -c | sort -k1,1nr -k2,2 | awk -v n="$n" 'NR <= n { print $1, $2 }'
        }

        # --- Tests ---------------------------------------------------------------
        tmp=$(mktemp -d)
        trap 'rm -rf "$tmp"' EXIT
        cat > "$tmp/access.log" <<'LOG'
        10.0.0.1 - - [10/Jan/2026:12:00:01 +0000] "GET / HTTP/1.1" 200 512
        10.0.0.2 - - [10/Jan/2026:12:00:02 +0000] "GET /a HTTP/1.1" 200 128
        10.0.0.1 - - [10/Jan/2026:12:00:03 +0000] "GET /b HTTP/1.1" 404 64
        10.0.0.3 - - [10/Jan/2026:12:00:04 +0000] "GET / HTTP/1.1" 200 512
        10.0.0.1 - - [10/Jan/2026:12:00:05 +0000] "GET / HTTP/1.1" 200 512
        10.0.0.2 - - [10/Jan/2026:12:00:06 +0000] "POST /c HTTP/1.1" 201 32
        10.0.0.4 - - [10/Jan/2026:12:00:07 +0000] "GET / HTTP/1.1" 200 512
        LOG
        expect() { [[ $1 == "$2" ]] || { printf 'FAIL\nexpected:\n%s\ngot:\n%s\n' "$2" "$1"; exit 1; }; }

        expect "$(top_ips "$tmp/access.log" 2)" $'3 10.0.0.1\n2 10.0.0.2'
        expect "$(top_ips "$tmp/access.log")" $'3 10.0.0.1\n2 10.0.0.2\n1 10.0.0.3\n1 10.0.0.4'   # ties ordered by IP
        : > "$tmp/empty.log"
        expect "$(top_ips "$tmp/empty.log")" ""

        # A bigger log: 200,000 lines from 50,000 IPs (head would risk SIGPIPE here)
        awk 'BEGIN { for (i = 0; i < 200000; i++) printf "10.%d.%d.%d - - [x] \"GET / HTTP/1.1\" 200 1\n", i % 7, (i * 7) % 250, i % 50000 % 250 }' > "$tmp/big.log"
        top_ips "$tmp/big.log" 3 > "$tmp/top3"
        expect "$(wc -l < "$tmp/top3")" "3"
        echo "PASS: top_ips"; cat "$tmp/top3"
        ''',
        "Fluency with the `sort | uniq -c | sort -rn` idiom, correct sort keys and tie-breaking, and awareness of the subtle `head` + `pipefail` SIGPIPE issue. Strong candidates mention the single-pass awk alternative (`awk '{ c[$1]++ } END { for (ip in c) print c[ip], ip }'`) and its memory trade-off.",
        "- How would you count only requests from the last hour?\n"
        "- The log is rotated and compressed (`access.log.1.gz`, `access.log.2.gz`...). How do you include those? (`zcat -f access.log*`)\n"
        "- How would you do this across 20 servers? (Run it over SSH in parallel, or ship logs to a central system.)\n"
        "- When is the single-pass awk counter better than sort, and when is it worse?",
        examples=r"""
        $ top_ips access.log 3
        3 10.0.0.1
        2 10.0.0.2
        1 10.0.0.3
        """,
    ),
    build(
        "linux-status-report", "HTTP Status Classes and Error Rate", "Easy", TEXT,
        ["awk", "Reporting"], ["linux-grep-sed-awk"],
        "From an access log in the common format (field 9 is the HTTP status), write `status_report LOG` that prints how many requests fell into each status class (2xx, 3xx, 4xx, 5xx) with their percentage of the total, sorted by class, followed by the server error rate (5xx) as `error_rate N.N%`. Skip malformed lines whose status isn't a three-digit code, and report how many were skipped. For an empty log, print `no requests`.",
        [
            "awk can do everything in one pass: count per class in an associative array and total in a variable.",
            "`substr($9, 1, 1) \"xx\"` turns 404 into 4xx.",
            "Validate the field with a regular expression before counting it.",
        ],
        "One awk pass: for each line, check that field 9 matches `^[1-5][0-9][0-9]$`, otherwise count it as skipped. Valid lines increment `total` and `count[class]`. In the `END` block, print each class with its percentage and the 5xx rate, plus the skipped count. Pipe through `sort`, and the classes come out in order, with `error_rate` and `skipped` after them (digits sort before letters).",
        r'''
        #!/usr/bin/env bash
        set -euo pipefail

        status_report() {              # usage: status_report LOG
          awk '
            $9 !~ /^[1-5][0-9][0-9]$/ { skipped++; next }
            { total++; count[substr($9, 1, 1) "xx"]++ }
            END {
              if (total == 0) { print "no requests"; exit }
              for (class in count) printf "%s %d %.1f%%\n", class, count[class], 100 * count[class] / total
              printf "error_rate %.1f%%\n", 100 * count["5xx"] / total
              if (skipped) printf "skipped %d\n", skipped
            }' "$1" | sort
        }

        # --- Tests ---------------------------------------------------------------
        tmp=$(mktemp -d)
        trap 'rm -rf "$tmp"' EXIT
        cat > "$tmp/access.log" <<'LOG'
        10.0.0.1 - - [10/Jan/2026:12:00:01 +0000] "GET / HTTP/1.1" 200 512
        10.0.0.2 - - [10/Jan/2026:12:00:02 +0000] "GET /old HTTP/1.1" 301 0
        10.0.0.1 - - [10/Jan/2026:12:00:03 +0000] "GET /x HTTP/1.1" 404 64
        10.0.0.3 - - [10/Jan/2026:12:00:04 +0000] "POST /pay HTTP/1.1" 502 0
        10.0.0.1 - - [10/Jan/2026:12:00:05 +0000] "GET / HTTP/1.1" 200 512
        10.0.0.2 - - [10/Jan/2026:12:00:06 +0000] "GET /api HTTP/1.1" 200 128
        10.0.0.4 - - [10/Jan/2026:12:00:07 +0000] "GET /api HTTP/1.1" 503 0
        10.0.0.5 - - [10/Jan/2026:12:00:08 +0000] "GET /api HTTP/1.1" 200 128
        garbage line without a status
        LOG
        expect() { [[ $1 == "$2" ]] || { printf 'FAIL\nexpected:\n%s\ngot:\n%s\n' "$2" "$1"; exit 1; }; }

        expect "$(status_report "$tmp/access.log")" $'2xx 4 50.0%\n3xx 1 12.5%\n4xx 1 12.5%\n5xx 2 25.0%\nerror_rate 25.0%\nskipped 1'
        grep ' 200 ' "$tmp/access.log" > "$tmp/ok.log"
        expect "$(status_report "$tmp/ok.log")" $'2xx 4 100.0%\nerror_rate 0.0%'
        : > "$tmp/empty.log"
        expect "$(status_report "$tmp/empty.log")" "no requests"
        echo "PASS: status_report"; status_report "$tmp/access.log"
        ''',
        "A single awk pass instead of several greps, input validation, correct percentages, and handling of the empty and all-success edge cases. Mentioning that you'd alert on the error rate (cron plus a threshold, or better, metrics in Prometheus) shows operational thinking.",
        "- How would you compute the error rate per minute and alert when it exceeds 5%?\n"
        "- Logs are in JSON instead. How does the solution change? (`jq` or Python.)\n"
        "- Should 499 (client closed the request) count as an error? What about 429?\n"
        "- How would you exclude health-check requests from the statistics?",
    ),
    build(
        "linux-find-cleanup", "Find Large, Old Files Safely", "Easy", FILES,
        ["find", "Null-safe"], ["linux-files", "linux-pipes", "linux-disks"],
        "Write `cleanup DIR DAYS SIZE_MB [--delete]` that lists every file under DIR larger than SIZE_MB mebibytes and last modified more than DAYS days ago, largest first, as `human-size<TAB>path`. Never descend into `.git` directories. Only delete the files when `--delete` is given. File names may contain spaces, or even newlines.",
        [
            "`find` already has tests for size (`-size +NM`) and age (`-mtime +N`).",
            "Use `-prune` to skip `.git` directories entirely.",
            "Print null-terminated records (`-printf '%s\\t%p\\0'`), sort with `sort -z`, and read with `read -d ''`.",
        ],
        "Let find do the filtering: `-type d -name .git -prune -o -type f -size +NM -mtime +N -printf ...`. The prune expression stops find from entering .git, and the `-o` continues with the real tests. Print `size<TAB>path` terminated by a NUL byte, so any file name survives; `sort -z -rn` orders by size; and a `while IFS=$'\\t' read -r -d ''` loop prints a human-readable size with `numfmt` and deletes only when asked. Listing by default and deleting behind a flag is the safe pattern for destructive scripts.",
        r'''
        #!/usr/bin/env bash
        set -euo pipefail

        cleanup() {                    # usage: cleanup DIR DAYS SIZE_MB [--delete]
          local dir=$1 days=$2 size_mb=$3 mode=${4:-} bytes path
          while IFS=$'\t' read -r -d '' bytes path; do
            printf '%s\t%s\n' "$(numfmt --to=iec "$bytes")" "$path"
            if [[ $mode == --delete ]]; then rm -- "$path"; fi
          done < <(find "$dir" -type d -name .git -prune -o \
                        -type f -size +"${size_mb}M" -mtime +"$days" -printf '%s\t%p\0' | sort -z -rn)
        }

        # --- Tests ---------------------------------------------------------------
        tmp=$(mktemp -d)
        trap 'rm -rf "$tmp"' EXIT
        mkdir -p "$tmp/logs" "$tmp/repo/.git/objects"
        head -c 3M /dev/zero > "$tmp/logs/old big.log"                 # old and big: a match (with a space)
        head -c 5M /dev/zero > "$tmp/logs/older"$'\n'"bigger.log"      # a newline in the name: a match
        head -c 3M /dev/zero > "$tmp/logs/new big.log"                 # big but new
        head -c 512K /dev/zero > "$tmp/logs/old small.log"             # old but small
        head -c 4M /dev/zero > "$tmp/repo/.git/objects/pack"           # old and big, but inside .git
        touch -d '40 days ago' "$tmp/logs/old big.log" "$tmp/logs/older"$'\n'"bigger.log" \
                               "$tmp/logs/old small.log" "$tmp/repo/.git/objects/pack"

        listing=$(cleanup "$tmp" 30 1)
        [[ $(grep -c . <<< "$listing") -eq 3 ]] || { echo "FAIL: expected 3 lines (one name spans two):"; echo "$listing"; exit 1; }
        [[ $listing == 5.0M* ]] || { echo "FAIL: largest first"; exit 1; }
        [[ $listing != *pack* && $listing != *"new big"* && $listing != *small* ]] || { echo "FAIL: wrong files"; exit 1; }
        [[ -f "$tmp/logs/old big.log" ]] || { echo "FAIL: deleted without --delete"; exit 1; }

        cleanup "$tmp" 30 1 --delete > /dev/null
        remaining=$(find "$tmp" -type f -printf '%f\n' | sort | tr '\n' '|')
        [[ $remaining == "new big.log|old small.log|pack|" ]] || { echo "FAIL: remaining $remaining"; exit 1; }
        echo "PASS: cleanup"; echo "$listing"
        ''',
        "Knowing find's tests and `-prune`, null-safe handling of arbitrary file names, and a dry-run-by-default design for destructive operations. Bonus points for knowing find's size rounding (`-size -1M` matches only empty files, because sizes round up to whole units).",
        "- Why might `-size -1M` surprise you? What would you use instead? (`-size -1024k`)\n"
        "- How would you move the files to cheaper storage (for example S3) instead of deleting them?\n"
        "- How would you run this from cron safely, and log what it deleted?\n"
        "- What's the difference between `-mtime`, `-ctime` and `-atime`, and why is atime often unreliable?",
    ),
    build(
        "linux-replace-config", "Replace a Hostname Across Config Files", "Medium", FILES,
        ["grep", "sed", "Escaping"], ["linux-grep-sed-awk", "linux-pipes"],
        "A database host is moving from `db-old.internal` to `db.internal`. Write `replace_host DIR OLD NEW` that replaces OLD with NEW in every `*.conf` and `*.env` file under DIR, recursively:\n\n"
        "- Only touch files that actually contain OLD, keeping a `.bak` copy of each changed file.\n"
        "- Match OLD literally: the dot must not match any character (`db-oldXinternal` stays as it is).\n"
        "- NEW may contain characters that are special in sed replacements, such as `&` or `/`.\n"
        "- Print `updated: <file>` for each changed file. File names may contain spaces.",
        [
            "`grep -rlZF --include=...` lists files containing a fixed string, null-separated.",
            "Escape regex metacharacters in OLD (`. * [ ] ^ $ \\ /`) before using it in a sed pattern.",
            "In the replacement, `&` means \"the whole match\", so escape `&`, `/` and `\\` in NEW.",
        ],
        "First select files: `grep -rlZF` does a fixed-string, recursive search restricted with `--include`, and prints matching names separated by NUL bytes, so only files that need changes are edited and any name is safe. Then build a safe sed expression: escape every regex metacharacter in OLD, and escape `&`, `/` and `\\` in NEW, because sed would otherwise treat them as syntax. Finally `sed -i.bak` edits each file in place, keeping a backup for review or rollback.",
        r'''
        #!/usr/bin/env bash
        set -euo pipefail

        replace_host() {               # usage: replace_host DIR OLD NEW
          local dir=$1 old=$2 new=$3 pattern replacement file
          pattern=$(printf '%s' "$old" | sed 's/[][\.*^$/]/\\&/g')        # match OLD literally
          replacement=$(printf '%s' "$new" | sed 's/[\&/]/\\&/g')         # & and / are special in replacements
          while IFS= read -r -d '' file; do
            sed -i.bak "s/$pattern/$replacement/g" "$file"
            echo "updated: $file"
          done < <(grep -rlZF --include='*.conf' --include='*.env' -- "$old" "$dir" || true)
        }

        # --- Tests ---------------------------------------------------------------
        tmp=$(mktemp -d)
        trap 'rm -rf "$tmp"' EXIT
        mkdir -p "$tmp/app/config" "$tmp/worker"
        printf 'DB_HOST=db-old.internal\nREPLICA=db-old.internal:5433\n' > "$tmp/app/.env"
        printf 'upstream db { server db-old.internal:5432; }\n' > "$tmp/app/config/my proxy.conf"
        printf 'host=db-oldXinternal\n' > "$tmp/worker/worker.conf"              # the dot must not match X
        printf 'host=db-old.internal\n' > "$tmp/worker/notes.txt"                # not a .conf or .env file
        printf 'cache=redis.internal\n' > "$tmp/worker/cache.conf"

        output=$(replace_host "$tmp" db-old.internal db.internal)
        [[ $(grep -c '^updated:' <<< "$output") -eq 2 ]] || { echo "FAIL: $output"; exit 1; }
        grep -q 'DB_HOST=db.internal' "$tmp/app/.env" && grep -q 'REPLICA=db.internal:5433' "$tmp/app/.env"
        grep -q 'server db.internal:5432' "$tmp/app/config/my proxy.conf"
        grep -q 'db-oldXinternal' "$tmp/worker/worker.conf"                       # untouched
        grep -q 'db-old.internal' "$tmp/worker/notes.txt"                         # untouched
        [[ -f "$tmp/app/.env.bak" && ! -e "$tmp/worker/cache.conf.bak" ]] || { echo "FAIL: backups"; exit 1; }

        replace_host "$tmp" db.internal 'db.internal/primary&ro' > /dev/null      # special characters in NEW
        grep -q 'DB_HOST=db.internal/primary&ro' "$tmp/app/.env" || { echo "FAIL: special characters"; exit 1; }
        echo "PASS: replace_host"; echo "$output"
        ''',
        "Selecting only the files that need changes, null-safe names, and, the real test, correct escaping on both sides of the sed expression. Mentioning backups, dry runs (`grep -rn` first) and committing configs to Git (so `git diff` reviews the change) shows production discipline.",
        "- How would you match whole hostnames only, so `mydb-old.internal` isn't changed? (Boundaries such as `\\b`, or anchoring on delimiters.)\n"
        "- How would you preview every change before applying it?\n"
        "- How would you roll back using the `.bak` files?\n"
        "- When would you template configs (Ansible, envsubst) instead of editing them with sed?",
    ),
    build(
        "linux-slow-endpoints", "Find the Slowest Endpoints", "Medium", TEXT,
        ["awk", "Aggregation"], ["linux-grep-sed-awk", "linux-troubleshooting"],
        "An application logs one line per request: `2026-01-10T12:00:01Z GET /api/orders?page=2 200 0.231`, giving the timestamp, method, path, status and duration in seconds. Write `slow_endpoints LOG [N]` that prints the N endpoints (default 5) with the highest **average** latency, as `path count avg_ms max_ms`, ignoring query strings (so `/api/orders?page=2` counts as `/api/orders`), breaking ties by path, and skipping malformed lines.",
        [
            "Strip the query string with `sub(/\\?.*/, \"\", path)` in awk.",
            "Keep count, total and max per path in associative arrays; compute averages in `END`.",
            "Sort numerically on the average column, then by path.",
        ],
        "A single awk pass aggregates per path: validate the line (at least five fields, numeric duration), strip the query string, then update `count`, `total` and `max`. The `END` block prints each path with the count, the average and the maximum in milliseconds. Sorting with `-k3,3nr -k1,1` orders by average, then path, and `awk 'NR <= n'` keeps the top N without SIGPIPE problems. Averages hide outliers, which is why the maximum is reported too.",
        r'''
        #!/usr/bin/env bash
        set -euo pipefail

        slow_endpoints() {             # usage: slow_endpoints LOG [N]
          awk '
            NF >= 5 && $5 ~ /^[0-9]+(\.[0-9]+)?$/ {
              path = $3; sub(/\?.*/, "", path)
              count[path]++; total[path] += $5
              if ($5 > max[path]) max[path] = $5
            }
            END { for (p in count) printf "%s %d %.0f %.0f\n", p, count[p], 1000 * total[p] / count[p], 1000 * max[p] }
          ' "$1" | sort -k3,3nr -k1,1 | awk -v n="${2:-5}" 'NR <= n'
        }

        # --- Tests ---------------------------------------------------------------
        tmp=$(mktemp -d)
        trap 'rm -rf "$tmp"' EXIT
        cat > "$tmp/app.log" <<'LOG'
        2026-01-10T12:00:01Z GET /api/orders?page=1 200 0.120
        2026-01-10T12:00:02Z GET /api/orders?page=2 200 0.280
        2026-01-10T12:00:03Z POST /api/checkout 201 0.950
        2026-01-10T12:00:04Z GET /api/products 200 0.040
        2026-01-10T12:00:05Z POST /api/checkout 500 1.450
        2026-01-10T12:00:06Z GET /api/products 200 0.060
        2026-01-10T12:00:07Z GET /health 200 0.002
        2026-01-10T12:00:08Z GET /api/search?q=pen 200 0.200
        broken line
        2026-01-10T12:00:09Z GET /api/orders 200 abc
        LOG
        expect() { [[ $1 == "$2" ]] || { printf 'FAIL\nexpected:\n%s\ngot:\n%s\n' "$2" "$1"; exit 1; }; }

        expect "$(slow_endpoints "$tmp/app.log" 3)" $'/api/checkout 2 1200 1450\n/api/orders 2 200 280\n/api/search 1 200 200'
        expect "$(slow_endpoints "$tmp/app.log" | wc -l)" "5"
        echo "PASS: slow_endpoints"; slow_endpoints "$tmp/app.log"
        ''',
        "Clean aggregation in one pass, normalising paths (query strings, and ideally IDs such as `/orders/123`), validation of numeric fields, and deterministic sorting. Strong candidates point out that averages hide tail latency and suggest percentiles (p95, p99), which need the individual values, or better, metrics with histograms.",
        "- How would you compute p95 latency per endpoint? (Collect values per path and sort them, or use `datamash`, or Python.)\n"
        "- How would you normalise `/api/orders/123` and `/api/orders/456` into one endpoint?\n"
        "- How would you restrict the report to the last 15 minutes?\n"
        "- Why are application metrics (Prometheus histograms) better than parsing logs for this in production?",
    ),
    build(
        "linux-free-port", "Free a Port That's Already in Use", "Medium", PROCESSES,
        ["ss", "Signals"], ["linux-processes", "linux-networking"],
        "Starting your server fails with \"Address already in use\". Write `free_port PORT [TIMEOUT]` that:\n\n"
        "1. Finds the PIDs listening on the TCP port (with `ss`).\n"
        "2. Prints `port N is free` and succeeds if there are none.\n"
        "3. Otherwise sends SIGTERM and waits up to TIMEOUT seconds (default 5) for the port to be released.\n"
        "4. If something is still listening, sends SIGKILL, and succeeds only if the port is then free.\n\n"
        "Test it against a cooperative server and one that ignores SIGTERM.",
        [
            "`ss -Hltnp \"sport = :$port\"` prints listeners without a header; the PID appears as `pid=1234`.",
            "`grep -o 'pid=[0-9]*'` extracts PIDs; `sort -u` removes duplicates (several workers can share one socket).",
            "Poll the port rather than individual PIDs: what matters is whether the port is free.",
        ],
        "Ask the kernel who owns the socket: `ss -Hltnp` with a filter prints each listener and its process as `users:((\"python3\",pid=123,fd=3))`, and grep extracts the PIDs. Send SIGTERM first so the server can close connections and clean up, then poll every 100 ms until the port is free or the timeout passes. Escalate to SIGKILL only for processes still listening, and report success based on the port itself. Without root, `ss` only shows your own processes, so production use usually needs sudo.",
        r'''
        #!/usr/bin/env bash
        set -euo pipefail

        port_pids() {                  # PIDs listening on TCP port $1 (sudo to see other users' processes)
          ss -Hltnp "sport = :$1" | grep -o 'pid=[0-9]*' | cut -d= -f2 | sort -u || true
        }

        free_port() {                  # usage: free_port PORT [TIMEOUT_SECONDS]
          local port=$1 timeout=${2:-5} i
          local -a pids
          mapfile -t pids < <(port_pids "$port")
          if (( ${#pids[@]} == 0 )); then echo "port $port is free"; return 0; fi
          echo "port $port is used by PID ${pids[*]}: sending SIGTERM"
          kill -TERM "${pids[@]}" 2>/dev/null || true
          for ((i = 0; i < timeout * 10; i++)); do
            if [[ -z $(port_pids "$port") ]]; then echo "port $port freed"; return 0; fi
            sleep 0.1
          done
          mapfile -t pids < <(port_pids "$port")
          echo "still listening after ${timeout}s: sending SIGKILL to ${pids[*]}"
          kill -KILL "${pids[@]}" 2>/dev/null || true
          sleep 0.3
          [[ -z $(port_pids "$port") ]]
        }

        # --- Tests ---------------------------------------------------------------
        wait_for_listener() { for _ in $(seq 50); do [[ -n $(port_pids "$1") ]] && return 0; sleep 0.1; done; return 1; }

        python3 -m http.server 8791 --bind 127.0.0.1 > /dev/null 2>&1 &     # a server that stops on SIGTERM
        wait_for_listener 8791
        free_port 8791 3
        [[ -z $(port_pids 8791) ]] || { echo "FAIL: 8791 still busy"; exit 1; }

        python3 -c '
        import signal, socket
        signal.signal(signal.SIGTERM, signal.SIG_IGN)                       # a server that ignores SIGTERM
        s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind(("127.0.0.1", 8792)); s.listen(); signal.pause()' &
        wait_for_listener 8792
        free_port 8792 1
        [[ -z $(port_pids 8792) ]] || { echo "FAIL: 8792 still busy"; exit 1; }

        free_port 8793
        wait 2>/dev/null || true
        echo "PASS: free_port"
        ''',
        "Using the right tool to map ports to processes (`ss`, `lsof` or `fuser`), graceful shutdown before SIGKILL, polling with a timeout, and handling several PIDs on one port. Candidates should mention permissions (sudo) and that for a systemd-managed service, `systemctl stop` is the right way, or systemd will just restart it.",
        "- The port belongs to a systemd service. Why would killing the PID not help for long?\n"
        "- How would you find the port's owner without ss? (`lsof -i :PORT`, `fuser PORT/tcp`, or /proc/net/tcp with the socket inode.)\n"
        "- What is SO_REUSEADDR, and why can a port stay busy for a while in TIME_WAIT?\n"
        "- How would you do this for a Docker container publishing the port?",
    ),
    build(
        "linux-disk-report", "Diagnose a Full Disk", "Medium", FILES,
        ["du", "find", "/proc"], ["linux-disks", "linux-troubleshooting"],
        "An alert says the disk is nearly full. Write `disk_report DIR` that prints three sections:\n\n"
        "1. `== biggest directories`: the three largest immediate subdirectories of DIR, staying on one file system.\n"
        "2. `== largest files`: the three largest files under DIR.\n"
        "3. `== deleted but open`: files under DIR that were deleted but are still held open by a process, with the PID, the command and the size. This explains why `df` and `du` disagree.\n\n"
        "Sizes are in MB with one decimal place. Paths may contain spaces.",
        [
            "`du -x -B1 --max-depth=1 DIR` gives byte sizes of subdirectories; the first line after sorting is DIR itself.",
            "`find DIR -xdev -type f -printf '%s\\t%p\\n'` lists sizes and paths; use tabs as the separator so spaces survive.",
            "Each `/proc/PID/fd/N` is a symlink; for deleted files its target ends with ` (deleted)`, and `stat -L` gives the size.",
        ],
        "Each section is a small pipeline. du with `-x` (one file system), `-B1` (bytes) and `--max-depth=1`, sorted numerically, minus its first line (DIR itself), gives the biggest directories. find with `-xdev` and `-printf`, sorted, gives the largest files; separating size and path with a tab keeps paths with spaces intact. For deleted-but-open files, walk `/proc/[0-9]*/fd/*`: `readlink` shows the target, and those ending in ` (deleted)` under DIR still occupy space; `stat -L` follows the link to measure the size, and `/proc/PID/comm` names the process. `lsof +L1` gives the same answer when it's installed.",
        r'''
        #!/usr/bin/env bash
        set -euo pipefail

        to_mb() { awk -F'\t' '{ printf "%8.1f MB  %s\n", $1 / 1048576, $2 }'; }

        disk_report() {                # usage: disk_report DIR
          local dir=${1%/} fd target pid
          echo "== biggest directories"
          du -x -B1 --max-depth=1 "$dir" 2>/dev/null | sort -rn | awk 'NR > 1 && NR <= 4' | to_mb
          echo "== largest files"
          find "$dir" -xdev -type f -printf '%s\t%p\n' 2>/dev/null | sort -rn | awk 'NR <= 3' | to_mb
          echo "== deleted but open"
          for fd in /proc/[0-9]*/fd/*; do
            target=$(readlink "$fd" 2>/dev/null) || continue
            [[ $target == "$dir"/*" (deleted)" ]] || continue
            pid=${fd#/proc/}; pid=${pid%%/*}
            printf '%s\t%s (PID %s, %s)\n' "$(stat -Lc %s "$fd")" "${target% (deleted)}" "$pid" "$(cat "/proc/$pid/comm")"
          done | sort -rn | to_mb
        }

        # --- Tests ---------------------------------------------------------------
        tmp=$(mktemp -d)
        mkdir -p "$tmp/uploads" "$tmp/app logs" "$tmp/cache"
        head -c 6M /dev/zero > "$tmp/uploads/video.mp4"
        head -c 2M /dev/zero > "$tmp/uploads/photo.jpg"
        head -c 3M /dev/zero > "$tmp/app logs/app.log"
        head -c 1M /dev/zero > "$tmp/cache/blob"
        bash -c 'exec 3> "$1"; head -c 4M /dev/zero >&3; sleep 30' _ "$tmp/app logs/huge.log" &
        holder=$!
        trap 'kill "$holder" 2>/dev/null || true; rm -rf "$tmp"' EXIT
        sleep 0.5
        rm "$tmp/app logs/huge.log"                                    # deleted, but still open

        report=$(disk_report "$tmp")
        echo "$report"
        [[ $(sed -n '2p' <<< "$report") == *"8.0 MB  $tmp/uploads" ]] || { echo "FAIL: biggest directory"; exit 1; }
        [[ $(sed -n '6p' <<< "$report") == *"6.0 MB  $tmp/uploads/video.mp4" ]] || { echo "FAIL: largest file"; exit 1; }
        grep -q "4.0 MB  $tmp/app logs/huge.log (PID $holder" <<< "$report" || { echo "FAIL: deleted file"; exit 1; }
        echo "PASS: disk_report"
        ''',
        "A methodical approach (directories, then files, then the df/du discrepancy), staying on one file system (`-x`, `-xdev`), robust path handling, and knowing about deleted-but-open files and how to release them (restart, reload, or truncate through `/proc/PID/fd/N`). Mentioning inodes (`df -i`) and log rotation as prevention completes the answer.",
        "- `df -h` shows free space but writes fail. What do you check? (`df -i` for inodes.)\n"
        "- How do you free the space held by a deleted log without restarting the app?\n"
        "- How would you prevent this class of problem? (logrotate, journald limits, alerts at 80%.)\n"
        "- Why does `du` on a directory sometimes take minutes, and how do you speed up the investigation?",
    ),
    build(
        "linux-error-spikes", "Detect Error Spikes per Minute", "Medium", TEXT,
        ["awk", "Monitoring"], ["linux-grep-sed-awk", "linux-bash-robust"],
        "Application logs look like `2026-01-10T12:00:05Z ERROR payment timeout` (ISO timestamp, level, message). Write `error_spikes LOG THRESHOLD [SINCE]` that prints each minute (`YYYY-MM-DDTHH:MM`) with at least THRESHOLD `ERROR` lines, as `minute count` in time order, optionally only for minutes at or after SINCE (in the same format). It must **exit with status 1 when any minute reaches the threshold**, so cron or a monitor can alert, and 0 otherwise.",
        [
            "The first 16 characters of an ISO timestamp are the minute: `substr($1, 1, 16)`.",
            "ISO timestamps in the same format and time zone sort, and compare, as plain strings.",
            "Capture the output first, then decide the exit status from whether it's empty.",
        ],
        "awk counts ERROR lines per minute using the first 16 characters of the timestamp, skipping minutes before SINCE with a plain string comparison (valid because ISO timestamps in one time zone sort lexically). The `END` block prints the minutes at or over the threshold, and `sort` puts them in time order. The function captures that output: if it's empty, return 0; otherwise print it and return 1. Keeping the alert decision separate from the counting makes the function easy to use from cron (`error_spikes app.log 50 || send_alert`).",
        r'''
        #!/usr/bin/env bash
        set -euo pipefail

        error_spikes() {               # usage: error_spikes LOG THRESHOLD [SINCE]
          local log=$1 threshold=$2 since=${3:-} spikes
          spikes=$(awk -v t="$threshold" -v since="$since" '
                     $2 == "ERROR" { minute = substr($1, 1, 16); if (minute >= since) count[minute]++ }
                     END { for (m in count) if (count[m] >= t) print m, count[m] }' "$log" | sort)
          [[ -z $spikes ]] && return 0
          echo "$spikes"
          return 1
        }

        # --- Tests ---------------------------------------------------------------
        tmp=$(mktemp -d)
        trap 'rm -rf "$tmp"' EXIT
        {
          for s in 01 05 09; do echo "2026-01-10T12:00:${s}Z ERROR db timeout"; done
          echo "2026-01-10T12:00:30Z INFO  order paid"
          echo "2026-01-10T12:01:10Z ERROR payment declined"
          for s in 02 03 04 05; do echo "2026-01-10T12:02:${s}Z ERROR upstream 502"; done
          echo "2026-01-10T12:02:59Z WARN  slow query"
        } > "$tmp/app.log"
        expect() { [[ $1 == "$2" ]] || { printf 'FAIL\nexpected:\n%s\ngot:\n%s\n' "$2" "$1"; exit 1; }; }

        status=0; out=$(error_spikes "$tmp/app.log" 3) || status=$?
        expect "$out" $'2026-01-10T12:00 3\n2026-01-10T12:02 4'
        expect "$status" "1"

        status=0; out=$(error_spikes "$tmp/app.log" 3 2026-01-10T12:01) || status=$?
        expect "$out" "2026-01-10T12:02 4"
        expect "$status" "1"

        status=0; out=$(error_spikes "$tmp/app.log" 5) || status=$?
        expect "$out" ""
        expect "$status" "0"
        echo "PASS: error_spikes"
        # In cron, every 5 minutes:  error_spikes /var/log/app.log 50 "$(date -u -d '-5 min' +%FT%H:%M)" || notify
        ''',
        "Correct time bucketing with string operations, using lexical ordering of ISO timestamps, a meaningful exit status for automation, and careful handling of `set -e` when a function returns non-zero on purpose (`|| status=$?`). Strong candidates note time-zone pitfalls, log rotation, and that real alerting belongs in a monitoring system.",
        "- How would you compute SINCE as \"5 minutes ago\" in the same format? (`date -u -d '-5 min' +%FT%H:%M`.)\n"
        "- Logs use local time and change with daylight saving time. What breaks?\n"
        "- How would you avoid re-alerting every 5 minutes for the same incident?\n"
        "- How would you count errors per minute per error message?",
    ),
    build(
        "linux-health-check", "Self-Healing Health Check Script", "Hard", SCRIPTING,
        ["curl", "flock", "Retries"], ["linux-bash-robust", "linux-systemd", "linux-networking"],
        "Write `health_check URL RESTART_COMMAND...` for cron to run every minute:\n\n"
        "- Check the URL with curl (3-second timeout). A 2xx or 3xx status is healthy.\n"
        "- Retry up to `ATTEMPTS` times (default 3), with exponential backoff starting at `RETRY_DELAY` seconds (default 1).\n"
        "- If it's still unhealthy, run the restart command, wait `SETTLE_SECONDS`, and check again.\n"
        "- Exit 0 if healthy or recovered, 1 if still unhealthy after the restart, and 2 if the restart command itself failed.\n"
        "- Log every step with a UTC timestamp, and never run two checks at once (use a lock).",
        [
            "`curl -s -o /dev/null -w '%{http_code}'` prints just the status (000 on connection failure).",
            "Take the lock with `exec 8> lockfile; flock -n 8` and the kernel releases it when the script ends.",
            "Pass the restart command as separate arguments and run it with `\"$@\"`, never through `eval`.",
        ],
        "Split it into small functions. `check_url` makes up to N attempts, sleeping with doubling delays between them, and treats any 2xx or 3xx status as healthy; curl's `000` covers refused connections and timeouts. `health_check` takes a non-blocking `flock`, so a slow run can't overlap the next cron run, then checks, restarts and re-checks, mapping each outcome to a distinct exit code that monitoring can act on. One subtle trap: child processes inherit open file descriptors, including the lock. If the restart command starts a long-running server directly, that server would hold the lock for ever and block every later check, so the restart runs with the lock's descriptor closed (`8>&-`). The restart command arrives as an argument list and runs with `\"$@\"`, which avoids quoting bugs and injection, and lets tests substitute a fake restart.",
        r'''
        #!/usr/bin/env bash
        set -euo pipefail

        log() { printf '%s %s\n' "$(date -u +%FT%TZ)" "$*"; }

        check_url() {                  # usage: check_url URL ATTEMPTS
          local url=$1 attempts=$2 delay=${RETRY_DELAY:-1} i status
          for ((i = 1; i <= attempts; i++)); do
            status=$(curl -s -o /dev/null -w '%{http_code}' --max-time 3 "$url" || true)
            if [[ $status =~ ^[23][0-9][0-9]$ ]]; then
              log "healthy: $url returned $status"
              return 0
            fi
            log "attempt $i/$attempts: $url returned ${status:-nothing}"
            if (( i < attempts )); then
              sleep "$delay"
              delay=$((delay * 2))
            fi
          done
          return 1
        }

        health_check() {               # usage: health_check URL RESTART_COMMAND...
          local url=$1 attempts=${ATTEMPTS:-3}
          shift
          exec 8> "${LOCK_FILE:-/tmp/health-check.lock}"
          if ! flock -n 8; then log "another check is still running"; return 0; fi
          check_url "$url" "$attempts" && return 0
          log "unhealthy: restarting with: $*"
          if ! "$@" 8>&-; then log "the restart command failed"; return 2; fi   # 8>&-: don't pass the lock on
          sleep "${SETTLE_SECONDS:-2}"
          if check_url "$url" "$attempts"; then log "recovered after restart"; return 0; fi
          log "still unhealthy after restart: alert a human"
          return 1
        }

        # --- Tests ---------------------------------------------------------------
        tmp=$(mktemp -d)
        cd "$tmp" && echo '{"status": "ok"}' > health.json
        export LOCK_FILE="$tmp/lock" ATTEMPTS=2 SETTLE_SECONDS=1
        start_server() { python3 -m http.server "$1" --bind 127.0.0.1 > /dev/null 2>&1 & echo $! >> "$tmp/pids"; sleep 0.7; }
        trap 'xargs -r kill < "$tmp/pids" 2>/dev/null || true; rm -rf "$tmp"' EXIT
        touch "$tmp/pids"
        run() { local status=0; "$@" > "$tmp/out" 2>&1 || status=$?; cat "$tmp/out"; echo "-> exit $status"; return 0; }

        start_server 8781
        result=$(run health_check http://127.0.0.1:8781/health.json false)            # healthy: no restart
        [[ $result == *"-> exit 0" && $result != *restarting* ]] || { echo "FAIL healthy: $result"; exit 1; }

        result=$(run health_check http://127.0.0.1:8782/health.json start_server 8782) # down, restart fixes it
        [[ $result == *"recovered after restart"*"-> exit 0" ]] || { echo "FAIL recovery: $result"; exit 1; }

        result=$(run health_check http://127.0.0.1:8783/health.json true)              # the restart doesn't help
        [[ $result == *"alert a human"*"-> exit 1" ]] || { echo "FAIL still down: $result"; exit 1; }

        result=$(run health_check http://127.0.0.1:8784/health.json false)             # the restart fails
        [[ $result == *"restart command failed"*"-> exit 2" ]] || { echo "FAIL restart failed: $result"; exit 1; }

        exec 9> "$LOCK_FILE"; flock -n 9                                               # simulate a running check
        result=$(run health_check http://127.0.0.1:8781/health.json false)
        [[ $result == *"still running"*"-> exit 0" ]] || { echo "FAIL lock: $result"; exit 1; }
        echo "PASS: health_check"
        # crontab:  * * * * *  /usr/local/bin/health_check.sh https://shop.example.com/api/health sudo systemctl restart shop >> /var/log/health.log 2>&1
        ''',
        "Clear structure, retries with backoff, safe command execution with `\"$@\"`, locking against overlapping cron runs (without leaking the lock to child processes), meaningful exit codes and timestamped logs. The best answers question the design: systemd's own `Restart=` and watchdog, or a load balancer's health checks, often make such scripts unnecessary, and restart loops can hide real bugs.",
        "- How would you stop the script from restarting the service in an endless loop? (Track restarts, back off, alert.)\n"
        "- What does systemd already offer (`Restart=on-failure`, `WatchdogSec=`)? When is this script still useful?\n"
        "- How would you send the alert (email, Slack webhook, PagerDuty) without blocking the check?\n"
        "- Why is `eval \"$RESTART_COMMAND\"` dangerous compared with `\"$@\"`?",
    ),
    build(
        "linux-duplicate-files", "Find Duplicate Files by Content", "Hard", FILES,
        ["sha256sum", "Null-safe", "Associative arrays"], ["linux-files", "linux-pipes", "linux-bash-basics"],
        "Write `find_duplicates DIR` that reports groups of files with identical **content** under DIR:\n\n"
        "- Print each group as `N copies of SIZE (WASTED wasted):` followed by the paths, sorted and indented, with the groups ordered by wasted space (`size × (copies - 1)`), largest first.\n"
        "- Ignore empty files. Names may contain spaces or newlines, and grouping must stay correct.\n"
        "- Be efficient: only hash files whose size matches another file's, because different sizes can't be duplicates.",
        [
            "Collect `size<TAB>path` records null-terminated with `find -printf '%s\\t%p\\0'` and read them with `read -d ''`.",
            "Count sizes in an associative array; only paths with a repeated size need hashing.",
            "`xargs -0 sha256sum -z` hashes many files at once and prints null-terminated `hash  path` records.",
        ],
        "Do it in passes. First, read every file's size and path with NUL separators (safe for any name) and count how often each size occurs; this needs no file reads at all. Second, keep only files whose size is shared, and hash just those with `sha256sum`, batched through `xargs -0`. On a typical disk this skips most of the data. Third, group the paths by hash in an associative array, skip groups of one, and compute the wasted bytes. Finally, sort the groups by waste and print them. Comparing hashes is safe in practice; a paranoid version runs `cmp` on candidates before deleting anything.",
        r'''
        #!/usr/bin/env bash
        set -euo pipefail

        find_duplicates() {            # usage: find_duplicates DIR
          local dir=$1 size path line hash wasted i
          local -a entries=() candidates=()
          local -A size_count=() group=() group_count=() group_size=()

          # 1. Sizes and paths, null-separated: safe for any file name
          while IFS=$'\t' read -r -d '' size path; do
            entries+=("$size" "$path")
            size_count[$size]=$(( ${size_count[$size]:-0} + 1 ))
          done < <(find "$dir" -type f -size +0 -printf '%s\t%p\0')

          # 2. Only files whose size is shared can be duplicates: hash just those
          for ((i = 0; i < ${#entries[@]}; i += 2)); do
            if (( size_count[${entries[i]}] > 1 )); then candidates+=("${entries[i + 1]}"); fi
          done
          (( ${#candidates[@]} > 0 )) || return 0

          # 3. Group by content hash
          while IFS= read -r -d '' line; do
            hash=${line%%  *}
            path=${line#*  }
            group[$hash]+="$path"$'\x1f'
            group_count[$hash]=$(( ${group_count[$hash]:-0} + 1 ))
            group_size[$hash]=$(stat -c %s "$path")
          done < <(printf '%s\0' "${candidates[@]}" | xargs -0 sha256sum -z)

          # 4. Report the groups, the most wasted space first
          for hash in "${!group[@]}"; do
            if (( group_count[$hash] > 1 )); then
              printf '%s\t%s\n' "$(( group_size[$hash] * (group_count[$hash] - 1) ))" "$hash"
            fi
          done | sort -k1,1nr -k2,2 | while IFS=$'\t' read -r wasted hash; do
            printf '%d copies of %s (%s wasted):\n' "${group_count[$hash]}" \
              "$(numfmt --to=iec "${group_size[$hash]}")" "$(numfmt --to=iec "$wasted")"
            printf '%s' "${group[$hash]}" | tr '\037' '\n' | sort | sed 's/^/  /'
          done
        }

        # --- Tests ---------------------------------------------------------------
        tmp=$(mktemp -d)
        trap 'rm -rf "$tmp"' EXIT
        mkdir -p "$tmp/photos/2025" "$tmp/backup"
        head -c 300000 /dev/urandom > "$tmp/photos/beach.jpg"
        cp "$tmp/photos/beach.jpg" "$tmp/photos/2025/beach copy.jpg"          # a space in the name
        cp "$tmp/photos/beach.jpg" "$tmp/backup/beach.jpg"
        echo "hello" > "$tmp/notes.txt"
        echo "hello" > "$tmp/backup/notes"$'\n'"old.txt"                      # a newline in the name
        echo "hellp" > "$tmp/other.txt"                                       # same size, different content
        : > "$tmp/empty1"; : > "$tmp/empty2"                                  # empty files are ignored

        report=$(find_duplicates "$tmp")
        echo "$report"
        [[ $(head -1 <<< "$report") == "3 copies of 293K (586K wasted):" ]] || { echo "FAIL: first group"; exit 1; }
        grep -q "^2 copies of 6 (6 wasted):$" <<< "$report" || { echo "FAIL: second group"; exit 1; }
        [[ $(grep -c "copies of" <<< "$report") -eq 2 ]] || { echo "FAIL: group count"; exit 1; }
        ! grep -q "other.txt\|empty" <<< "$report" || { echo "FAIL: false positives"; exit 1; }
        [[ -z $(find_duplicates "$tmp/photos/2025") ]] || { echo "FAIL: a single file isn't a duplicate"; exit 1; }
        echo "PASS: find_duplicates"
        ''',
        "The size-first optimisation, null-safe handling of names all the way through, batching hashes with xargs, grouping with associative arrays, and a clear report. Interviewers also listen for safety: never auto-delete without verifying (`cmp`), and consider hard links or deduplicating file systems instead of deletion.",
        "- How would you replace duplicates with hard links safely? What are the risks?\n"
        "- Hashing a 50 GB file is slow. How could you avoid it for files that differ early? (Hash the first few MB first.)\n"
        "- When would you switch to a Python script, or a tool like `fdupes` or `rdfind`?\n"
        "- How does a content-addressed store (Git objects, Docker layers) use the same idea?",
    ),
]

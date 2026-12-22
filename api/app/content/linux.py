"""Linux and the Command Line: commands, shell scripting and running servers.

Commands are for Ubuntu/Debian with GNU tools (the same on WSL, most servers and Docker images).
Interactive commands use the "shell" language label; complete scripts use "bash".
"""

from app.content._build import lesson, question, section

CONTENT = {
    "linux-basics": lesson(
        "Linux runs most servers, containers and cloud machines, so backend developers spend a lot of time in its terminal. Learn what the kernel, a distribution and the shell are, get a Linux shell on Windows with WSL, find your way around the file system, and look things up with `man` and `--help`.",
        [
            section(
                "Kernel, distributions and shells",
                "**Linux** is strictly the **kernel**: the core program that manages the CPU, memory, disks, network and processes. A **distribution** packages the kernel with the GNU tools, a package manager and defaults: Ubuntu and Debian (with `apt`), Fedora, RHEL and Rocky Linux (with `dnf`), and Alpine (with `apk`, popular in Docker images).\n\n"
                "You talk to the system through a **shell**, a program that reads your commands and runs them. Bash is the default almost everywhere; zsh and fish are popular alternatives. The **terminal** is just the window the shell runs in.",
                r'''
                cat /etc/os-release          # which distribution and version
                uname -r                     # the kernel version, e.g. 6.6.87.2-microsoft-standard-WSL2
                echo "$SHELL"                # your login shell, e.g. /bin/bash
                whoami && hostname           # the current user and the machine's name
                ''',
                "shell",
            ),
            section(
                "Get a Linux shell on Windows with WSL",
                "The **Windows Subsystem for Linux** (WSL 2) runs a real Linux kernel in a lightweight virtual machine. Install it once from PowerShell as administrator, then open Ubuntu from the Start menu or by typing `wsl`. Your Windows drives appear under `/mnt/c`, but keep projects inside the Linux file system (for example `~/projects`), where file access is much faster. VS Code's WSL extension edits those files directly.\n\n"
                "Other ways to practise are a small cloud server, a Docker container (`docker run -it ubuntu bash`), or the terminal on macOS. macOS ships BSD versions of many tools, so a few options differ.",
                r'''
                wsl --install            # once, in PowerShell as administrator: installs WSL and Ubuntu
                wsl -l -v                # list your distributions and their WSL versions
                wsl                      # open a shell in the default distribution
                wsl --shutdown           # stop every running distribution (they start again on demand)
                ''',
                "powershell",
            ),
            section(
                "The file system hierarchy",
                "Linux has a single tree that starts at `/` (\"root\"); there are no drive letters. The important directories are:\n\n"
                "- `/home/<user>`: your files; `~` is shorthand for your home directory. `/root` is the root user's home.\n"
                "- `/etc`: system-wide configuration (`/etc/nginx`, `/etc/ssh/sshd_config`, `/etc/hosts`).\n"
                "- `/var`: data that changes, especially logs in `/var/log`.\n"
                "- `/usr/bin` and `/usr/local/bin`: programs. `/opt`: add-on software. `/tmp`: temporary files, often cleared at reboot.\n"
                "- `/proc` and `/sys`: the kernel's live view of processes and hardware, presented as files. `/dev`: devices.\n\n"
                "The Unix idea that \"everything is a file\" means the same tools (`cat`, `grep`, `ls`) work on configuration, logs, devices and even running processes.",
                r'''
                ls /                                   # the top-level directories
                ls /etc | head                         # system configuration
                ls /var/log                            # logs
                grep -m1 "model name" /proc/cpuinfo    # the kernel exposes hardware details as files
                head -3 /proc/meminfo
                ''',
                "shell",
            ),
            section(
                "Help yourself: man, --help and shortcuts",
                "Every command documents itself. `man ls` opens the manual (space pages down, `/word` searches, `q` quits), and most commands print a short summary with `--help`. `type` tells you whether a name is a builtin, an alias or a program, and `which` shows where a program lives.\n\n"
                "Learn the keyboard shortcuts early: **Tab** completes names, **Ctrl+R** searches your command history, **Ctrl+C** stops the running command, **Ctrl+D** ends input or logs out, **Ctrl+L** clears the screen, and `!!` repeats the last command (as in `sudo !!`).",
                r'''
                man ls                       # the manual page
                ls --help | head -20         # a quick summary of the options
                type cd ls                   # cd is a shell builtin; ls is /usr/bin/ls
                which python3                # where a program lives
                history | tail -5            # your recent commands
                ''',
                "shell",
            ),
        ],
        [
            "Linux is the kernel; a distribution (Ubuntu, Fedora, Alpine) adds tools, a package manager and defaults.",
            "The shell (usually Bash) runs your commands; the terminal is only the window.",
            "On Windows, WSL 2 gives you a real Linux; keep projects in the Linux file system for speed.",
            "Configuration lives in `/etc`, logs in `/var/log`, programs in `/usr/bin`, and process information in `/proc`.",
            "Use `man`, `--help`, `type`, Tab completion and Ctrl+R before searching the web.",
        ],
        r'''
        #!/usr/bin/env bash
        # sysinfo.sh - print a short summary of this Linux system.   Run: bash sysinfo.sh
        echo "Distribution: $(. /etc/os-release && echo "$PRETTY_NAME")"
        echo "Kernel:       $(uname -r)"
        echo "User:         $(whoami) (shell: $SHELL, home: $HOME)"
        echo "Host:         $(hostname)"
        echo "Uptime:       $(uptime -p)"
        echo "CPUs:         $(nproc)"
        echo "Memory:       $(free -h | awk '/^Mem:/ { print $3 " used of " $2 }')"
        echo "Disk (/):     $(df -h / | awk 'NR == 2 { print $3 " used of " $2 " (" $5 ")" }')"
        echo
        echo "Configuration directories in /etc (first 5):"
        find /etc -mindepth 1 -maxdepth 1 -type d | sort | head -5
        echo
        echo "Largest .log files in /var/log (the ones you can read):"
        find /var/log -type f -name "*.log" -readable -printf '%s\t%p\n' 2>/dev/null | sort -rn | head -3 |
          awk -F'\t' '{ printf "  %8.1f KB  %s\n", $1 / 1024, $2 }'
        ''',
        [
            question("Which statement about Linux distributions is correct?",
                     ["Each distribution has its own incompatible kernel language", "A distribution bundles the Linux kernel with tools, a package manager and defaults",
                      "Ubuntu and Alpine use the same package manager", "A distribution is another name for a shell"], 1,
                     "Ubuntu (apt), Fedora (dnf) and Alpine (apk) all use the Linux kernel but package it differently."),
            question("Where would you look for a web server's configuration on a typical Linux system?",
                     ["/home", "/etc", "/tmp", "/proc"], 1,
                     "System-wide configuration lives under /etc, for example /etc/nginx/nginx.conf."),
            question("You work in WSL. Where should your project files live for the best performance?",
                     ["/mnt/c/Users/you/projects", "Inside the Linux file system, such as ~/projects", "/proc/projects", "It makes no difference"], 1,
                     "Files under /mnt/c cross the Windows-Linux boundary on every access, which is much slower."),
        ],
        solution_language="bash",
    ),
    "linux-files": lesson(
        "Moving around and managing files is most of everyday terminal work. Navigate with absolute and relative paths, create, copy, move and delete files safely, understand hard and symbolic links, and find files by name, size and age with `find`.",
        [
            section(
                "Move around: pwd, ls and cd",
                "An **absolute path** starts at `/` (`/var/log/nginx`); a **relative path** starts where you are (`logs/app.log`). `.` is the current directory, `..` its parent and `~` your home. Files whose names start with a dot are hidden; `ls -a` shows them.",
                r'''
                pwd                      # where am I? e.g. /home/asha
                ls -lah                  # long listing, all files (including hidden ones), human-readable sizes
                ls -lt | head            # newest first
                cd /var/log              # absolute path
                cd ../..                 # relative: up two levels
                cd ~/projects            # your home directory's projects folder
                cd -                     # back to the previous directory
                ''',
                "shell",
            ),
            section(
                "Create, copy, move and delete",
                "`mkdir -p` creates nested directories (and doesn't complain if they exist). `cp -r` copies directories; `cp -a` also keeps permissions and timestamps. `mv` both moves and renames. `rm` deletes immediately: there is **no recycle bin**, so double-check wildcards before pressing Enter (`ls` the pattern first).\n\n"
                "The shell expands **wildcards** before the command runs: `*` matches anything, `?` one character, `[ab]` one of a set. **Brace expansion** generates words: `{src,tests}`. Quote names that contain spaces.",
                r'''
                mkdir -p shop/{src,tests,docs}              # brace expansion: three directories
                touch shop/src/{app,models}.py shop/README.md
                cp shop/README.md shop/docs/                # copy a file into a directory
                cp -a shop shop-backup                      # copy a tree, keeping permissions and times
                mv shop/docs/README.md shop/docs/guide.md   # rename
                ls shop/src/*.py                            # check what a wildcard matches...
                rm shop/src/*.py                            # ...before deleting with it
                rm -r shop-backup                           # delete a directory tree (no undo)
                touch "my notes.txt" && ls -l "my notes.txt"   # quote names with spaces
                ''',
                "shell",
            ),
            section(
                "Hard links and symbolic links",
                "A file's data and metadata live in an **inode**; a file name is just a link to an inode. A **hard link** is a second name for the same inode: the data survives until the last name is deleted, but hard links can't span file systems or point to directories. A **symbolic (soft) link** is a small file containing a path. It can point anywhere, including directories, but it breaks if the target moves. Symlinks are everywhere on servers, for example `/etc/nginx/sites-enabled/shop` pointing to `sites-available/shop`.",
                r'''
                echo "v1" > config.yaml
                ln config.yaml config-hard.yaml         # hard link: another name for the same inode
                ln -s config.yaml current.yaml          # symbolic link: a pointer to the path
                ls -li config.yaml config-hard.yaml current.yaml   # the first column is the inode number
                rm config.yaml
                cat config-hard.yaml                    # still prints v1
                cat current.yaml                        # error: the symlink now points at nothing
                ''',
                "shell",
            ),
            section(
                "Find files with find",
                "`find` walks a directory tree and filters by name, type, size, age, owner or permissions, then prints or acts on each match. Quote patterns so the shell doesn't expand them first. `-mtime -1` means modified less than a day ago and `+30` more than 30 days ago; `-size +10M` means bigger than 10 MiB. Use `-exec ... {} +` to run a command on the matches. Check what `find` matches before adding `-delete`.",
                r'''
                find . -name "*.py"                                  # by name
                find . -iname "readme*"                              # case-insensitive
                find /var/log -type f -size +10M                     # files bigger than 10 MiB
                find . -type f -mtime -1                             # modified in the last 24 hours
                find . -name "*.log" -mtime +30 -print               # check the list first...
                find . -name "*.log" -mtime +30 -delete              # ...then delete logs older than 30 days
                find . -type d -name node_modules -prune -o -name "*.js" -print   # skip node_modules
                find . -name "*.sh" -exec chmod +x {} +              # run a command on every match
                file /bin/ls && stat /etc/hostname                   # what kind of file, and its metadata
                ''',
                "shell",
            ),
        ],
        [
            "Absolute paths start at `/`; relative paths start at the current directory; `~` is home.",
            "`mkdir -p`, `cp -a`, `mv` and `rm -r` cover most file work; `rm` has no undo, so check wildcards with `ls` first.",
            "Hard links share an inode; symbolic links store a path and can dangle.",
            "`find` filters by name, type, size and age, and acts on matches with `-exec ... {} +` or `-delete`.",
            "Quote names with spaces and quote `find` patterns so the shell doesn't expand them.",
        ],
        r'''
        #!/usr/bin/env bash
        # Practise in a throwaway directory.   Run: bash files.sh
        set -euo pipefail
        cd "$(mktemp -d)"

        mkdir -p app/{src,tests,logs,docs}
        touch app/src/{main,models,routes}.py app/tests/test_main.py
        head -c 6000 /dev/zero | tr '\0' 'x' > app/logs/big.log      # a 6 KB log
        echo "old entry" > app/logs/old.log
        touch -d '40 days ago' app/logs/old.log                      # pretend it's old

        cp app/src/*.py app/docs/                                    # copy with a wildcard
        mv app/docs/main.py app/docs/main_example.py                 # rename
        ln -s "$PWD/app/logs" logs                                   # a shortcut to the logs

        echo "Python files:";          find app -name "*.py" | sort
        echo "Bigger than 4 KB:";      find app -type f -size +4k
        echo "Older than 30 days:";    find app -type f -mtime +30
        echo "logs points to:";        readlink -f logs
        echo "Through the symlink:";   ls logs/
        ''',
        [
            question("You are in /home/asha/shop/src. Which command moves you to /home/asha/shop?",
                     ["cd /", "cd ..", "cd ~/src", "cd -r"], 1,
                     "`..` is the parent directory of the current one."),
            question("You delete the original file that a symbolic link points to. What happens to the link?",
                     ["It keeps the data", "It now points at nothing (a dangling link)", "It's deleted automatically", "It becomes a hard link"], 1,
                     "A symlink stores a path. A hard link, by contrast, keeps the data alive."),
            question("Which command lists files under /var/log larger than 100 MiB?",
                     ["ls -size 100M /var/log", "find /var/log -type f -size +100M", "grep -r 100M /var/log", "du /var/log > 100M"], 1,
                     "`find` with `-size +100M` matches files bigger than 100 MiB."),
        ],
        solution_language="bash",
    ),
    "linux-text": lesson(
        "Logs, CSV files and command output are all text, and Linux has small tools that each do one thing well. Read files with `cat`, `less`, `head` and `tail`, count and de-duplicate with `sort` and `uniq`, and slice columns with `cut`, `tr` and `paste`.",
        [
            section(
                "Read files: cat, less, head and tail",
                "`cat` prints whole files, which suits small ones. `less` pages through big files without loading them all: `/` searches, `n` jumps to the next match, `G` goes to the end and `q` quits. `head` and `tail` show the start and end, and `tail -F` follows a log as it grows, even after the log is rotated. `wc` counts lines, words and bytes.",
                r'''
                cat /etc/hostname                # a small file
                less /var/log/syslog             # page through a big one (q to quit)
                head -n 5 access.log             # the first 5 lines
                tail -n 20 access.log            # the last 20 lines
                tail -F access.log               # follow new lines live; Ctrl+C stops
                wc -l access.log                 # count lines
                ''',
                "shell",
            ),
            section(
                "Sort, count and de-duplicate",
                "`sort` orders lines: `-n` numerically, `-r` in reverse, `-h` by human sizes (2K, 1G), `-k` by a field, `-t` sets the separator, and `-u` removes duplicates. `uniq` only collapses *adjacent* duplicates, so sort first; `uniq -c` counts them. The pipeline `sort | uniq -c | sort -rn` (count, then order by count) is one of the most useful in Linux.\n\n"
                "In the common web log format, field 1 is the client IP, field 7 the path, field 9 the status code and field 10 the response size in bytes.",
                r'''
                # 203.0.113.7 - - [10/Jan/2026:12:00:01 +0000] "GET /api/orders HTTP/1.1" 200 512
                cut -d' ' -f9 access.log | sort | uniq -c | sort -rn     # requests per status code, most common first
                cut -d' ' -f7 access.log | sort | uniq -c | sort -rn | head -5   # the five busiest paths
                sort -t' ' -k10,10n access.log | tail -3                 # the three largest responses
                sort -u emails.txt                                       # sorted, without duplicates
                du -sh -- */ | sort -h                                   # directories by size
                ''',
                "shell",
            ),
            section(
                "Cut, translate, join and compare",
                "`cut` extracts fields (`-d` sets the delimiter, `-f` picks fields) or character ranges (`-c`). It suits simple CSV files only: commas inside quotes break it, so use a real CSV parser or Python for those. `tr` translates or deletes characters, `paste` joins files side by side, `column -t` aligns a table, and `diff -u` shows what changed between two files.",
                r'''
                cut -d, -f1,3 users.csv                  # columns 1 and 3 of a simple CSV
                cut -d: -f1 /etc/passwd | head -3        # user names
                echo "Hello World" | tr 'A-Z' 'a-z'      # hello world
                tr -s ' ' < messy.txt                    # squeeze repeated spaces
                tr -d '\r' < windows.txt > unix.txt      # remove Windows line endings
                paste -d, names.txt emails.txt           # join two files line by line
                column -t -s, users.csv                  # show a CSV as an aligned table
                diff -u old.conf new.conf                # what changed, in the format git uses
                ''',
                "shell",
            ),
        ],
        [
            "`less` pages big files, `head` and `tail` show the ends, and `tail -F` follows a growing log.",
            "`uniq` only removes adjacent duplicates, so sort first; `sort | uniq -c | sort -rn` ranks by frequency.",
            "`sort -n` sorts numbers, `-h` human sizes, and `-k`/`-t` choose the field and separator.",
            "`cut`, `tr`, `paste` and `column` slice and reshape simple text; use a real parser for quoted CSV.",
            "`wc -l` counts lines and `diff -u` shows changes between files.",
        ],
        r'''
        #!/usr/bin/env bash
        # Analyse a web server access log.   Run: bash logs.sh
        set -euo pipefail
        cd "$(mktemp -d)"
        cat > access.log <<'LOG'
        203.0.113.7 - - [10/Jan/2026:12:00:01 +0000] "GET /api/orders HTTP/1.1" 200 512
        198.51.100.4 - - [10/Jan/2026:12:00:02 +0000] "GET /api/products HTTP/1.1" 200 2048
        203.0.113.7 - - [10/Jan/2026:12:00:03 +0000] "POST /api/orders HTTP/1.1" 201 128
        192.0.2.15 - - [10/Jan/2026:12:00:04 +0000] "GET /api/orders/99 HTTP/1.1" 404 64
        198.51.100.4 - - [10/Jan/2026:12:00:05 +0000] "GET /api/products HTTP/1.1" 200 2048
        203.0.113.7 - - [10/Jan/2026:12:00:06 +0000] "GET /api/checkout HTTP/1.1" 500 32
        192.0.2.15 - - [10/Jan/2026:12:00:07 +0000] "GET /api/products HTTP/1.1" 200 2048
        LOG

        echo "Lines: $(wc -l < access.log)"
        echo "Last 3 requests:";                  tail -n 3 access.log
        echo "Requests per status code:";         cut -d' ' -f9 access.log | sort | uniq -c | sort -rn
        echo "Busiest paths:";                    cut -d' ' -f7 access.log | sort | uniq -c | sort -rn | head -3
        echo "Unique clients:";                   cut -d' ' -f1 access.log | sort -u
        echo "Server errors:";                    grep ' 5[0-9][0-9] ' access.log | cut -d' ' -f1,7,9
        # To watch a live log, use: tail -F /var/log/nginx/access.log
        ''',
        [
            question("Why does `uniq -c` usually follow `sort`?",
                     ["uniq only works on numbers", "uniq only collapses adjacent identical lines", "sort adds the counts", "It doesn't; the order is irrelevant"], 1,
                     "Without sorting, identical lines that aren't next to each other are counted separately."),
            question("Which command keeps showing new lines as they're appended to app.log, even after log rotation?",
                     ["cat app.log", "head -f app.log", "tail -F app.log", "less -n app.log"], 2,
                     "`tail -F` follows the file by name and reopens it when it's rotated; `-f` follows the original file descriptor."),
            question("What does `cut -d, -f2 users.csv` print?",
                     ["The second line", "The second comma-separated field of each line", "Every line except the second", "The second character"], 1,
                     "`-d,` sets the delimiter and `-f2` selects the second field."),
        ],
        solution_language="bash",
    ),
    "linux-grep-sed-awk": lesson(
        "Three tools handle most text processing on servers: `grep` finds lines, `sed` edits them as they stream past, and `awk` treats each line as columns to filter, compute and summarise. For JSON, use `jq`. Together they answer questions about logs and configs in seconds.",
        [
            section(
                "grep: find matching lines",
                "`grep` prints the lines that match a pattern. The options you'll use daily are `-i` (ignore case), `-v` (invert), `-n` (line numbers), `-c` (count), `-r` (recurse into directories), `-l` (only file names), `-w` (whole words), `-o` (only the matching part), `-C 2` (context lines), and `-E` for extended regular expressions (`+`, `?`, `|`, `{n}` without backslashes). `grep -q` prints nothing and only sets the exit status, which suits scripts.",
                r'''
                grep "ERROR" app.log                          # lines containing ERROR
                grep -i "timeout" app.log                     # any case
                grep -n -C 2 "Traceback" app.log              # with line numbers and 2 lines of context
                grep -v "GET /health" access.log              # everything except health checks
                grep -c " 500 " access.log                    # how many lines match
                grep -rn --include="*.py" "TODO" src/         # search a tree, only .py files
                grep -rl "old-api.example.com" .              # only the names of matching files
                grep -Eo "[0-9]{1,3}(\.[0-9]{1,3}){3}" access.log | sort -u   # extract IPv4 addresses
                ''',
                "shell",
            ),
            section(
                "sed: edit text as it streams",
                "`sed` applies editing commands to each line. The most common is substitution, `s/old/new/g` (`g` replaces every match on the line, not just the first). `-i` edits files in place; `-i.bak` keeps a backup first. `-n` with `p` prints selected lines, `d` deletes lines, and any character can replace `/` as the delimiter, which helps with paths. `-E` enables extended regular expressions, with capture groups referenced as `\\1`.",
                r'''
                sed 's/http:/https:/g' links.txt                    # print the result; the file is unchanged
                sed -i.bak 's/^DEBUG=.*/DEBUG=false/' settings.env  # edit in place, keeping settings.env.bak
                sed -n '10,20p' app.log                             # print only lines 10 to 20
                sed '/^#/d; /^$/d' nginx.conf                       # drop comments and blank lines
                sed 's|/usr/local/bin|/opt/bin|g' paths.txt         # | as the delimiter: no escaping slashes
                sed -E 's/([0-9]{4})-([0-9]{2})-([0-9]{2})/\3.\2.\1/' dates.txt   # 2026-01-10 -> 10.01.2026
                ''',
                "shell",
            ),
            section(
                "awk: work with columns",
                "`awk` splits each line into fields (`$1`, `$2`... with `$NF` the last and `$0` the whole line), using whitespace by default or `-F` to choose a separator. A program is a list of `pattern { action }` rules. `BEGIN` runs before input and `END` after it, `NR` is the line number, and associative arrays make grouping easy. It's the tool for sums, averages and group-by on text.",
                r'''
                awk '{ print $1, $9 }' access.log                          # IP and status code
                awk '$9 >= 500' access.log                                 # only server errors
                awk -F, 'NR > 1 { total += $3 } END { print total }' sales.csv   # sum a column, skipping the header
                awk '{ bytes[$7] += $10 } END { for (p in bytes) print bytes[p], p }' access.log | sort -rn | head
                awk -F: '$3 >= 1000 { print $1 }' /etc/passwd              # regular (non-system) users
                awk '{ printf "%-15s %6.1f KB\n", $1, $10 / 1024 }' access.log   # formatted output
                ''',
                "shell",
            ),
            section(
                "jq: query JSON",
                "APIs and many tools speak JSON, and `jq` is `sed` and `awk` for it (`sudo apt install jq`). `.` is the whole input, `.field` selects a key, `.[]` iterates an array, `select(...)` filters, and `-r` prints raw strings without quotes. Pipe `curl` into `jq` to explore an API.",
                r'''
                echo '{"orders":[{"id":1,"total":499,"status":"paid"},{"id":2,"total":120,"status":"failed"}]}' > orders.json
                jq . orders.json                                             # pretty-print
                jq '.orders[] | select(.status == "paid") | .id' orders.json # 1
                jq '[.orders[].total] | add' orders.json                     # 619
                jq -r '.orders[] | "\(.id)\t\(.status)"' orders.json         # tab-separated text
                curl -s http://localhost:8000/api/health | jq .              # explore an API response
                ''',
                "shell",
            ),
        ],
        [
            "`grep` finds lines: `-i`, `-v`, `-n`, `-c`, `-r`, `-l`, `-o`, `-E` and `-q` cover most needs.",
            "`sed 's/old/new/g'` substitutes; `-i.bak` edits files in place with a backup.",
            "`awk` works with fields, conditions, `BEGIN`/`END` blocks and associative arrays for group-by summaries.",
            "Use `-F` in awk and `-d` in cut to change the field separator.",
            "`jq` filters and reshapes JSON, which makes it ideal with `curl` and API responses.",
        ],
        r'''
        #!/usr/bin/env bash
        # Search, edit and summarise.   Run: bash text-tools.sh
        set -euo pipefail
        cd "$(mktemp -d)"
        mkdir logs
        printf '%s\n' "2026-01-10 12:00:01 INFO  started" "2026-01-10 12:00:05 ERROR db timeout" \
                      "2026-01-10 12:01:00 INFO  order 1042 paid" > logs/app.log
        printf '%s\n' "2026-01-10 12:02:00 ERROR payment declined" "2026-01-10 12:03:00 WARN  slow query" > logs/worker.log
        printf '%s\n' "API_URL=http://old-api.example.com" "DEBUG=true" "TIMEOUT=30" > settings.env
        cat > access.log <<'LOG'
        203.0.113.7 - - [10/Jan/2026:12:00:01 +0000] "GET /api/orders HTTP/1.1" 200 512
        198.51.100.4 - - [10/Jan/2026:12:00:02 +0000] "GET /api/products HTTP/1.1" 200 2048
        203.0.113.7 - - [10/Jan/2026:12:00:03 +0000] "GET /api/orders HTTP/1.1" 200 1024
        192.0.2.15 - - [10/Jan/2026:12:00:04 +0000] "GET /api/products HTTP/1.1" 200 4096
        LOG

        echo "Errors in every log, with file names:"
        grep -rn "ERROR" logs/

        echo "Point the app at the new API and turn debugging off (backup kept):"
        sed -i.bak -e 's|http://old-api.example.com|https://api.example.com|' -e 's/^DEBUG=.*/DEBUG=false/' settings.env
        diff -u settings.env.bak settings.env || true          # diff exits 1 when files differ

        echo "Bytes served per endpoint:"
        awk '{ bytes[$7] += $10; hits[$7]++ }
             END { for (path in bytes) printf "%-15s %3d requests %7.1f KB\n", path, hits[path], bytes[path] / 1024 }' access.log |
          sort
        ''',
        [
            question("Which command prints only the names of files under src/ that contain \"TODO\"?",
                     ["grep -c TODO src/", "grep -rl TODO src/", "grep -v TODO src/", "grep -o TODO src/"], 1,
                     "`-r` searches recursively and `-l` prints only the names of matching files."),
            question("What does `sed -i.bak 's/8000/9000/g' app.conf` do?",
                     ["Prints app.conf with 8000 replaced", "Replaces every 8000 with 9000 in app.conf, saving the original as app.conf.bak",
                      "Deletes lines containing 8000", "Renames app.conf to app.conf.bak"], 1,
                     "`-i.bak` edits in place after copying the original to a .bak file; `g` replaces every match on each line."),
            question("Which awk program prints the total of the third comma-separated column, skipping the header row?",
                     ["awk '{ print $3 }' data.csv", "awk -F, 'NR > 1 { s += $3 } END { print s }' data.csv",
                      "awk -F, '$3 > 1' data.csv", "awk 'END { print NR }' data.csv"], 1,
                     "`-F,` splits on commas, `NR > 1` skips the header, and `END` prints the sum after the last line."),
        ],
        solution_language="bash",
    ),
    "linux-pipes": lesson(
        "The real power of the shell comes from connecting small commands. Redirect input, output and errors, chain commands with pipes, react to exit codes with `&&` and `||`, capture output with `$(...)`, and pass long file lists safely with `find -print0 | xargs -0`.",
        [
            section(
                "Standard streams and redirection",
                "Every process starts with three streams: **standard input** (0), **standard output** (1) and **standard error** (2). Redirection connects them to files: `>` overwrites, `>>` appends, `2>` redirects errors, and `<` reads input from a file. `2>&1` sends errors wherever output currently goes, so its position matters: `> file 2>&1` puts both in the file, while `2>&1 > file` doesn't. Bash's `&>` does both at once, and `/dev/null` discards anything written to it. A **here document** (`<<EOF`) feeds several lines as input.",
                r'''
                ls /etc > files.txt                       # output to a file (overwrite)
                date >> run.log                           # append
                find / -name "*.conf" 2> errors.txt       # only the errors to a file
                find / -name "*.conf" > found.txt 2>&1    # output and errors in one file (order matters)
                ls /no/such/dir &> /dev/null              # discard everything (bash)
                sort < names.txt                          # read standard input from a file
                cat > greeting.txt <<EOF
                Hello, $USER
                Today is $(date +%A)
                EOF
                ''',
                "shell",
            ),
            section(
                "Pipes and tee",
                "A pipe `|` connects one command's standard output to the next command's standard input. The commands run at the same time, streaming data, so pipelines handle huge files with little memory. `tee` copies its input to a file *and* passes it on, which lets you watch output while saving it. Because `sudo echo ... >> /etc/hosts` runs the redirection as *you*, it fails; `| sudo tee -a` is the standard fix. `${PIPESTATUS[@]}` holds every command's exit status.",
                r'''
                ps aux | grep "[p]ython"                            # the [p] trick stops grep from matching itself
                awk '{ print $1 }' access.log | sort | uniq -c | sort -rn | head -5
                ./build.sh 2>&1 | tee build.log                     # watch the output and keep a copy
                echo "127.0.0.1 shop.local" | sudo tee -a /etc/hosts > /dev/null   # write a root-owned file
                false | true; echo "${PIPESTATUS[@]}"               # 1 0: the status of each command
                ''',
                "shell",
            ),
            section(
                "Exit codes, && and ||, and command substitution",
                "Every command returns an **exit status**: 0 means success, anything else means failure, and `$?` holds the last one. `a && b` runs `b` only if `a` succeeded, `a || b` runs `b` only if `a` failed, and `;` runs commands regardless. `$(command)` substitutes a command's output into another command, which is how scripts capture values. `{ ...; }` groups commands so one redirect applies to all of them.",
                r'''
                grep -q "ERROR" app.log; echo $?            # 0 if found, 1 if not found, 2 on error
                mkdir -p build && cd build                  # cd only if mkdir succeeded
                ping -c1 -W1 db.internal || echo "database host unreachable"
                today=$(date +%F)                           # command substitution, e.g. 2026-01-10
                echo "Backup file: backup-$today.tar.gz"
                { echo "started"; date; uname -r; } > report.txt   # one redirect for a group of commands
                ''',
                "shell",
            ),
            section(
                "xargs and safe file lists",
                "`xargs` turns lines of input into arguments for another command, and can run jobs in parallel with `-P`. File names may contain spaces or even newlines, so never pipe plain `find` or `ls` output into `xargs`. Use `find -print0 | xargs -0`, which separates names with null bytes, or `find -exec ... {} +`. To process a file line by line in Bash, use `while IFS= read -r line`.",
                r'''
                find . -name "*.log" -print0 | xargs -0 gzip              # safe with spaces and newlines in names
                find . -name "*.tmp" -exec rm {} +                         # the same idea without xargs
                xargs -n 1 -P 4 curl -s -o /dev/null -w "%{http_code} %{url_effective}\n" < urls.txt   # 4 at a time
                printf '%s\n' api web worker | xargs -I {} echo "restarting {}"   # {} is replaced by each item
                while IFS= read -r host; do                                # read a file line by line, safely
                  echo "checking $host"
                done < hosts.txt
                ''',
                "shell",
            ),
        ],
        [
            "Streams 0, 1 and 2 are input, output and errors; `>`, `>>`, `2>`, `<` and `&>` redirect them.",
            "Put `2>&1` after `> file` to capture errors too; `/dev/null` discards output.",
            "Pipes stream data between commands; `tee` saves a copy, and `sudo tee` writes root-owned files.",
            "Exit status 0 means success; `&&`, `||` and `$?` react to it; `$(...)` captures output.",
            "Use `find -print0 | xargs -0` or `-exec {} +` for file lists, and `while IFS= read -r` for lines.",
        ],
        r'''
        #!/usr/bin/env bash
        # Pipelines, redirection and safe file handling.   Run: bash pipes.sh
        set -euo pipefail
        cd "$(mktemp -d)"
        mkdir -p "reports/q1 2026" reports/q2
        echo "revenue 1200" > "reports/q1 2026/sales report.txt"     # a name with spaces
        echo "revenue 900" > reports/q2/sales.txt
        echo "draft" > "reports/q2/notes old.tmp"

        # 1. Output and errors to different places
        ls reports /does/not/exist > listing.txt 2> errors.txt || true
        echo "listing: $(wc -l < listing.txt) lines, errors: $(cat errors.txt)"

        # 2. One pipeline: total revenue across every report
        total=$(find reports -name "*.txt" -print0 | xargs -0 cat | awk '{ sum += $2 } END { print sum }')
        echo "total revenue: $total"

        # 3. Act on files safely, spaces and all
        find reports -name "*.tmp" -print0 | xargs -0 rm -v
        find reports -name "*.txt" -print0 | xargs -0 gzip
        find reports -type f | sort

        # 4. React to exit codes (zgrep searches compressed files)
        zgrep -q 1200 "reports/q1 2026/sales report.txt.gz" && echo "Q1 report intact"
        zgrep -q 5000 reports/q2/sales.txt.gz || echo "Q2 revenue isn't 5000"
        ''',
        [
            question("Which command saves both normal output and errors of `./deploy.sh` into deploy.log?",
                     ["./deploy.sh 2>&1 > deploy.log", "./deploy.sh > deploy.log 2>&1", "./deploy.sh | deploy.log", "./deploy.sh 2> deploy.log"], 1,
                     "Redirect output to the file first, then point errors (2) at wherever output (1) now goes."),
            question("What does `make test && make deploy` do?",
                     ["Runs both commands at the same time", "Runs deploy only if the tests succeed", "Runs deploy only if the tests fail", "Runs deploy first"], 1,
                     "`&&` runs the second command only when the first exits with status 0."),
            question("Why use `find . -name '*.log' -print0 | xargs -0 rm` instead of `find . -name '*.log' | xargs rm`?",
                     ["It's shorter", "Null separators keep file names with spaces or newlines intact", "xargs -0 runs faster", "It asks before deleting"], 1,
                     "Plain xargs splits on whitespace, so \"my app.log\" would become two arguments."),
        ],
        solution_language="bash",
    ),
    "linux-permissions": lesson(
        "Every file has an owner, a group and permission bits, and every process runs as a user. Read permission strings, change them with `chmod` and `chown`, understand `sudo`, `umask` and the special setuid, setgid and sticky bits, and apply least privilege to your apps.",
        [
            section(
                "Users, groups and root",
                "Each user has a numeric ID (UID) and belongs to groups. `root` (UID 0) can do anything, so administrators use their own accounts and run single commands with `sudo`, which is allowed for members of the `sudo` group on Ubuntu (`wheel` on Fedora). Accounts are listed in `/etc/passwd`, groups in `/etc/group`, and password hashes in `/etc/shadow`, which only root can read.\n\n"
                "Apps should run as their own unprivileged **service account** with no login shell, so a bug in the app can't touch the rest of the system.",
                r'''
                id                                   # uid=1000(asha) gid=1000(asha) groups=1000(asha),27(sudo)
                grep "^$USER:" /etc/passwd           # name:x:uid:gid:comment:home:shell
                getent group sudo                    # members of the sudo group
                sudo -l                              # what may I run with sudo?
                sudo useradd --system --create-home --home-dir /srv/shop --shell /usr/sbin/nologin shopapp
                sudo usermod -aG docker asha         # add a user to a group (-a appends; log in again to apply)
                ''',
                "shell",
            ),
            section(
                "Read permission strings",
                "`ls -l` shows a type character followed by three sets of `rwx`: for the **owner**, the **group** and **others**. On a file, `r` lets you read it, `w` change it and `x` run it. On a directory, `r` lets you list names, `w` create and delete entries, and `x` enter it and reach the files inside.\n\n"
                "Each set is also an octal digit: read 4, write 2, execute 1, so `rwx` is 7, `r-x` 5 and `rw-` 6. Common modes are 644 (normal files), 755 (programs and directories), 600 (secrets and private keys) and 750 (a directory only the owner and group can enter).",
                r'''
                ls -l deploy.sh
                # -rwxr-x--- 1 asha devs 512 Jan 10 12:00 deploy.sh
                #  rwx            owner (asha): read, write, execute  = 7
                #     r-x         group (devs): read, execute         = 5
                #        ---      others: nothing                     = 0
                stat -c '%A %a %U:%G %n' deploy.sh      # -rwxr-x--- 750 asha:devs deploy.sh
                ''',
                "shell",
            ),
            section(
                "Change permissions and ownership",
                "`chmod` changes permissions, either symbolically (`u+x`, `g-w`, `o=`, `a+r`) or in octal (`chmod 640`). `chown user:group` changes the owner and group, which needs root. Be careful with `chmod -R`, which applies the same mode to files and directories alike; use `find` to treat them differently.\n\n"
                "New files get permissions limited by the **umask**: with the usual `022`, files start at 644 and directories at 755. SSH refuses private keys that others can read, which is why `chmod 600` is part of every key setup.",
                r'''
                chmod +x deploy.sh                          # make a script executable
                chmod u=rwx,g=rx,o= deploy.sh               # exactly rwxr-x---
                chmod 640 settings.env                      # owner read/write, group read, others nothing
                chmod 600 ~/.ssh/id_ed25519                 # private keys must be private
                sudo chown -R shopapp:shopapp /srv/shop     # change owner and group recursively
                umask                                       # 0022: files 644, directories 755
                find /srv/shop -type d -exec chmod 755 {} + -o -type f -exec chmod 644 {} +   # directories 755, files 644
                ''',
                "shell",
            ),
            section(
                "Special bits: setuid, setgid and sticky",
                "Three extra bits come before the usual three digits. **Setuid** (4) makes a program run as its owner: `passwd` is owned by root and setuid, so ordinary users can change their own password. A setuid bug is a root bug, so audit them. **Setgid** (2) on a directory makes new files inherit the directory's group, which is ideal for shared team folders. The **sticky bit** (1) on a shared directory such as `/tmp` lets users delete only their own files. For finer control, ACLs (`setfacl`) grant access to individual extra users or groups.",
                r'''
                ls -l /usr/bin/passwd            # -rwsr-xr-x: the s means setuid
                ls -ld /tmp                      # drwxrwxrwt: the t is the sticky bit
                sudo mkdir -p /srv/shared && sudo chgrp devs /srv/shared
                sudo chmod 2775 /srv/shared      # setgid: new files belong to devs
                find / -xdev -perm -4000 -type f 2>/dev/null   # audit every setuid program on this file system
                ''',
                "shell",
            ),
        ],
        [
            "Every process runs as a user; apps should use an unprivileged service account, and people should use sudo rather than root.",
            "Permissions are owner, group and others, each `rwx`; octal digits add read 4, write 2 and execute 1.",
            "On directories, `x` means enter and `w` means create or delete entries.",
            "`chmod` changes modes, `chown` changes ownership, and `umask` sets defaults (022 gives 644 files and 755 directories).",
            "Setgid directories keep group ownership for teams; the sticky bit protects shared directories; setuid programs need auditing.",
        ],
        r'''
        #!/usr/bin/env bash
        # permissions.sh - run once with --setup (needs sudo), then without arguments to practise.
        set -euo pipefail

        if [[ ${1:-} == --setup ]]; then
          sudo groupadd --force deploy                  # a group for everyone who deploys
          sudo usermod -aG deploy "$USER"                # join it (log out and back in to apply)
          sudo mkdir -p /srv/shop
          sudo chown root:deploy /srv/shop
          sudo chmod 2775 /srv/shop                      # rwxrwsr-x: the group can write; setgid keeps files in deploy
          ls -ld /srv/shop
          exit 0
        fi

        words() {                                        # 6 -> read+write
          local digit=$1 out=()
          (( digit & 4 )) && out+=(read)
          (( digit & 2 )) && out+=(write)
          (( digit & 1 )) && out+=(execute)
          local IFS=+
          echo "${out[*]:-nothing}"
        }

        explain() {                                      # show a file's mode as letters, octal and words
          local file=$1 mode perms
          mode=$(stat -c '%a' "$file")
          perms=${mode: -3}                              # the last three digits: owner, group, others
          printf '%-17s %s %4s  owner=%s group=%s others=%s\n' "$file" "$(stat -c '%A' "$file")" "$mode" \
            "$(words "${perms:0:1}")" "$(words "${perms:1:1}")" "$(words "${perms:2:1}")"
        }

        cd "$(mktemp -d)"
        umask 022                                        # the usual default
        mkdir app && touch app/settings.env app/README.md
        printf '#!/usr/bin/env bash\necho "deploying..."\n' > app/deploy.sh

        chmod +x app/deploy.sh                           # 755: anyone may run it
        chmod 600 app/settings.env                       # secrets: owner only
        chmod g+s app                                    # setgid: new files inherit the directory's group

        for file in app app/deploy.sh app/settings.env app/README.md; do explain "$file"; done

        ./app/deploy.sh                                  # runs: it's executable
        chmod -x app/deploy.sh
        ./app/deploy.sh 2>&1 || echo "(without x it can't be run directly, but 'bash app/deploy.sh' still works)"
        ''',
        [
            question("What does `chmod 640 settings.env` allow?",
                     ["Everyone can read it", "The owner reads and writes, the group reads, others get nothing", "Only the owner can execute it", "The group can write"], 1,
                     "6 = read + write for the owner, 4 = read for the group, 0 = nothing for others."),
            question("Which permission do you need on a directory to `cd` into it and open files inside?",
                     ["r", "w", "x", "s"], 2,
                     "On directories, execute means \"enter or traverse\"; read only lets you list the names."),
            question("Why does `echo 'x' | sudo tee /etc/file` work when `sudo echo 'x' > /etc/file` fails?",
                     ["tee is faster", "The redirection `>` is done by your own (non-root) shell; tee runs as root and opens the file itself",
                      "echo can't run with sudo", "/etc is read-only"], 1,
                     "Redirections happen in the calling shell before sudo starts, so they use your permissions."),
        ],
        solution_language="bash",
    ),
    "linux-env-packages": lesson(
        "Programs read settings from environment variables, the shell finds commands through `PATH`, and startup files such as `~/.bashrc` customise every new shell. Learn how they fit together, then install and manage software with a package manager.",
        [
            section(
                "Environment variables and PATH",
                "A **shell variable** exists only in the current shell; `export` turns it into an **environment variable**, which every child process inherits. Programs read configuration from the environment (`DATABASE_URL`, `LOG_LEVEL`), which is how twelve-factor apps and containers are configured. `VAR=value command` sets a variable for one command only.\n\n"
                "`PATH` is a colon-separated list of directories that the shell searches, in order, when you type a command name. If a command isn't found, its directory isn't on your `PATH`.",
                r'''
                printenv | sort | head                   # the environment passed to programs
                echo "$HOME $USER"
                GREETING="hi"                             # a shell variable: children don't see it
                bash -c 'echo "child sees: [$GREETING]"'  # child sees: []
                export GREETING                           # now it's an environment variable
                bash -c 'echo "child sees: [$GREETING]"'  # child sees: [hi]
                LOG_LEVEL=debug python3 -c 'import os; print(os.environ["LOG_LEVEL"])'   # for one command only
                echo "$PATH" | tr ':' '\n'                # the directories searched for commands, in order
                ''',
                "shell",
            ),
            section(
                "Shell startup files",
                "Bash reads `~/.profile` (or `~/.bash_profile`) for **login** shells, such as an SSH session, and `~/.bashrc` for every interactive shell; Ubuntu's `.profile` also loads `.bashrc`. Put environment variables and `PATH` changes where both see them, and aliases, functions and the prompt in `~/.bashrc`. After editing, `source ~/.bashrc` applies the changes to the current shell. Keep secrets out of dotfiles you share; use a `.env` file or a secrets manager.",
                r'''
                cat >> ~/.bashrc <<'EOF'

                # --- my additions ---
                export PATH="$HOME/.local/bin:$PATH"     # my scripts and pipx tools
                alias ll='ls -lah'
                alias ports='ss -tulpn'
                mkcd() { mkdir -p "$1" && cd "$1"; }     # make a directory and enter it
                EOF
                source ~/.bashrc                         # apply to this shell now
                type ll mkcd                             # ll is aliased to 'ls -lah'; mkcd is a function
                ''',
                "shell",
            ),
            section(
                "Install software with a package manager",
                "Distributions install software from signed repositories through a package manager, which resolves dependencies and delivers security updates. On Debian and Ubuntu, `apt update` refreshes the package lists and `apt upgrade` installs newer versions; they're separate steps. Other families use `dnf` (Fedora, RHEL), `apk` (Alpine) or `pacman` (Arch); macOS users use Homebrew. Turn on automatic security updates on servers (`unattended-upgrades`), and pin versions in Dockerfiles for reproducible builds.",
                r'''
                sudo apt update                    # refresh the list of available packages
                sudo apt install -y jq tree        # install packages and their dependencies
                apt show jq | head -5              # details about a package
                apt list --installed 2>/dev/null | grep -c .   # how many packages are installed
                dpkg -L jq | head                  # the files a package installed
                sudo apt remove jq                 # remove it ("purge" also deletes its configuration)
                sudo apt upgrade                   # upgrade everything installed
                sudo apt autoremove                # remove dependencies that nothing needs any more
                # Other families: sudo dnf install jq (Fedora/RHEL), apk add jq (Alpine), brew install jq (macOS)
                ''',
                "shell",
            ),
        ],
        [
            "`export` makes a variable visible to child processes; `VAR=value cmd` sets it for one command.",
            "`PATH` lists the directories searched for commands, in order.",
            "`~/.profile` runs for login shells and `~/.bashrc` for interactive ones; `source` reloads a file.",
            "Use `apt update` to refresh package lists, then `apt install` or `apt upgrade`; other distributions use dnf or apk.",
            "Enable unattended security upgrades on servers, and keep secrets out of shared dotfiles.",
        ],
        r'''
        #!/usr/bin/env bash
        # shell-setup.sh - add ~/bin to PATH and some aliases, safely (running it twice changes nothing).
        set -euo pipefail
        rc="$HOME/.bashrc"
        touch "$rc"
        mkdir -p "$HOME/bin"

        add_line() {                                 # append a line only if it isn't already there
          grep -qxF "$1" "$rc" || echo "$1" >> "$rc"
        }
        add_line 'export PATH="$HOME/bin:$PATH"'
        add_line "alias ll='ls -lah'"
        add_line "alias ports='ss -tulpn'"

        cat > "$HOME/bin/hello" <<'EOF'
        #!/usr/bin/env bash
        echo "hello from $(basename "$0"), run by $USER"
        EOF
        chmod +x "$HOME/bin/hello"

        export PATH="$HOME/bin:$PATH"                # use it in this shell straight away
        command -v hello
        hello
        add_line "alias ll='ls -lah'"                # running again adds nothing
        echo "alias lines in .bashrc: $(grep -c '^alias ' "$rc")"

        # Packages (needs sudo):
        #   sudo apt update && sudo apt install -y tree
        #   tree -L 1 ~ && dpkg -L tree | head -3
        #   sudo apt remove -y tree
        ''',
        [
            question("A script starts a child process. Which variables can the child read?",
                     ["All shell variables", "Only exported (environment) variables", "None", "Only PATH"], 1,
                     "Child processes inherit the environment; plain shell variables stay in the shell that set them."),
            question("You installed a tool into ~/.local/bin, but typing its name gives \"command not found\". What's the likely fix?",
                     ["Reboot", "Add ~/.local/bin to PATH (for example in ~/.bashrc) and reload the shell", "chmod 777 the tool", "Run apt update"], 1,
                     "The shell only searches directories listed in PATH."),
            question("What's the difference between `apt update` and `apt upgrade`?",
                     ["They're the same", "update refreshes the package lists; upgrade installs newer versions of installed packages",
                      "update installs new packages; upgrade removes old ones", "upgrade only works on Fedora"], 1,
                     "Run update first so apt knows which versions are available, then upgrade."),
        ],
        solution_language="bash",
    ),
    "linux-processes": lesson(
        "Every running program is a process with an ID, a parent, an owner and a state. Inspect processes with `ps` and `top`, stop them properly with signals, run work in the background, and recognise zombies, orphans and priorities.",
        [
            section(
                "List and inspect processes",
                "`ps aux` lists every process with its user, PID, CPU and memory use, and command. `ps -ef --forest` shows parent-child relationships, and `ps -o` chooses columns. `pgrep` finds PIDs by name. `top` (or the friendlier `htop`) shows a live view: press `P` to sort by CPU, `M` by memory, `k` to kill and `q` to quit. The kernel exposes each process under `/proc/<pid>`.",
                r'''
                ps aux | head -5                              # user, PID, %CPU, %MEM, start time, command
                ps -ef --forest | tail -15                    # the parent/child tree
                ps -o pid,ppid,user,stat,etime,cmd -p $$      # details for one process ($$ is this shell)
                pgrep -a python3                              # PIDs and command lines matching python3
                top -b -n 1 | head -15                        # one snapshot of top (run plain `top` interactively)
                head -5 /proc/$$/status                       # the kernel's view of this shell
                ''',
                "shell",
            ),
            section(
                "Signals: stop processes properly",
                "`kill` sends a **signal**. The default, **SIGTERM** (15), asks a process to exit, and well-written programs finish current work, close connections and clean up. **SIGINT** (2) is what Ctrl+C sends. **SIGKILL** (9) can't be caught: the kernel stops the process immediately, with no cleanup, so use it only when TERM fails. **SIGHUP** (1) makes many daemons reload their configuration. Service managers and Docker send TERM, wait (Docker waits 10 seconds), then send KILL.",
                r'''
                sleep 600 &                         # something to practise on
                pid=$!                              # $! is the PID of the last background job
                kill "$pid"                         # SIGTERM: please stop
                sleep 0.2
                kill -0 "$pid" 2>/dev/null && echo "still running" || echo "stopped"   # -0 only checks it exists
                kill -KILL "$pid" 2>/dev/null || true   # SIGKILL: the last resort, when TERM is ignored
                pkill -f "uvicorn app.main"         # signal processes by matching their full command line
                kill -l                             # every signal name and number
                ''',
                "shell",
            ),
            section(
                "Jobs, the background and nohup",
                "Ending a command with `&` runs it in the background. Ctrl+Z suspends the foreground job, `bg` resumes it in the background, `fg` brings it back, and `jobs` lists them. When you log out, the shell sends SIGHUP to its jobs, so use `nohup` (or `disown`) to keep one running. For anything that must stay up, such as a web app, use systemd (next lesson); for long interactive work on a server, use `tmux`.",
                r'''
                python3 -m http.server 8080 &               # run in the background; the prompt returns
                jobs                                        # [1]+  Running   python3 -m http.server 8080 &
                fg %1                                       # bring it to the foreground (Ctrl+C stops, Ctrl+Z suspends)
                bg %1                                       # resume a suspended job in the background
                nohup ./long_task.sh > task.log 2>&1 &      # keeps running after you log out
                disown -h %1                                # or detach a job that's already running
                ''',
                "shell",
            ),
            section(
                "States, priorities, zombies and orphans",
                "A process is running (`R`), sleeping (`S`), in uninterruptible I/O wait (`D`, which even SIGKILL can't interrupt until the I/O finishes), stopped (`T`) or a zombie (`Z`). A **zombie** has exited, but its parent hasn't collected its exit status; it uses no CPU or memory, but many zombies point to a buggy parent, and killing the parent clears them. An **orphan** is a process whose parent died; PID 1 (systemd) adopts it. `nice` and `renice` set a process's priority, from -20 (highest) to 19 (lowest).",
                r'''
                nice -n 10 tar -czf backup.tar.gz /srv/shop      # a heavy job at lower priority
                renice -n 5 -p "$(pgrep -o -f backup)"            # change the priority of a running process
                ps -eo pid,ppid,stat,cmd | awk '$3 ~ /^Z/'        # list zombies (and their parent PIDs)
                ps -o stat= -p $$                                 # this shell's state, e.g. Ss
                ''',
                "shell",
            ),
        ],
        [
            "`ps aux`, `pgrep` and `top` show processes; `/proc/<pid>` holds the kernel's details.",
            "Stop processes with SIGTERM first, so they can clean up; SIGKILL is a last resort with no cleanup.",
            "`&`, `jobs`, `fg`, `bg` and Ctrl+Z manage jobs; `nohup` keeps a job alive after logout.",
            "Use systemd for services that must stay up, and tmux for long interactive sessions.",
            "Zombies are exited children not yet reaped by their parent; orphans are adopted by PID 1; `nice` sets priority.",
        ],
        r'''
        #!/usr/bin/env bash
        # processes.sh - find processes and stop them gracefully.   Run: bash processes.sh
        set -euo pipefail

        stop_gracefully() {                      # usage: stop_gracefully PID [TIMEOUT_SECONDS]
          local pid=$1 timeout=${2:-10} i
          kill -TERM "$pid" 2>/dev/null || return 0          # already gone
          for ((i = 0; i < timeout * 10; i++)); do
            if ! kill -0 "$pid" 2>/dev/null; then
              echo "PID $pid exited after SIGTERM"
              return 0
            fi
            sleep 0.1
          done
          echo "PID $pid ignored SIGTERM for ${timeout}s; sending SIGKILL"
          kill -KILL "$pid" 2>/dev/null || true
        }

        # A well-behaved process
        sleep 300 &
        polite=$!
        echo "started sleep as PID $polite; pgrep finds: $(pgrep -x sleep | grep -c "^$polite$") match"
        ps -o pid,ppid,stat,etime,cmd -p "$polite"
        stop_gracefully "$polite" 3

        # A process that ignores SIGTERM (as a stuck program might)
        bash -c 'trap "" TERM; exec sleep 300' &
        stubborn=$!
        sleep 0.2
        stop_gracefully "$stubborn" 1
        sleep 0.2
        kill -0 "$stubborn" 2>/dev/null && echo "still alive?!" || echo "PID $stubborn is gone"

        # A background job that survives logout, with its output in a file
        log=$(mktemp)
        nohup bash -c 'echo "working in the background"; sleep 1; echo "done"' > "$log" 2>&1 &
        wait $!
        cat "$log"
        ''',
        [
            question("Which signal should you send first to stop a web server so it can finish requests and clean up?",
                     ["SIGKILL (9)", "SIGTERM (15)", "SIGSTOP", "SIGSEGV"], 1,
                     "SIGTERM can be handled for a graceful shutdown; SIGKILL ends the process instantly with no cleanup."),
            question("What is a zombie process?",
                     ["A process using 100% CPU", "A process that has exited but whose parent hasn't collected its exit status",
                      "A process with no parent", "A process running as root"], 1,
                     "Zombies hold only a process table entry; the fix is in the parent (or killing the parent)."),
            question("You start a long job over SSH and need to log out. What keeps it running?",
                     ["Ctrl+Z", "Running it with `nohup ... &` (or inside tmux)", "`kill -0`", "Closing the terminal quickly"], 1,
                     "nohup ignores the SIGHUP sent when the session ends; tmux keeps the whole session alive."),
        ],
        solution_language="bash",
    ),
    "linux-systemd": lesson(
        "On almost every modern distribution, systemd starts services, restarts them when they crash, collects their logs and runs scheduled jobs. Manage services with `systemctl`, write a unit file for your own app, read logs with `journalctl`, and schedule work with cron or systemd timers.",
        [
            section(
                "Manage services with systemctl",
                "systemd is PID 1, the first process, and it manages **units**: services, timers, sockets and mounts. `start`, `stop` and `restart` act now; `enable` starts a unit at boot, and `enable --now` does both. `reload` asks a service to re-read its configuration without dropping connections, if it supports that. After creating or editing a unit file, run `daemon-reload` so systemd reads it again.",
                r'''
                systemctl status ssh                        # state, PID, memory and the latest log lines
                sudo systemctl restart nginx                # stop, then start
                sudo systemctl reload nginx                 # re-read the configuration without downtime
                sudo systemctl enable --now shop            # start at boot, and start now
                systemctl is-active shop; systemctl is-enabled shop
                systemctl list-units --type=service --state=failed   # what's broken?
                sudo systemctl daemon-reload                # after creating or editing a unit file
                ''',
                "shell",
            ),
            section(
                "Write a unit file for your app",
                "A service unit in `/etc/systemd/system/` describes how to run your app: as which user, from which directory, with which environment, and what to do when it exits. `Restart=on-failure` brings it back after a crash. Hardening options sandbox the process: `ProtectSystem=strict` makes the file system read-only except for the paths you list. Two details trip people up: `ExecStart` needs an absolute path, and comments must be on their own line, never after a value.",
                r'''
                # /etc/systemd/system/shop.service
                [Unit]
                Description=Shop API (FastAPI and uvicorn)
                After=network-online.target
                Wants=network-online.target

                [Service]
                User=shopapp
                Group=shopapp
                WorkingDirectory=/srv/shop/app
                EnvironmentFile=/srv/shop/.env
                ExecStart=/srv/shop/.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 2
                Restart=on-failure
                RestartSec=3
                # Hardening: no privilege escalation, and a read-only system except the data directory
                NoNewPrivileges=true
                ProtectSystem=strict
                ReadWritePaths=/srv/shop/data
                PrivateTmp=true

                [Install]
                WantedBy=multi-user.target
                ''',
                "ini",
            ),
            section(
                "Read logs with journalctl",
                "Anything a service writes to standard output or standard error goes to the **journal**, so a Python app can simply log to the console. `journalctl -u` filters by unit, `-f` follows, `-n` limits lines, `--since` and `-p` filter by time and priority, and `-b` limits to the current boot. Many programs still write their own files under `/var/log` (nginx, auth.log), which `logrotate` compresses and rotates.",
                r'''
                journalctl -u shop -n 50 --no-pager                  # the last 50 lines from the shop service
                journalctl -u shop -f                                # follow live
                journalctl -u shop --since "1 hour ago" -p warning   # warnings and worse, recently
                journalctl -b -p err                                 # errors since the last boot
                journalctl --disk-usage
                sudo journalctl --vacuum-time=14d                    # delete entries older than 14 days
                sudo tail -f /var/log/nginx/error.log                # a program's own log file
                ''',
                "shell",
            ),
            section(
                "Schedule jobs: cron and systemd timers",
                "**cron** runs commands on a schedule. `crontab -e` edits your table, where each line has five fields (minute, hour, day of month, month, day of week) and a command. Cron jobs run with a minimal environment, so use absolute paths and redirect output to a log; otherwise failures go unnoticed.\n\n"
                "**systemd timers** are the modern alternative: the job is a normal service with logs in the journal, `Persistent=true` catches up on runs missed while the machine was off, and `systemctl list-timers` shows when each will run next.",
                r'''
                # crontab -e    (minute hour day-of-month month day-of-week  command)
                30 2 * * *     /home/asha/bin/backup.sh >> /home/asha/backup.log 2>&1      # every day at 02:30
                */15 * * * *   curl -fsS https://shop.example.com/health > /dev/null || echo "health check failed"
                0 9 * * 1-5    /home/asha/bin/report.sh                                   # 09:00, Monday to Friday
                0 0 1 * *      /home/asha/bin/monthly-cleanup.sh                          # midnight on the 1st of each month
                ''',
                "text",
            ),
        ],
        [
            "`systemctl start/stop/restart/reload/enable --now/status` manage services; run `daemon-reload` after editing units.",
            "A unit file sets the user, working directory, environment, absolute `ExecStart` and restart policy; add hardening options.",
            "Comments in unit files go on their own lines; `systemd-analyze verify` catches mistakes.",
            "Services log to the journal: `journalctl -u NAME -f`, `--since`, `-p err`.",
            "Cron uses five time fields and a minimal environment; systemd timers add logging and catch-up runs.",
        ],
        r'''
        #!/usr/bin/env bash
        # systemd-units.sh - write units for the shop app and its nightly backup, check them,
        # and install them with --install (needs sudo on a server with systemd).
        set -euo pipefail
        mkdir -p deploy && cd deploy

        cat > shop.service <<'EOF'
        [Unit]
        Description=Shop API (FastAPI and uvicorn)
        After=network-online.target
        Wants=network-online.target

        [Service]
        User=shopapp
        WorkingDirectory=/srv/shop/app
        EnvironmentFile=/srv/shop/.env
        ExecStart=/srv/shop/.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
        Restart=on-failure
        RestartSec=3
        NoNewPrivileges=true
        ProtectSystem=strict
        ReadWritePaths=/srv/shop/data

        [Install]
        WantedBy=multi-user.target
        EOF

        cat > shop-backup.service <<'EOF'
        [Unit]
        Description=Back up the shop's data directory

        [Service]
        Type=oneshot
        User=shopapp
        ExecStart=/usr/local/bin/shop-backup
        EOF

        cat > shop-backup.timer <<'EOF'
        [Unit]
        Description=Run the shop backup every night

        [Timer]
        OnCalendar=*-*-* 02:30:00
        # Run at the next boot if the machine was off at 02:30
        Persistent=true
        RandomizedDelaySec=10m

        [Install]
        WantedBy=timers.target
        EOF

        echo "Next two backup times:"
        systemd-analyze calendar --iterations=2 '*-*-* 02:30:00' | grep -E "Next elapse|Iteration"

        echo "Checking the timer (it's valid even before the backup script exists):"
        systemd-analyze verify ./shop-backup.timer ./shop-backup.service 2>&1 | grep -v "is not executable" || true
        echo "Checking the service (expect 'not executable' until the app is installed):"
        systemd-analyze verify ./shop.service 2>&1 || true

        if [[ ${1:-} == --install ]]; then
          sudo cp shop.service shop-backup.service shop-backup.timer /etc/systemd/system/
          sudo systemctl daemon-reload
          sudo systemctl enable --now shop.service shop-backup.timer
          systemctl status shop --no-pager
          systemctl list-timers shop-backup.timer --no-pager
          journalctl -u shop -n 20 --no-pager
        fi
        # The cron equivalent of the timer:   30 2 * * *  /usr/local/bin/shop-backup >> /var/log/shop-backup.log 2>&1
        ''',
        [
            question("You edited /etc/systemd/system/shop.service. What must you run before restarting it?",
                     ["systemctl reboot", "sudo systemctl daemon-reload", "sudo apt update", "journalctl --vacuum"], 1,
                     "daemon-reload makes systemd re-read unit files; otherwise it keeps using the old definition."),
            question("Your FastAPI service writes logs with print() and the logging module to the console. Where do they go under systemd?",
                     ["Nowhere", "To the journal: read them with journalctl -u shop", "To /dev/null", "Only to /var/log/syslog"], 1,
                     "systemd captures standard output and error into the journal, tagged with the unit name."),
            question("What does the cron line `*/15 * * * * /usr/local/bin/check.sh` mean?",
                     ["At 15 minutes past every hour", "Every 15 minutes", "On the 15th of every month", "Every 15 seconds"], 1,
                     "`*/15` in the minute field means every 15th minute: :00, :15, :30 and :45."),
        ],
        solution_language="bash",
    ),
    "linux-networking": lesson(
        "Most production problems eventually become network questions: which address, which port, is it listening, can I reach it, and what does DNS say? Answer them with `ip`, `ss`, `curl`, `nc`, `dig` and the firewall tools.",
        [
            section(
                "Interfaces, addresses and routes",
                "`ip address` lists network interfaces and their addresses, and `ip route` shows where traffic goes, including the **default route** (the gateway for everything else). `127.0.0.1` (localhost) is reachable only from the same machine. Private ranges (`10.x`, `172.16-31.x`, `192.168.x`) aren't routed on the internet. `/etc/hosts` overrides DNS for chosen names, and `/etc/resolv.conf` lists the DNS servers in use.",
                r'''
                ip -brief address            # interfaces and their IP addresses
                ip route                     # the default route is the gateway to everything else
                hostname -I                  # this machine's addresses
                cat /etc/hosts               # local name overrides, checked before DNS
                cat /etc/resolv.conf         # which DNS servers are used
                ''',
                "shell",
            ),
            section(
                "Ports and listening services: ss and lsof",
                "A server **listens** on an address and port. `ss -tulpn` lists listening TCP and UDP sockets with their processes (run it with sudo to see other users' processes); `ss` replaces the older `netstat`. The address matters: a service on `127.0.0.1:8000` accepts only local connections (ideal behind Nginx), while `0.0.0.0:8000` accepts connections on every interface. \"Address already in use\" means another process holds the port, and `ss` or `lsof -i` tells you which.",
                r'''
                ss -tulpn                              # listening sockets and the owning processes
                ss -ltnp 'sport = :8000'               # who listens on port 8000?
                ss -tn state established | head        # current TCP connections
                lsof -nP -iTCP:8000 -sTCP:LISTEN       # the same question, answered by lsof
                # 127.0.0.1:8000  only this machine can connect
                # 0.0.0.0:8000    any IPv4 interface: other machines can connect (if the firewall allows)
                ''',
                "shell",
            ),
            section(
                "Test connectivity: ping, curl, nc and traceroute",
                "`ping` checks basic reachability, though many hosts block it. `curl` is the HTTP Swiss army knife: `-I` fetches headers only, `-v` shows the whole exchange, `-L` follows redirects, `-f` fails on HTTP errors, and `-w` prints timings, which helps split a slow request into DNS, connect and server time. `nc -zv` tests whether a TCP port is open, and `traceroute` (or `mtr`) shows the path packets take.",
                r'''
                ping -c 3 example.com                          # reachability (some hosts block ping)
                curl -I https://example.com                    # response headers only
                curl -sS -X POST http://localhost:8000/api/orders \
                     -H "Content-Type: application/json" -d '{"sku": "notebook", "qty": 2}'
                curl -s -o /dev/null -w "status %{http_code}, dns %{time_namelookup}s, connect %{time_connect}s, total %{time_total}s\n" https://example.com
                nc -zv db.internal 5432                        # is the PostgreSQL port open?
                traceroute example.com                         # the routers on the way (apt install traceroute)
                ''',
                "shell",
            ),
            section(
                "DNS lookups and the firewall",
                "`dig` (from the `dnsutils` package) queries DNS directly: `+short` prints just the answer, a record type such as `MX` or `TXT` selects what to look up, and `@server` asks a specific resolver. `getent hosts` resolves names the way programs do, including `/etc/hosts`. Changes propagate as old records' TTLs expire.\n\n"
                "On Ubuntu servers, `ufw` is a simple front end to the kernel firewall (nftables or iptables). Allow SSH **before** enabling it, or you'll lock yourself out. Cloud providers add their own security groups in front of the server.",
                r'''
                dig +short shop.example.com           # the A record (IP address)
                dig +short MX example.com             # mail servers
                dig @1.1.1.1 shop.example.com         # ask a specific resolver
                getent hosts localhost                # resolve as programs do (including /etc/hosts)
                sudo ufw allow OpenSSH                # first: keep SSH open
                sudo ufw allow 80,443/tcp             # web traffic
                sudo ufw enable && sudo ufw status verbose
                ''',
                "shell",
            ),
        ],
        [
            "`ip address` and `ip route` show addresses and the default gateway; `/etc/hosts` overrides DNS.",
            "`ss -tulpn` (or `lsof -i`) shows which process listens on which port.",
            "`127.0.0.1` accepts only local connections; `0.0.0.0` accepts them on every interface.",
            "`curl -w` timings, `-I` and `-v` diagnose HTTP; `nc -zv` tests TCP ports; `dig` queries DNS.",
            "With `ufw`, allow SSH before enabling the firewall; cloud security groups apply too.",
        ],
        r'''
        #!/usr/bin/env bash
        # network-checks.sh - start a local server, then inspect it like a production service.
        set -euo pipefail
        port=8765
        cd "$(mktemp -d)"
        echo '{"status": "ok"}' > health.json
        python3 -m http.server "$port" --bind 127.0.0.1 > server.log 2>&1 &
        server=$!
        trap 'kill "$server" 2>/dev/null || true' EXIT
        for _ in $(seq 30); do curl -s -o /dev/null "http://127.0.0.1:$port/" && break; sleep 0.2; done

        echo "Who is listening on port $port?"
        ss -ltnp "sport = :$port"
        echo
        echo "The same with lsof:"
        lsof -nP -iTCP:"$port" -sTCP:LISTEN

        echo
        echo "An HTTP check with timings:"
        curl -sS -o /dev/null -w "status %{http_code}, connect %{time_connect}s, total %{time_total}s\n" \
          "http://127.0.0.1:$port/health.json"
        curl -s "http://127.0.0.1:$port/health.json"

        echo "Which ports are open? (Bash can test TCP without extra tools)"
        for p in "$port" 9; do
          if timeout 1 bash -c "</dev/tcp/127.0.0.1/$p" 2>/dev/null; then echo "  port $p: open"; else echo "  port $p: closed"; fi
        done

        echo "Name resolution, the way programs see it:"
        getent hosts localhost
        getent ahostsv4 example.com | head -1 || echo "  (no DNS from this machine)"
        # With dnsutils installed:  dig +short example.com A   and   dig +short MX example.com
        ''',
        [
            question("Your app listens on 127.0.0.1:8000, but another machine can't reach it. Why?",
                     ["Port 8000 is reserved", "127.0.0.1 only accepts connections from the same machine", "curl is missing", "DNS is down"], 1,
                     "Bind to 0.0.0.0 (or put Nginx in front) to accept external connections."),
            question("Which command shows the process listening on TCP port 5432?",
                     ["ping 5432", "ss -ltnp 'sport = :5432'", "dig 5432", "ip route 5432"], 1,
                     "ss lists sockets; -l listening, -t TCP, -n numeric, -p process."),
            question("You're about to enable ufw on a remote server over SSH. What must you do first?",
                     ["Reboot", "Allow SSH (ufw allow OpenSSH), or enabling the firewall will lock you out", "Disable DNS", "Stop nginx"], 1,
                     "Once enabled, ufw drops connections that aren't allowed, including your SSH session's port."),
        ],
        solution_language="bash",
    ),
    "linux-ssh": lesson(
        "SSH is how you reach servers: an encrypted shell, file copies and tunnels, authenticated with keys instead of passwords. Create and protect keys, shorten connections with `~/.ssh/config`, forward ports and jump through bastion hosts, copy files with `scp` and `rsync`, and keep long sessions alive with `tmux`.",
        [
            section(
                "SSH keys",
                "A key pair has a **private key**, which never leaves your machine (`~/.ssh/id_ed25519`, mode 600), and a **public key** (`.pub`) that you put in the server's `~/.ssh/authorized_keys`. `ssh-copy-id` does that for you. Ed25519 keys are short, fast and secure. Protect the private key with a passphrase, and let `ssh-agent` remember it for the session.\n\n"
                "The first time you connect, SSH shows the server's fingerprint and saves it in `~/.ssh/known_hosts`. If it later changes unexpectedly, SSH refuses to connect, because someone may be intercepting the connection.",
                r'''
                ssh-keygen -t ed25519 -C "asha@laptop"              # creates ~/.ssh/id_ed25519 and id_ed25519.pub
                ssh-copy-id deploy@203.0.113.10                     # adds your public key to the server's authorized_keys
                ssh deploy@203.0.113.10                             # log in with the key
                eval "$(ssh-agent -s)" && ssh-add ~/.ssh/id_ed25519 # type the passphrase once per session
                ssh-keygen -lf ~/.ssh/id_ed25519.pub                # the key's fingerprint
                ''',
                "shell",
            ),
            section(
                "~/.ssh/config, tunnels and jump hosts",
                "Give each server a short alias in `~/.ssh/config` with its address, user, port and key; `ssh`, `scp` and `rsync` all read it. `ssh host 'command'` runs a single command remotely. A **local port forward** (`-L 5433:localhost:5432`) makes a remote service, such as a database that only listens on the server, appear on your laptop. **ProxyJump** (`-J`) reaches private servers through a public bastion host.",
                r'''
                cat >> ~/.ssh/config <<'EOF'
                Host shop
                    HostName 203.0.113.10
                    User deploy
                    IdentityFile ~/.ssh/id_ed25519

                Host db-private
                    HostName 10.0.2.15
                    User deploy
                    ProxyJump shop
                EOF
                chmod 600 ~/.ssh/config
                ssh shop                                   # uses the settings above
                ssh shop 'uptime && df -h /'               # run one command remotely
                ssh -L 5433:localhost:5432 shop            # then connect a database tool to localhost:5433
                ssh db-private                             # jumps through shop automatically
                ''',
                "shell",
            ),
            section(
                "Copy files: scp and rsync",
                "`scp` copies files over SSH, which is fine for one file. `rsync` is better for directories: it sends only the differences, can resume, preserves permissions with `-a`, compresses with `-z`, skips files with `--exclude`, and mirrors deletions with `--delete`. Always try `--dry-run` first with `--delete`. A trailing slash matters: `src/` copies the contents of src, while `src` copies the directory itself.",
                r'''
                scp report.pdf shop:/tmp/                              # copy a file to the server
                scp shop:/var/log/nginx/access.log .                   # and back
                rsync -avz --exclude ".venv" --exclude "__pycache__" ./shop/ shop:/srv/shop/app/   # sync only changes
                rsync -avz --delete --dry-run ./site/ shop:/var/www/site/   # preview, including deletions
                rsync -avz --delete ./site/ shop:/var/www/site/             # then do it
                ''',
                "shell",
            ),
            section(
                "Keep sessions alive with tmux",
                "If your connection drops, everything running in that SSH session is killed. **tmux** runs a session on the server that survives disconnects: start one, run a long migration, detach with Ctrl+b then d, log out, and reattach later, even from another computer. It also splits the screen into panes, so you can watch logs while you work.",
                r'''
                tmux new -s deploy          # start a named session on the server
                # ...run something long, then press Ctrl+b, then d, to detach; it's safe to log out
                tmux ls                     # list sessions
                tmux attach -t deploy       # reattach later
                # Inside tmux: Ctrl+b % splits left/right, Ctrl+b " splits top/bottom, Ctrl+b c opens a window
                ''',
                "shell",
            ),
        ],
        [
            "Use Ed25519 keys with a passphrase; the private key stays private (600), and the public key goes in authorized_keys.",
            "`~/.ssh/config` aliases save typing and work with ssh, scp and rsync.",
            "`-L` forwards a remote port to your machine; `ProxyJump` reaches private hosts through a bastion.",
            "rsync sends only changes; preview `--delete` with `--dry-run`, and mind the trailing slash.",
            "Run long jobs on servers inside tmux so a dropped connection doesn't kill them.",
        ],
        r'''
        #!/usr/bin/env bash
        # ssh-practice.sh - keys, host aliases, rsync and tmux, all without a server.   Run: bash ssh-practice.sh
        set -euo pipefail
        work=$(mktemp -d)
        cd "$work"

        # 1. A key pair (for real use, keep the default path ~/.ssh/id_ed25519 and set a passphrase)
        ssh-keygen -t ed25519 -C "asha@laptop" -N "" -f ./id_ed25519 -q
        stat -c '%a %n' id_ed25519 id_ed25519.pub          # 600 for the private key
        ssh-keygen -lf id_ed25519.pub

        # 2. Host aliases, checked with ssh -G (prints the settings ssh would use, without connecting)
        cat > config <<EOF
        Host shop
            HostName 203.0.113.10
            User deploy
            IdentityFile $work/id_ed25519

        Host db-private
            HostName 10.0.2.15
            User deploy
            ProxyJump shop
        EOF
        ssh -G -F config shop | grep -E "^(hostname|user|port) "
        ssh -G -F config db-private | grep -E "^(hostname|proxyjump) "

        # 3. rsync copies only what changed; preview deletions with --dry-run
        mkdir -p site/css site/.venv
        echo "<h1>Shop</h1>" > site/index.html
        echo "body {}" > site/css/app.css
        echo "big" > site/.venv/lib.so
        rsync -a --exclude ".venv" site/ backup/            # trailing slash: copy the contents of site
        echo "<h1>Shop v2</h1>" > site/index.html
        rm site/css/app.css
        echo "Dry run:"
        rsync -av --delete --exclude ".venv" --dry-run site/ backup/ | grep -E "deleting|index.html"
        rsync -a --delete --exclude ".venv" site/ backup/
        echo "Backup now holds:"; find backup -type f

        # 4. A tmux session that keeps running while detached (a private tmux server, -L practice)
        tmux -L practice new-session -d -s deploy 'sleep 30'
        tmux -L practice ls
        tmux -L practice kill-server
        rm -rf "$work"
        ''',
        [
            question("Which file must stay only on your own machine?",
                     ["id_ed25519.pub", "id_ed25519", "authorized_keys", "known_hosts"], 1,
                     "The private key proves your identity; the .pub file is safe to share and goes in authorized_keys."),
            question("What does `ssh -L 5433:localhost:5432 shop` do?",
                     ["Opens port 5433 on the server", "Makes the server's local port 5432 reachable at localhost:5433 on your machine",
                      "Copies a database", "Changes SSH's port"], 1,
                     "Traffic to your local 5433 travels through the SSH connection to localhost:5432 as seen from the server."),
            question("What's the difference between `rsync -a src/ dest/` and `rsync -a src dest/`?",
                     ["None", "With the slash, the contents of src go into dest; without it, dest/src is created",
                      "The slash enables compression", "The slash deletes files"], 1,
                     "A trailing slash on the source means \"the contents of this directory\"."),
        ],
        solution_language="bash",
    ),
    "linux-disks": lesson(
        "Full disks cause outages: databases stop writing, logs vanish and deployments fail. Check free space and inodes, find what's using it, mount a new volume so it survives reboots, and create, list, extract and verify compressed archives.",
        [
            section(
                "How full is it? df, du and inodes",
                "`df -h` shows free space per mounted file system, and `du` measures directories. Starting from the top and drilling down with `du -h --max-depth=1 | sort -h` finds the culprit quickly; `-x` keeps `du` on one file system. Every file also uses an **inode**, and a disk can run out of inodes while showing free space, typically with millions of tiny cache or session files, so check `df -i` too. `lsblk` lists disks and partitions, and `findmnt` shows what's mounted where.",
                r'''
                df -h                                               # free space on each file system
                df -i                                               # free inodes
                du -sh /var/log                                     # total size of one directory
                sudo du -xh --max-depth=1 / 2>/dev/null | sort -h | tail   # the biggest top-level directories
                lsblk                                               # disks and partitions
                findmnt /                                           # which device is mounted at /
                ''',
                "shell",
            ),
            section(
                "Mount a new volume",
                "Cloud servers often get extra block storage for data. Identify the new disk with `lsblk`, create a file system (which **erases** the disk), mount it, and add it to `/etc/fstab` by **UUID** (device names such as `/dev/sdb` can change between boots). The `nofail` option lets the server boot even if the volume is missing, and `mount -a` tests your fstab line now rather than at the next reboot.",
                r'''
                lsblk                                               # find the new, empty disk, e.g. /dev/nvme1n1
                sudo mkfs.ext4 /dev/nvme1n1                         # create a file system (erases the disk!)
                sudo mkdir -p /data && sudo mount /dev/nvme1n1 /data
                sudo blkid /dev/nvme1n1                             # its UUID, which stays the same across reboots
                echo 'UUID=<uuid-from-blkid> /data ext4 defaults,nofail 0 2' | sudo tee -a /etc/fstab
                sudo mount -a && df -h /data                        # test fstab now, not at the next reboot
                ''',
                "shell",
            ),
            section(
                "Archives and compression: tar, gzip and zip",
                "`tar` bundles files into one archive and compresses it: `c` creates, `x` extracts, `t` lists, `z` uses gzip (`J` xz, `--zstd` zstd), `f` names the file, and `-C` changes directory first. In GNU tar, put `--exclude` **before** the paths it should apply to; placed after them it's silently ignored, apart from a warning. `gzip` compresses single files (`zcat` and `zgrep` read them without extracting). Record a checksum with `sha256sum` so you can verify a backup after copying it.",
                r'''
                tar -czf shop-2026-01-10.tar.gz --exclude="shop/.venv" -C /srv shop   # create (exclude first!)
                tar -tzf shop-2026-01-10.tar.gz | head                                # list the contents
                mkdir -p /tmp/restore && tar -xzf shop-2026-01-10.tar.gz -C /tmp/restore   # extract elsewhere
                gzip -k big.log && ls -lh big.log*                     # compress, keeping the original (-k)
                zgrep "ERROR" app.log.2.gz                             # search a compressed log
                sha256sum shop-2026-01-10.tar.gz > SHA256SUMS && sha256sum -c SHA256SUMS
                zip -r site.zip site/ && unzip -l site.zip             # zip files for Windows users (apt install zip)
                ''',
                "shell",
            ),
        ],
        [
            "`df -h` shows free space and `df -i` free inodes; `du -h --max-depth=1 | sort -h` finds what's big.",
            "`lsblk`, `findmnt` and `blkid` describe disks; mount volumes in `/etc/fstab` by UUID with `nofail`.",
            "Test fstab changes with `mount -a` before you reboot.",
            "`tar -czf` creates, `-tzf` lists and `-xzf` extracts; GNU tar's `--exclude` must come before the paths.",
            "Verify archives with `sha256sum -c`, and practise restoring them.",
        ],
        r'''
        #!/usr/bin/env bash
        # disk-backup.sh - check space, find what's big, and make a verified backup.   Run: bash disk-backup.sh
        set -euo pipefail
        cd "$(mktemp -d)"
        mkdir -p shop/app shop/data shop/.venv/lib restore
        head -c 3000000 /dev/urandom > shop/data/uploads.bin       # 3 MB of real data
        head -c 5000000 /dev/zero > shop/.venv/lib/big.so          # 5 MB we don't want in backups
        printf 'print("hello")\n' > shop/app/main.py

        echo "Free space here:  $(df -h . | awk 'NR == 2 { print $4 " of " $2 " free" }')"
        echo "Free inodes here: $(df -i . | awk 'NR == 2 { print $4 }')"
        echo "Biggest directories:"
        du -h --max-depth=2 shop | sort -h | tail -4

        name="shop-$(date +%F).tar.gz"
        tar -czf "$name" --exclude="shop/.venv" shop               # --exclude before the paths
        echo "Archive $name is $(du -h "$name" | cut -f1) and contains:"
        tar -tzf "$name"
        sha256sum "$name" > SHA256SUMS
        sha256sum -c SHA256SUMS                                    # run again after copying it elsewhere
        tar -xzf "$name" -C restore
        diff -r --exclude=.venv shop restore/shop && echo "The restore matches the original (without .venv)"
        ''',
        [
            question("`df -h` shows 40% free, but writes fail with \"No space left on device\". What should you check next?",
                     ["The CPU load", "Free inodes with df -i", "The DNS settings", "The swap size"], 1,
                     "A file system can run out of inodes (millions of small files) while bytes are still free."),
            question("Why add volumes to /etc/fstab by UUID rather than /dev/sdb?",
                     ["UUIDs are shorter", "Device names can change between boots; the UUID identifies the file system itself", "fstab requires it", "It's faster"], 1,
                     "If disks are detected in a different order, /dev/sdb could become another disk."),
            question("Which command creates a gzip-compressed archive of the shop directory without its .venv?",
                     ["tar -xzf shop.tar.gz shop", "tar -czf shop.tar.gz --exclude=shop/.venv shop", "tar -czf shop.tar.gz shop --exclude=shop/.venv", "gzip shop"], 1,
                     "With GNU tar, `--exclude` must come before the paths; placed after `shop` it has no effect."),
        ],
        solution_language="bash",
    ),
    "linux-troubleshooting": lesson(
        "When a server is slow or broken, a calm checklist beats guessing. Read the load average against the CPU count, tell real memory pressure from cache, spot I/O waits, use `dmesg` and the journal, and solve the classic mysteries: the out-of-memory killer, deleted files that still fill the disk, and running out of file descriptors.",
        [
            section(
                "A checklist for a slow server",
                "Work through the resources in order. For CPU, compare the **load average** (processes running or waiting, over 1, 5 and 15 minutes) with the number of CPUs: a load of 8 on 4 CPUs means work is queuing. For memory, read `available` in `free -h`, not `free`, because Linux uses spare RAM as disk cache and gives it back on demand; heavy swapping (`si` and `so` in `vmstat`) means real pressure. For disks, a high `wa` (I/O wait) in `vmstat` and full file systems are the usual suspects. Finally, read the kernel log and the journal for errors.",
                r'''
                uptime                           # load averages for 1, 5 and 15 minutes
                nproc                            # the number of CPUs to compare them with
                free -h                          # look at "available", not "free"
                vmstat 1 5                       # r = runnable, si/so = swapping, wa = waiting for disk
                top -b -n 1 -o %CPU | head -15   # the busiest processes (in top, press P or M to sort)
                df -h && df -i                   # full disks (or inodes) break writes, logs and databases
                sudo dmesg -T | tail -20         # kernel messages: out-of-memory kills, disk errors
                journalctl -p err -b --no-pager  # errors since boot
                ''',
                "shell",
            ),
            section(
                "Out of memory and the OOM killer",
                "When RAM and swap run out, the kernel's **OOM killer** picks a process (usually the biggest) and kills it with SIGKILL, so it vanishes without logging an error. Look for \"Out of memory: Killed process\" in `dmesg`; systemd marks the service as killed by signal 9 or reports an OOM kill. Find out why memory grew (a leak, too many workers, a huge query), and cap the service with `MemoryMax=` in its unit, so one leak can't take down the whole server.",
                r'''
                ps aux --sort=-%mem | head -5                         # the biggest memory users
                sudo dmesg -T | grep -i -E "out of memory|killed process"
                systemctl status shop --no-pager | grep -i -E "oom|signal"
                cat /proc/"$(pgrep -o -f uvicorn)"/oom_score          # higher = more likely to be killed next
                # In the [Service] section of the unit:  MemoryMax=512M
                ''',
                "shell",
            ),
            section(
                "Disk full, but du disagrees",
                "A classic puzzle: `df` says the disk is full, but `du` can't find the files. Someone deleted a large log while a process still had it open. The name is gone, but the data stays on disk until the process closes it. `lsof +L1` lists open files with no remaining names. Restart or reload the process to release the space, or truncate the file through `/proc/<pid>/fd/<n>`. Prevent it with `logrotate` and `copytruncate`, or by signalling the app to reopen its logs.\n\n"
                "The related error \"Too many open files\" means a process hit its file-descriptor limit. Check it in `/proc/<pid>/limits`, look for leaked connections, and raise `LimitNOFILE=` in the unit if needed.",
                r'''
                sudo lsof -nP +L1                             # deleted files still held open
                sudo find /proc/*/fd -lname '*(deleted)' 2>/dev/null   # the same without lsof
                : > "/proc/$PID/fd/$FD"                       # free the space now by truncating the open file
                ulimit -n                                     # this shell's open-file limit
                grep "open files" /proc/"$(pgrep -o -f uvicorn)"/limits
                ls /proc/"$(pgrep -o -f uvicorn)"/fd | wc -l  # how many files it has open right now
                ''',
                "shell",
            ),
            section(
                "Trace what a process is doing",
                "If the logs say nothing, watch the process itself. `strace` shows its system calls: files opened, network calls, and what it's blocked on. `-c` summarises where the time goes, and `-e trace=network` or `-e trace=file` narrows the output. `lsof -p` lists everything a process has open, and `tcpdump` captures its network traffic. These tools need root, and slow the process down, so use them briefly.",
                r'''
                sudo strace -p "$(pgrep -o -f uvicorn)" -f -e trace=network   # a live process's network calls
                strace -c -f python3 slow_script.py                           # count system calls and their time
                strace -e trace=openat python3 -c "import json" 2>&1 | grep json   # which files does it open?
                sudo lsof -p "$(pgrep -o -f uvicorn)" | head                  # everything it has open
                sudo tcpdump -i any port 5432 -c 20                           # packets to and from PostgreSQL
                ''',
                "shell",
            ),
        ],
        [
            "Compare the load average with `nproc`; a load above the CPU count means work is queuing.",
            "Judge memory by `available`, watch swapping (`si`/`so`) and I/O wait (`wa`) in `vmstat`.",
            "The OOM killer leaves traces in `dmesg`; cap services with `MemoryMax=`.",
            "If `df` and `du` disagree, a process holds a deleted file open: find it with `lsof +L1`.",
            "Use `strace`, `lsof -p` and `tcpdump` when logs aren't enough, briefly and as root.",
        ],
        r'''
        #!/usr/bin/env bash
        # triage.sh - a first look at a slow server, then the "disk full but du disagrees" case.
        set -uo pipefail          # no -e: a diagnostic script should keep going when one check fails

        heading() { printf '\n== %s ==\n' "$1"; }

        heading "Load"
        read -r one five fifteen _ < /proc/loadavg
        echo "load averages: $one $five $fifteen on $(nproc) CPUs"
        awk -v avg="$one" -v cpus="$(nproc)" 'BEGIN { print (avg > cpus ? "-> work is queuing for the CPU" : "-> the CPU is keeping up") }'

        heading "Memory"
        free -h | head -2
        awk '/^MemTotal/ { total = $2 } /^MemAvailable/ { printf "available: %.0f%% of RAM\n", 100 * $2 / total }' /proc/meminfo

        heading "Busiest processes"
        ps -eo pid,user,%cpu,%mem,etime,comm --sort=-%cpu | head -6

        heading "Disks"
        df -h -x tmpfs -x devtmpfs 2>/dev/null | head -5
        echo "inodes on /: $(df -i / | awk 'NR == 2 { print $5 " used" }')"

        heading "Recent errors"
        journalctl -p err -n 5 --no-pager 2>/dev/null || echo "(no access to the journal)"

        heading "A deleted file that still uses space"
        dir=$(mktemp -d)
        bash -c 'exec 3> "$1/huge.log"; head -c 20000000 /dev/zero >&3; sleep 30' _ "$dir" &
        writer=$!
        sleep 1
        rm "$dir/huge.log"                                     # someone "cleans up" the log...
        echo "files left in the directory: $(find "$dir" -type f | wc -l), but the data is still on disk:"
        lsof -nP +L1 2>/dev/null | awk -v pid="$writer" '$2 == pid'
        for fd in /proc/"$writer"/fd/*; do
          target=$(readlink "$fd")
          if [[ $target == *"(deleted)"* ]]; then
            echo "PID $writer, fd $(basename "$fd") -> $target: $(stat -Lc %s "$fd") bytes"
          fi
        done
        : > "/proc/$writer/fd/3"                                # truncate it through the open descriptor
        echo "after truncating: $(stat -Lc %s "/proc/$writer/fd/3") bytes"
        kill "$writer"
        wait "$writer" 2>/dev/null
        rm -rf "$dir"
        ''',
        [
            question("A 4-CPU server shows load averages of 12, 11 and 10. What does that suggest?",
                     ["The server is idle", "About three times more work is queued than the CPUs can run", "It has 12 users", "The disk is full"], 1,
                     "Load counts runnable (and uninterruptible) processes; well above the CPU count means waiting."),
            question("`free -h` shows 300 MB free but 5 GB available. Is the server short of memory?",
                     ["Yes, only 300 MB is left", "Probably not: most of the RAM is cache that Linux frees on demand", "Yes, add swap immediately", "Memory can't be measured"], 1,
                     "\"available\" estimates how much memory new work can get, including reclaimable cache."),
            question("`df` shows the disk 100% full, but `du` finds only 20% in use. What's the likely cause?",
                     ["A DNS failure", "A process holds deleted files open (find them with lsof +L1)", "The inode table is corrupt", "du is out of date"], 1,
                     "Deleted-but-open files still use space until the process closes them or is restarted."),
        ],
        solution_language="bash",
    ),
    "linux-bash-basics": lesson(
        "When the same commands keep coming back, put them in a script. Learn the shebang, variables and quoting, arguments and exit codes, conditions with `[[ ]]`, loops, arrays and functions: enough Bash to automate everyday server tasks.",
        [
            section(
                "Your first script: shebang, variables and quoting",
                "A script starts with a **shebang** line, `#!/usr/bin/env bash`, which picks the interpreter. Make it executable with `chmod +x` and run it as `./script.sh`. Assign variables without spaces (`name=value`) and **always quote** expansions (`\"$name\"`); unquoted values are split on spaces and expanded as wildcards, the source of countless bugs. `${var:-default}` supplies a default, `$(command)` captures output, and `$(( ))` does integer arithmetic.",
                r'''
                #!/usr/bin/env bash
                name="Asha"                          # no spaces around =
                greeting="Hello, ${name}!"
                echo "$greeting"                     # always quote variables
                count=$(find /etc -maxdepth 1 | wc -l)
                echo "There are $count entries in /etc"
                echo "Next year is $(( $(date +%Y) + 1 ))"
                echo "Editor: ${EDITOR:-nano}"       # a default when EDITOR is unset or empty
                file="my report.txt"
                touch "$file" && ls -l "$file"       # quoted: one file; unquoted it would be two arguments
                ''',
                "bash",
            ),
            section(
                "Arguments, exit codes and conditions",
                "`$1`, `$2`... are the arguments, `$#` their count, `\"$@\"` all of them (each kept intact) and `$0` the script's name. A script ends with `exit 0` for success or a non-zero code for failure, and error messages go to standard error (`>&2`). `[[ ]]` tests conditions: `-f` (a file exists), `-d` (a directory), `-z` (an empty string), `==` and `!=` (strings, with patterns), `=~` (regular expressions) and `-lt`, `-gt`, `-eq` (numbers). `case` matches patterns.",
                r'''
                #!/usr/bin/env bash
                # usage: ./describe.sh PATH
                if [[ $# -ne 1 ]]; then
                  echo "usage: $0 PATH" >&2          # errors go to standard error
                  exit 2
                fi
                target=$1
                if [[ -d $target ]]; then
                  echo "$target is a directory with $(find "$target" -mindepth 1 -maxdepth 1 | wc -l) entries"
                elif [[ -f $target ]]; then
                  echo "$target is a file of $(stat -c %s "$target") bytes"
                else
                  echo "$target doesn't exist" >&2
                  exit 1
                fi
                case "${target##*.}" in              # the extension
                  py) echo "a Python file" ;;
                  sh) echo "a shell script" ;;
                  *)  echo "something else" ;;
                esac
                ''',
                "bash",
            ),
            section(
                "Loops and arrays",
                "`for` loops over words, globs or arrays; `while` loops while a condition holds, and `while IFS= read -r` reads input line by line. Loop over globs (`/etc/*.conf`), never over `ls` output. Arrays hold lists (`\"${arr[@]}\"` expands every element, quoted), and associative arrays (`declare -A`) act as dictionaries.",
                r'''
                #!/usr/bin/env bash
                for file in /etc/*.conf; do                    # a glob, not `ls` output
                  echo "config: $(basename "$file")"
                done | head -3

                services=(nginx postgresql redis)              # an array
                for svc in "${services[@]}"; do echo "checking $svc"; done
                echo "${#services[@]} services"

                declare -A port=([http]=80 [https]=443)        # an associative array
                for name in "${!port[@]}"; do echo "$name -> ${port[$name]}"; done

                for ((i = 1; i <= 3; i++)); do echo "attempt $i"; done

                printf 'asha,asha@example.com\nben,ben@example.com\n' > users.csv
                while IFS=, read -r user email; do             # read a CSV line by line
                  echo "$user <$email>"
                done < users.csv
                ''',
                "bash",
            ),
            section(
                "Functions",
                "Functions group commands under a name and are called like commands. Use `local` for their variables. A function's `return` value is an exit status (0 for true or success), so return data by printing it and capturing it with `$(...)`. Put shared functions in a file and load them with `source lib.sh`.",
                r'''
                #!/usr/bin/env bash
                log() {                                 # call it like a command
                  echo "$(date '+%H:%M:%S') $*"
                }
                is_port_open() {                        # returns 0 (true) or 1 (false), like a command
                  local host=$1 port=$2
                  timeout 1 bash -c "</dev/tcp/$host/$port" 2>/dev/null
                }
                largest_file() {                        # "returns" data by printing it
                  find "$1" -type f -printf '%s %p\n' 2>/dev/null | sort -rn | head -1
                }
                log "starting"
                if is_port_open localhost 22; then log "SSH is listening"; else log "nothing on port 22"; fi
                log "largest file in /etc: $(largest_file /etc)"
                ''',
                "bash",
            ),
        ],
        [
            "Start scripts with `#!/usr/bin/env bash`, make them executable, and quote every expansion.",
            "`$1`, `$#` and `\"$@\"` are the arguments; exit 0 for success, non-zero for failure, and send errors to `>&2`.",
            "`[[ ]]` tests files (`-f`, `-d`), strings (`==`, `-z`, `=~`) and numbers (`-lt`, `-eq`).",
            "Loop over globs and arrays, never over `ls` output; `while IFS= read -r` reads lines safely.",
            "Functions use `local` variables and return data by printing it.",
        ],
        r'''
        #!/usr/bin/env bash
        # largest.sh DIR [COUNT] - report the largest files under a directory.
        # Run without arguments for a demo:  bash largest.sh
        set -euo pipefail

        usage() { echo "usage: $(basename "$0") DIR [COUNT]" >&2; exit 2; }

        human() { numfmt --to=iec --suffix=B "$1"; }      # 1536 -> 1.5KB

        report() {
          [[ $# -ge 1 && $# -le 2 ]] || usage
          local dir=$1 count=${2:-5}
          [[ -d $dir ]] || { echo "error: '$dir' is not a directory" >&2; exit 1; }
          [[ $count =~ ^[1-9][0-9]*$ ]] || { echo "error: COUNT must be a positive whole number" >&2; exit 2; }

          echo "Largest $count files under $dir:"
          local rank=0 size path
          while IFS=$'\t' read -r size path; do
            rank=$((rank + 1))
            printf '%2d. %8s  %s\n' "$rank" "$(human "$size")" "$path"
          done < <(find "$dir" -type f -printf '%s\t%p\n' 2>/dev/null | sort -rn | head -n "$count")
          (( rank > 0 )) || echo "  (no files)"
        }

        if [[ $# -gt 0 ]]; then
          report "$@"
          exit 0
        fi

        # Demo: build a sample directory and report on it
        demo=$(mktemp -d)
        mkdir -p "$demo/logs" "$demo/media"
        head -c 2500000 /dev/zero > "$demo/media/launch video.mp4"     # a name with a space
        head -c 800000 /dev/zero > "$demo/logs/app.log"
        head -c 120000 /dev/zero > "$demo/logs/old.log"
        echo "hi" > "$demo/notes.txt"
        report "$demo" 3
        ( report "$demo/missing" ) || echo "(exit status $?)"
        ( report "$demo" zero ) || echo "(exit status $?)"
        rm -rf "$demo"
        ''',
        [
            question("Why write `rm \"$file\"` instead of `rm $file`?",
                     ["It's faster", "Unquoted, a name with spaces or wildcards splits into several arguments, possibly deleting the wrong files",
                      "Quotes make rm ask for confirmation", "There's no difference"], 1,
                     "Quoting keeps the value as one argument and stops glob expansion."),
            question("A script is run as `./deploy.sh staging \"v1.2 beta\"`. What is `$#`?",
                     ["1", "2", "3", "4"], 1,
                     "The quoted \"v1.2 beta\" is a single argument, so there are two."),
            question("How should a Bash function hand a computed value back to its caller?",
                     ["return \"$value\"", "Print it with echo and capture it with $(...)", "Set $0", "Write it to /proc"], 1,
                     "`return` only sets an exit status from 0 to 255; data is passed by printing it."),
        ],
        solution_language="bash",
    ),
    "linux-bash-robust": lesson(
        "Scripts that run from cron or in CI must fail loudly and clean up after themselves. Use strict mode, parse options with `getopts`, clean up with `trap`, prevent overlapping runs with `flock`, log with timestamps, and debug and lint with `bash -x` and ShellCheck. Know when to switch to Python.",
        [
            section(
                "Strict mode: set -euo pipefail",
                "By default Bash carries on after errors. `set -e` exits when a command fails, `-u` treats unset variables as errors (catching typos such as `$BACKUP_DRI`), and `-o pipefail` makes a pipeline fail when any part fails, not just the last.\n\n"
                "Know the exceptions. `-e` doesn't trigger inside `if` conditions or before `&&` and `||`, and a command that normally \"fails\" (`grep` with no match exits 1) needs `|| true`. With pipefail, `producer | head -1` can fail when `head` closes the pipe early (SIGPIPE), so avoid that pattern on large outputs.",
                r'''
                #!/usr/bin/env bash
                set -euo pipefail          # stop on errors, unset variables and failures inside pipelines

                backup_dir=${BACKUP_DIR:?BACKUP_DIR must be set}     # a clear error if it's missing
                if ! grep -q "ready" status.txt; then                # a failing condition doesn't stop the script
                  echo "not ready yet"
                fi
                errors=$(grep -c "ERROR" app.log || true)            # grep exits 1 with no matches: allow it
                echo "backing up to $backup_dir ($errors errors so far)"
                ''',
                "bash",
            ),
            section(
                "Options with getopts and a usage message",
                "`getopts` parses short options such as `-k 7 -n`. A leading `:` in its option string lets you report missing values yourself, `OPTARG` holds an option's value, and `shift $((OPTIND - 1))` leaves only the positional arguments. Validate everything, and print a usage message to standard error with exit code 2 on bad input. Long options (`--keep`) need a manual `while`/`case` loop.",
                r'''
                #!/usr/bin/env bash
                usage() {
                  echo "usage: $(basename "$0") [-k KEEP] [-n] SOURCE_DIR BACKUP_DIR" >&2
                  exit 2
                }
                keep=7
                dry_run=false
                while getopts ":k:nh" opt; do
                  case $opt in
                    k) keep=$OPTARG ;;
                    n) dry_run=true ;;
                    h) usage ;;
                    :) echo "option -$OPTARG needs a value" >&2; usage ;;
                    *) echo "unknown option -$OPTARG" >&2; usage ;;
                  esac
                done
                shift $((OPTIND - 1))
                [[ $# -eq 2 ]] || usage
                [[ $keep =~ ^[0-9]+$ ]] || { echo "KEEP must be a number" >&2; exit 2; }
                echo "source=$1 dest=$2 keep=$keep dry_run=$dry_run"
                ''',
                "bash",
            ),
            section(
                "Clean up with trap, and lock with flock",
                "`mktemp` creates private temporary files and directories, and `trap '...' EXIT` removes them however the script ends: success, error or Ctrl+C. Cron happily starts a new run while the last one is still going, so take a lock: `flock -n` on a file descriptor fails immediately if another copy holds it, and the lock is released automatically when the script exits. Write logs with timestamps to standard error or a file, so standard output stays clean for data.",
                r'''
                #!/usr/bin/env bash
                set -euo pipefail
                tmp=$(mktemp -d)                              # a private temporary directory
                trap 'rm -rf "$tmp"' EXIT                     # cleaned up even after an error or Ctrl+C

                exec 9> /tmp/backup.lock                      # open the lock file on file descriptor 9
                if ! flock -n 9; then                         # only one copy may run at a time
                  echo "another backup is still running" >&2
                  exit 1
                fi

                log() { printf '%s %s\n' "$(date -Is)" "$*" >&2; }
                log "backup started, working in $tmp"
                ''',
                "bash",
            ),
            section(
                "Debug, lint, and know when to switch",
                "`bash -n` checks syntax without running anything, and `bash -x` (or `set -x` inside the script) prints each command as it runs; a custom `PS4` adds file and line numbers. **ShellCheck** catches the classic mistakes: unquoted variables, loops over `ls`, `cd` without error handling, and misused `[ ]`. Run it in your editor and in CI.\n\n"
                "Bash is ideal for gluing commands together. Once a script needs data structures, JSON, real error handling or more than about a hundred lines, rewrite it in Python.",
                r'''
                bash -n backup.sh                                   # syntax check only
                bash -x backup.sh src dest                          # trace every command
                PS4='+ ${BASH_SOURCE}:${LINENO}: ' bash -x backup.sh src dest   # ...with file and line numbers
                shellcheck backup.sh                                # lint (apt install shellcheck)
                # SC2086: Double quote to prevent globbing and word splitting.   rm $file  ->  rm "$file"
                ''',
                "shell",
            ),
        ],
        [
            "`set -euo pipefail` stops on errors, unset variables and pipeline failures; know its exceptions (`if`, `||`, grep's exit 1).",
            "Parse options with `getopts`, validate input, and print usage to standard error with exit code 2.",
            "`mktemp` plus `trap '...' EXIT` guarantees cleanup; `flock -n` prevents overlapping cron runs.",
            "Log with timestamps to standard error; keep standard output for data.",
            "Use `bash -n`, `bash -x` and ShellCheck; move to Python when a script outgrows Bash.",
        ],
        r'''
        #!/usr/bin/env bash
        # backup.sh - archive a directory, keep the newest KEEP archives, and never run twice at once.
        # usage: backup.sh [-k KEEP] [-n] SOURCE_DIR BACKUP_DIR      (no arguments: run a demo)
        set -euo pipefail
        SCRIPT=$(basename "$0")
        readonly SCRIPT

        log() { printf '%s [%s] %s\n' "$(date '+%F %T')" "$SCRIPT" "$*" >&2; }
        die() { log "ERROR: $*"; exit 1; }
        usage() {
          echo "usage: $SCRIPT [-k KEEP] [-n] SOURCE_DIR BACKUP_DIR" >&2
          echo "  -k KEEP  how many backups to keep (default 7)   -n  dry run" >&2
          exit 2
        }

        if [[ $# -eq 0 ]]; then                                    # demo mode
          demo=$(mktemp -d)
          mkdir -p "$demo/shop/data" && echo "order,total" > "$demo/shop/data/orders.csv"
          for _ in 1 2 3; do bash "$0" -k 2 "$demo/shop" "$demo/backups"; done
          bash "$0" -n -k 1 "$demo/shop" "$demo/backups"
          echo "backups kept:" && ls "$demo/backups"
          bash "$0" -k abc "$demo/shop" "$demo/backups" || echo "(rejected with exit status $?)"
          rm -rf "$demo"
          exit 0
        fi

        keep=7
        dry_run=false
        while getopts ":k:nh" opt; do
          case $opt in
            k) keep=$OPTARG ;;
            n) dry_run=true ;;
            h) usage ;;
            :) log "option -$OPTARG needs a value"; usage ;;
            *) log "unknown option -$OPTARG"; usage ;;
          esac
        done
        shift $((OPTIND - 1))
        [[ $# -eq 2 ]] || usage
        src=${1%/} dest=$2
        [[ $keep =~ ^[1-9][0-9]*$ ]] || die "KEEP must be a positive number, got '$keep'"
        [[ -d $src ]] || die "source '$src' is not a directory"
        mkdir -p "$dest"

        exec 9> "$dest/.backup.lock"
        flock -n 9 || die "another backup into $dest is still running"

        tmp=$(mktemp -d)
        trap 'rm -rf "$tmp"' EXIT

        base=$(basename "$src")
        name="$base-$(date +%Y%m%d-%H%M%S-%3N).tar.gz"            # milliseconds keep names in time order
        if $dry_run; then
          log "dry run: would create $dest/$name"
        else
          tar -czf "$tmp/$name" -C "$(dirname "$src")" "$base"
          tar -tzf "$tmp/$name" > /dev/null || die "the new archive is unreadable"
          mv "$tmp/$name" "$dest/$name"                           # it only appears once complete
          log "created $name ($(du -h "$dest/$name" | cut -f1))"
        fi

        mapfile -t old < <(find "$dest" -maxdepth 1 -name "$base-*.tar.gz" -printf '%f\n' | sort -r | tail -n +"$((keep + 1))")
        for file in "${old[@]}"; do
          if $dry_run; then log "dry run: would delete $file"; else rm -- "$dest/$file" && log "deleted old backup $file"; fi
        done
        ''',
        [
            question("With `set -e`, why does `count=$(grep -c ERROR app.log)` stop the script when there are no errors?",
                     ["grep -c is invalid", "grep exits with status 1 when nothing matches, which set -e treats as a failure",
                      "count is a reserved word", "set -e forbids command substitution"], 1,
                     "Add `|| true` (or handle the status explicitly) for commands whose non-zero status is normal."),
            question("A backup script runs from cron every 10 minutes but sometimes takes 15. How do you stop runs from overlapping?",
                     ["Run it less often", "Take a lock with flock -n at the start, and exit if another run holds it", "Use set -x", "Add sleep 600"], 1,
                     "flock gives mutual exclusion; the lock is released automatically when the process exits."),
            question("What does `trap 'rm -rf \"$tmp\"' EXIT` guarantee?",
                     ["The script never fails", "The temporary directory is removed however the script ends", "The script runs as root", "Errors are hidden"], 1,
                     "An EXIT trap runs on normal exit, on errors under set -e, and after signals such as Ctrl+C."),
        ],
        solution_language="bash",
    ),
    "linux-deploy": lesson(
        "Put it all together by deploying a FastAPI app on a fresh Ubuntu server: a personal sudo user, key-only SSH, a firewall and automatic security updates, the app under systemd as its own user, Nginx in front with HTTPS from Let's Encrypt, and a deploy script that rolls back when the health check fails.",
        [
            section(
                "Prepare and secure a fresh server",
                "Log in as root once, create a personal user with sudo rights, and copy your SSH key to it. Then lock down SSH: keys only, and no root login. Ubuntu reads files in `/etc/ssh/sshd_config.d/` first and keeps the first value it finds for each setting, so a drop-in file named `00-...` wins over cloud defaults that may enable passwords. Test the configuration with `sshd -t` and **keep your current session open** until a new login works.\n\n"
                "Then enable the firewall (SSH first), automatic security updates and `fail2ban`, which bans IP addresses that keep failing to log in.",
                r'''
                # As root on a new Ubuntu server
                adduser deploy && usermod -aG sudo deploy                     # a personal user with sudo
                rsync --archive --chown=deploy:deploy ~/.ssh /home/deploy     # reuse root's authorised keys
                cat > /etc/ssh/sshd_config.d/00-hardening.conf <<'EOF'
                PasswordAuthentication no
                PermitRootLogin no
                EOF
                sshd -t && systemctl reload ssh        # test first; keep this session open until a new login works
                ufw allow OpenSSH && ufw --force enable
                apt update && apt install -y unattended-upgrades fail2ban
                dpkg-reconfigure -f noninteractive unattended-upgrades
                ''',
                "shell",
            ),
            section(
                "Run the app with systemd",
                "Run the app as a dedicated service account that owns its directory, from a virtual environment, with secrets in a `.env` file only that account can read. Give it the unit file from the systemd lesson, listening on `127.0.0.1:8000`: only Nginx should talk to it.",
                r'''
                sudo apt install -y python3-venv git nginx
                sudo useradd --system --create-home --home-dir /srv/shop --shell /usr/sbin/nologin shopapp
                sudo -u shopapp git clone https://github.com/you/shop.git /srv/shop/app
                sudo -u shopapp python3 -m venv /srv/shop/.venv
                sudo -u shopapp /srv/shop/.venv/bin/pip install -r /srv/shop/app/requirements.txt
                sudo install -d -o shopapp -g shopapp /srv/shop/data
                sudo install -m 600 -o shopapp -g shopapp /dev/null /srv/shop/.env   # then add the secrets
                sudo cp /srv/shop/app/deploy/shop.service /etc/systemd/system/
                sudo systemctl daemon-reload && sudo systemctl enable --now shop
                curl -fsS http://127.0.0.1:8000/api/health         # {"status":"ok"}
                ''',
                "shell",
            ),
            section(
                "Nginx as a reverse proxy, with HTTPS",
                "Nginx accepts public traffic on ports 80 and 443, terminates TLS, serves static files and forwards requests to the app. Put the site in `/etc/nginx/sites-available/shop`, enable it with a symlink in `sites-enabled`, then check and reload: `sudo nginx -t && sudo systemctl reload nginx`. Open the firewall with `sudo ufw allow 'Nginx Full'`.\n\n"
                "For HTTPS, point your domain's DNS A record at the server, then run `sudo certbot --nginx -d shop.example.com --redirect` (from the `certbot` and `python3-certbot-nginx` packages). Certbot gets a free Let's Encrypt certificate, edits the Nginx config, and installs a timer that renews it; `sudo certbot renew --dry-run` tests renewal. The `X-Forwarded-*` headers tell the app the real client IP and scheme; start uvicorn with `--proxy-headers` to trust them.",
                r'''
                # /etc/nginx/sites-available/shop
                server {
                    listen 80;
                    server_name shop.example.com;
                    client_max_body_size 10m;

                    location / {
                        proxy_pass http://127.0.0.1:8000;
                        proxy_set_header Host $host;
                        proxy_set_header X-Real-IP $remote_addr;
                        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
                        proxy_set_header X-Forwarded-Proto $scheme;
                    }
                }
                ''',
                "nginx",
            ),
            section(
                "Deploy updates and roll back",
                "Automate deployments so every release goes out the same way: fetch the code, check out a tagged version, install dependencies, restart, then confirm with a health check. If the check fails, roll back to the previous commit automatically. Run the script from CI over SSH, or by hand.",
                r'''
                #!/usr/bin/env bash
                # deploy.sh TAG - run on the server by the deploy user
                set -euo pipefail
                tag=${1:?usage: deploy.sh TAG}
                app=/srv/shop/app
                as_app() { sudo -u shopapp "$@"; }
                previous=$(as_app git -C "$app" rev-parse HEAD)

                release() {
                  as_app git -C "$app" fetch --tags --quiet
                  as_app git -C "$app" checkout --quiet "$1"
                  as_app /srv/shop/.venv/bin/pip install --quiet -r "$app/requirements.txt"
                  sudo systemctl restart shop
                }
                healthy() {
                  for _ in 1 2 3 4 5; do
                    curl -fsS --max-time 2 http://127.0.0.1:8000/api/health > /dev/null && return 0
                    sleep 2
                  done
                  return 1
                }

                release "$tag"
                if healthy; then
                  echo "deployed $tag"
                else
                  echo "health check failed: rolling back to $previous" >&2
                  release "$previous"
                  exit 1
                fi
                ''',
                "bash",
            ),
        ],
        [
            "Use a personal sudo user, key-only SSH without root login (a `00-` drop-in), and keep a session open while testing.",
            "Enable ufw (SSH first), unattended security upgrades and fail2ban on every server.",
            "Run the app as its own system user, from a virtualenv, under systemd, listening on 127.0.0.1.",
            "Nginx proxies public traffic to the app; Certbot adds HTTPS and renews it automatically.",
            "Deploy with a script: check out a tag, install, restart, health check, and roll back on failure.",
        ],
        r'''
        #!/usr/bin/env bash
        # provision.sh DOMAIN - set up a fresh Ubuntu server for the shop app.   Run as root.
        set -euo pipefail
        domain=${1:?usage: provision.sh DOMAIN}
        [[ $EUID -eq 0 ]] || { echo "run as root: sudo bash provision.sh $domain" >&2; exit 1; }

        # 1. A personal sudo user with root's SSH keys
        id deploy &>/dev/null || adduser --gecos "" deploy           # asks for a password (used for sudo)
        usermod -aG sudo deploy
        install -d -m 700 -o deploy -g deploy /home/deploy/.ssh
        install -m 600 -o deploy -g deploy /root/.ssh/authorized_keys /home/deploy/.ssh/authorized_keys

        # 2. SSH: keys only, no root login
        printf 'PasswordAuthentication no\nPermitRootLogin no\n' > /etc/ssh/sshd_config.d/00-hardening.conf
        sshd -t && systemctl reload ssh

        # 3. Packages, firewall and automatic security updates
        apt-get update
        apt-get install -y ufw unattended-upgrades fail2ban nginx python3-venv git certbot python3-certbot-nginx
        ufw allow OpenSSH
        ufw allow 'Nginx Full'
        ufw --force enable
        dpkg-reconfigure -f noninteractive unattended-upgrades

        # 4. The app: a service account, code, virtualenv, data directory and secrets file
        id shopapp &>/dev/null || useradd --system --create-home --home-dir /srv/shop --shell /usr/sbin/nologin shopapp
        [[ -d /srv/shop/app ]] || sudo -u shopapp git clone https://github.com/you/shop.git /srv/shop/app
        sudo -u shopapp python3 -m venv /srv/shop/.venv
        sudo -u shopapp /srv/shop/.venv/bin/pip install --quiet -r /srv/shop/app/requirements.txt
        install -d -o shopapp -g shopapp /srv/shop/data
        [[ -f /srv/shop/.env ]] || install -m 600 -o shopapp -g shopapp /dev/null /srv/shop/.env

        # 5. systemd
        cp /srv/shop/app/deploy/shop.service /etc/systemd/system/shop.service
        systemctl daemon-reload
        systemctl enable --now shop

        # 6. Nginx and HTTPS
        cat > /etc/nginx/sites-available/shop <<EOF
        server {
            listen 80;
            server_name $domain;
            location / {
                proxy_pass http://127.0.0.1:8000;
                proxy_set_header Host \$host;
                proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
                proxy_set_header X-Forwarded-Proto \$scheme;
            }
        }
        EOF
        ln -sf /etc/nginx/sites-available/shop /etc/nginx/sites-enabled/shop
        rm -f /etc/nginx/sites-enabled/default
        nginx -t && systemctl reload nginx
        certbot --nginx -d "$domain" --non-interactive --agree-tos -m "admin@$domain" --redirect

        # 7. Smoke test
        curl -fsS "https://$domain/api/health" && echo "  <- $domain is live"
        ''',
        [
            question("Why keep your current SSH session open after changing sshd's configuration?",
                     ["sshd needs it", "If the new configuration locks you out, the open session lets you fix it", "It speeds up the reload", "To keep the firewall open"], 1,
                     "A mistake in sshd settings can block new logins; an existing session survives a reload."),
            question("Why should the app listen on 127.0.0.1:8000 rather than 0.0.0.0:8000 behind Nginx?",
                     ["It's faster", "So only Nginx (on the same machine) can reach it, never the internet directly", "uvicorn requires it", "For HTTPS"], 1,
                     "All public traffic then goes through Nginx, which handles TLS, limits and headers."),
            question("What does `sudo certbot --nginx -d shop.example.com --redirect` do?",
                     ["Installs Nginx", "Gets a Let's Encrypt certificate, configures Nginx for HTTPS and redirects HTTP to HTTPS", "Opens port 443 in ufw", "Renews DNS"], 1,
                     "Certbot also sets up automatic renewal; test it with certbot renew --dry-run."),
        ],
        solution_language="bash",
    ),
}

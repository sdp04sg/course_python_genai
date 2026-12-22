from app.content._build import lesson, question, section

CONTENT = {
    "dsa-big-o": lesson(
        "Big-O describes how an algorithm's work grows as its input grows. It lets you compare approaches before you write them.",
        [
            section(
                "Common growth rates",
                "Count the steps relative to the input size n and keep only the fastest-growing term. O(1) is constant, O(log n) halves the work each step, O(n) is one pass, O(n log n) is efficient sorting, and O(n²) usually means nested loops over the same data. Constants are dropped: 3n + 5 is O(n).",
                r"""
                def first(items):                  # O(1): one step, whatever the size
                    return items[0]


                def total(items):                  # O(n): one pass
                    result = 0
                    for x in items:
                        result += x
                    return result


                def has_pair_sum(items, target):   # O(n^2): checks every pair
                    for i in range(len(items)):
                        for j in range(i + 1, len(items)):
                            if items[i] + items[j] == target:
                                return True
                    return False
                """,
            ),
            section(
                "Measure with timeit",
                "Big-O predicts growth; `timeit` measures real time. Double n and watch: O(n) code roughly doubles, O(n²) code roughly quadruples. Space complexity counts extra memory in the same way.",
                r"""
                import timeit

                for n in (1_000, 2_000, 4_000):
                    data = list(range(n))
                    seconds = timeit.timeit(lambda: has_pair_sum(data, -1), number=3)
                    print(n, round(seconds, 3))
                """,
            ),
        ],
        [
            "Big-O keeps the fastest-growing term and drops constants.",
            "Nested loops over the same input usually mean O(n²).",
            "Confirm your analysis by timing the code with `timeit` at several sizes.",
        ],
        r"""
        import timeit


        def dupes_nested(items):      # O(n^2) time, O(1) extra space
            return any(items[i] == items[j]
                       for i in range(len(items))
                       for j in range(i + 1, len(items)))


        def dupes_sorted(items):      # O(n log n) time, O(n) space
            s = sorted(items)
            return any(a == b for a, b in zip(s, s[1:]))


        def dupes_set(items):         # O(n) time, O(n) space
            return len(set(items)) != len(items)


        data = list(range(3_000))     # no duplicates: the worst case
        for fn in (dupes_nested, dupes_sorted, dupes_set):
            print(fn.__name__, round(timeit.timeit(lambda: fn(data), number=3), 4))
        """,
        [
            question("What is the Big-O of `3n² + 100n + 7`?", ["O(n)", "O(n²)", "O(3n²)", "O(n³)"], 1,
                     "Keep the fastest-growing term (n²) and drop constant factors."),
            question("Binary search halves the remaining items at each step. Its complexity is…", ["O(1)", "O(log n)", "O(n)", "O(n log n)"], 1,
                     "Halving n repeatedly reaches 1 after about log₂(n) steps."),
            question("An O(n²) function takes 1 second for n = 1,000. Roughly how long for n = 2,000?", ["1 s", "2 s", "4 s", "8 s"], 2,
                     "Doubling n multiplies n² by 4."),
        ],
    ),
    "dsa-builtins": lesson(
        "Python's built-in types have very different costs. Knowing them is the quickest way to speed up real code.",
        [
            section(
                "A cost cheat sheet",
                "**list**: indexing O(1), append and pop at the end O(1), insert or pop at the front O(n), `x in list` O(n).\n\n"
                "**dict** and **set** are hash tables: lookup, insert and delete are O(1) on average.\n\n"
                "**collections.deque**: append and pop at both ends O(1), but indexing into the middle is O(n).",
                r"""
                from collections import deque

                items = [1, 2, 3]
                items.append(4)        # O(1) amortised
                items.pop()            # O(1): from the end
                items.insert(0, 0)     # O(n): shifts every element
                items.pop(0)           # O(n)

                queue = deque([1, 2, 3])
                queue.appendleft(0)    # O(1)
                queue.popleft()        # O(1)
                """,
            ),
            section(
                "Membership: list vs set",
                "`x in list` checks items one by one; `x in set` hashes x and jumps straight to it. If you test membership inside a loop, convert the list to a set once, first.",
                r"""
                import timeit

                numbers = list(range(100_000))
                as_set = set(numbers)
                print(timeit.timeit(lambda: 99_999 in numbers, number=1_000))   # O(n): slow
                print(timeit.timeit(lambda: 99_999 in as_set, number=1_000))    # O(1): fast
                """,
            ),
        ],
        [
            "Avoid `list.insert(0, x)` and `list.pop(0)` in loops; use a deque.",
            "Use a set or dict for repeated membership tests.",
            "`sorted()` and `list.sort()` cost O(n log n).",
        ],
        r"""
        import timeit
        from collections import deque

        N = 50_000
        as_list, as_set = list(range(N)), set(range(N))
        print("list membership:", timeit.timeit(lambda: N - 1 in as_list, number=200))
        print("set membership: ", timeit.timeit(lambda: N - 1 in as_set, number=200))


        def fill_list():
            items = []
            for i in range(N):
                items.insert(0, i)      # O(n) each time -> O(n^2) overall


        def fill_deque():
            items = deque()
            for i in range(N):
                items.appendleft(i)     # O(1) each time -> O(n) overall


        print("list front inserts: ", timeit.timeit(fill_list, number=1))
        print("deque front inserts:", timeit.timeit(fill_deque, number=1))
        """,
        [
            question("What is the average cost of `key in my_dict`?", ["O(1)", "O(log n)", "O(n)", "O(n²)"], 0,
                     "Dicts are hash tables, so a lookup jumps straight to the right slot on average."),
            question("Which list operation is O(n)?", ["items[5]", "items.append(x)", "items.pop()", "items.pop(0)"], 3,
                     "Removing the first item shifts every remaining element one place to the left."),
            question("You need a first-in, first-out queue with fast adds and removes. Use…", ["a list with pop(0)", "collections.deque", "a set", "a string"], 1,
                     "deque supports O(1) append and popleft, which is exactly what a queue needs."),
        ],
    ),
    "dsa-arrays": lesson(
        "Two pointers and sliding windows turn many O(n²) array problems into a single O(n) pass.",
        [
            section(
                "Two pointers",
                "On a sorted list, start one pointer at each end. If the pair's sum is too small, move the left pointer right; if it's too big, move the right pointer left. Each step rules out one candidate, so the loop is O(n).",
                r"""
                def pair_with_sum(nums: list[int], target: int) -> tuple[int, int] | None:
                    left, right = 0, len(nums) - 1
                    while left < right:
                        total = nums[left] + nums[right]
                        if total == target:
                            return nums[left], nums[right]
                        if total < target:
                            left += 1
                        else:
                            right -= 1
                    return None


                print(pair_with_sum([1, 3, 4, 6, 9], 10))   # (1, 9)
                """,
            ),
            section(
                "Sliding windows",
                "Keep a window over part of the list. Grow it on the right, and when it breaks a rule, shrink it from the left. Each index enters and leaves the window once, so the whole scan is O(n). A fixed-size window simply adds the new item and removes the old one.",
                r"""
                def max_window_sum(nums: list[int], k: int) -> int:
                    window = sum(nums[:k])
                    best = window
                    for right in range(k, len(nums)):
                        window += nums[right] - nums[right - k]   # slide by one
                        best = max(best, window)
                    return best


                print(max_window_sum([2, 1, 5, 1, 3, 2], 3))   # 9 (5 + 1 + 3)
                """,
            ),
        ],
        [
            "Two pointers work when the data is sorted or the pointers only ever move in one direction.",
            "A sliding window reuses the previous window's work instead of recomputing it.",
            "Both patterns typically turn O(n²) into O(n).",
        ],
        r"""
        def longest_unique_substring(text: str) -> int:
            last_seen: dict[str, int] = {}
            left = best = 0
            for right, char in enumerate(text):
                if char in last_seen and last_seen[char] >= left:
                    left = last_seen[char] + 1      # shrink past the earlier copy
                last_seen[char] = right
                best = max(best, right - left + 1)
            return best


        assert longest_unique_substring("abcabcbb") == 3   # "abc"
        assert longest_unique_substring("bbbb") == 1
        assert longest_unique_substring("") == 0
        # pair_with_sum from the lesson solves the first part of the exercise.
        """,
        [
            question("Why does the two-pointer pair search need a sorted list?", ["So it uses less memory", "So moving a pointer predictably makes the sum bigger or smaller", "Python requires it", "It doesn't"], 1,
                     "Sorting guarantees that moving left increases the sum and moving right decreases it."),
            question("What is the time complexity of the sliding-window maximum sum?", ["O(k)", "O(n)", "O(n·k)", "O(n²)"], 1,
                     "Each step adds one item and removes one, so the scan is a single pass."),
            question("In the longest-unique-substring window, what happens when a character repeats inside the window?", ["Reset both pointers to 0", "Move left to just after the earlier copy", "Move right back", "Stop the scan"], 1,
                     "Moving left past the earlier copy restores the 'no repeats' rule while keeping as much of the window as possible."),
        ],
    ),
    "dsa-stacks-queues": lesson(
        "A stack is last-in, first-out (LIFO); a queue is first-in, first-out (FIFO). Many problems become simple once you see which one they need.",
        [
            section(
                "Stacks with a list",
                "Use a list's `append` and `pop`, which are both O(1) at the end. Stacks fit anything involving nesting or undo: matching brackets, function calls, browser history.",
                r"""
                history = []
                history.append("home")
                history.append("docs")
                history.append("api")
                print(history.pop())   # api  (last in, first out)
                print(history[-1])     # docs (peek without removing)
                """,
            ),
            section(
                "Queues with deque",
                "A queue serves items in arrival order. `collections.deque` adds and removes at both ends in O(1). Use `queue.Queue` instead when several threads share the queue.",
                r"""
                from collections import deque

                jobs = deque()
                jobs.append("report.pdf")
                jobs.append("photo.png")
                while jobs:
                    print("Printing", jobs.popleft())   # first in, first out
                """,
            ),
        ],
        [
            "Stack = LIFO: `append` and `pop` at the end of a list.",
            "Queue = FIFO: `append` and `popleft` on a deque.",
            "If a problem mentions nesting, matching or undo, think stack.",
        ],
        r"""
        from collections import deque

        PAIRS = {")": "(", "]": "[", "}": "{"}


        def is_balanced(text: str) -> bool:
            stack: list[str] = []
            for char in text:
                if char in "([{":
                    stack.append(char)
                elif char in PAIRS:
                    if not stack or stack.pop() != PAIRS[char]:
                        return False
            return not stack


        assert is_balanced("f(a[1]) {ok}")
        assert not is_balanced("(]")
        assert not is_balanced("((")


        def print_queue(documents: list[str]) -> None:
            queue = deque(documents)
            while queue:
                doc = queue.popleft()
                print(f"Printing {doc} ({len(queue)} waiting)")


        print_queue(["cv.pdf", "notes.txt", "photo.png"])
        """,
        [
            question("You push 1, 2 and 3 onto a stack, then pop twice. What's left?", ["[1]", "[3]", "[1, 2]", "[2, 3]"], 0,
                     "Pops remove 3, then 2, leaving 1."),
            question("Which structure does breadth-first search use?", ["Stack", "Queue", "Heap", "Set"], 1,
                     "BFS visits nodes in the order they were discovered, which is first-in, first-out."),
            question("Why is `list.pop(0)` a poor queue?", ["It raises an error", "It's O(n) because every element shifts", "It removes the last item", "Lists can't hold strings"], 1,
                     "Removing from the front shifts all remaining elements; deque.popleft() is O(1)."),
        ],
    ),
    "dsa-linked-lists": lesson(
        "A linked list stores items in nodes that point to the next node. Inserting at the front is O(1), but finding an item is O(n).",
        [
            section(
                "Nodes and traversal",
                "Each node holds a value and a reference to the next node; the last node points to `None`. To visit every item, start at the head and follow `next` until you reach `None`.",
                r"""
                class Node:
                    def __init__(self, value, next=None):
                        self.value = value
                        self.next = next


                head = Node(1, Node(2, Node(3)))   # 1 -> 2 -> 3
                node = head
                while node:
                    print(node.value)
                    node = node.next
                """,
            ),
            section(
                "Reverse in place",
                "Reversal is the classic linked-list exercise: walk the list once and point each node back at the previous one. Keep three references (previous, current and following) so you never lose the rest of the list.",
                r"""
                def reverse(head):
                    previous = None
                    current = head
                    while current:
                        following = current.next   # save the rest of the list
                        current.next = previous    # flip the pointer
                        previous = current
                        current = following
                    return previous                # the new head
                """,
            ),
        ],
        [
            "Linked lists trade O(1) inserts at the front for O(n) lookups.",
            "Draw the pointers on paper before you code a change.",
            "Always handle the empty list (`head is None`) and the one-node case.",
        ],
        r"""
        class Node:
            def __init__(self, value, next=None):
                self.value = value
                self.next = next


        class LinkedList:
            def __init__(self):
                self.head = None

            def append(self, value):
                new = Node(value)
                if self.head is None:
                    self.head = new
                    return
                node = self.head
                while node.next:
                    node = node.next
                node.next = new

            def delete(self, value) -> bool:
                previous, node = None, self.head
                while node:
                    if node.value == value:
                        if previous is None:
                            self.head = node.next
                        else:
                            previous.next = node.next
                        return True
                    previous, node = node, node.next
                return False

            def reverse(self):
                previous, current = None, self.head
                while current:
                    following = current.next
                    current.next = previous
                    previous = current
                    current = following
                self.head = previous

            def to_list(self):
                values, node = [], self.head
                while node:
                    values.append(node.value)
                    node = node.next
                return values


        def test_linked_list():
            items = LinkedList()
            for value in (1, 2, 3):
                items.append(value)
            assert items.to_list() == [1, 2, 3]
            assert items.delete(2) and items.to_list() == [1, 3]
            assert not items.delete(42)
            items.reverse()
            assert items.to_list() == [3, 1]
        """,
        [
            question("What does reading the k-th item of a singly linked list cost?", ["O(1)", "O(log n)", "O(k)", "O(k²)"], 2,
                     "You have to follow k `next` pointers from the head."),
            question("When reversing, why save `current.next` before changing it?", ["To speed it up", "Otherwise you lose the reference to the rest of the list", "Python requires it", "To free memory"], 1,
                     "Once `current.next` points backwards, the only way to reach the rest of the list is the reference you saved."),
            question("Which operation is O(1) for a singly linked list with only a head pointer?", ["Append at the end", "Insert at the front", "Find the maximum", "Delete the last node"], 1,
                     "A new node can point at the old head and become the head in constant time."),
        ],
    ),
    "dsa-recursion": lesson(
        "A recursive function solves a problem by calling itself on smaller versions of it. Backtracking uses recursion to try choices and undo them.",
        [
            section(
                "Base case and recursive case",
                "Every recursive function needs a base case that stops, and a recursive case that moves toward it. Python limits recursion depth (about 1,000 calls by default), so very deep recursion should become a loop.",
                r"""
                def factorial(n: int) -> int:
                    if n <= 1:                      # base case
                        return 1
                    return n * factorial(n - 1)     # a smaller problem


                def total(items: list[int]) -> int:
                    if not items:
                        return 0
                    return items[0] + total(items[1:])


                print(factorial(5), total([1, 2, 3]))   # 120 6
                """,
            ),
            section(
                "Backtracking: choose, explore, undo",
                "To list every possibility, make a choice, recurse, then undo the choice and try the next one. The recursion explores every path; rejecting invalid choices early (pruning) keeps it fast.",
                r"""
                def subsets(items: list[int]) -> list[list[int]]:
                    result: list[list[int]] = []
                    current: list[int] = []

                    def explore(index: int) -> None:
                        if index == len(items):
                            result.append(current.copy())
                            return
                        current.append(items[index])   # choose
                        explore(index + 1)
                        current.pop()                  # undo
                        explore(index + 1)             # skip this item

                    explore(0)
                    return result


                print(subsets([1, 2]))   # [[1, 2], [1], [2], []]
                """,
            ),
        ],
        [
            "Write the base case first.",
            "Backtracking = choose, explore, undo.",
            "n items have 2ⁿ subsets and n! permutations, so expect exponential time.",
        ],
        r"""
        def permutations(items: list[int]) -> list[list[int]]:
            if len(items) <= 1:
                return [items[:]]
            result = []
            for i, first in enumerate(items):
                rest = items[:i] + items[i + 1:]
                for perm in permutations(rest):
                    result.append([first] + perm)
            return result


        print(len(permutations([1, 2, 3])))   # 6


        def solve_queens(n: int) -> list[list[int]]:
            solutions: list[list[int]] = []
            cols: list[int] = []      # cols[row] = column of the queen in that row

            def safe(col: int) -> bool:
                row = len(cols)
                return all(c != col and abs(c - col) != row - r for r, c in enumerate(cols))

            def place() -> None:
                if len(cols) == n:
                    solutions.append(cols.copy())
                    return
                for col in range(n):
                    if safe(col):
                        cols.append(col)   # choose
                        place()            # explore
                        cols.pop()         # undo

            place()
            return solutions


        print(solve_queens(4))   # [[1, 3, 0, 2], [2, 0, 3, 1]]
        """,
        [
            question("What happens if a recursive function never reaches its base case?", ["It returns None", "Python raises RecursionError", "It loops silently forever", "It returns 0"], 1,
                     "Python stops after roughly 1,000 nested calls with RecursionError."),
            question("How many subsets does a 4-item list have?", ["4", "8", "16", "24"], 2,
                     "Each item is either in or out: 2⁴ = 16."),
            question("In backtracking, why do we `pop()` after the recursive call?", ["To save memory", "To undo the choice before trying the next option", "To end the recursion", "To sort the result"], 1,
                     "Undoing restores the state so the next branch starts from the same place."),
        ],
    ),
    "dsa-binary-search": lesson(
        "Binary search finds a value in sorted data by halving the search range at each step: O(log n) instead of O(n).",
        [
            section(
                "The classic loop",
                "Keep `low` and `high` bounds. Look at the middle item: if it's the target you're done; if it's too small, search the right half; otherwise search the left half. A million sorted items need at most about 20 steps.",
                r"""
                def binary_search(nums: list[int], target: int) -> int:
                    low, high = 0, len(nums) - 1
                    while low <= high:
                        mid = (low + high) // 2
                        if nums[mid] == target:
                            return mid
                        if nums[mid] < target:
                            low = mid + 1
                        else:
                            high = mid - 1
                    return -1


                print(binary_search([2, 5, 8, 12, 16], 12))   # 3
                """,
            ),
            section(
                "Boundaries and the bisect module",
                "Many problems need the first position where a condition becomes true, not just any match. Python's `bisect` module does this: `bisect_left` returns the first index where a value could be inserted while keeping the list sorted, and `bisect_right` the index just after any equal items.",
                r"""
                from bisect import bisect_left, bisect_right

                scores = [10, 20, 20, 20, 30]
                print(bisect_left(scores, 20))    # 1: the first 20
                print(bisect_right(scores, 20))   # 4: just after the last 20
                print(bisect_right(scores, 20) - bisect_left(scores, 20))   # 3 copies
                """,
            ),
        ],
        [
            "Binary search needs sorted data (or a condition that flips only once).",
            "Use `while low <= high` and always move a bound past `mid` to avoid infinite loops.",
            "`bisect` gives you tested boundary searches for free.",
        ],
        r"""
        def first_last(nums: list[int], target: int) -> tuple[int, int]:
            def boundary(find_first: bool) -> int:
                low, high, found = 0, len(nums) - 1, -1
                while low <= high:
                    mid = (low + high) // 2
                    if nums[mid] < target:
                        low = mid + 1
                    elif nums[mid] > target:
                        high = mid - 1
                    else:
                        found = mid
                        if find_first:
                            high = mid - 1     # keep looking left
                        else:
                            low = mid + 1      # keep looking right
                return found

            return boundary(True), boundary(False)


        assert first_last([5, 7, 7, 8, 8, 10], 8) == (3, 4)
        assert first_last([5, 7, 7, 8, 8, 10], 6) == (-1, -1)
        assert first_last([], 1) == (-1, -1)
        assert first_last([4], 4) == (0, 0)
        """,
        [
            question("At most how many comparisons does binary search need on 1,024 sorted items?", ["About 11", "About 32", "About 512", "1,024"], 0,
                     "Each step halves the range: 1,024 → 512 → … → 1 takes 10 halvings, so at most 11 comparisons."),
            question("What does `bisect_left([1, 3, 3, 5], 3)` return?", ["0", "1", "2", "3"], 1,
                     "Index 1 is the first position where 3 could go while keeping the list sorted."),
            question("What happens if you binary-search an unsorted list?", ["It works but slower", "It may return wrong answers", "It sorts the list first", "It raises an error"], 1,
                     "The halving logic assumes order; without it the search can skip over the target."),
        ],
    ),
    "dsa-sorting": lesson(
        "Merge sort and quicksort are the two classic O(n log n) divide-and-conquer sorts. Writing them teaches recursion and trade-offs.",
        [
            section(
                "Merge sort",
                "Split the list in half, sort each half recursively, then merge the two sorted halves. It's always O(n log n) and stable (equal items keep their original order), but it needs O(n) extra memory.",
                r"""
                def merge_sort(items: list[int]) -> list[int]:
                    if len(items) <= 1:
                        return items
                    mid = len(items) // 2
                    left, right = merge_sort(items[:mid]), merge_sort(items[mid:])
                    merged, i, j = [], 0, 0
                    while i < len(left) and j < len(right):
                        if left[i] <= right[j]:       # <= keeps the sort stable
                            merged.append(left[i])
                            i += 1
                        else:
                            merged.append(right[j])
                            j += 1
                    return merged + left[i:] + right[j:]
                """,
            ),
            section(
                "Quicksort",
                "Pick a pivot, split the items into smaller, equal and larger groups, and sort the groups recursively. It averages O(n log n) but degrades to O(n²) when pivots are consistently bad, such as always taking the first item of an already sorted list. A random pivot avoids that.",
                r"""
                import random


                def quick_sort(items: list[int]) -> list[int]:
                    if len(items) <= 1:
                        return items
                    pivot = random.choice(items)
                    smaller = [x for x in items if x < pivot]
                    equal = [x for x in items if x == pivot]
                    larger = [x for x in items if x > pivot]
                    return quick_sort(smaller) + equal + quick_sort(larger)
                """,
            ),
        ],
        [
            "Merge sort guarantees O(n log n); quicksort averages it.",
            "Merge sort is stable; the classic in-place quicksort is not.",
            "In real code use `sorted()` or `list.sort()`: Timsort is stable, O(n log n) and written in C.",
        ],
        r"""
        import random
        import timeit

        # merge_sort and quick_sort as defined in the lesson
        data = [random.randint(0, 1_000_000) for _ in range(10_000)]
        assert merge_sort(data) == quick_sort(data) == sorted(data)

        for fn in (merge_sort, quick_sort, sorted):
            seconds = timeit.timeit(lambda: fn(data), number=5)
            print(f"{fn.__name__:<10} {seconds:.3f}s")

        # Stable: merge_sort and sorted (Timsort).
        # Not stable in general: the classic in-place quicksort.
        """,
        [
            question("What is the worst-case time of quicksort?", ["O(n)", "O(n log n)", "O(n²)", "O(2ⁿ)"], 2,
                     "If every pivot splits off only one item, there are n levels of O(n) work."),
            question("What does it mean for a sort to be stable?", ["It never crashes", "Equal items keep their original relative order", "It uses no extra memory", "It's always O(n log n)"], 1,
                     "Stability matters when you sort by one key after another, such as by name and then by grade."),
            question("Which algorithm does Python's `sorted()` use?", ["Quicksort", "Heap sort", "Timsort, a merge sort and insertion sort hybrid", "Bubble sort"], 2,
                     "Timsort takes advantage of runs that are already sorted, which are common in real data."),
        ],
    ),
    "dsa-hashing": lesson(
        "Hash maps (dict) and sets give O(1) average lookups. Many 'find a matching pair' problems become a single pass with them.",
        [
            section(
                "Remember what you've seen",
                "Instead of comparing every pair, store what you've seen in a dict and ask, for each new item, whether its partner is already there. That turns O(n²) into O(n).",
                r"""
                def two_sum(nums: list[int], target: int) -> tuple[int, int] | None:
                    seen: dict[int, int] = {}          # value -> index
                    for i, num in enumerate(nums):
                        partner = target - num
                        if partner in seen:
                            return seen[partner], i
                        seen[num] = i
                    return None


                print(two_sum([2, 7, 11, 15], 9))   # (0, 1)
                """,
            ),
            section(
                "Counting and grouping",
                "`collections.Counter` counts items and `defaultdict(list)` groups them under a computed key. Keys must be hashable: strings, numbers and tuples work, lists don't.",
                r"""
                from collections import Counter, defaultdict

                print(Counter("banana").most_common(1))   # [('a', 3)]

                groups = defaultdict(list)
                for word in ["eat", "tea", "tan", "ate", "nat"]:
                    groups["".join(sorted(word))].append(word)
                print(list(groups.values()))   # [['eat', 'tea', 'ate'], ['tan', 'nat']]
                """,
            ),
        ],
        [
            "Store what you've seen in a dict to avoid nested loops.",
            "`Counter` counts; `defaultdict` groups.",
            "Dict keys must be hashable, so convert lists to tuples or strings.",
        ],
        r"""
        from collections import Counter, defaultdict


        def two_sum(nums, target):
            seen = {}
            for i, num in enumerate(nums):
                if target - num in seen:
                    return seen[target - num], i
                seen[num] = i
            return None


        def group_anagrams(words):
            groups = defaultdict(list)
            for word in words:
                groups["".join(sorted(word))].append(word)
            return list(groups.values())


        def first_unique_char(text):
            counts = Counter(text)
            for i, char in enumerate(text):
                if counts[char] == 1:
                    return i
            return -1


        assert two_sum([3, 2, 4], 6) == (1, 2)
        assert group_anagrams(["eat", "tea", "tan"]) == [["eat", "tea"], ["tan"]]
        assert first_unique_char("leetcode") == 0
        assert first_unique_char("aabb") == -1
        """,
        [
            question("Why can't a list be a dict key?", ["Lists are too big", "Lists are mutable, so they aren't hashable", "Keys must be strings", "It is allowed"], 1,
                     "A key's hash must never change; a list could change after being stored. Use a tuple instead."),
            question("What is the time complexity of the dict-based two-sum?", ["O(1)", "O(n)", "O(n log n)", "O(n²)"], 1,
                     "One pass over the list, with O(1) dict lookups at each step."),
            question("What is `Counter('hello')['l']`?", ["1", "2", "3", "A KeyError"], 1,
                     "'hello' contains two l's. (Counter also returns 0 instead of raising for missing keys.)"),
        ],
    ),
    "dsa-trees": lesson(
        "Trees model hierarchies. A binary search tree keeps smaller values on the left and larger ones on the right, so a search follows a single path from the root.",
        [
            section(
                "Binary search trees",
                "Each node has at most two children. In a BST, everything in a node's left subtree is smaller and everything in its right subtree is larger. Search and insert cost O(h), where h is the tree's height: O(log n) when balanced, but O(n) if values arrive already sorted.",
                r"""
                class TreeNode:
                    def __init__(self, value):
                        self.value = value
                        self.left = None
                        self.right = None


                def insert(root, value):
                    if root is None:
                        return TreeNode(value)
                    if value < root.value:
                        root.left = insert(root.left, value)
                    else:
                        root.right = insert(root.right, value)
                    return root


                def contains(root, value) -> bool:
                    while root:
                        if value == root.value:
                            return True
                        root = root.left if value < root.value else root.right
                    return False
                """,
            ),
            section(
                "Depth-first and breadth-first traversal",
                "Depth-first traversals recurse: pre-order (node, left, right), in-order (left, node, right), which gives a BST's values in sorted order, and post-order (left, right, node). Breadth-first, or level-order, traversal uses a queue to visit the tree level by level.",
                r"""
                from collections import deque


                def in_order(node, out):
                    if node:
                        in_order(node.left, out)
                        out.append(node.value)
                        in_order(node.right, out)
                    return out


                def level_order(root):
                    levels, queue = [], deque([root] if root else [])
                    while queue:
                        level = []
                        for _ in range(len(queue)):
                            node = queue.popleft()
                            level.append(node.value)
                            queue.extend(child for child in (node.left, node.right) if child)
                        levels.append(level)
                    return levels
                """,
            ),
        ],
        [
            "BST rule: left < node < right.",
            "In-order traversal of a BST returns its values sorted.",
            "Use a queue for level-order (BFS) and recursion or a stack for depth-first.",
        ],
        r"""
        # Uses TreeNode, insert, contains, in_order and level_order from the lesson.
        root = None
        for value in [8, 3, 10, 1, 6, 14, 4]:
            root = insert(root, value)


        def pre_order(node, out):
            if node:
                out.append(node.value)
                pre_order(node.left, out)
                pre_order(node.right, out)
            return out


        def height(node) -> int:
            return 0 if node is None else 1 + max(height(node.left), height(node.right))


        assert contains(root, 6) and not contains(root, 7)
        assert in_order(root, []) == [1, 3, 4, 6, 8, 10, 14]
        assert pre_order(root, []) == [8, 3, 1, 6, 4, 10, 14]
        assert level_order(root) == [[8], [3, 10], [1, 6, 14], [4]]
        assert height(root) == 4
        """,
        [
            question("In-order traversal of a BST visits values in…", ["Insertion order", "Sorted order", "Reverse order", "Random order"], 1,
                     "Left subtree (smaller), then the node, then the right subtree (larger) produces ascending order."),
            question("You insert 1, 2, 3, 4, 5 into an empty BST, in that order. What does a search cost now?", ["O(1)", "O(log n)", "O(n): the tree is a straight line", "O(n²)"], 2,
                     "Each value goes to the right of the previous one, so the 'tree' is a linked list. Balanced trees (such as AVL or red-black trees) prevent this."),
            question("Which traversal uses a queue?", ["Pre-order", "In-order", "Post-order", "Level-order"], 3,
                     "Level-order is breadth-first search on a tree."),
        ],
    ),
    "dsa-heaps": lesson(
        "A heap always gives you its smallest item in O(1) and adds or removes items in O(log n). It's the tool for priority queues and 'top k' problems.",
        [
            section(
                "heapq basics",
                "Python's `heapq` module keeps a list arranged as a min-heap: `heap[0]` is always the smallest item. `heappush` and `heappop` are O(log n), and `heapify` turns a list into a heap in O(n). Push `(priority, item)` tuples to order items by priority. For a max-heap of numbers, push negated values (Python 3.14 also adds `heappush_max` and `heappop_max`).",
                r"""
                import heapq

                tasks = []
                heapq.heappush(tasks, (2, "write tests"))
                heapq.heappush(tasks, (1, "fix bug"))
                heapq.heappush(tasks, (3, "update docs"))
                while tasks:
                    priority, name = heapq.heappop(tasks)
                    print(priority, name)      # 1 fix bug, 2 write tests, 3 update docs
                """,
            ),
            section(
                "Top k with a bounded heap",
                "To keep the k largest items from a stream, hold a min-heap of size k. A new item replaces the smallest one only if it's bigger. That's O(n log k) time and O(k) memory, which is far better than sorting everything when k is small.",
                r"""
                import heapq


                def k_largest(stream, k: int) -> list[int]:
                    heap: list[int] = []
                    for value in stream:
                        if len(heap) < k:
                            heapq.heappush(heap, value)
                        elif value > heap[0]:
                            heapq.heapreplace(heap, value)   # pop the smallest, push value
                    return sorted(heap, reverse=True)


                print(k_largest([5, 1, 9, 3, 7, 8], 3))   # [9, 8, 7]
                """,
            ),
        ],
        [
            "`heap[0]` is the minimum; push and pop cost O(log n).",
            "Store `(priority, item)` tuples to order items by priority.",
            "For the k largest items, keep a min-heap of size k.",
        ],
        r"""
        import heapq


        def merge_sorted(lists: list[list[int]]) -> list[int]:
            heap = [(items[0], i, 0) for i, items in enumerate(lists) if items]
            heapq.heapify(heap)
            merged = []
            while heap:
                value, list_index, item_index = heapq.heappop(heap)
                merged.append(value)
                if item_index + 1 < len(lists[list_index]):
                    next_value = lists[list_index][item_index + 1]
                    heapq.heappush(heap, (next_value, list_index, item_index + 1))
            return merged


        assert merge_sorted([[1, 4, 7], [2, 5], [0, 9]]) == [0, 1, 2, 4, 5, 7, 9]
        assert merge_sorted([[], [3]]) == [3]
        # k_largest from the lesson solves the first part of the exercise.
        # The standard library also offers heapq.merge(*lists) and heapq.nlargest(k, items).
        """,
        [
            question("In a heapq min-heap `h`, where is the smallest item?", ["h[-1]", "h[0]", "h[len(h) // 2]", "It varies"], 1,
                     "heapq maintains the invariant that `h[0]` is the smallest element."),
            question("Which approach turns heapq's min-heap into a max-heap for numbers?", ["Push negated values, and negate them again when you pop", "Push values in descending order", "Read heap[-1] instead of heap[0]", "Call heapify twice"], 0,
                     "Negating flips the order, so the largest number becomes the smallest. Python 3.14 also adds dedicated max-heap functions."),
            question("How long does finding the 10 largest of n numbers with a size-10 heap take?", ["O(n log 10), effectively O(n)", "O(n²)", "Always O(n log n)", "O(1)"], 0,
                     "Each of the n items costs at most O(log k) with k = 10, a constant."),
        ],
    ),
    "dsa-graph-traversal": lesson(
        "Graphs model networks such as roads, links and dependencies. Store them as adjacency lists and explore them with breadth-first search (BFS) or depth-first search (DFS).",
        [
            section(
                "Adjacency lists, DFS and BFS",
                "An adjacency list maps each node to its neighbours. DFS goes as deep as possible first, using recursion or a stack. BFS explores level by level with a queue, so in an unweighted graph it finds the path with the fewest edges. Track visited nodes to avoid loops. Both run in O(V + E) for V nodes and E edges.",
                r"""
                from collections import deque

                graph = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": []}


                def dfs(node, visited=None):
                    visited = visited if visited is not None else set()
                    visited.add(node)
                    for neighbour in graph[node]:
                        if neighbour not in visited:
                            dfs(neighbour, visited)
                    return visited


                def bfs_distance(start, goal):
                    queue, seen = deque([(start, 0)]), {start}
                    while queue:
                        node, distance = queue.popleft()
                        if node == goal:
                            return distance
                        for neighbour in graph[node]:
                            if neighbour not in seen:
                                seen.add(neighbour)
                                queue.append((neighbour, distance + 1))
                    return -1


                print(sorted(dfs("A")), bfs_distance("A", "D"))   # ['A', 'B', 'C', 'D'] 2
                """,
            ),
            section(
                "Grids are graphs too",
                "In a grid, each cell is a node and its neighbours are the cells above, below, left and right. Check the bounds before stepping, and mark cells as visited.",
                r"""
                DIRECTIONS = [(1, 0), (-1, 0), (0, 1), (0, -1)]


                def neighbours(grid, row, col):
                    for dr, dc in DIRECTIONS:
                        r, c = row + dr, col + dc
                        if 0 <= r < len(grid) and 0 <= c < len(grid[0]):
                            yield r, c
                """,
            ),
        ],
        [
            "Adjacency list: a dict mapping each node to a list of neighbours.",
            "BFS (queue) finds fewest-edge paths in unweighted graphs; DFS (stack or recursion) explores fully.",
            "Always track visited nodes; traversal is O(V + E).",
        ],
        r"""
        from collections import deque


        def count_islands(grid: list[list[str]]) -> int:
            rows, cols = len(grid), len(grid[0]) if grid else 0
            seen = set()

            def sink(r: int, c: int) -> None:
                stack = [(r, c)]
                while stack:
                    r, c = stack.pop()
                    if (r, c) in seen or not (0 <= r < rows and 0 <= c < cols) or grid[r][c] != "1":
                        continue
                    seen.add((r, c))
                    stack.extend([(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)])

            islands = 0
            for r in range(rows):
                for c in range(cols):
                    if grid[r][c] == "1" and (r, c) not in seen:
                        islands += 1
                        sink(r, c)
            return islands


        def maze_steps(maze: list[str]) -> int:
            rows, cols = len(maze), len(maze[0])
            queue, seen = deque([(0, 0, 0)]), {(0, 0)}
            while queue:
                r, c, steps = queue.popleft()
                if (r, c) == (rows - 1, cols - 1):
                    return steps
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < rows and 0 <= nc < cols and maze[nr][nc] == "." and (nr, nc) not in seen:
                        seen.add((nr, nc))
                        queue.append((nr, nc, steps + 1))
            return -1


        assert count_islands([list("110"), list("010"), list("001")]) == 2
        assert maze_steps(["..#", "#..", "#.."]) == 4
        """,
        [
            question("Which traversal finds the path with the fewest edges in an unweighted graph?", ["DFS", "BFS", "Either, always", "Neither"], 1,
                     "BFS reaches every node at distance d before any node at distance d + 1."),
            question("Why track visited nodes?", ["To sort the output", "To avoid revisiting nodes and looping forever on cycles", "Python requires it", "To use the CPU cache"], 1,
                     "Without a visited set, a cycle such as A → B → A would be followed forever."),
            question("What is the time complexity of BFS on a graph with V nodes and E edges?", ["O(V)", "O(E²)", "O(V + E)", "O(V·E)"], 2,
                     "Each node is dequeued once and each edge is examined once."),
        ],
    ),
    "dsa-shortest-paths": lesson(
        "When edges have weights (distances, times, costs), BFS isn't enough. Dijkstra's algorithm finds shortest paths using a priority queue.",
        [
            section(
                "How Dijkstra's algorithm works",
                "Keep the best known distance to each node. Repeatedly take the closest unfinished node from a min-heap, then try to improve its neighbours' distances by going through it. With heapq it runs in O((V + E) log V). All edge weights must be non-negative.",
                r"""
                import heapq


                def dijkstra(graph: dict[str, list[tuple[str, int]]], start: str) -> dict[str, int]:
                    distances = {start: 0}
                    heap = [(0, start)]
                    while heap:
                        distance, node = heapq.heappop(heap)
                        if distance > distances.get(node, float("inf")):
                            continue                          # a stale heap entry
                        for neighbour, weight in graph[node]:
                            candidate = distance + weight
                            if candidate < distances.get(neighbour, float("inf")):
                                distances[neighbour] = candidate
                                heapq.heappush(heap, (candidate, neighbour))
                    return distances
                """,
            ),
            section(
                "Rebuild the route",
                "To return the route itself, record each node's predecessor whenever you improve its distance, then walk backwards from the destination.",
                r"""
                def path_to(previous: dict[str, str], goal: str) -> list[str]:
                    path = [goal]
                    while path[-1] in previous:
                        path.append(previous[path[-1]])
                    return path[::-1]
                """,
            ),
        ],
        [
            "Dijkstra = BFS with a min-heap ordered by distance.",
            "Skip stale heap entries instead of trying to delete them.",
            "Negative edge weights break Dijkstra; use Bellman-Ford for those.",
        ],
        r"""
        import heapq

        ROADS = {
            "Delhi": [("Agra", 3), ("Jaipur", 5)],
            "Agra": [("Jaipur", 4), ("Gwalior", 2)],
            "Jaipur": [("Udaipur", 6)],
            "Gwalior": [("Udaipur", 9)],
            "Udaipur": [],
        }


        def fastest_route(graph, start, goal):
            distances, previous = {start: 0}, {}
            heap = [(0, start)]
            while heap:
                distance, city = heapq.heappop(heap)
                if city == goal:
                    break
                if distance > distances[city]:
                    continue
                for neighbour, hours in graph[city]:
                    candidate = distance + hours
                    if candidate < distances.get(neighbour, float("inf")):
                        distances[neighbour] = candidate
                        previous[neighbour] = city
                        heapq.heappush(heap, (candidate, neighbour))
            if goal not in distances:
                return None
            path = [goal]
            while path[-1] != start:
                path.append(previous[path[-1]])
            return distances[goal], path[::-1]


        print(fastest_route(ROADS, "Delhi", "Udaipur"))   # (11, ['Delhi', 'Jaipur', 'Udaipur'])
        """,
        [
            question("Why does Dijkstra's algorithm fail with negative edge weights?", ["heapq can't store negative numbers", "A node treated as final could later get a shorter path through a negative edge", "It always loops forever", "It doesn't fail"], 1,
                     "Dijkstra assumes a path can only get longer as you add edges, which negative weights break."),
            question("Which data structure chooses the next node in Dijkstra's algorithm?", ["A stack", "A FIFO queue", "A min-heap (priority queue)", "A set"], 2,
                     "The heap always yields the unfinished node with the smallest known distance."),
            question("What should you do with a popped heap entry whose distance is larger than the best known distance?", ["Return immediately", "Skip it, because it's stale", "Push it again", "Reset all distances"], 1,
                     "A better distance was found after this entry was pushed, so the entry is out of date."),
        ],
    ),
    "dsa-topo-union-find": lesson(
        "Topological sort orders tasks so each one comes after its prerequisites. Union-find tracks which items are connected. Both are staples of interviews and real systems.",
        [
            section(
                "Topological sort (Kahn's algorithm)",
                "Count each node's incoming edges (its in-degree). Start with the nodes that have none, remove them, and reduce their neighbours' counts; any node that reaches zero is ready. If some nodes never reach zero, the graph has a cycle and no valid order exists.",
                r"""
                from collections import deque


                def topo_order(graph: dict) -> list | None:
                    indegree = {node: 0 for node in graph}
                    for node in graph:
                        for nxt in graph[node]:
                            indegree[nxt] += 1
                    ready = deque(node for node, d in indegree.items() if d == 0)
                    order = []
                    while ready:
                        node = ready.popleft()
                        order.append(node)
                        for nxt in graph[node]:
                            indegree[nxt] -= 1
                            if indegree[nxt] == 0:
                                ready.append(nxt)
                    return order if len(order) == len(graph) else None   # None: a cycle


                print(topo_order({"python": ["fastapi", "dsa"], "dsa": [], "fastapi": ["docker"], "docker": []}))
                # ['python', 'fastapi', 'dsa', 'docker']
                """,
            ),
            section(
                "Union-find (disjoint sets)",
                "Union-find keeps groups of connected items. `find` returns a group's representative and `union` merges two groups. With path compression and union by size, each operation is nearly O(1). If `union` finds both items already in the same group, adding that edge would create a cycle.",
                r"""
                class UnionFind:
                    def __init__(self, n: int):
                        self.parent = list(range(n))
                        self.size = [1] * n

                    def find(self, x: int) -> int:
                        while self.parent[x] != x:
                            self.parent[x] = self.parent[self.parent[x]]   # path compression
                            x = self.parent[x]
                        return x

                    def union(self, a: int, b: int) -> bool:
                        ra, rb = self.find(a), self.find(b)
                        if ra == rb:
                            return False                  # already connected
                        if self.size[ra] < self.size[rb]:
                            ra, rb = rb, ra
                        self.parent[rb] = ra
                        self.size[ra] += self.size[rb]
                        return True
                """,
            ),
        ],
        [
            "A topological order exists only when the graph has no cycles (a DAG).",
            "Kahn's algorithm repeatedly takes the nodes whose in-degree is 0.",
            "Union-find answers 'are these connected?' in near O(1).",
        ],
        r"""
        def can_finish(num_courses: int, prerequisites: list[tuple[int, int]]) -> bool:
            graph = {course: [] for course in range(num_courses)}
            for course, needs in prerequisites:
                graph[needs].append(course)
            return topo_order(graph) is not None      # topo_order from the lesson


        def has_cycle(n: int, edges: list[tuple[int, int]]) -> bool:
            # For an undirected graph; UnionFind from the lesson
            groups = UnionFind(n)
            return any(not groups.union(a, b) for a, b in edges)


        assert can_finish(2, [(1, 0)])
        assert not can_finish(2, [(1, 0), (0, 1)])
        assert not has_cycle(3, [(0, 1), (1, 2)])
        assert has_cycle(3, [(0, 1), (1, 2), (2, 0)])
        """,
        [
            question("Kahn's algorithm finishes, but its order is shorter than the number of nodes. What does that mean?", ["The graph is disconnected", "The graph has a cycle", "It sorted in descending order", "Nothing; that's normal"], 1,
                     "Nodes on a cycle always keep an incoming edge, so they never become ready."),
            question("In union-find, `union(a, b)` returns False when…", ["a and b are equal numbers", "a and b were already in the same group", "the structure is full", "b is larger than a"], 1,
                     "If both have the same representative, they're already connected."),
            question("Which problem suits topological sort?", ["The shortest weighted route", "Ordering build steps that depend on each other", "Finding duplicates", "Sorting numbers"], 1,
                     "Dependencies form a directed graph, and a topological order respects every dependency."),
        ],
    ),
    "dsa-dynamic-programming": lesson(
        "Dynamic programming (DP) solves problems whose subproblems overlap by solving each subproblem once and reusing the answer.",
        [
            section(
                "Memoization: top-down",
                "Write the natural recursive solution, then cache results so each subproblem is computed only once. `functools.cache` does the caching for you. Naive Fibonacci is O(2ⁿ); memoized, it's O(n).",
                r"""
                from functools import cache


                @cache
                def fib(n: int) -> int:
                    return n if n < 2 else fib(n - 1) + fib(n - 2)


                print(fib(80))   # 23416728348467685, instantly
                """,
            ),
            section(
                "Tabulation: bottom-up",
                "Fill a table from the smallest subproblems upward. This avoids recursion limits, and often you only need the last row or two. The recipe: define exactly what `dp[i]` means, write the recurrence, set the base cases, then choose the fill order.",
                r"""
                def climb_stairs(n: int) -> int:
                    # dp[i] = number of ways to reach step i taking 1 or 2 steps at a time
                    dp = [0] * (n + 1)
                    dp[0] = 1
                    for i in range(1, n + 1):
                        dp[i] = dp[i - 1] + (dp[i - 2] if i >= 2 else 0)
                    return dp[n]


                print(climb_stairs(5))   # 8
                """,
            ),
        ],
        [
            "DP fits when subproblems overlap and the best answer is built from the best sub-answers.",
            "Top-down = recursion plus a cache; bottom-up = filling a table.",
            "Start by writing down exactly what `dp[i]` (or `dp[i][j]`) means.",
        ],
        r"""
        from functools import cache


        def coin_change(coins: list[int], amount: int) -> int:
            @cache
            def fewest(remaining: int) -> float:
                if remaining == 0:
                    return 0
                if remaining < 0:
                    return float("inf")
                return 1 + min(fewest(remaining - coin) for coin in coins)

            answer = fewest(amount)
            return -1 if answer == float("inf") else int(answer)


        def coin_change_table(coins: list[int], amount: int) -> int:
            dp = [0] + [float("inf")] * amount      # dp[a] = fewest coins that make amount a
            for a in range(1, amount + 1):
                for coin in coins:
                    if coin <= a:
                        dp[a] = min(dp[a], dp[a - coin] + 1)
            return -1 if dp[amount] == float("inf") else int(dp[amount])


        def lcs(a: str, b: str) -> int:
            dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
            for i in range(1, len(a) + 1):
                for j in range(1, len(b) + 1):
                    if a[i - 1] == b[j - 1]:
                        dp[i][j] = dp[i - 1][j - 1] + 1
                    else:
                        dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
            return dp[-1][-1]


        assert coin_change([1, 2, 5], 11) == coin_change_table([1, 2, 5], 11) == 3
        assert coin_change([2], 3) == coin_change_table([2], 3) == -1
        assert lcs("abcde", "ace") == 3
        """,
        [
            question("Which two properties make a problem a good fit for DP?", ["Sorted input and small n", "Overlapping subproblems and optimal substructure", "Recursion and loops", "Graphs and weights"], 1,
                     "Overlap means caching pays off; optimal substructure means best answers combine into a best answer."),
            question("What does `@functools.cache` do?", ["Runs the function in parallel", "Stores results by argument, so repeated calls return instantly", "Raises the recursion limit", "Compiles the function"], 1,
                     "It memoizes the function: each distinct argument is computed once."),
            question("What is the time complexity of the table-based coin change for amount A and C coin types?", ["O(A)", "O(A·C)", "O(2^A)", "O(C log A)"], 1,
                     "For each of the A amounts, it tries each of the C coins."),
        ],
    ),
    "dsa-greedy": lesson(
        "A greedy algorithm makes the best-looking choice at each step and never revisits it. When it works it's simple and fast, but you need to be able to argue why it works.",
        [
            section(
                "Interval scheduling",
                "To fit the most non-overlapping meetings into one room, always pick the meeting that ends earliest. Finishing early leaves the most room for everything else, and an 'exchange argument' proves this is optimal. Sorting dominates the cost: O(n log n).",
                r"""
                def max_meetings(meetings: list[tuple[int, int]]) -> list[tuple[int, int]]:
                    chosen, last_end = [], float("-inf")
                    for start, end in sorted(meetings, key=lambda m: m[1]):   # by end time
                        if start >= last_end:
                            chosen.append((start, end))
                            last_end = end
                    return chosen


                print(max_meetings([(1, 4), (3, 5), (0, 6), (5, 7), (8, 9)]))
                # [(1, 4), (5, 7), (8, 9)]
                """,
            ),
            section(
                "When greedy fails",
                "Greedy isn't always right. To make 6 from coins [1, 3, 4], greedy takes 4 + 1 + 1 (three coins), but 3 + 3 uses only two. When a quick counterexample exists, switch to dynamic programming.",
                r"""
                def greedy_change(coins: list[int], amount: int) -> list[int]:
                    used = []
                    for coin in sorted(coins, reverse=True):
                        while amount >= coin:
                            amount -= coin
                            used.append(coin)
                    return used


                print(greedy_change([1, 3, 4], 6))   # [4, 1, 1]: not optimal, 3 + 3 is better
                """,
            ),
        ],
        [
            "Greedy = commit to the locally best choice and never backtrack.",
            "Prove it (for example with an exchange argument) or look for a counterexample before trusting it.",
            "Many interval problems become easy after sorting by start or end time.",
        ],
        r"""
        def merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
            merged: list[list[int]] = []
            for start, end in sorted(intervals):
                if merged and start <= merged[-1][1]:
                    merged[-1][1] = max(merged[-1][1], end)   # overlaps: extend it
                else:
                    merged.append([start, end])
            return [(start, end) for start, end in merged]


        assert merge_intervals([(1, 3), (2, 6), (8, 10), (15, 18)]) == [(1, 6), (8, 10), (15, 18)]
        assert merge_intervals([(1, 4), (4, 5)]) == [(1, 5)]

        # Why earliest-end-first works for max_meetings: if an optimal schedule starts
        # with a meeting that ends later, swapping in the earliest-ending meeting never
        # causes a clash and keeps the same count, so greedy is never worse.
        """,
        [
            question("To fit the most non-overlapping meetings, sort them by…", ["Start time", "End time", "Duration, longest first", "Room name"], 1,
                     "Picking the earliest finish leaves the most time for the remaining meetings."),
            question("How many coins does greedy use to make 6 from coins [1, 3, 4]?", ["2", "3", "4", "6"], 1,
                     "Greedy takes 4 + 1 + 1 = 3 coins, while the optimal answer, 3 + 3, uses 2."),
            question("What is the usual time complexity of a sort-then-scan greedy algorithm?", ["O(n)", "O(n log n)", "O(n²)", "O(2ⁿ)"], 1,
                     "Sorting costs O(n log n) and the scan is O(n)."),
        ],
    ),
    "dsa-tries-practice": lesson(
        "A trie stores strings character by character, so finding every word with a given prefix is fast. Then you'll put the whole course together with timed practice.",
        [
            section(
                "Build a trie",
                "Each node holds a dict of child characters and a flag that marks the end of a word. Inserting or looking up a word of length m takes O(m), no matter how many words are stored.",
                r"""
                class Trie:
                    def __init__(self):
                        self.children: dict[str, "Trie"] = {}
                        self.is_word = False

                    def insert(self, word: str) -> None:
                        node = self
                        for char in word:
                            node = node.children.setdefault(char, Trie())
                        node.is_word = True

                    def find(self, prefix: str) -> "Trie | None":
                        node = self
                        for char in prefix:
                            node = node.children.get(char)
                            if node is None:
                                return None
                        return node
                """,
            ),
            section(
                "A problem-solving routine",
                "In timed practice, follow the same steps every time:\n\n"
                "1. Restate the problem and work through an example by hand.\n\n"
                "2. Note the input size; it hints at the complexity you need. For n = 10⁵, aim for O(n log n) or better.\n\n"
                "3. Write down the brute-force idea, then look for a pattern: two pointers, hashing, BFS/DFS, a heap, binary search or DP.\n\n"
                "4. Code it, then test the edge cases: empty input, one item, duplicates, negatives.\n\n"
                "5. State the time and space complexity.",
            ),
        ],
        [
            "Trie operations cost O(length of the word), however many words are stored.",
            "The input size hints at the complexity you need.",
            "Always finish by testing edge cases and stating the complexity.",
        ],
        r"""
        class Trie:
            def __init__(self):
                self.children: dict[str, "Trie"] = {}
                self.is_word = False

            def insert(self, word: str) -> None:
                node = self
                for char in word:
                    node = node.children.setdefault(char, Trie())
                node.is_word = True

            def complete(self, prefix: str, limit: int = 5) -> list[str]:
                node = self
                for char in prefix:
                    node = node.children.get(char)
                    if node is None:
                        return []
                results: list[str] = []

                def collect(current: "Trie", word: str) -> None:
                    if len(results) >= limit:
                        return
                    if current.is_word:
                        results.append(word)
                    for char in sorted(current.children):
                        collect(current.children[char], word + char)

                collect(node, prefix)
                return results


        words = Trie()
        for w in ["python", "pytest", "pydantic", "pandas", "docker"]:
            words.insert(w)
        assert words.complete("py") == ["pydantic", "pytest", "python"]
        assert words.complete("x") == []

        # Timed set (60 minutes): 1) valid anagram (hashing), 2) k closest points
        # to the origin (heap), 3) number of ways to decode "226" (DP).
        # Write down each solution's time and space complexity.
        """,
        [
            question("What does checking for a word of length m in a trie of n words cost?", ["O(n)", "O(m)", "O(n·m)", "O(log n)"], 1,
                     "You follow one child link per character, independent of how many words are stored."),
            question("n can be up to 100,000. Which complexity should you aim for?", ["O(n²) is fine", "O(n log n) or better", "O(2ⁿ)", "O(n³)"], 1,
                     "n² would be 10¹⁰ steps, far too slow; n log n is about 1.7 million."),
            question("Your solution passes the first example. What should you do next?", ["Submit immediately", "Test edge cases such as empty input, one item and duplicates", "Rewrite it in another language", "Remove the comments"], 1,
                     "Most wrong answers come from edge cases that the first example doesn't cover."),
        ],
    ),
    "dsa-prefix-monotonic": lesson(
        "Prefix sums turn any range-sum query into one subtraction, and a monotonic stack finds the next greater or smaller element for every position in a single pass. Both turn O(n²) re-scanning into O(n).",
        [
            section(
                "Prefix sums",
                "Store running totals: `prefix[i]` is the sum of the first i items, with `prefix[0] = 0`. The sum of `items[i:j]` is then `prefix[j] - prefix[i]`, which is O(1) per query after O(n) set-up. `itertools.accumulate` builds the running totals for you.",
                r'''
                from itertools import accumulate

                sales = [3, 1, 4, 1, 5, 9, 2]
                prefix = [0, *accumulate(sales)]          # [0, 3, 4, 8, 9, 14, 23, 25]


                def range_sum(i: int, j: int) -> int:
                    """Sum of sales[i:j] in O(1)."""
                    return prefix[j] - prefix[i]


                print(range_sum(2, 5))       # 4 + 1 + 5 = 10
                print(range_sum(0, 7))       # 25: everything
                ''',
            ),
            section(
                "Prefix sums with a hash map",
                "Many 'subarray' questions become dictionary lookups. A subarray `items[i:j]` sums to k exactly when `prefix[i] == prefix[j] - k`, so while you walk the list, count how often each prefix sum has appeared. This works with negative numbers, which break the sliding-window technique.",
                r'''
                def count_subarrays(items: list[int], k: int) -> int:
                    seen = {0: 1}                 # prefix sum -> times seen (the empty prefix once)
                    total = count = 0
                    for x in items:
                        total += x
                        count += seen.get(total - k, 0)
                        seen[total] = seen.get(total, 0) + 1
                    return count


                print(count_subarrays([1, 2, 3, -2, 2], 3))
                # 4: [1, 2], [3], [2, 3, -2] and [3, -2, 2]
                ''',
            ),
            section(
                "Monotonic stacks",
                "To find, for each element, the next element to its right that is greater, keep a stack of indexes whose answer isn't known yet, with values decreasing from bottom to top. Each new value pops (and answers) every smaller value on top of the stack, then is pushed itself. Every index is pushed and popped at most once, so the whole pass is O(n).",
                r'''
                def next_greater(values: list[int]) -> list[int]:
                    """For each position, the next value to the right that is greater, or -1."""
                    answer = [-1] * len(values)
                    stack: list[int] = []                    # indexes; values decrease upwards
                    for i, value in enumerate(values):
                        while stack and values[stack[-1]] < value:
                            answer[stack.pop()] = value
                        stack.append(i)
                    return answer


                print(next_greater([2, 1, 2, 4, 3]))     # [4, 2, 4, -1, -1]
                ''',
            ),
        ],
        [
            "`prefix[j] - prefix[i]` is the sum of `items[i:j]`: build the prefix array once and answer queries in O(1).",
            "Prefix sums plus a dict count subarrays with a given sum, even with negative numbers.",
            "A monotonic stack answers next-greater and next-smaller questions in O(n).",
            "Reach for these patterns when a brute force re-scans the same range again and again.",
        ],
        r'''
        from itertools import accumulate

        sales = [120, 80, 150, 90, 200, 170, 210]
        prefix = [0, *accumulate(sales)]


        def total(start_day: int, end_day: int) -> int:
            """Total sales from start_day to end_day inclusive (0-based), in O(1)."""
            return prefix[end_day + 1] - prefix[start_day]


        def days_until_higher(values: list[int]) -> list[int]:
            wait = [0] * len(values)
            stack: list[int] = []
            for day, value in enumerate(values):
                while stack and values[stack[-1]] < value:
                    earlier = stack.pop()
                    wait[earlier] = day - earlier
                stack.append(day)
            return wait


        assert total(0, 6) == sum(sales)
        assert total(2, 4) == 150 + 90 + 200
        assert days_until_higher(sales) == [2, 1, 2, 1, 2, 1, 0]
        print("all checks passed")
        ''',
        [
            question("With `prefix = [0, 3, 4, 8, 9]` for the items `[3, 1, 4, 1]`, what is the sum of `items[1:3]`?",
                     ["5", "4", "8", "1"], 0,
                     "`prefix[3] - prefix[1] = 8 - 3 = 5`, which is 1 + 4."),
            question("Why does a sliding window fail for 'count subarrays that sum to k' when numbers can be negative?",
                     ["Windows can't shrink", "The sum no longer grows as the window grows, so you can't tell which side to move", "Negative numbers can't be stored in a list", "It doesn't fail"], 1,
                     "Sliding windows rely on sums changing monotonically as the window grows or shrinks; negative numbers break that."),
            question("What is the time complexity of finding the next greater element for every item with a monotonic stack?",
                     ["O(n²)", "O(n log n)", "O(n)", "O(log n)"], 2,
                     "Each index is pushed once and popped at most once."),
        ],
    ),
    "dsa-bit-manipulation": lesson(
        "Integers are sequences of bits. Bitwise operators let you pack many true/false flags into one number, test for powers of two in O(1) and enumerate subsets. These tricks appear in interviews and in real systems, from permissions to Bloom filters.",
        [
            section(
                "The operators",
                "`&` (and), `|` (or), `^` (xor), `~` (not), `<<` and `>>` (shifts). `1 << k` is a number with only bit k set; `x >> k` drops the lowest k bits, which floor-divides by 2ᵏ. `bin(x)` shows the bits and `x.bit_count()` counts the ones (Python 3.10+). Python integers have unlimited size, so `~x` is simply `-x - 1`.",
                r'''
                a, b = 0b1100, 0b1010
                print(bin(a & b), bin(a | b), bin(a ^ b))   # 0b1000 0b1110 0b110
                print(1 << 4, 40 >> 3)                       # 16 5
                print(bin(13), (13).bit_count())             # 0b1101 3
                print(~5)                                    # -6
                ''',
            ),
            section(
                "Flags in one integer",
                "Give each flag its own bit. Set a flag with `|`, clear it with `& ~`, toggle it with `^` and test it with `&`. `enum.IntFlag` gives the bits readable names. One integer column can hold dozens of booleans, and checking several flags at once is a single operation.",
                r'''
                from enum import IntFlag


                class Perm(IntFlag):
                    READ = 1        # 0b001
                    WRITE = 2       # 0b010
                    DELETE = 4      # 0b100


                user = Perm.READ | Perm.WRITE
                print(Perm.WRITE in user, Perm.DELETE in user)     # True False
                user |= Perm.DELETE                                # grant
                user &= ~Perm.WRITE                                # revoke
                print(repr(user), int(user))                       # <Perm.READ|DELETE: 5> 5

                flags = 0
                flags |= 1 << 3                                    # set bit 3
                print(bool(flags & (1 << 3)), bin(flags))          # True 0b1000
                ''',
            ),
            section(
                "Classic tricks",
                "- `x & (x - 1)` clears the lowest set bit, so `x > 0 and x & (x - 1) == 0` tests for a power of two.\n"
                "- `x & -x` isolates the lowest set bit.\n"
                "- `a ^ a == 0` and `a ^ 0 == a`, so XOR-ing a whole list cancels every pair.\n"
                "- The numbers 0 to 2ⁿ - 1 enumerate every subset of n items: bit i of the number means 'take item i'.",
                r'''
                def is_power_of_two(x: int) -> bool:
                    return x > 0 and x & (x - 1) == 0


                def subsets(items: list[str]) -> list[list[str]]:
                    n = len(items)
                    return [[items[i] for i in range(n) if mask >> i & 1] for mask in range(1 << n)]


                print([x for x in range(20) if is_power_of_two(x)])   # [1, 2, 4, 8, 16]
                print(12 & -12)                                       # 4: the lowest set bit of 0b1100
                print(subsets(["a", "b", "c"]))
                # [[], ['a'], ['b'], ['a', 'b'], ['c'], ['a', 'c'], ['b', 'c'], ['a', 'b', 'c']]
                ''',
            ),
        ],
        [
            "`1 << k` builds a mask; `x & mask` tests a bit, `x | mask` sets it and `x & ~mask` clears it.",
            "`x & (x - 1)` drops the lowest set bit: the core of power-of-two and bit-counting tricks.",
            "XOR cancels equal values, which finds the odd one out in O(1) space.",
            "Bitmasks enumerate the 2ⁿ subsets of n items; that's practical up to about n = 20.",
            "In application code, prefer `enum.IntFlag` for readable flags.",
        ],
        r'''
        READ, WRITE, DELETE, ADMIN = (1 << i for i in range(4))


        def grant(perms: int, flag: int) -> int:
            return perms | flag


        def revoke(perms: int, flag: int) -> int:
            return perms & ~flag


        def has(perms: int, flag: int) -> bool:
            return perms & flag == flag              # all the requested bits are set


        def count_set_bits(x: int) -> int:
            count = 0
            while x:
                x &= x - 1                           # clear the lowest set bit
                count += 1
            return count


        def subsets(items):
            return [[items[i] for i in range(len(items)) if mask & (1 << i)]
                    for mask in range(1 << len(items))]


        perms = grant(grant(0, READ), WRITE)
        assert has(perms, READ) and has(perms, READ | WRITE) and not has(perms, DELETE)
        perms = revoke(perms, WRITE)
        assert perms == READ
        assert [count_set_bits(x) for x in (0, 1, 7, 8, 255)] == [0, 1, 3, 1, 8]
        assert len(subsets(["a", "b", "c", "d"])) == 16
        print("all checks passed")
        ''',
        [
            question("What is `0b0110 ^ 0b0011`?", ["0b0101", "0b0111", "0b0010", "0b1001"], 0,
                     "XOR sets the bits that differ: 0110 and 0011 differ in bits 0 and 2, giving 0101."),
            question("Which expression is true exactly when a positive integer x is a power of two?",
                     ["`x & (x - 1) == 0`", "`x | 1 == x`", "`x >> 1 == 0`", "`x ^ x == 0`"], 0,
                     "A power of two has a single set bit, and `x & (x - 1)` clears it, leaving 0."),
            question("How many subsets does a bitmask loop over `range(1 << n)` produce for n = 5?", ["5", "10", "25", "32"], 3,
                     "2⁵ = 32: every combination of in-or-out choices for 5 items."),
        ],
    ),
    "dsa-math": lesson(
        "Coding rounds regularly include math: digits and bases, divisibility, primes, modular arithmetic and counting. A handful of techniques solve most of them: digit loops, Euclid's GCD, the sieve, fast modular power and combinations. Python's big integers remove overflow worries, but interviewers still expect you to explain them.",
        [
            section(
                "Digits, bases and overflow",
                "`divmod(n, 10)` splits off the last digit, and `result = result * 10 + digit` builds a number back up; the same loops convert between bases. Python integers never overflow, but interviewers using Java or C++ expect you to know the limits (a 32-bit int holds about ±2.1 billion, a 64-bit one about ±9.2 × 10¹⁸) and to check before multiplying.\n\n"
                "Python's `//` and `%` round toward negative infinity, so `-7 // 2` is `-4`, whereas C and Java truncate toward zero (`-3`). When a problem says \"truncate\", use `int(a / b)` for small numbers, or divide absolute values and reapply the sign.",
                r'''
                def digit_sum(n: int) -> int:
                    total = 0
                    while n:
                        n, digit = divmod(n, 10)          # the rest, and the last digit
                        total += digit
                    return total


                def to_base(n: int, base: int) -> str:
                    symbols = "0123456789abcdefghijklmnopqrstuvwxyz"
                    if n == 0:
                        return "0"
                    out = []
                    while n:
                        n, remainder = divmod(n, base)
                        out.append(symbols[remainder])
                    return "".join(reversed(out))


                print(digit_sum(2026), to_base(255, 16), int("ff", 16), bin(10))   # 10 ff 255 0b1010
                print(-7 // 2, -7 % 2, int(-7 / 2))      # -4 1 -3: Python floors; C and Java truncate
                ''',
            ),
            section(
                "GCD, LCM and primes",
                "**Euclid's algorithm** finds the greatest common divisor quickly: gcd(a, b) = gcd(b, a mod b), in O(log min(a, b)) steps; the least common multiple is `a // gcd(a, b) * b`. Python has `math.gcd` and `math.lcm`, but be ready to write Euclid.\n\n"
                "To test one number for primality, try divisors only up to √n, because any factor above √n pairs with one below it. To find all primes below n, use the **Sieve of Eratosthenes** (O(n log log n)); the same trial division gives a prime factorisation.",
                r'''
                import math


                def gcd(a: int, b: int) -> int:
                    while b:
                        a, b = b, a % b                   # gcd(a, b) = gcd(b, a mod b)
                    return abs(a)


                def is_prime(n: int) -> bool:
                    if n < 2:
                        return False
                    for d in range(2, math.isqrt(n) + 1):  # a composite n has a factor <= sqrt(n)
                        if n % d == 0:
                            return False
                    return True


                def prime_factors(n: int) -> list[int]:
                    factors, d = [], 2
                    while d * d <= n:
                        while n % d == 0:
                            factors.append(d)
                            n //= d
                        d += 1
                    if n > 1:
                        factors.append(n)                 # what's left is a prime
                    return factors


                print(gcd(84, 36), math.lcm(4, 6), is_prime(97), prime_factors(360))   # 12 12 True [2, 2, 2, 3, 3, 5]
                ''',
            ),
            section(
                "Modular arithmetic and fast power",
                "When true answers are astronomically large, problems ask for them **modulo 10⁹ + 7**, a large prime. You can reduce after every addition and multiplication, because (a + b) mod m and (a × b) mod m depend only on a mod m and b mod m, so numbers stay small. Subtraction may go negative, so add m (Python's `%` already returns a non-negative result).\n\n"
                "Division is different: multiply by the **modular inverse** instead. When m is prime, Fermat's little theorem gives a⁻¹ = a^(m-2) mod m. Compute powers with **exponentiation by squaring** in O(log n) multiplications; Python's `pow(a, b, m)` does exactly that, and `pow(a, -1, m)` computes inverses directly.",
                r'''
                MOD = 10**9 + 7


                def power(base: int, exponent: int, mod: int) -> int:
                    result = 1
                    base %= mod
                    while exponent:                       # square and multiply: O(log exponent)
                        if exponent & 1:
                            result = result * base % mod
                        base = base * base % mod
                        exponent >>= 1
                    return result


                a, b = 10**18, 10**18 + 3
                print((a * b) % MOD == (a % MOD) * (b % MOD) % MOD)      # True: reduce at every step
                print(power(2, 10**18, MOD) == pow(2, 10**18, MOD))      # True
                inverse = pow(3, MOD - 2, MOD)                            # Fermat's little theorem
                print(3 * inverse % MOD, pow(3, -1, MOD) == inverse)     # 1 True
                ''',
            ),
            section(
                "Counting: permutations, combinations and probability",
                "Ordered arrangements of k items from n are permutations, n! / (n - k)!; unordered choices are combinations, C(n, k) = n! / (k! (n - k)!), available as `math.perm` and `math.comb`. Pascal's rule C(n, k) = C(n - 1, k - 1) + C(n - 1, k) turns counting problems into DP. For many queries modulo a prime, precompute factorials and inverse factorials once, and answer each query in O(1).\n\n"
                "**Inclusion-exclusion** counts unions: |A ∪ B| = |A| + |B| - |A ∩ B|. Probability is often favourable counts divided by total counts; keep it exact with integers or `fractions.Fraction`, not floats.",
                r'''
                import math
                from fractions import Fraction

                MOD = 10**9 + 7
                N = 1000
                fact = [1] * (N + 1)
                for i in range(1, N + 1):
                    fact[i] = fact[i - 1] * i % MOD
                inv_fact = [1] * (N + 1)
                inv_fact[N] = pow(fact[N], MOD - 2, MOD)
                for i in range(N, 0, -1):
                    inv_fact[i - 1] = inv_fact[i] * i % MOD


                def n_choose_k(n: int, k: int) -> int:     # O(1) per query after O(N) setup
                    if k < 0 or k > n:
                        return 0
                    return fact[n] * inv_fact[k] % MOD * inv_fact[n - k] % MOD


                print(math.comb(5, 2), math.perm(5, 2), n_choose_k(1000, 500) == math.comb(1000, 500) % MOD)   # 10 20 True
                multiples = 1000 // 3 + 1000 // 5 - 1000 // 15    # multiples of 3 or 5 up to 1000
                print(multiples, Fraction(1, 6) + Fraction(1, 3))   # 467 1/2
                ''',
            ),
        ],
        [
            "Peel digits with `divmod(n, 10)`; remember that Python floors negative division while C and Java truncate.",
            "Euclid's algorithm computes the GCD in O(log n); lcm(a, b) = a // gcd(a, b) * b.",
            "Test one number for primality up to √n; sieve all primes below n in O(n log log n).",
            "Reduce modulo m after every + and ×, and divide with a modular inverse (a^(m-2) mod m for prime m).",
            "Exponentiation by squaring computes powers in O(log n); combinations come from factorials, Pascal's rule or `math.comb`.",
        ],
        r'''
        import math
        import random

        MOD = 10**9 + 7


        def gcd(a: int, b: int) -> int:
            while b:
                a, b = b, a % b
            return abs(a)


        def is_prime(n: int) -> bool:
            if n < 2:
                return False
            if n % 2 == 0:
                return n == 2
            for d in range(3, math.isqrt(n) + 1, 2):     # odd divisors up to sqrt(n)
                if n % d == 0:
                    return False
            return True


        def sieve(n: int) -> list[int]:
            """All primes below n."""
            flags = bytearray([1]) * max(n, 2)
            flags[0] = flags[1] = 0
            for p in range(2, math.isqrt(n - 1) + 1 if n > 1 else 2):
                if flags[p]:
                    flags[p * p :: p] = bytes(len(range(p * p, len(flags), p)))
            return [i for i in range(n) if flags[i]]


        def power_mod(base: int, exponent: int, mod: int) -> int:
            result, base = 1 % mod, base % mod
            while exponent:
                if exponent & 1:
                    result = result * base % mod
                base = base * base % mod
                exponent >>= 1
            return result


        def n_choose_k_mod(n: int, k: int) -> int:
            if k < 0 or k > n:
                return 0
            numerator = denominator = 1
            for i in range(k):
                numerator = numerator * (n - i) % MOD
                denominator = denominator * (i + 1) % MOD
            return numerator * power_mod(denominator, MOD - 2, MOD) % MOD


        # Test each tool against Python's built-ins on many random inputs
        for _ in range(2000):
            a, b = random.randint(0, 10**6), random.randint(0, 10**6)
            assert gcd(a, b) == math.gcd(a, b)
            assert power_mod(a, b, 1_000_003) == pow(a, b, 1_000_003)
        assert sieve(50) == [n for n in range(50) if is_prime(n)] == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]
        assert len(sieve(1_000_000)) == 78498
        assert all(n_choose_k_mod(n, k) == math.comb(n, k) % MOD for n in range(60) for k in range(n + 1))
        assert n_choose_k_mod(5, 7) == 0
        print("math toolkit: all tests pass")
        ''',
        [
            question("What is `-7 // 2` in Python?", ["-3", "-4", "-3.5", "3"], 1,
                     "Python's floor division rounds toward negative infinity; C and Java would give -3."),
            question("Why do coding problems often ask for answers modulo 10⁹ + 7?",
                     ["It makes the code faster", "The true answers are huge; reducing modulo a large prime keeps numbers small while still checking correctness",
                      "Python requires it", "It avoids negative numbers"], 1,
                     "Being prime also guarantees modular inverses exist, so division works through Fermat's little theorem."),
            question("To test whether n is prime by trial division, which divisors must you check?",
                     ["Every number below n", "2 up to √n", "Odd numbers up to n / 2", "Only primes above √n"], 1,
                     "If n = a × b with a ≤ b, then a ≤ √n, so a factor would have been found by then."),
        ],
    ),
    "dsa-coding-round": lesson(
        "A coding round tests how you solve problems, not only whether you finish. Use the same method every time: clarify the problem and its constraints, state a brute force, optimise by recognising the pattern, write clean code, test it out loud, and analyse its complexity, thinking aloud throughout.",
        [
            section(
                "Clarify, and let the constraints guide you",
                "Before writing code, restate the problem and ask: How large can the input be? Can it be empty? Are there duplicates or negative numbers? Is it sorted? What should be returned when there's no answer? Then work one example by hand. Interviewers often leave details out on purpose to see whether you ask.\n\n"
                "The input size tells you roughly which complexity will pass, which narrows the search for an algorithm:",
                r'''
                n up to         target complexity       typical techniques
                10 to 20        O(2ⁿ), O(n!)            backtracking, bitmasks
                500             O(n³)                   triple loops, interval DP
                10⁴             O(n²)                   nested loops, 2-D dynamic programming
                10⁶             O(n log n), O(n)        sorting, heaps, hashing, two pointers, prefix sums
                10⁹ and more    O(log n), O(1)          binary search, math formulas
                ''',
                "text",
            ),
            section(
                "From brute force to the right pattern",
                "Always state the brute force and its complexity first: it shows you understand the problem and gives you a fallback. Then look for the repeated work it does, and match the problem's wording to a known pattern:\n\n"
                "- Pairs that sum to a target: a hash map, or sort and use two pointers.\n"
                "- Longest or shortest contiguous subarray or substring: a sliding window, or prefix sums with a hash map.\n"
                "- Sorted input, or \"minimise the maximum\": binary search, possibly on the answer.\n"
                "- Top k, k-th largest, or a running median: a heap.\n"
                "- Shortest path in an unweighted grid or graph: BFS; with weights, Dijkstra.\n"
                "- All combinations, permutations or subsets: backtracking.\n"
                "- Counting ways or minimum cost with overlapping subproblems: dynamic programming.\n"
                "- Intervals: sort by start. Next greater element: a monotonic stack. Dependencies: topological sort. Connected groups: union-find.",
                r'''
                def two_sum_brute_force(nums: list[int], target: int) -> tuple[int, int] | None:
                    for i in range(len(nums)):                # O(n²): every pair
                        for j in range(i + 1, len(nums)):
                            if nums[i] + nums[j] == target:
                                return i, j
                    return None


                def two_sum(nums: list[int], target: int) -> tuple[int, int] | None:
                    seen: dict[int, int] = {}                 # O(n): remember what we've passed
                    for i, num in enumerate(nums):
                        if target - num in seen:
                            return seen[target - num], i
                        seen[num] = i
                    return None


                assert two_sum([2, 7, 11, 15], 9) == two_sum_brute_force([2, 7, 11, 15], 9) == (0, 1)
                ''',
            ),
            section(
                "Write clean code, then test it out loud",
                "Use clear names, a small helper function where it helps, and handle edge cases up front. Then test before you say you're done: trace the example line by line, then try edge cases (empty input, one element, duplicates, negative numbers, very large values). Writing those cases as asserts is a habit that impresses interviewers. It's also exactly how this app's practice mode works: open any DSA problem and choose **Solve it in the browser** to run your code against its tests.\n\n"
                "A powerful extra check is to compare your fast solution with the brute force on many small random inputs.",
                r'''
                import random


                def longest_unique_substring(text: str) -> int:
                    last_seen: dict[str, int] = {}
                    start = best = 0
                    for end, char in enumerate(text):
                        if last_seen.get(char, -1) >= start:  # repeated inside the window: move start past it
                            start = last_seen[char] + 1
                        last_seen[char] = end
                        best = max(best, end - start + 1)
                    return best


                def brute_force(text: str) -> int:
                    return max((j - i for i in range(len(text) + 1) for j in range(i, len(text) + 1)
                                if len(set(text[i:j])) == j - i), default=0)


                assert longest_unique_substring("abcabcbb") == 3      # the example
                assert longest_unique_substring("") == 0              # edge cases
                assert longest_unique_substring("bbbb") == 1
                assert longest_unique_substring("abba") == 2
                for _ in range(300):                                  # random tests against the brute force
                    text = "".join(random.choice("abc") for _ in range(random.randint(0, 8)))
                    assert longest_unique_substring(text) == brute_force(text), text
                ''',
            ),
            section(
                "Think aloud, manage time, and recover when stuck",
                "Interviewers grade your reasoning, so narrate it: what you're trying, why, and what you've ruled out. A typical 45-minute round runs about 5 minutes clarifying, 5 to 10 choosing an approach, 15 to 20 coding, 5 to 10 testing and analysing complexity, and the rest on follow-ups.\n\n"
                "If you get stuck, try a smaller or simpler version (sorted input, tiny n), work examples by hand looking for structure, run through the pattern list, or ask for a hint. Taking a hint isn't failure; silence is worse. At the end, state the time and space complexity, the trade-offs, and how you'd extend or scale the solution.",
            ),
        ],
        [
            "Clarify inputs, edge cases and output before coding, and work one example by hand.",
            "Use the input size to pick a target complexity (10⁵ means O(n log n) or better).",
            "State the brute force first, then match the problem to a pattern to optimise it.",
            "Test out loud: the example, edge cases, and random comparisons against the brute force.",
            "Think aloud, keep to time, ask for hints when stuck, and finish with complexity and trade-offs.",
        ],
        r'''
        import random

        # Problem: given non-negative integers nums and a budget k, return the length of the longest
        # contiguous subarray whose sum is at most k.
        #
        # 1. Clarify: numbers are >= 0, so a window's sum only grows as it widens; empty input -> 0;
        #    n is up to 10⁵, so O(n²) is too slow: aim for O(n log n) or O(n).
        # 2. Brute force: try every start and end with a running sum, O(n²).
        # 3. Pattern: "longest contiguous subarray" plus non-negative numbers -> sliding window, O(n).


        def longest_brute_force(nums: list[int], k: int) -> int:
            best = 0
            for start in range(len(nums)):
                total = 0
                for end in range(start, len(nums)):
                    total += nums[end]
                    if total > k:
                        break
                    best = max(best, end - start + 1)
            return best


        def longest_within_budget(nums: list[int], k: int) -> int:
            best = total = start = 0
            for end, value in enumerate(nums):
                total += value                        # widen the window to include nums[end]
                while total > k:                      # shrink from the left until it fits again
                    total -= nums[start]
                    start += 1
                best = max(best, end - start + 1)
            return best


        # 4. Test out loud: the example, edge cases, then random comparisons with the brute force.
        assert longest_within_budget([3, 1, 2, 1, 1], 4) == 3       # [1, 2, 1] or [2, 1, 1]
        assert longest_within_budget([], 5) == 0
        assert longest_within_budget([7], 5) == 0
        assert longest_within_budget([0, 0, 0], 0) == 3
        for _ in range(500):
            nums = [random.randint(0, 9) for _ in range(random.randint(0, 12))]
            k = random.randint(0, 20)
            assert longest_within_budget(nums, k) == longest_brute_force(nums, k), (nums, k)

        # 5. Complexity: each index enters and leaves the window at most once -> O(n) time, O(1) space.
        print("all tests pass")
        ''',
        [
            question("The input can hold up to 10⁵ items. Which complexity should you aim for?",
                     ["O(2ⁿ)", "O(n²)", "O(n log n) or better", "O(n³)"], 2,
                     "About 10⁸ simple operations per second is a safe budget; n² = 10¹⁰ is far too slow."),
            question("A problem asks for the longest contiguous substring with some property. Which technique should you consider first?",
                     ["Dijkstra's algorithm", "A sliding window", "Topological sort", "Backtracking"], 1,
                     "Contiguous ranges whose validity changes monotonically as they grow or shrink are the sliding window's home ground."),
            question("You're stuck halfway through an interview problem. What's the best move?",
                     ["Stay silent until you think of something", "Talk through a smaller example, revisit the patterns, and ask for a hint if needed",
                      "Switch to a different problem", "Write the brute force without explaining it"], 1,
                     "Interviewers assess your reasoning; showing it, and using hints well, scores far better than silence."),
        ],
    ),
}

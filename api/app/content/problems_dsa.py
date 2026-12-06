"""Coding interview problems for Data Structures and Algorithms with Python.

Every solution is runnable: the asserts at the end of each one are its tests.
"""

from app.content._build import problem, section

SOLUTION_NOTE = "Run it as a script: the asserts at the end are the tests."


def coding(
    id: str,
    title: str,
    difficulty: str,
    category: str,
    tags: list[str],
    lessons: list[str],
    prompt: str,
    examples: str,
    hints: list[str],
    approach: str,
    code: str,
    complexity: str,
    follow_ups: str,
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
            section("Python solution", SOLUTION_NOTE, code),
            section("Complexity", complexity),
            section("Follow-up questions", follow_ups),
        ],
        lessons,
        examples=examples,
        tags=tags,
    )


ARRAYS = "Arrays and hashing"
WINDOWS = "Two pointers and sliding window"
STACKS = "Stacks and monotonic stacks"
SEARCH = "Binary search"
LINKED = "Linked lists"
TREES = "Trees"
HEAPS = "Heaps"
GRAPHS = "Graphs"
BACKTRACK = "Backtracking"
DP = "Dynamic programming"
GREEDY = "Greedy and intervals"
DESIGN = "Design a data structure"
BITS = "Bit manipulation"

PROBLEMS = [
    # ------------------------------------------------------------------ arrays and hashing
    coding(
        "two-sum", "Two Sum", "Easy", ARRAYS, ["Hash map"], ["dsa-hashing", "dsa-arrays"],
        "Given a list of integers `nums` and an integer `target`, return the indexes of the two numbers that add up to `target`. Use each element at most once. Return `None` if no pair exists.",
        r"""
        Input:  nums = [2, 7, 11, 15], target = 9
        Output: (0, 1)          # 2 + 7 == 9
        Input:  nums = [3, 3], target = 6
        Output: (0, 1)
        """,
        [
            "The brute force checks every pair, which is O(n²). What do you need to know, at each number, to finish in one pass?",
            "For each `num`, you are looking for `target - num`. Which data structure answers 'have I seen this value, and where?' in O(1)?",
        ],
        "Brute force: try every pair with two nested loops, which is O(n²).\n\n"
        "Better: walk the list once and keep a dict from each value you've seen to its index. At each number, the partner you need is `target - num`; if it's already in the dict, you've found the pair. Check before you insert, so a number can't pair with itself.",
        r'''
        def two_sum(nums: list[int], target: int) -> tuple[int, int] | None:
            seen: dict[int, int] = {}            # value -> index
            for i, num in enumerate(nums):
                need = target - num
                if need in seen:
                    return seen[need], i
                seen[num] = i
            return None


        assert two_sum([2, 7, 11, 15], 9) == (0, 1)
        assert two_sum([3, 2, 4], 6) == (1, 2)
        assert two_sum([3, 3], 6) == (0, 1)
        assert two_sum([1, 2], 7) is None
        ''',
        "Time O(n): one pass with O(1) dict operations. Space O(n) for the dict.",
        "- What if the list is sorted? Use two pointers from both ends for O(1) extra space.\n"
        "- What if you must return every pair? Keep counts instead of one index, and be careful with duplicates.\n"
        "- What if the data doesn't fit in memory? Sort it externally, then stream it with two pointers, or partition it by hash.",
    ),
    coding(
        "group-anagrams", "Group Anagrams", "Medium", ARRAYS, ["Hash map", "Strings"], ["dsa-hashing"],
        "Given a list of lowercase words, group the words that are anagrams of each other, meaning they use exactly the same letters. Return the groups in any order.",
        r"""
        Input:  ["eat", "tea", "tan", "ate", "nat", "bat"]
        Output: [["eat", "tea", "ate"], ["tan", "nat"], ["bat"]]
        """,
        [
            "Two words are anagrams when some 'signature' of them is equal. What signature could you compute?",
            "Use the signature as a dict key and append each word to that key's list.",
        ],
        "Anagrams share the same multiset of letters, so give each word a key that ignores letter order and group by it:\n\n"
        "- `''.join(sorted(word))` is simple and costs O(k log k) per word of length k.\n"
        "- A tuple of 26 letter counts costs O(k) per word, which is faster for long words.\n\n"
        "A `defaultdict(list)` collects the groups in one pass.",
        r'''
        from collections import defaultdict


        def group_anagrams(words: list[str]) -> list[list[str]]:
            groups: dict[tuple[int, ...], list[str]] = defaultdict(list)
            for word in words:
                counts = [0] * 26
                for ch in word:
                    counts[ord(ch) - ord("a")] += 1
                groups[tuple(counts)].append(word)      # lists can't be keys; tuples can
            return list(groups.values())


        result = group_anagrams(["eat", "tea", "tan", "ate", "nat", "bat"])
        assert sorted(sorted(group) for group in result) == [["ate", "eat", "tea"], ["bat"], ["nat", "tan"]]
        assert group_anagrams([""]) == [[""]]
        ''',
        "Time O(n·k) for n words of length k. Space O(n·k) for the groups.",
        "- What if the words contain Unicode? Use `Counter(word)` turned into a sorted tuple of items, or the sorted-string key.\n"
        "- How would you do this for a billion words? Map each word to its key, then shuffle by key (MapReduce style) so each machine groups one range of keys.",
    ),
    coding(
        "top-k-frequent", "Top K Frequent Elements", "Medium", ARRAYS, ["Counting", "Bucket sort", "Heap"], ["dsa-hashing", "dsa-heaps"],
        "Given a list of integers `nums` and an integer `k`, return the `k` most frequent values. You may assume the answer is unique. Aim for better than O(n log n).",
        r"""
        Input:  nums = [1, 1, 1, 2, 2, 3], k = 2
        Output: [1, 2]
        """,
        [
            "Start by counting with `collections.Counter`. The question is how to pick the top k without sorting all counts.",
            "A frequency can only be between 1 and n. Could you use the frequency as a list index?",
        ],
        "Count every value with `Counter` in O(n). Then pick the top k:\n\n"
        "- Sorting the counts is O(n log n).\n"
        "- A heap of size k (`heapq.nlargest(k, counts, key=counts.get)`) is O(n log k).\n"
        "- Bucket sort is O(n): put each value in `buckets[frequency]`, then walk the buckets from the highest frequency down until you have k values.",
        r'''
        from collections import Counter


        def top_k_frequent(nums: list[int], k: int) -> list[int]:
            counts = Counter(nums)
            buckets: list[list[int]] = [[] for _ in range(len(nums) + 1)]   # index = frequency
            for value, frequency in counts.items():
                buckets[frequency].append(value)
            result: list[int] = []
            for frequency in range(len(buckets) - 1, 0, -1):
                for value in buckets[frequency]:
                    result.append(value)
                    if len(result) == k:
                        return result
            return result


        assert top_k_frequent([1, 1, 1, 2, 2, 3], 2) == [1, 2]
        assert top_k_frequent([4], 1) == [4]
        assert sorted(top_k_frequent([5, 5, 6, 6, 7], 2)) == [5, 6]
        ''',
        "Time O(n) for counting and bucketing. Space O(n).",
        "- What if the data is a stream? Keep counts and a size-k min-heap, or use an approximate structure such as Count-Min Sketch with a heap of heavy hitters.\n"
        "- Where is this used? Trending hashtags, the most-viewed products and the top error messages in logs.",
    ),
    coding(
        "product-except-self", "Product of Array Except Self", "Medium", ARRAYS, ["Prefix products"], ["dsa-arrays", "dsa-prefix-monotonic"],
        "Given a list `nums`, return a list where position `i` holds the product of every element except `nums[i]`. Don't use division, and run in O(n).",
        r"""
        Input:  [1, 2, 3, 4]
        Output: [24, 12, 8, 6]
        Input:  [-1, 1, 0, -3, 3]
        Output: [0, 0, 9, 0, 0]
        """,
        [
            "The answer at `i` is (product of everything to the left of i) × (product of everything to the right of i).",
            "Compute the left products in one pass and multiply in the right products in a second pass from the end.",
        ],
        "Division fails when the list contains a zero, and the interviewer forbids it anyway.\n\n"
        "Split the answer into a prefix product and a suffix product. First pass, left to right: store in `result[i]` the product of everything before i. Second pass, right to left: keep a running suffix product and multiply it into `result[i]`. The output list does the work of the prefix array, so the extra space is O(1).",
        r'''
        def product_except_self(nums: list[int]) -> list[int]:
            n = len(nums)
            result = [1] * n
            prefix = 1
            for i in range(n):                 # result[i] = product of everything left of i
                result[i] = prefix
                prefix *= nums[i]
            suffix = 1
            for i in range(n - 1, -1, -1):     # multiply in everything right of i
                result[i] *= suffix
                suffix *= nums[i]
            return result


        assert product_except_self([1, 2, 3, 4]) == [24, 12, 8, 6]
        assert product_except_self([-1, 1, 0, -3, 3]) == [0, 0, 9, 0, 0]
        assert product_except_self([5, 2]) == [2, 5]
        ''',
        "Time O(n), two passes. Space O(1) beyond the output list.",
        "- What if you could use division? Count the zeros: with two or more every answer is 0; with one, only that position is non-zero.\n"
        "- The same prefix/suffix idea solves 'trapping rain water' and 'best time to buy and sell stock'.",
    ),
    coding(
        "longest-consecutive", "Longest Consecutive Sequence", "Medium", ARRAYS, ["Set"], ["dsa-hashing"],
        "Given an unsorted list of integers, return the length of the longest run of consecutive values (such as 1, 2, 3, 4). The values don't need to be next to each other in the list. Run in O(n).",
        r"""
        Input:  [100, 4, 200, 1, 3, 2]
        Output: 4               # 1, 2, 3, 4
        """,
        [
            "Sorting gives O(n log n). To get O(n), you need O(1) membership tests.",
            "Only start counting at a number that begins a run: one where `num - 1` is not present.",
        ],
        "Sort and scan is O(n log n). For O(n), put every value in a set. A value starts a run only if `value - 1` isn't in the set; from each start, count upwards while `value + length` is in the set.\n\n"
        "Each value is visited at most twice (once in the outer loop, once while counting a run), so the total work is O(n) even though there is a nested loop.",
        r'''
        def longest_consecutive(nums: list[int]) -> int:
            values = set(nums)
            best = 0
            for value in values:
                if value - 1 in values:
                    continue                     # not the start of a run
                length = 1
                while value + length in values:
                    length += 1
                best = max(best, length)
            return best


        assert longest_consecutive([100, 4, 200, 1, 3, 2]) == 4
        assert longest_consecutive([0, 3, 7, 2, 5, 8, 4, 6, 0, 1]) == 9
        assert longest_consecutive([]) == 0
        ''',
        "Time O(n): set building plus at most two visits per value. Space O(n).",
        "- Why iterate over the set rather than the list? Duplicates in the list would recount the same run.\n"
        "- Union-find also solves it by joining each value with value + 1, but the set version is simpler.",
    ),
    coding(
        "subarray-sum-k", "Subarray Sum Equals K", "Medium", ARRAYS, ["Prefix sums", "Hash map"], ["dsa-prefix-monotonic", "dsa-hashing"],
        "Given a list of integers (which may be negative) and an integer `k`, count the contiguous subarrays whose sum is exactly `k`.",
        r"""
        Input:  nums = [1, 1, 1], k = 2
        Output: 2
        Input:  nums = [1, -1, 0], k = 0
        Output: 3               # [1, -1], [0], [1, -1, 0]
        """,
        [
            "The sum of `nums[i:j]` equals `prefix[j] - prefix[i]`. What condition on prefix sums means the subarray sums to k?",
            "As you walk, keep a count of every prefix sum seen so far. Negative numbers rule out a sliding window.",
        ],
        "Checking every subarray is O(n²). A sliding window doesn't work because negative numbers mean the sum doesn't grow monotonically.\n\n"
        "Use prefix sums. If the running total is `total` now and some earlier prefix was `total - k`, the elements between them sum to k. Keep a dict counting how many times each prefix sum has occurred, seeded with `{0: 1}` for the empty prefix, and add `counts[total - k]` at every step.",
        r'''
        def subarray_sum(nums: list[int], k: int) -> int:
            seen = {0: 1}                  # prefix sum -> how many times it occurred
            total = count = 0
            for num in nums:
                total += num
                count += seen.get(total - k, 0)    # earlier prefixes that leave exactly k
                seen[total] = seen.get(total, 0) + 1
            return count


        assert subarray_sum([1, 1, 1], 2) == 2
        assert subarray_sum([1, 2, 3], 3) == 2
        assert subarray_sum([1, -1, 0], 0) == 3
        assert subarray_sum([], 0) == 0
        ''',
        "Time O(n). Space O(n) for the prefix-sum counts.",
        "- What if all numbers are positive? A sliding window also works, with O(1) space.\n"
        "- How would you return the longest such subarray? Store the first index of each prefix sum instead of a count.",
    ),
    # ------------------------------------------------------------------ two pointers and sliding window
    coding(
        "three-sum", "3Sum", "Medium", WINDOWS, ["Two pointers", "Sorting"], ["dsa-arrays", "dsa-sorting"],
        "Given a list of integers, return every unique triplet `[a, b, c]` with `a + b + c == 0`. The result must not contain duplicate triplets.",
        r"""
        Input:  [-1, 0, 1, 2, -1, -4]
        Output: [[-1, -1, 2], [-1, 0, 1]]
        """,
        [
            "Sort first. Then fix the first number; what problem is left for the other two?",
            "The rest is two-sum on a sorted list: move a left and a right pointer towards each other. Skip equal neighbours to avoid duplicates.",
        ],
        "Three nested loops are O(n³), and removing duplicates afterwards is messy.\n\n"
        "Sort the list. For each index i, look for two numbers after it that sum to `-nums[i]` using two pointers: if the total is too small, move left up; if too large, move right down. Skip a value of i equal to the previous one, and after a match skip equal left values, so each triplet appears once. Stop early when `nums[i] > 0`, since three positives can't sum to zero.",
        r'''
        def three_sum(nums: list[int]) -> list[list[int]]:
            nums = sorted(nums)
            result: list[list[int]] = []
            for i in range(len(nums) - 2):
                if nums[i] > 0:
                    break                              # three positives can't sum to 0
                if i > 0 and nums[i] == nums[i - 1]:
                    continue                           # skip duplicate first values
                left, right = i + 1, len(nums) - 1
                while left < right:
                    total = nums[i] + nums[left] + nums[right]
                    if total < 0:
                        left += 1
                    elif total > 0:
                        right -= 1
                    else:
                        result.append([nums[i], nums[left], nums[right]])
                        left += 1
                        right -= 1
                        while left < right and nums[left] == nums[left - 1]:
                            left += 1                  # skip duplicate second values
            return result


        assert three_sum([-1, 0, 1, 2, -1, -4]) == [[-1, -1, 2], [-1, 0, 1]]
        assert three_sum([0, 1, 1]) == []
        assert three_sum([0, 0, 0, 0]) == [[0, 0, 0]]
        ''',
        "Time O(n²): O(n log n) to sort plus O(n) two-pointer scans for each of n first values. Space O(1) extra, apart from sorting and the output.",
        "- How would you solve 4Sum? Add one more outer loop: O(n³).\n"
        "- How would you find the triplet closest to a target? Same scan, tracking the smallest `abs(total - target)`.",
    ),
    coding(
        "container-most-water", "Container With Most Water", "Medium", WINDOWS, ["Two pointers", "Greedy"], ["dsa-arrays"],
        "You get a list of wall heights; wall `i` stands at position `i`. Choose two walls that, with the ground, hold the most water. Return that amount, which is the width between the walls times the shorter wall's height.",
        r"""
        Input:  [1, 8, 6, 2, 5, 4, 8, 3, 7]
        Output: 49              # walls at index 1 (8) and 8 (7): width 7 × height 7
        """,
        [
            "Start with the widest container: the first and last walls. Which pointer should move?",
            "The shorter wall limits the area. Moving the taller wall inward can never help, because width shrinks and height can't exceed the short wall.",
        ],
        "Trying every pair is O(n²).\n\n"
        "Start with pointers at both ends, the widest possible container. Record its area, then move the pointer at the shorter wall inward. That's safe: any container that keeps the shorter wall is narrower and no taller, so it can't beat the current one. Every step discards one wall, giving O(n).",
        r'''
        def max_area(heights: list[int]) -> int:
            left, right = 0, len(heights) - 1
            best = 0
            while left < right:
                width = right - left
                best = max(best, width * min(heights[left], heights[right]))
                if heights[left] < heights[right]:
                    left += 1                      # the shorter wall limits the area: move it
                else:
                    right -= 1
            return best


        assert max_area([1, 8, 6, 2, 5, 4, 8, 3, 7]) == 49
        assert max_area([1, 1]) == 1
        assert max_area([4, 3, 2, 1, 4]) == 16
        ''',
        "Time O(n), one pass. Space O(1).",
        "- How would you justify the greedy step in an interview? Explain that it never discards a pair that could beat the current best.\n"
        "- Related problem: 'trapping rain water' also uses two pointers, but sums water over every position.",
    ),
    coding(
        "longest-substring-no-repeat", "Longest Substring Without Repeating Characters", "Medium", WINDOWS, ["Sliding window", "Hash map"], ["dsa-arrays", "dsa-hashing"],
        "Given a string, return the length of its longest substring in which no character repeats.",
        r"""
        Input:  "abcabcbb"
        Output: 3               # "abc"
        Input:  "pwwkew"
        Output: 3               # "wke"
        """,
        [
            "Keep a window `[start, i]` that has no repeats. What should happen when character i is already inside the window?",
            "Remember the last index of every character. On a repeat, move `start` just past that index, but never backwards.",
        ],
        "Checking every substring is O(n³), or O(n²) with a set.\n\n"
        "Slide a window. Store each character's most recent index in a dict. When the current character was last seen inside the window (at or after `start`), jump `start` to one past that position. The window is always repeat-free, so its length is a candidate answer.",
        r'''
        def longest_unique_substring(s: str) -> int:
            last_seen: dict[str, int] = {}
            start = best = 0
            for i, ch in enumerate(s):
                if last_seen.get(ch, -1) >= start:
                    start = last_seen[ch] + 1          # jump past the earlier copy
                last_seen[ch] = i
                best = max(best, i - start + 1)
            return best


        assert longest_unique_substring("abcabcbb") == 3
        assert longest_unique_substring("bbbbb") == 1
        assert longest_unique_substring("pwwkew") == 3
        assert longest_unique_substring("") == 0
        assert longest_unique_substring("abba") == 2   # start must never move backwards
        ''',
        "Time O(n). Space O(min(n, alphabet size)).",
        "- What if at most k distinct characters are allowed? Keep counts per character and shrink from the left while there are more than k keys.\n"
        "- Common bug: moving `start` back to an index before the window, which the `abba` test catches.",
    ),
    coding(
        "min-window-substring", "Minimum Window Substring", "Hard", WINDOWS, ["Sliding window", "Counting"], ["dsa-arrays", "dsa-hashing"],
        "Given strings `s` and `t`, return the shortest substring of `s` that contains every character of `t`, including duplicates. Return an empty string if there is none.",
        r"""
        Input:  s = "ADOBECODEBANC", t = "ABC"
        Output: "BANC"
        Input:  s = "a", t = "aa"
        Output: ""
        """,
        [
            "Grow the window to the right until it covers `t`, then shrink it from the left while it still covers `t`.",
            "Keep a count of what you still need, and a single number `missing`, so checking 'does the window cover t?' is O(1).",
        ],
        "Expand the right edge one character at a time and keep `need[ch]`, the number of each character still required. A counter `missing` tracks how many characters of `t` aren't covered yet; it drops when you add a character that was still needed.\n\n"
        "When `missing` reaches 0 the window is valid: record it if it's the shortest so far, then remove characters from the left until it stops being valid. Each index enters and leaves the window once.",
        r'''
        from collections import Counter


        def min_window(s: str, t: str) -> str:
            if not s or not t:
                return ""
            need = Counter(t)                  # may go negative for surplus characters
            missing = len(t)                   # characters of t not yet covered
            left = 0
            best_start, best_len = 0, len(s) + 1
            for right, ch in enumerate(s):
                if need[ch] > 0:
                    missing -= 1
                need[ch] -= 1
                while missing == 0:            # valid window: try to shrink it
                    if right - left + 1 < best_len:
                        best_start, best_len = left, right - left + 1
                    need[s[left]] += 1
                    if need[s[left]] > 0:
                        missing += 1           # we just dropped a needed character
                    left += 1
            return "" if best_len > len(s) else s[best_start:best_start + best_len]


        assert min_window("ADOBECODEBANC", "ABC") == "BANC"
        assert min_window("a", "a") == "a"
        assert min_window("a", "aa") == ""
        assert min_window("aaflslflsldkalskaaa", "aaa") == "aaa"
        ''',
        "Time O(|s| + |t|): each index of s enters and leaves the window once. Space O(alphabet size).",
        "- Why use `missing` instead of comparing two counters? Comparing costs O(alphabet) per step; the counter makes each step O(1).\n"
        "- Variant: find all anagrams of t in s, which uses a fixed-size window.",
    ),
    # ------------------------------------------------------------------ stacks
    coding(
        "valid-parentheses", "Valid Parentheses", "Easy", STACKS, ["Stack"], ["dsa-stacks-queues"],
        "Given a string made of the characters `()[]{}`, decide whether every bracket is closed by the same type of bracket, in the correct order.",
        r"""
        Input:  "{[()]}"   Output: True
        Input:  "([)]"     Output: False
        Input:  "(("       Output: False
        """,
        [
            "The most recently opened bracket must be the first one closed. Which data structure gives you 'most recent first'?",
            "Push opening brackets. On a closing bracket, the top of the stack must be its matching opener.",
        ],
        "Push each opening bracket onto a stack. For a closing bracket, the stack must be non-empty and its top must be the matching opener; pop it. At the end the string is valid only if the stack is empty. A dict from closer to opener keeps the code short.",
        r'''
        def is_valid(s: str) -> bool:
            pairs = {")": "(", "]": "[", "}": "{"}
            stack: list[str] = []
            for ch in s:
                if ch in pairs:                        # a closing bracket
                    if not stack or stack.pop() != pairs[ch]:
                        return False
                else:
                    stack.append(ch)
            return not stack                           # anything left was never closed


        assert is_valid("()[]{}")
        assert is_valid("{[()]}")
        assert not is_valid("(]")
        assert not is_valid("([)]")
        assert not is_valid("((")
        assert not is_valid(")")
        ''',
        "Time O(n). Space O(n) in the worst case, such as a string of openers.",
        "- With only one bracket type, a counter replaces the stack (it must never go negative).\n"
        "- Real uses: code editors highlighting matching brackets, HTML/XML validators and expression parsers.",
    ),
    coding(
        "daily-temperatures", "Days Until a Warmer Temperature", "Medium", STACKS, ["Monotonic stack"], ["dsa-stacks-queues", "dsa-prefix-monotonic"],
        "Given daily temperatures, return a list where position `i` is the number of days until a warmer temperature after day `i`, or 0 if there is none.",
        r"""
        Input:  [73, 74, 75, 71, 69, 72, 76, 73]
        Output: [1, 1, 4, 2, 1, 1, 0, 0]
        """,
        [
            "For each day you need the next greater element to its right. Scanning right from every day is O(n²).",
            "Keep a stack of days still waiting for a warmer day, with temperatures decreasing from bottom to top. A warmer day resolves everything colder on top.",
        ],
        "This is the 'next greater element' pattern. Walk the days left to right and keep a stack of indexes whose answer isn't known yet; their temperatures are decreasing from bottom to top. When today is warmer than the day on top, that day's wait is `today - day`: pop it and repeat. Then push today.\n\n"
        "Each index is pushed and popped at most once, so the whole thing is O(n).",
        r'''
        def days_until_warmer(temps: list[int]) -> list[int]:
            answer = [0] * len(temps)
            waiting: list[int] = []             # indexes, temperatures decreasing upwards
            for today, temp in enumerate(temps):
                while waiting and temps[waiting[-1]] < temp:
                    day = waiting.pop()
                    answer[day] = today - day
                waiting.append(today)
            return answer


        assert days_until_warmer([73, 74, 75, 71, 69, 72, 76, 73]) == [1, 1, 4, 2, 1, 1, 0, 0]
        assert days_until_warmer([30, 60, 90]) == [1, 1, 0]
        assert days_until_warmer([90, 80]) == [0, 0]
        ''',
        "Time O(n): each index is pushed and popped at most once. Space O(n).",
        "- Same pattern: next smaller element, stock span, and the largest rectangle in a histogram.\n"
        "- How would you find the previous greater element? Scan from the right, or read the stack before pushing.",
    ),
    coding(
        "largest-rectangle-histogram", "Largest Rectangle in a Histogram", "Hard", STACKS, ["Monotonic stack"], ["dsa-prefix-monotonic"],
        "Given bar heights of a histogram where every bar has width 1, return the area of the largest rectangle that fits entirely inside the histogram.",
        r"""
        Input:  [2, 1, 5, 6, 2, 3]
        Output: 10              # bars 5 and 6: width 2 × height 5
        """,
        [
            "For each bar, imagine the widest rectangle using that bar's full height. How far can it stretch left and right?",
            "It stretches until a shorter bar on each side. A stack of increasing heights tells you both limits when a bar is popped.",
        ],
        "For every bar, the best rectangle of exactly that height extends left and right until it hits a shorter bar, so you need each bar's previous-smaller and next-smaller positions.\n\n"
        "Keep a stack of indexes with increasing heights. When the current bar is lower than the top, the top bar's rectangle ends here: its right limit is the current index, and its left limit is the new top of the stack. Pop it and compute the area. A sentinel bar of height 0 at the end flushes the stack.",
        r'''
        def largest_rectangle(heights: list[int]) -> int:
            bars = heights + [0]                    # the final 0 flushes the stack
            stack: list[int] = []                   # indexes of bars with increasing heights
            best = 0
            for i, h in enumerate(bars):
                while stack and bars[stack[-1]] >= h:
                    height = bars[stack.pop()]
                    left = stack[-1] + 1 if stack else 0   # first index the rectangle can use
                    best = max(best, height * (i - left))
                stack.append(i)
            return best


        assert largest_rectangle([2, 1, 5, 6, 2, 3]) == 10
        assert largest_rectangle([2, 4]) == 4
        assert largest_rectangle([3, 3, 3]) == 9
        assert largest_rectangle([]) == 0
        ''',
        "Time O(n): every index is pushed and popped once. Space O(n).",
        "- Extension: the largest rectangle of 1s in a binary matrix. Build a histogram for each row (heights of consecutive 1s) and run this function on each.\n"
        "- Brute force for comparison: try every pair of edges, O(n²).",
    ),
    # ------------------------------------------------------------------ binary search
    coding(
        "search-rotated", "Search in a Rotated Sorted Array", "Medium", SEARCH, ["Binary search"], ["dsa-binary-search"],
        "A sorted list of distinct integers was rotated at an unknown point (for example `[0, 1, 2, 4, 5, 6, 7]` became `[4, 5, 6, 7, 0, 1, 2]`). Return the index of `target`, or -1 if it isn't there, in O(log n).",
        r"""
        Input:  nums = [4, 5, 6, 7, 0, 1, 2], target = 0
        Output: 4
        Input:  nums = [4, 5, 6, 7, 0, 1, 2], target = 3
        Output: -1
        """,
        [
            "Pick the middle element. At least one half, left or right of it, is still sorted. How can you tell which?",
            "If `nums[lo] <= nums[mid]`, the left half is sorted. Check whether the target lies inside that sorted range; if not, it's in the other half.",
        ],
        "A linear scan is O(n). Binary search still works because after any split one half is sorted:\n\n"
        "- If `nums[lo] <= nums[mid]`, the left half is sorted. If `nums[lo] <= target < nums[mid]`, search left; otherwise search right.\n"
        "- Otherwise the right half is sorted. If `nums[mid] < target <= nums[hi]`, search right; otherwise search left.",
        r'''
        def search_rotated(nums: list[int], target: int) -> int:
            lo, hi = 0, len(nums) - 1
            while lo <= hi:
                mid = (lo + hi) // 2
                if nums[mid] == target:
                    return mid
                if nums[lo] <= nums[mid]:                  # left half is sorted
                    if nums[lo] <= target < nums[mid]:
                        hi = mid - 1
                    else:
                        lo = mid + 1
                else:                                      # right half is sorted
                    if nums[mid] < target <= nums[hi]:
                        lo = mid + 1
                    else:
                        hi = mid - 1
            return -1


        assert search_rotated([4, 5, 6, 7, 0, 1, 2], 0) == 4
        assert search_rotated([4, 5, 6, 7, 0, 1, 2], 3) == -1
        assert search_rotated([1], 0) == -1
        assert search_rotated([3, 1], 1) == 1
        assert search_rotated([5, 1, 3], 5) == 0
        ''',
        "Time O(log n). Space O(1).",
        "- With duplicates, `nums[lo] == nums[mid]` tells you nothing; shrink `lo` by one, which makes the worst case O(n).\n"
        "- Related: find the minimum of a rotated array, or the rotation point, with the same reasoning.",
    ),
    coding(
        "min-ship-capacity", "Minimum Capacity to Ship Within D Days", "Medium", SEARCH, ["Binary search on the answer"], ["dsa-binary-search"],
        "Packages with the given `weights` must ship in order, one truckload per day. Find the smallest truck capacity that ships everything within `days` days.",
        r"""
        Input:  weights = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], days = 5
        Output: 15     # [1..5], [6, 7], [8], [9], [10]
        """,
        [
            "If a capacity works, every bigger capacity also works. That monotonic yes/no pattern is the cue for binary search.",
            "Search over capacities from `max(weights)` to `sum(weights)`; for each candidate, simulate greedily how many days it needs.",
        ],
        "You aren't searching a list; you're searching the answer space. The capacity must be at least the heaviest package and at most the total weight. 'Can we ship with capacity c in time?' is false for small c and true from some point onwards, so binary search finds the first true.\n\n"
        "Checking one capacity is a greedy simulation: keep loading packages until the next one doesn't fit, then start a new day.",
        r'''
        def ship_within_days(weights: list[int], days: int) -> int:
            def days_needed(capacity: int) -> int:
                needed, load = 1, 0
                for weight in weights:
                    if load + weight > capacity:      # start a new day
                        needed += 1
                        load = 0
                    load += weight
                return needed

            lo, hi = max(weights), sum(weights)       # the answer lies in this range
            while lo < hi:
                mid = (lo + hi) // 2
                if days_needed(mid) <= days:
                    hi = mid                          # mid works: try smaller
                else:
                    lo = mid + 1                      # too small
            return lo


        assert ship_within_days([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 5) == 15
        assert ship_within_days([3, 2, 2, 4, 1, 4], 3) == 6
        assert ship_within_days([1, 2, 3, 1, 1], 4) == 3
        assert ship_within_days([7], 1) == 7
        ''',
        "Time O(n log S), where S is the sum of the weights: log S candidates, each checked in O(n). Space O(1).",
        "- The same pattern solves 'minimum eating speed', 'split an array into k parts with the smallest largest sum' and 'minimum days to make bouquets'.\n"
        "- How do you spot it? The question asks for a minimum or maximum value, and a candidate value can be checked with a yes/no test that is monotonic.",
    ),
    # ------------------------------------------------------------------ linked lists
    coding(
        "reverse-linked-list", "Reverse a Linked List", "Easy", LINKED, ["Pointers"], ["dsa-linked-lists"],
        "Given the head of a singly linked list, reverse the list in place and return the new head.",
        r"""
        Input:  1 -> 2 -> 3 -> 4 -> None
        Output: 4 -> 3 -> 2 -> 1 -> None
        """,
        [
            "Walk the list once. At each node, which pointer has to change, and what must you save first so you don't lose the rest of the list?",
            "Keep `previous` (initially None). For each node: save `next`, point the node at `previous`, then advance both.",
        ],
        "Use three references: `previous`, the current node, and the saved next node. For each node, save `node.next`, point `node.next` back at `previous`, then move `previous` and the current node one step forward. When the current node is None, `previous` is the new head.\n\n"
        "A recursive version is shorter, but it uses O(n) stack space and fails on very long lists.",
        r'''
        class Node:
            def __init__(self, value, next=None):
                self.value = value
                self.next = next


        def reverse(head: Node | None) -> Node | None:
            previous = None
            while head:
                next_node = head.next        # save the rest of the list
                head.next = previous         # point this node backwards
                previous = head
                head = next_node
            return previous


        def from_list(values):
            head = None
            for value in reversed(values):
                head = Node(value, head)
            return head


        def to_list(head):
            values = []
            while head:
                values.append(head.value)
                head = head.next
            return values


        assert to_list(reverse(from_list([1, 2, 3, 4]))) == [4, 3, 2, 1]
        assert to_list(reverse(from_list([1]))) == [1]
        assert reverse(None) is None
        ''',
        "Time O(n). Space O(1) for the iterative version.",
        "- Reverse only positions m to n, or reverse in groups of k: the same pointer moves, with care at the joins.\n"
        "- Check a palindrome list: find the middle with slow/fast pointers, reverse the second half and compare.",
    ),
    coding(
        "linked-list-cycle-start", "Find Where a Linked List Cycle Starts", "Medium", LINKED, ["Fast and slow pointers"], ["dsa-linked-lists"],
        "Given the head of a linked list, return the node where a cycle begins, or `None` if there is no cycle. Use O(1) extra space.",
        r"""
        Input:  3 -> 2 -> 0 -> -4 -> (back to 2)
        Output: the node with value 2
        """,
        [
            "A set of visited nodes solves it in O(n) space. For O(1) space, move one pointer twice as fast as the other.",
            "After the pointers meet inside the cycle, put one back at the head and move both one step at a time. Where do they meet now?",
        ],
        "Floyd's algorithm. Move `slow` one step and `fast` two steps. If `fast` reaches the end there's no cycle; otherwise they meet inside the cycle.\n\n"
        "Why the second phase works: say the cycle starts k steps from the head and the meeting point is m steps into the cycle. A little algebra shows that k steps from the head and k steps from the meeting point both land on the cycle's start. So reset one pointer to the head and step both one at a time; they meet at the start.",
        r'''
        class Node:
            def __init__(self, value):
                self.value = value
                self.next = None


        def cycle_start(head: Node | None) -> Node | None:
            slow = fast = head
            while fast and fast.next:
                slow, fast = slow.next, fast.next.next
                if slow is fast:                 # they met inside the cycle
                    slow = head
                    while slow is not fast:      # same speed now: they meet at the start
                        slow, fast = slow.next, fast.next
                    return slow
            return None


        nodes = [Node(v) for v in (3, 2, 0, -4)]
        for a, b in zip(nodes, nodes[1:]):
            a.next = b
        nodes[-1].next = nodes[1]                # -4 points back to 2
        assert cycle_start(nodes[0]) is nodes[1]

        nodes[-1].next = None                    # remove the cycle
        assert cycle_start(nodes[0]) is None
        single = Node(1)
        single.next = single
        assert cycle_start(single) is single
        ''',
        "Time O(n). Space O(1).",
        "- The same trick finds the duplicate in a list of n + 1 numbers in the range 1..n, treating each value as a 'next' pointer.\n"
        "- How do you find the cycle's length? After the meeting, keep one pointer still and count steps until the other returns.",
    ),
    # ------------------------------------------------------------------ trees
    coding(
        "validate-bst", "Validate a Binary Search Tree", "Medium", TREES, ["DFS", "BST"], ["dsa-trees"],
        "Given the root of a binary tree, decide whether it's a valid binary search tree: every value in a node's left subtree is smaller than the node, every value in its right subtree is larger, and both subtrees are valid too.",
        r"""
        Valid:        5            Invalid:      5
                     / \                        / \
                    3   8                      3   8
                   / \   \                      \
                  2   4   9                      6     # 6 > 5 but sits in 5's left subtree
        """,
        [
            "Checking only each node against its direct children isn't enough; the invalid example passes that test.",
            "Pass down the allowed range `(low, high)` for each subtree. Going left tightens `high`; going right tightens `low`.",
        ],
        "The common mistake is to compare a node only with its children. Instead, every node must fall inside a range inherited from all its ancestors. Start with (-∞, +∞). Recursing left, the node's value becomes the new upper bound; recursing right, it becomes the new lower bound.\n\n"
        "An equivalent approach: an in-order traversal of a valid BST produces strictly increasing values.",
        r'''
        class TreeNode:
            def __init__(self, value, left=None, right=None):
                self.value, self.left, self.right = value, left, right


        def is_valid_bst(node, low=float("-inf"), high=float("inf")) -> bool:
            if node is None:
                return True
            if not low < node.value < high:
                return False
            return (is_valid_bst(node.left, low, node.value)
                    and is_valid_bst(node.right, node.value, high))


        good = TreeNode(5, TreeNode(3, TreeNode(2), TreeNode(4)), TreeNode(8, None, TreeNode(9)))
        bad = TreeNode(5, TreeNode(3, None, TreeNode(6)), TreeNode(8))
        assert is_valid_bst(good)
        assert not is_valid_bst(bad)
        assert is_valid_bst(None)
        assert not is_valid_bst(TreeNode(2, TreeNode(2)))     # duplicates aren't allowed here
        ''',
        "Time O(n): every node is visited once. Space O(h) for the recursion, where h is the tree's height.",
        "- Should duplicates be allowed? Ask; it changes `<` to `<=` on one side.\n"
        "- For very deep trees, use an iterative in-order traversal with an explicit stack to avoid Python's recursion limit.",
    ),
    coding(
        "level-order", "Binary Tree Level Order Traversal", "Medium", TREES, ["BFS", "Queue"], ["dsa-trees", "dsa-stacks-queues"],
        "Return the values of a binary tree level by level, from left to right, as a list of lists.",
        r"""
        Input:        3
                     / \
                    9   20
                       /  \
                      15   7
        Output: [[3], [9, 20], [15, 7]]
        """,
        [
            "Breadth-first search visits nodes level by level. Which data structure does BFS use?",
            "At the start of each level the queue holds exactly that level's nodes, so `len(queue)` tells you how many to pop.",
        ],
        "Use BFS with a `deque`. At the start of each round, the queue contains exactly one level. Pop `len(queue)` nodes, collect their values, and push their children, which form the next level.",
        r'''
        from collections import deque


        class TreeNode:
            def __init__(self, value, left=None, right=None):
                self.value, self.left, self.right = value, left, right


        def level_order(root) -> list[list[int]]:
            if root is None:
                return []
            levels, queue = [], deque([root])
            while queue:
                level = []
                for _ in range(len(queue)):            # exactly this level's nodes
                    node = queue.popleft()
                    level.append(node.value)
                    if node.left:
                        queue.append(node.left)
                    if node.right:
                        queue.append(node.right)
                levels.append(level)
            return levels


        root = TreeNode(3, TreeNode(9), TreeNode(20, TreeNode(15), TreeNode(7)))
        assert level_order(root) == [[3], [9, 20], [15, 7]]
        assert level_order(None) == []
        ''',
        "Time O(n). Space O(w), where w is the widest level (up to n/2 for a complete tree).",
        "- Zigzag order: reverse every other level.\n"
        "- Right-side view: keep the last value of each level.\n"
        "- Minimum depth: return the level number of the first leaf you meet.",
    ),
    coding(
        "lowest-common-ancestor", "Lowest Common Ancestor of a Binary Tree", "Medium", TREES, ["DFS", "Recursion"], ["dsa-trees", "dsa-recursion"],
        "Given a binary tree and two of its nodes `p` and `q`, return their lowest common ancestor: the deepest node that has both as descendants. A node counts as a descendant of itself.",
        r"""
        Tree:         3
                    /   \
                   5     1
                  / \   / \
                 6   2 0   8
                    / \
                   7   4
        LCA(5, 1) = 3      LCA(5, 4) = 5
        """,
        [
            "Ask each subtree: 'did you find p or q?' What does it mean if both the left and the right subtree say yes?",
            "Return the node itself when it is p or q. If both recursive calls return something, the current node is the answer.",
        ],
        "Recurse from the root. If the current node is None, p or q, return it. Otherwise ask both subtrees. If both return a node, p and q are on different sides, so the current node is their lowest common ancestor. If only one side returns a node, pass it up: it's either one of the targets or an ancestor already found deeper down.",
        r'''
        class TreeNode:
            def __init__(self, value, left=None, right=None):
                self.value, self.left, self.right = value, left, right


        def lowest_common_ancestor(root, p, q):
            if root is None or root is p or root is q:
                return root
            left = lowest_common_ancestor(root.left, p, q)
            right = lowest_common_ancestor(root.right, p, q)
            if left and right:
                return root                  # p and q are on different sides
            return left or right


        seven, four = TreeNode(7), TreeNode(4)
        two = TreeNode(2, seven, four)
        five = TreeNode(5, TreeNode(6), two)
        one = TreeNode(1, TreeNode(0), TreeNode(8))
        root = TreeNode(3, five, one)
        assert lowest_common_ancestor(root, five, one) is root
        assert lowest_common_ancestor(root, five, four) is five
        assert lowest_common_ancestor(root, seven, four) is two
        ''',
        "Time O(n). Space O(h) for the recursion.",
        "- In a binary search tree it's simpler: walk down from the root; the first node whose value lies between p and q is the answer, O(h).\n"
        "- If nodes have parent pointers, it becomes 'find where two linked lists meet'.\n"
        "- Real use: finding the merge base of two Git commits is a lowest-common-ancestor problem on a graph.",
    ),
    coding(
        "serialize-tree", "Serialize and Deserialize a Binary Tree", "Hard", TREES, ["DFS", "Design"], ["dsa-trees", "dsa-recursion"],
        "Design two functions: `serialize(root)` turns a binary tree into a string, and `deserialize(text)` rebuilds exactly the same tree from that string.",
        r"""
        Tree:      1
                  / \
                 2   3
                    / \
                   4   5
        serialize -> "1,2,#,#,3,4,#,#,5,#,#"      ('#' marks an empty child)
        """,
        [
            "A pre-order list of values alone is ambiguous. What extra information makes the shape unambiguous?",
            "Write a marker for every missing child. When reading back, consume the tokens in the same pre-order with an iterator.",
        ],
        "Do a pre-order traversal (node, left, right) and write `#` for every missing child. With the empty children marked, the token sequence describes exactly one tree.\n\n"
        "To deserialize, read the tokens through an iterator in the same order: a `#` means None; otherwise create the node, then build its left subtree, then its right subtree.",
        r'''
        class TreeNode:
            def __init__(self, value, left=None, right=None):
                self.value, self.left, self.right = value, left, right


        def serialize(root) -> str:
            tokens: list[str] = []

            def walk(node):
                if node is None:
                    tokens.append("#")
                    return
                tokens.append(str(node.value))
                walk(node.left)
                walk(node.right)

            walk(root)
            return ",".join(tokens)


        def deserialize(text: str):
            tokens = iter(text.split(","))

            def build():
                token = next(tokens)
                if token == "#":
                    return None
                node = TreeNode(int(token))
                node.left = build()
                node.right = build()
                return node

            return build()


        root = TreeNode(1, TreeNode(2), TreeNode(3, TreeNode(4), TreeNode(5)))
        text = serialize(root)
        assert text == "1,2,#,#,3,4,#,#,5,#,#"
        assert serialize(deserialize(text)) == text
        assert deserialize(serialize(None)) is None
        ''',
        "Time O(n) for both functions. Space O(n) for the string, plus O(h) for recursion.",
        "- Level-order (BFS) serialization works too, and it's the format many coding sites use to show trees.\n"
        "- For a BST, the pre-order values alone are enough, because the value ranges determine the shape.\n"
        "- In production, prefer a standard format such as JSON or Protocol Buffers, with a version field.",
    ),
    # ------------------------------------------------------------------ heaps
    coding(
        "kth-largest", "Kth Largest Element", "Medium", HEAPS, ["Heap", "Quickselect"], ["dsa-heaps"],
        "Return the k-th largest element of an unsorted list. It's the k-th largest in sorted order, not the k-th distinct value.",
        r"""
        Input:  nums = [3, 2, 1, 5, 6, 4], k = 2
        Output: 5
        Input:  nums = [3, 2, 3, 1, 2, 4, 5, 5, 6], k = 4
        Output: 4
        """,
        [
            "Sorting is O(n log n). Can you keep only the k largest values seen so far?",
            "Use a min-heap of size k: its smallest element is the k-th largest overall.",
        ],
        "Sorting and indexing is O(n log n). Better is a min-heap that holds the k largest values seen so far: push each number, and if the heap grows past k, pop the smallest. At the end, the heap's root is the k-th largest. That's O(n log k), and it also works on a stream.\n\n"
        "Quickselect, the partition step of quicksort applied to one side only, averages O(n) but is O(n²) in the worst case, and it modifies the list.",
        r'''
        import heapq


        def kth_largest(nums: list[int], k: int) -> int:
            heap: list[int] = []                 # the k largest values seen so far
            for num in nums:
                heapq.heappush(heap, num)
                if len(heap) > k:
                    heapq.heappop(heap)          # drop the smallest
            return heap[0]


        assert kth_largest([3, 2, 1, 5, 6, 4], 2) == 5
        assert kth_largest([3, 2, 3, 1, 2, 4, 5, 5, 6], 4) == 4
        assert kth_largest([7], 1) == 7
        ''',
        "Time O(n log k). Space O(k).",
        "- In Python, `heapq.nlargest(k, nums)[-1]` does the same in one line.\n"
        "- For a live leaderboard with updates, a heap isn't enough; use a sorted structure or a Redis sorted set.",
    ),
    coding(
        "median-stream", "Median of a Data Stream", "Hard", HEAPS, ["Two heaps"], ["dsa-heaps"],
        "Design a class that accepts numbers one at a time (`add`) and can return the median of all numbers so far (`median`) at any moment. Both operations must be fast.",
        r"""
        add(1), add(2)  -> median() == 1.5
        add(3)          -> median() == 2.0
        """,
        [
            "Keeping a sorted list makes `add` O(n). Split the numbers into a smaller half and a larger half instead.",
            "Use a max-heap for the smaller half and a min-heap for the larger half, and keep their sizes within one of each other.",
        ],
        "Keep two heaps: `low`, a max-heap of the smaller half (store negated values, because `heapq` is a min-heap), and `high`, a min-heap of the larger half. Every value in `low` is ≤ every value in `high`, and `low` has the same size as `high` or one more.\n\n"
        "To add: push into `low`, move `low`'s largest value to `high` (this keeps the ordering), and if `high` became bigger, move its smallest back. The median is the top of `low`, or the average of both tops when the sizes are equal.",
        r'''
        import heapq


        class MedianFinder:
            def __init__(self) -> None:
                self.low: list[int] = []      # max-heap (negated values) of the smaller half
                self.high: list[int] = []     # min-heap of the larger half

            def add(self, num: int) -> None:
                heapq.heappush(self.low, -num)
                heapq.heappush(self.high, -heapq.heappop(self.low))     # move the largest low value up
                if len(self.high) > len(self.low):
                    heapq.heappush(self.low, -heapq.heappop(self.high))  # low keeps the extra value

            def median(self) -> float:
                if len(self.low) > len(self.high):
                    return float(-self.low[0])
                return (-self.low[0] + self.high[0]) / 2


        finder = MedianFinder()
        finder.add(1)
        finder.add(2)
        assert finder.median() == 1.5
        finder.add(3)
        assert finder.median() == 2.0
        for value in (10, -5, 4):
            finder.add(value)
        assert finder.median() == 2.5          # sorted: -5 1 2 3 4 10
        ''',
        "`add` is O(log n); `median` is O(1). Space O(n).",
        "- If all values lie between 0 and 100, use 101 counters instead: O(1) add, O(100) median.\n"
        "- Sliding-window median (the median of the last k values) also needs deletions: use lazy deletion or a sorted container.\n"
        "- Real use: latency percentiles. At scale, systems use approximate sketches such as t-digest instead of storing every value.",
    ),
    coding(
        "merge-k-sorted", "Merge K Sorted Lists", "Hard", HEAPS, ["Heap", "K-way merge"], ["dsa-heaps", "dsa-sorting"],
        "Given k sorted lists, merge them into one sorted list efficiently.",
        r"""
        Input:  [[1, 4, 5], [1, 3, 4], [2, 6]]
        Output: [1, 1, 2, 3, 4, 4, 5, 6]
        """,
        [
            "Concatenating and sorting is O(N log N) for N total items. At any moment, the next output value is the smallest of the k list heads.",
            "Keep the current head of each list in a min-heap of `(value, list_index, position)`.",
        ],
        "The next value to output is always the smallest among the k current heads. A min-heap holds one entry per list: `(value, list_index, position)`. Pop the smallest, append it, and push the next element from the same list. The list index in the tuple breaks ties, so the heap never has to compare anything else.",
        r'''
        import heapq


        def merge_k_sorted(lists: list[list[int]]) -> list[int]:
            heap = [(lst[0], i, 0) for i, lst in enumerate(lists) if lst]
            heapq.heapify(heap)
            result: list[int] = []
            while heap:
                value, which, position = heapq.heappop(heap)
                result.append(value)
                if position + 1 < len(lists[which]):
                    heapq.heappush(heap, (lists[which][position + 1], which, position + 1))
            return result


        assert merge_k_sorted([[1, 4, 5], [1, 3, 4], [2, 6]]) == [1, 1, 2, 3, 4, 4, 5, 6]
        assert merge_k_sorted([]) == []
        assert merge_k_sorted([[], [0]]) == [0]
        ''',
        "Time O(N log k) for N items in total. Space O(k) for the heap.",
        "- Python's `heapq.merge(*lists)` does this lazily.\n"
        "- Divide and conquer, merging pairs of lists, is also O(N log k).\n"
        "- Real use: external sorting (sort chunks that fit in memory, then k-way merge them) and merging time-ordered logs from many servers.",
    ),
    # ------------------------------------------------------------------ graphs
    coding(
        "number-of-islands", "Number of Islands", "Medium", GRAPHS, ["BFS", "Grid"], ["dsa-graph-traversal"],
        "Given a grid of `'1'` (land) and `'0'` (water), count the islands. An island is a group of land cells connected horizontally or vertically.",
        r"""
        Input:  1 1 0 0 0
                1 1 0 0 0
                0 0 1 0 0
                0 0 0 1 1
        Output: 3
        """,
        [
            "Treat each cell as a graph node with up to four neighbours.",
            "Scan the grid. When you find unvisited land, that's a new island: flood-fill it with BFS or DFS so you don't count it again.",
        ],
        "Scan every cell. When you find land you haven't visited, count a new island and flood-fill it, visiting every connected land cell with BFS and marking each as seen. Later cells of the same island are already marked, so each island is counted once.\n\n"
        "BFS with a deque avoids Python's recursion limit on large grids, which a recursive DFS can hit.",
        r'''
        from collections import deque


        def count_islands(grid: list[list[str]]) -> int:
            rows, cols = len(grid), len(grid[0]) if grid else 0
            seen: set[tuple[int, int]] = set()
            islands = 0
            for r in range(rows):
                for c in range(cols):
                    if grid[r][c] != "1" or (r, c) in seen:
                        continue
                    islands += 1                          # new island: flood-fill it
                    seen.add((r, c))
                    queue = deque([(r, c)])
                    while queue:
                        cr, cc = queue.popleft()
                        for nr, nc in ((cr + 1, cc), (cr - 1, cc), (cr, cc + 1), (cr, cc - 1)):
                            if (0 <= nr < rows and 0 <= nc < cols
                                    and grid[nr][nc] == "1" and (nr, nc) not in seen):
                                seen.add((nr, nc))
                                queue.append((nr, nc))
            return islands


        grid = [list("11000"), list("11000"), list("00100"), list("00011")]
        assert count_islands(grid) == 3
        assert count_islands([list("111"), list("010"), list("111")]) == 1
        assert count_islands([]) == 0
        ''',
        "Time O(rows × cols): every cell is visited once. Space O(rows × cols) for the seen set.",
        "- The size of the largest island: count cells during each flood-fill.\n"
        "- Islands appearing one by one (land is added over time): use union-find so each addition is nearly O(1).\n"
        "- Real use: connected regions in images (flood fill in paint programs), map tiles and network segments.",
    ),
    coding(
        "course-schedule", "Course Schedule (Order Tasks With Prerequisites)", "Medium", GRAPHS, ["Topological sort"], ["dsa-topo-union-find"],
        "There are `n` courses numbered 0 to n-1. Each pair `(course, first)` means you must take `first` before `course`. Return an order in which you can take every course, or an empty list if that's impossible.",
        r"""
        Input:  n = 4, prerequisites = [(1, 0), (2, 0), (3, 1), (3, 2)]
        Output: [0, 1, 2, 3]        # [0, 2, 1, 3] is also valid
        Input:  n = 2, prerequisites = [(1, 0), (0, 1)]
        Output: []                  # a cycle
        """,
        [
            "Model the courses as a directed graph with an edge `first -> course`. What makes an order impossible?",
            "Kahn's algorithm: start with courses that have no prerequisites (in-degree 0), and 'take' them one by one, lowering their dependants' in-degrees.",
        ],
        "Build a directed graph with an edge from each prerequisite to the course that needs it, and count each course's in-degree (the number of unmet prerequisites). Put every course with in-degree 0 in a queue. Repeatedly take one, add it to the order, and decrement its dependants; any that reach 0 join the queue.\n\n"
        "If the order ends up shorter than n, the remaining courses are in a cycle and can never be taken.",
        r'''
        from collections import deque


        def course_order(num_courses: int, prerequisites: list[tuple[int, int]]) -> list[int]:
            graph: list[list[int]] = [[] for _ in range(num_courses)]
            indegree = [0] * num_courses
            for course, first in prerequisites:
                graph[first].append(course)
                indegree[course] += 1
            queue = deque(c for c in range(num_courses) if indegree[c] == 0)
            order: list[int] = []
            while queue:
                current = queue.popleft()
                order.append(current)
                for dependant in graph[current]:
                    indegree[dependant] -= 1
                    if indegree[dependant] == 0:
                        queue.append(dependant)
            return order if len(order) == num_courses else []   # leftovers are in a cycle


        assert course_order(2, [(1, 0)]) == [0, 1]
        assert course_order(4, [(1, 0), (2, 0), (3, 1), (3, 2)]) == [0, 1, 2, 3]
        assert course_order(2, [(1, 0), (0, 1)]) == []
        assert course_order(3, []) == [0, 1, 2]
        ''',
        "Time O(V + E) for V courses and E prerequisites. Space O(V + E).",
        "- DFS with three colours (unvisited, in progress, done) also detects cycles: meeting an 'in progress' node means a cycle.\n"
        "- Real use: build systems (Make, Bazel), package managers resolving install order, spreadsheet recalculation and task schedulers such as Airflow.",
    ),
    coding(
        "network-delay", "Network Delay Time", "Medium", GRAPHS, ["Dijkstra", "Heap"], ["dsa-shortest-paths"],
        "A network has `n` nodes labelled 1 to n and directed edges `(u, v, ms)`: a signal from u reaches v after `ms` milliseconds. A signal starts at node `start`. Return how long it takes for every node to receive it, or -1 if some node never does.",
        r"""
        Input:  times = [(2, 1, 1), (2, 3, 1), (3, 4, 1)], n = 4, start = 2
        Output: 2
        """,
        [
            "Every node receives the signal at its shortest-path distance from `start`. The answer is the largest of those distances.",
            "Edge weights are non-negative, so use Dijkstra's algorithm with a min-heap of `(time, node)`.",
        ],
        "Each node hears the signal at its shortest-path time from `start`, so you need single-source shortest paths with non-negative weights: Dijkstra's algorithm. Keep a min-heap of `(time, node)`. The first time you pop a node, its time is final; record it and push its neighbours with `time + weight`. Skip nodes that are already final.\n\n"
        "The answer is the largest final time, or -1 if some node was never reached.",
        r'''
        import heapq


        def network_delay(times: list[tuple[int, int, int]], n: int, start: int) -> int:
            graph: dict[int, list[tuple[int, int]]] = {node: [] for node in range(1, n + 1)}
            for u, v, ms in times:
                graph[u].append((v, ms))
            arrival: dict[int, int] = {}
            heap = [(0, start)]
            while heap:
                time, node = heapq.heappop(heap)
                if node in arrival:
                    continue                          # already final with a shorter time
                arrival[node] = time
                for neighbour, ms in graph[node]:
                    if neighbour not in arrival:
                        heapq.heappush(heap, (time + ms, neighbour))
            return max(arrival.values()) if len(arrival) == n else -1


        assert network_delay([(2, 1, 1), (2, 3, 1), (3, 4, 1)], 4, 2) == 2
        assert network_delay([(1, 2, 1)], 2, 1) == 1
        assert network_delay([(1, 2, 1)], 2, 2) == -1
        assert network_delay([(1, 2, 5), (1, 3, 1), (3, 2, 1)], 3, 1) == 2   # the indirect route is faster
        ''',
        "Time O(E log E) with a binary heap. Space O(V + E).",
        "- Negative edge weights break Dijkstra; use Bellman-Ford, O(V·E).\n"
        "- 'Cheapest flight with at most k stops' adds a state (node, stops), so use BFS or Bellman-Ford limited to k rounds.\n"
        "- Real use: routing protocols (OSPF), map directions and network latency analysis.",
    ),
    coding(
        "redundant-connection", "Find the Redundant Connection", "Medium", GRAPHS, ["Union-find"], ["dsa-topo-union-find"],
        "A network started as a tree (connected, with no cycles), and then one extra undirected edge was added. Given the edges in the order they were added, return the edge that created a cycle.",
        r"""
        Input:  [(1, 2), (1, 3), (2, 3)]
        Output: (2, 3)
        Input:  [(1, 2), (2, 3), (3, 4), (1, 4), (1, 5)]
        Output: (1, 4)
        """,
        [
            "Process edges in order. An edge creates a cycle exactly when its two ends are already connected.",
            "Union-find answers 'are these already connected?' and 'connect them' in nearly O(1).",
        ],
        "Process the edges in order with union-find. For each edge, find the root of both ends. If the roots are equal, the ends were already connected, so this edge closes a cycle: return it. Otherwise union the two sets.\n\n"
        "Path compression (here, path halving) keeps the trees flat, making each operation nearly constant time.",
        r'''
        def find_redundant_connection(edges: list[tuple[int, int]]) -> tuple[int, int] | None:
            parent: dict[int, int] = {}

            def find(x: int) -> int:
                parent.setdefault(x, x)
                while parent[x] != x:
                    parent[x] = parent[parent[x]]      # path halving
                    x = parent[x]
                return x

            for a, b in edges:
                root_a, root_b = find(a), find(b)
                if root_a == root_b:
                    return (a, b)                      # already connected: this edge closes a cycle
                parent[root_a] = root_b
            return None


        assert find_redundant_connection([(1, 2), (1, 3), (2, 3)]) == (2, 3)
        assert find_redundant_connection([(1, 2), (2, 3), (3, 4), (1, 4), (1, 5)]) == (1, 4)
        assert find_redundant_connection([(1, 2), (2, 3)]) is None
        ''',
        "Time O(E · α(V)), effectively O(E). Space O(V).",
        "- Add union by rank or size for the full guarantee; path compression alone is usually enough in practice.\n"
        "- Kruskal's minimum spanning tree uses exactly this check: skip any edge whose ends are already connected.\n"
        "- Real use: merging duplicate accounts that share an email, and network connectivity checks.",
    ),
    coding(
        "word-ladder", "Word Ladder", "Hard", GRAPHS, ["BFS"], ["dsa-graph-traversal"],
        "Transform `begin` into `end` by changing one letter at a time, where every intermediate word must be in the given word list. Return the number of words in the shortest such sequence, including `begin` and `end`, or 0 if it's impossible.",
        r"""
        Input:  begin = "hit", end = "cog", words = ["hot", "dot", "dog", "lot", "log", "cog"]
        Output: 5          # hit -> hot -> dot -> dog -> cog
        """,
        [
            "Each word is a node; words that differ by one letter are connected. 'Shortest sequence' in an unweighted graph means BFS.",
            "Don't compare every pair of words. Generate a word's neighbours by trying all 26 letters in each position and checking the set.",
        ],
        "It's a shortest-path problem in an unweighted graph, so use BFS from `begin`. Don't build the graph up front, which would mean comparing every pair of words. Generate neighbours on the fly instead: for each position, try all 26 letters and keep the candidates that are in the word set and not yet seen. The first time you pop `end`, its step count is the answer.",
        r'''
        from collections import deque
        from string import ascii_lowercase


        def ladder_length(begin: str, end: str, words: list[str]) -> int:
            word_set = set(words)
            if end not in word_set:
                return 0
            queue = deque([(begin, 1)])
            seen = {begin}
            while queue:
                word, steps = queue.popleft()
                if word == end:
                    return steps
                for i in range(len(word)):
                    for ch in ascii_lowercase:
                        candidate = word[:i] + ch + word[i + 1:]
                        if candidate in word_set and candidate not in seen:
                            seen.add(candidate)
                            queue.append((candidate, steps + 1))
            return 0


        words = ["hot", "dot", "dog", "lot", "log", "cog"]
        assert ladder_length("hit", "cog", words) == 5
        assert ladder_length("hit", "cog", words[:-1]) == 0
        assert ladder_length("hot", "dog", words) == 3
        ''',
        "Time O(N · L · 26) for N words of length L (each candidate also costs O(L) to build). Space O(N · L).",
        "- Bidirectional BFS, searching from both ends and stopping when the frontiers meet, explores far fewer nodes.\n"
        "- Returning all shortest paths requires recording parents level by level, then backtracking.",
    ),
    coding(
        "rotting-oranges", "Minutes Until Every Orange Rots", "Medium", GRAPHS, ["Multi-source BFS", "Grid"], ["dsa-graph-traversal"],
        "In a grid, 0 is empty, 1 is a fresh orange and 2 is a rotten orange. Every minute, fresh oranges next to a rotten one (up, down, left or right) become rotten. Return the minutes until no fresh orange is left, or -1 if that never happens.",
        r"""
        Input:  2 1 1
                1 1 0
                0 1 1
        Output: 4
        """,
        [
            "The rot spreads from all rotten oranges at once, one step per minute: a BFS with several starting points.",
            "Put every rotten orange in the queue at minute 0, and count the fresh ones so you can tell at the end whether any are unreachable.",
        ],
        "Running a separate BFS from each rotten orange would repeat work. Instead, start one BFS with every rotten orange in the queue at minute 0 (multi-source BFS). Each time you rot a fresh neighbour, queue it with minute + 1 and decrement the fresh count. When the queue empties, the last minute processed is the answer, if no fresh oranges remain.",
        r'''
        from collections import deque


        def minutes_to_rot(grid: list[list[int]]) -> int:
            grid = [row[:] for row in grid]              # don't modify the caller's grid
            rows, cols = len(grid), len(grid[0])
            queue: deque[tuple[int, int, int]] = deque()
            fresh = 0
            for r in range(rows):
                for c in range(cols):
                    if grid[r][c] == 2:
                        queue.append((r, c, 0))          # every rotten orange starts at minute 0
                    elif grid[r][c] == 1:
                        fresh += 1
            minutes = 0
            while queue:
                r, c, minutes = queue.popleft()
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 1:
                        grid[nr][nc] = 2
                        fresh -= 1
                        queue.append((nr, nc, minutes + 1))
            return minutes if fresh == 0 else -1


        assert minutes_to_rot([[2, 1, 1], [1, 1, 0], [0, 1, 1]]) == 4
        assert minutes_to_rot([[2, 1, 1], [0, 1, 1], [1, 0, 1]]) == -1
        assert minutes_to_rot([[0, 2]]) == 0
        ''',
        "Time O(rows × cols). Space O(rows × cols) for the queue and the copy.",
        "- The same pattern: distance from every cell to the nearest exit or gate, fire spreading in a maze, and walls and gates.\n"
        "- Real use: modelling how failures or updates spread through a network, minute by minute.",
    ),
    # ------------------------------------------------------------------ backtracking
    coding(
        "subsets", "Subsets", "Medium", BACKTRACK, ["Backtracking"], ["dsa-recursion"],
        "Given a list of distinct integers, return every possible subset (the power set). The result must not contain duplicate subsets.",
        r"""
        Input:  [1, 2, 3]
        Output: [[], [1], [1, 2], [1, 2, 3], [1, 3], [2], [2, 3], [3]]
        """,
        [
            "Each element is either in a subset or not, so there are 2ⁿ subsets.",
            "Backtracking: record the current choice, then for each later element choose it, recurse, and undo the choice.",
        ],
        "Use choose / explore / undo. `backtrack(start)` first records the current subset (every partial selection is a valid subset), then for each index from `start` onwards appends that element, recurses with `i + 1` so elements are only used in increasing index order (preventing duplicates), and pops it again.\n\n"
        "An alternative without recursion: start with `[[]]` and, for each number, add it to a copy of every existing subset.",
        r'''
        def subsets(nums: list[int]) -> list[list[int]]:
            result: list[list[int]] = []
            current: list[int] = []

            def backtrack(start: int) -> None:
                result.append(current[:])          # copy: current keeps changing
                for i in range(start, len(nums)):
                    current.append(nums[i])        # choose
                    backtrack(i + 1)               # explore
                    current.pop()                  # undo

            backtrack(0)
            return result


        assert subsets([1, 2, 3]) == [[], [1], [1, 2], [1, 2, 3], [1, 3], [2], [2, 3], [3]]
        assert subsets([]) == [[]]
        assert len(subsets(list(range(10)))) == 2 ** 10
        ''',
        "Time O(n · 2ⁿ): 2ⁿ subsets, each copied in O(n). Space O(n) for the recursion, plus the output.",
        "- With duplicates in the input, sort first and skip `nums[i] == nums[i - 1]` when `i > start`.\n"
        "- Bitmask version: the subsets of n items correspond to the numbers 0 to 2ⁿ - 1, where bit i means 'take item i'.",
    ),
    coding(
        "combination-sum", "Combination Sum", "Medium", BACKTRACK, ["Backtracking", "Pruning"], ["dsa-recursion"],
        "Given distinct positive integers `candidates` and a `target`, return every unique combination of candidates that sums to `target`. The same number may be used any number of times.",
        r"""
        Input:  candidates = [2, 3, 6, 7], target = 7
        Output: [[2, 2, 3], [7]]
        """,
        [
            "Build combinations in non-decreasing order so the same combination isn't produced twice in different orders.",
            "Pass the current index into the recursion and allow it again (`i`, not `i + 1`) because numbers can repeat. Sort to stop early.",
        ],
        "Backtrack with the remaining amount. From index `start`, try each candidate: append it and recurse with the same index (it may be reused) and a smaller remainder. Only moving forward through the candidates means each combination is built in one order, so no duplicates appear. Sorting first lets you `break` as soon as a candidate exceeds the remainder.",
        r'''
        def combination_sum(candidates: list[int], target: int) -> list[list[int]]:
            candidates = sorted(candidates)
            result: list[list[int]] = []
            current: list[int] = []

            def backtrack(start: int, remaining: int) -> None:
                if remaining == 0:
                    result.append(current[:])
                    return
                for i in range(start, len(candidates)):
                    if candidates[i] > remaining:
                        break                                # sorted: later ones are bigger
                    current.append(candidates[i])
                    backtrack(i, remaining - candidates[i])  # i, not i + 1: reuse allowed
                    current.pop()

            backtrack(0, target)
            return result


        assert combination_sum([2, 3, 6, 7], 7) == [[2, 2, 3], [7]]
        assert combination_sum([2, 3, 5], 8) == [[2, 2, 2, 2], [2, 3, 3], [3, 5]]
        assert combination_sum([2], 1) == []
        ''',
        "Time is exponential in the worst case, roughly O(n^(target / smallest)). Pruning by sorting cuts it a lot in practice. Space O(target / smallest) for the recursion.",
        "- If each number may be used once and the input has duplicates, recurse with `i + 1` and skip equal neighbours.\n"
        "- If you only need the number of combinations, use dynamic programming (coin-change ways) instead of listing them.",
    ),
    coding(
        "word-search", "Word Search in a Grid", "Medium", BACKTRACK, ["Backtracking", "Grid", "DFS"], ["dsa-recursion", "dsa-graph-traversal"],
        "Given a grid of letters and a word, decide whether the word can be spelled by moving between horizontally or vertically adjacent cells, using each cell at most once.",
        r"""
        Grid:  A B C E
               S F C S
               A D E E
        "ABCCED" -> True     "SEE" -> True     "ABCB" -> False
        """,
        [
            "Start a DFS from every cell that matches the first letter.",
            "Mark a cell as used while it's on the current path, and restore it when you backtrack.",
        ],
        "Try every cell as a start. `search(r, c, i)` succeeds if the cell matches `word[i]` and one of its neighbours continues with `i + 1`. Temporarily overwrite the cell with a marker so the path can't reuse it, then restore it afterwards (undo). Return as soon as any path completes the word.",
        r'''
        def exists(board: list[list[str]], word: str) -> bool:
            rows, cols = len(board), len(board[0])

            def search(r: int, c: int, i: int) -> bool:
                if i == len(word):
                    return True
                if not (0 <= r < rows and 0 <= c < cols) or board[r][c] != word[i]:
                    return False
                saved = board[r][c]
                board[r][c] = "#"                          # used on this path
                found = any(search(r + dr, c + dc, i + 1)
                            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                board[r][c] = saved                        # undo
                return found

            return any(search(r, c, 0) for r in range(rows) for c in range(cols))


        board = [list("ABCE"), list("SFCS"), list("ADEE")]
        assert exists(board, "ABCCED")
        assert exists(board, "SEE")
        assert not exists(board, "ABCB")
        assert board == [list("ABCE"), list("SFCS"), list("ADEE")]   # restored
        ''',
        "Time O(rows · cols · 3^L) for a word of length L: after the first step, each cell has at most 3 unvisited directions. Space O(L) for the recursion.",
        "- To find many words at once (Word Search II), put the words in a trie and walk the grid and the trie together.\n"
        "- Prune early: if the board doesn't contain enough of some letter, return False immediately.",
    ),
    # ------------------------------------------------------------------ dynamic programming
    coding(
        "climbing-stairs", "Climbing Stairs", "Easy", DP, ["1-D DP"], ["dsa-dynamic-programming"],
        "You climb a staircase of `n` steps, taking 1 or 2 steps at a time. In how many distinct ways can you reach the top?",
        r"""
        Input:  n = 3
        Output: 3           # 1+1+1, 1+2, 2+1
        """,
        [
            "Your last move onto step n was either a 1-step from n-1 or a 2-step from n-2.",
            "So ways(n) = ways(n-1) + ways(n-2), which is the Fibonacci sequence. Keep only the last two values.",
        ],
        "Think about the last move: you arrive at step n from n-1 or from n-2, so `ways(n) = ways(n - 1) + ways(n - 2)`, with `ways(1) = 1` and `ways(2) = 2`.\n\n"
        "Plain recursion recomputes the same values exponentially often. Memoization makes it O(n); iterating bottom-up with two variables is also O(1) space.",
        r'''
        def climb_stairs(n: int) -> int:
            current, previous = 1, 1         # ways to reach step i and step i-1
            for _ in range(n - 1):
                current, previous = current + previous, current
            return current


        assert [climb_stairs(n) for n in range(1, 7)] == [1, 2, 3, 5, 8, 13]
        ''',
        "Time O(n). Space O(1).",
        "- With step sizes from a set (such as 1, 3 and 5), sum over the allowed steps: `ways(n) = Σ ways(n - s)`.\n"
        "- With a cost per step (minimum cost to climb), replace the sum with a min.",
    ),
    coding(
        "house-robber", "House Robber", "Medium", DP, ["1-D DP"], ["dsa-dynamic-programming"],
        "Each house on a street holds some money. You can't take from two adjacent houses. Return the most money you can collect.",
        r"""
        Input:  [2, 7, 9, 3, 1]
        Output: 12          # houses 0, 2 and 4: 2 + 9 + 1
        """,
        [
            "At each house you either take it (then you skipped the previous one) or skip it.",
            "best(i) = max(best(i-1), best(i-2) + money[i]). You only need the last two values.",
        ],
        "At house i, either skip it, keeping the best total so far, or take it, adding its money to the best total that ended before the previous house. So `best[i] = max(best[i - 1], best[i - 2] + money[i])`. Two rolling variables replace the array.",
        r'''
        def rob(houses: list[int]) -> int:
            skip, take = 0, 0            # best totals if the previous house was skipped / taken
            for money in houses:
                skip, take = max(skip, take), skip + money
            return max(skip, take)


        assert rob([1, 2, 3, 1]) == 4
        assert rob([2, 7, 9, 3, 1]) == 12
        assert rob([]) == 0
        assert rob([5]) == 5
        ''',
        "Time O(n). Space O(1).",
        "- Houses in a circle: the first and last are adjacent. Solve twice, without the first and without the last, and take the better result.\n"
        "- Houses in a binary tree: return (best if taken, best if skipped) from each subtree.",
    ),
    coding(
        "coin-change", "Coin Change (Fewest Coins)", "Medium", DP, ["Unbounded knapsack"], ["dsa-dynamic-programming", "dsa-greedy"],
        "Given coin values and an amount, return the fewest coins that add up to the amount, or -1 if it can't be made. You have unlimited coins of each value.",
        r"""
        Input:  coins = [1, 2, 5], amount = 11
        Output: 3           # 5 + 5 + 1
        Input:  coins = [1, 3, 4], amount = 6
        Output: 2           # 3 + 3; greedy (4 + 1 + 1) gives 3
        """,
        [
            "Greedy (always take the biggest coin) fails for some coin systems. Try `[1, 3, 4]` with amount 6.",
            "Let best[a] be the fewest coins for amount a. The last coin used was some c, so best[a] = 1 + min(best[a - c]).",
        ],
        "Greedy fails for coin sets such as [1, 3, 4], so use DP. `best[a]` is the fewest coins that make amount a, with `best[0] = 0`. For each amount from 1 upwards, try every coin as the last coin: `best[a] = min(best[a], best[a - coin] + 1)`. Initialise with a value larger than any real answer (amount + 1) to mean 'impossible'.",
        r'''
        def coin_change(coins: list[int], amount: int) -> int:
            impossible = amount + 1                       # more coins than could ever be needed
            best = [0] + [impossible] * amount            # best[a] = fewest coins that make a
            for a in range(1, amount + 1):
                for coin in coins:
                    if coin <= a:
                        best[a] = min(best[a], best[a - coin] + 1)
            return best[amount] if best[amount] != impossible else -1


        assert coin_change([1, 2, 5], 11) == 3
        assert coin_change([2], 3) == -1
        assert coin_change([1], 0) == 0
        assert coin_change([1, 3, 4], 6) == 2
        ''',
        "Time O(amount × number of coins). Space O(amount).",
        "- Counting the number of ways instead: `ways[a] += ways[a - coin]`, looping over coins in the outer loop so that orderings aren't counted twice.\n"
        "- BFS also works: amounts are nodes, coins are edges, and the shortest path to `amount` is the fewest coins.",
    ),
    coding(
        "longest-increasing-subsequence", "Longest Increasing Subsequence", "Medium", DP, ["DP", "Binary search"], ["dsa-dynamic-programming", "dsa-binary-search"],
        "Return the length of the longest strictly increasing subsequence of a list. A subsequence keeps the original order but may skip elements.",
        r"""
        Input:  [10, 9, 2, 5, 3, 7, 101, 18]
        Output: 4           # for example 2, 3, 7, 18
        """,
        [
            "O(n²) DP: lis[i] = 1 + max(lis[j]) over every j < i with nums[j] < nums[i].",
            "O(n log n): keep `tails[k]`, the smallest possible tail of an increasing subsequence of length k + 1, and update it with binary search.",
        ],
        "The O(n²) DP computes, for each i, the longest increasing subsequence ending at i by looking at all earlier smaller values.\n\n"
        "The O(n log n) method keeps `tails`, where `tails[k]` is the smallest tail value of any increasing subsequence of length k + 1. `tails` is always sorted. For each number, find with `bisect_left` the first tail ≥ it: replace that tail (a smaller tail is never worse), or append if the number is bigger than every tail. The length of `tails` is the answer.",
        r'''
        from bisect import bisect_left


        def length_of_lis(nums: list[int]) -> int:
            tails: list[int] = []     # tails[k] = smallest tail of an increasing run of length k + 1
            for num in nums:
                i = bisect_left(tails, num)
                if i == len(tails):
                    tails.append(num)  # extends the longest run so far
                else:
                    tails[i] = num     # a smaller tail for runs of length i + 1
            return len(tails)


        assert length_of_lis([10, 9, 2, 5, 3, 7, 101, 18]) == 4
        assert length_of_lis([0, 1, 0, 3, 2, 3]) == 4
        assert length_of_lis([7, 7, 7]) == 1
        assert length_of_lis([]) == 0
        ''',
        "Time O(n log n). Space O(n).",
        "- `tails` is not the subsequence itself; to rebuild it, store a parent index for each element.\n"
        "- Non-decreasing instead of strictly increasing: use `bisect_right`.\n"
        "- Related: 'Russian doll envelopes' sorts by width, then runs LIS on the heights.",
    ),
    coding(
        "longest-common-subsequence", "Longest Common Subsequence", "Medium", DP, ["2-D DP", "Strings"], ["dsa-dynamic-programming"],
        "Given two strings, return the length of their longest common subsequence: the longest sequence of characters that appears in both, in order but not necessarily next to each other.",
        r"""
        Input:  a = "abcde", b = "ace"
        Output: 3           # "ace"
        """,
        [
            "Compare the strings' prefixes. If the last characters match, they extend the LCS of the shorter prefixes.",
            "dp[i][j] = dp[i-1][j-1] + 1 if a[i-1] == b[j-1], else max(dp[i-1][j], dp[i][j-1]). Each row only needs the previous row.",
        ],
        "Let `dp[i][j]` be the LCS length of `a[:i]` and `b[:j]`. If `a[i - 1] == b[j - 1]`, that character extends the LCS of both shorter prefixes: `dp[i - 1][j - 1] + 1`. Otherwise drop one character from one of the strings: `max(dp[i - 1][j], dp[i][j - 1])`. Each row depends only on the previous one, so keep two rows.",
        r'''
        def lcs(a: str, b: str) -> int:
            previous = [0] * (len(b) + 1)
            for i in range(1, len(a) + 1):
                current = [0] * (len(b) + 1)
                for j in range(1, len(b) + 1):
                    if a[i - 1] == b[j - 1]:
                        current[j] = previous[j - 1] + 1
                    else:
                        current[j] = max(previous[j], current[j - 1])
                previous = current
            return previous[-1]


        assert lcs("abcde", "ace") == 3
        assert lcs("abc", "abc") == 3
        assert lcs("abc", "def") == 0
        assert lcs("", "abc") == 0
        ''',
        "Time O(m × n). Space O(n) with two rows (O(m × n) if you need to rebuild the subsequence).",
        "- Real use: `diff` and Git compute line differences with LCS-style algorithms; DNA sequence alignment is a weighted version.\n"
        "- Longest common substring (contiguous) resets to 0 on a mismatch instead of taking the max.",
    ),
    coding(
        "edit-distance", "Edit Distance", "Medium", DP, ["2-D DP", "Strings"], ["dsa-dynamic-programming"],
        "Return the minimum number of single-character inserts, deletes and replacements needed to turn string `a` into string `b`.",
        r"""
        Input:  a = "horse", b = "ros"
        Output: 3           # horse -> rorse -> rose -> ros
        """,
        [
            "Work on prefixes: how many edits turn `a[:i]` into `b[:j]`? What are the base cases when one prefix is empty?",
            "If the last characters match, no edit is needed. Otherwise take 1 + the minimum of delete, insert and replace.",
        ],
        "`dp[i][j]` is the edit distance between `a[:i]` and `b[:j]`. The base cases: turning a prefix into an empty string takes i deletions, and building `b[:j]` from nothing takes j inserts. If `a[i - 1] == b[j - 1]`, then `dp[i][j] = dp[i - 1][j - 1]`. Otherwise it's 1 plus the minimum of delete (`dp[i - 1][j]`), insert (`dp[i][j - 1]`) and replace (`dp[i - 1][j - 1]`). Two rows are enough.",
        r'''
        def edit_distance(a: str, b: str) -> int:
            previous = list(range(len(b) + 1))         # "" -> b[:j] takes j inserts
            for i in range(1, len(a) + 1):
                current = [i] + [0] * len(b)           # a[:i] -> "" takes i deletes
                for j in range(1, len(b) + 1):
                    if a[i - 1] == b[j - 1]:
                        current[j] = previous[j - 1]
                    else:
                        current[j] = 1 + min(previous[j],        # delete a[i-1]
                                             current[j - 1],     # insert b[j-1]
                                             previous[j - 1])    # replace
                previous = current
            return previous[-1]


        assert edit_distance("horse", "ros") == 3
        assert edit_distance("intention", "execution") == 5
        assert edit_distance("", "abc") == 3
        assert edit_distance("same", "same") == 0
        ''',
        "Time O(m × n). Space O(n).",
        "- Real use: spell checkers ('did you mean...?'), fuzzy search and DNA comparison.\n"
        "- If you only need to know whether the distance is ≤ k, compute just a band of width 2k + 1 around the diagonal.",
    ),
    # ------------------------------------------------------------------ greedy and intervals
    coding(
        "merge-intervals", "Merge Overlapping Intervals", "Medium", GREEDY, ["Intervals", "Sorting"], ["dsa-greedy", "dsa-sorting"],
        "Given a list of `[start, end]` intervals, merge all overlapping intervals and return the result sorted by start.",
        r"""
        Input:  [[1, 3], [2, 6], [8, 10], [15, 18]]
        Output: [[1, 6], [8, 10], [15, 18]]
        Input:  [[1, 4], [4, 5]]
        Output: [[1, 5]]        # touching intervals merge
        """,
        [
            "Sort by start time. After sorting, an interval can only overlap the last merged one.",
            "If the next start ≤ the last merged end, extend the end with `max`; otherwise start a new interval.",
        ],
        "Sort the intervals by start. Walk through them, keeping a list of merged intervals. If the current interval starts at or before the end of the last merged one, they overlap: extend the last end to `max(last end, current end)`. The `max` matters when one interval contains another. Otherwise append the current interval.",
        r'''
        def merge(intervals: list[list[int]]) -> list[list[int]]:
            merged: list[list[int]] = []
            for start, end in sorted(intervals):
                if merged and start <= merged[-1][1]:
                    merged[-1][1] = max(merged[-1][1], end)    # overlaps: extend the last one
                else:
                    merged.append([start, end])
            return merged


        assert merge([[1, 3], [2, 6], [8, 10], [15, 18]]) == [[1, 6], [8, 10], [15, 18]]
        assert merge([[1, 4], [4, 5]]) == [[1, 5]]
        assert merge([[1, 4], [2, 3]]) == [[1, 4]]           # contained interval
        assert merge([]) == []
        ''',
        "Time O(n log n) for sorting. Space O(n) for the output.",
        "- Insert one new interval into a sorted, non-overlapping list: O(n) without re-sorting.\n"
        "- Real use: merging calendar busy times, combining IP ranges in firewall rules and coalescing time ranges in metrics.",
    ),
    coding(
        "meeting-rooms", "Minimum Meeting Rooms", "Medium", GREEDY, ["Intervals", "Heap"], ["dsa-greedy", "dsa-heaps"],
        "Given meeting times as `(start, end)` pairs, return the minimum number of rooms needed so that no two meetings in the same room overlap. A meeting that ends at 10 frees its room for one starting at 10.",
        r"""
        Input:  [(0, 30), (5, 10), (15, 20)]
        Output: 2
        """,
        [
            "Process meetings in order of start time. When a meeting starts, is any room free?",
            "Keep a min-heap of the end times of meetings in progress. The heap's smallest end tells you whether the earliest-finishing room is free.",
        ],
        "Sort meetings by start time. Keep a min-heap of end times, one per room in use. For each meeting, if the earliest end time is ≤ its start, that room is free: replace its end time. Otherwise open a new room by pushing. The heap's final size is the number of rooms needed.\n\n"
        "Another approach: sort all starts and all ends separately and sweep through them, counting how many meetings are in progress.",
        r'''
        import heapq


        def min_meeting_rooms(meetings: list[tuple[int, int]]) -> int:
            ends: list[int] = []                    # end times of meetings in progress
            for start, end in sorted(meetings):
                if ends and ends[0] <= start:
                    heapq.heapreplace(ends, end)    # reuse the room that frees up first
                else:
                    heapq.heappush(ends, end)       # open another room
            return len(ends)


        assert min_meeting_rooms([(0, 30), (5, 10), (15, 20)]) == 2
        assert min_meeting_rooms([(7, 10), (2, 4)]) == 1
        assert min_meeting_rooms([(1, 5), (2, 6), (3, 7), (5, 8)]) == 3
        assert min_meeting_rooms([]) == 0
        ''',
        "Time O(n log n). Space O(n).",
        "- Can one person attend every meeting? Sort and check that no meeting starts before the previous one ends.\n"
        "- Real use: allocating servers, CPU cores or parking spots, and finding the peak number of concurrent connections.",
    ),
    coding(
        "jump-game", "Jump Game", "Medium", GREEDY, ["Greedy"], ["dsa-greedy"],
        "Each element of a list is the maximum jump length from that position. Starting at index 0, decide whether you can reach the last index.",
        r"""
        Input:  [2, 3, 1, 1, 4]   Output: True
        Input:  [3, 2, 1, 0, 4]   Output: False     # every path lands on the 0 at index 3
        """,
        [
            "You don't need to track which path you took; only how far you could possibly reach.",
            "Walk left to right, keeping the furthest reachable index. If you ever stand beyond it, you're stuck.",
        ],
        "Trying every path is exponential, and a DP over positions is O(n²). Greedy is O(n): keep `reach`, the furthest index reachable so far. Walk through the list; if the current index is beyond `reach`, you can't get here, so return False. Otherwise update `reach = max(reach, i + nums[i])`.",
        r'''
        def can_jump(nums: list[int]) -> bool:
            reach = 0                               # furthest index we can get to
            for i, step in enumerate(nums):
                if i > reach:
                    return False                    # stuck before index i
                reach = max(reach, i + step)
            return True


        assert can_jump([2, 3, 1, 1, 4])
        assert not can_jump([3, 2, 1, 0, 4])
        assert can_jump([0])
        ''',
        "Time O(n). Space O(1).",
        "- Fewest jumps to reach the end (Jump Game II): BFS by 'levels', where each level is the range reachable with one more jump, still O(n).\n"
        "- Why does greedy work here? Reachability only depends on the furthest point, so no choice can make a later position harder to reach.",
    ),
    # ------------------------------------------------------------------ design
    coding(
        "lru-cache", "Design an LRU Cache", "Medium", DESIGN, ["Hash map", "Doubly linked list"], ["dsa-hashing", "dsa-linked-lists"],
        "Design a cache with a fixed capacity. `get(key)` returns the value or -1. `put(key, value)` inserts or updates a value, and when the cache is full it evicts the least recently used key. Both operations must be O(1).",
        r"""
        cache = LRUCache(2)
        put(1, 1); put(2, 2); get(1) -> 1
        put(3, 3)   # evicts key 2, the least recently used
        get(2) -> -1
        """,
        [
            "A dict gives O(1) lookup but doesn't know the usage order. What structure can move an item to the front, or remove the oldest, in O(1)?",
            "Combine a dict (key -> node) with a doubly linked list ordered by recency. Sentinel head and tail nodes remove edge cases.",
        ],
        "You need O(1) lookup and O(1) reordering, so combine two structures. A dict maps keys to nodes. A doubly linked list keeps nodes in order of use, oldest first. On `get`, unlink the node and re-append it at the end. On `put`, insert or replace at the end, and if the size exceeds the capacity, remove the node after the head sentinel (the least recently used) and delete its key from the dict.\n\n"
        "In Python, `collections.OrderedDict` with `move_to_end` and `popitem(last=False)` gives the same behaviour in a few lines. Interviewers usually want the linked-list version first.",
        r'''
        class _Node:
            __slots__ = ("key", "value", "prev", "next")

            def __init__(self, key=0, value=0):
                self.key, self.value = key, value
                self.prev = self.next = None


        class LRUCache:
            def __init__(self, capacity: int) -> None:
                self.capacity = capacity
                self.nodes: dict[int, _Node] = {}
                self.head, self.tail = _Node(), _Node()      # sentinels: head.next is the oldest
                self.head.next, self.tail.prev = self.tail, self.head

            def _unlink(self, node: _Node) -> None:
                node.prev.next = node.next
                node.next.prev = node.prev

            def _append(self, node: _Node) -> None:          # newest goes just before tail
                node.prev, node.next = self.tail.prev, self.tail
                self.tail.prev.next = node
                self.tail.prev = node

            def get(self, key: int) -> int:
                node = self.nodes.get(key)
                if node is None:
                    return -1
                self._unlink(node)
                self._append(node)                           # now the most recently used
                return node.value

            def put(self, key: int, value: int) -> None:
                if key in self.nodes:
                    self._unlink(self.nodes[key])
                node = _Node(key, value)
                self.nodes[key] = node
                self._append(node)
                if len(self.nodes) > self.capacity:
                    oldest = self.head.next
                    self._unlink(oldest)
                    del self.nodes[oldest.key]


        cache = LRUCache(2)
        cache.put(1, 1)
        cache.put(2, 2)
        assert cache.get(1) == 1          # 1 is now the most recent
        cache.put(3, 3)                   # evicts 2
        assert cache.get(2) == -1
        cache.put(4, 4)                   # evicts 1
        assert cache.get(1) == -1
        assert cache.get(3) == 3 and cache.get(4) == 4
        cache.put(3, 30)                  # update keeps the size at 2
        assert cache.get(3) == 30 and len(cache.nodes) == 2
        ''',
        "Both `get` and `put` are O(1). Space O(capacity).",
        "- Thread safety: wrap operations in a lock, or shard the cache by key hash so that threads rarely contend.\n"
        "- LFU (least frequently used) cache: keep a list of nodes per frequency plus the current minimum frequency.\n"
        "- Real use: `functools.lru_cache`, database buffer pools, CDN edge caches and Redis's `allkeys-lru` eviction policy.",
    ),
    coding(
        "search-suggestions", "Autocomplete Search Suggestions", "Medium", DESIGN, ["Sorting", "Binary search", "Trie"], ["dsa-tries-practice", "dsa-binary-search"],
        "Given a list of product names and a search word typed one character at a time, return, after each character, up to three product names that start with the typed prefix, in alphabetical order.",
        r"""
        products = ["python", "pytest", "pydantic", "pandas", "pip", "pyright"]
        typed    = "pyt"
        Output:  [["pandas", "pip", "pydantic"],     # after "p"
                  ["pydantic", "pyright", "pytest"], # after "py"
                  ["pytest", "python"]]              # after "pyt"
        """,
        [
            "Words sharing a prefix sit next to each other in a sorted list.",
            "Sort once; for each prefix, binary-search the first word ≥ the prefix and check the next three. A trie is the other classic answer.",
        ],
        "Sort the products once. In sorted order, every word that starts with a prefix forms one contiguous block, and the block begins at `bisect_left(products, prefix)`. Take up to three words from there and keep those that really start with the prefix.\n\n"
        "A trie that stores the three best suggestions at each node answers each keystroke in O(1) after building, and it's what you'd describe for a large system.",
        r'''
        from bisect import bisect_left


        def suggestions(products: list[str], typed: str) -> list[list[str]]:
            products = sorted(products)
            result: list[list[str]] = []
            prefix = ""
            for ch in typed:
                prefix += ch
                start = bisect_left(products, prefix)          # first word >= prefix
                result.append([w for w in products[start:start + 3] if w.startswith(prefix)])
            return result


        products = ["python", "pytest", "pydantic", "pandas", "pip", "pyright"]
        assert suggestions(products, "pyt") == [
            ["pandas", "pip", "pydantic"],
            ["pydantic", "pyright", "pytest"],
            ["pytest", "python"],
        ]
        assert suggestions(products, "x") == [[]]
        ''',
        "Sorting is O(n log n · L); each keystroke costs O(log n · L) for the binary search, where L is the word length. Space O(1) beyond the sorted copy.",
        "- Rank by popularity instead of alphabetically: store the top 3 by score at each trie node, updated offline.\n"
        "- At web scale this becomes the 'design typeahead' system design question: precomputed prefix tables, caching and sampling of search logs.",
    ),
    # ------------------------------------------------------------------ bit manipulation
    coding(
        "single-number", "Single Number", "Easy", BITS, ["XOR"], ["dsa-bit-manipulation"],
        "Every number in a list appears exactly twice except one, which appears once. Find that one number in O(n) time and O(1) extra space.",
        r"""
        Input:  [4, 1, 2, 1, 2]
        Output: 4
        """,
        [
            "A set or a Counter works, but uses O(n) space.",
            "What is `x ^ x`? What is `x ^ 0`? XOR is also order-independent.",
        ],
        "XOR has three useful properties: `x ^ x == 0`, `x ^ 0 == x`, and it's commutative and associative. XOR every number together; each pair cancels to 0, leaving only the single number.",
        r'''
        def single_number(nums: list[int]) -> int:
            result = 0
            for num in nums:
                result ^= num          # pairs cancel: x ^ x == 0 and x ^ 0 == x
            return result


        assert single_number([2, 2, 1]) == 1
        assert single_number([4, 1, 2, 1, 2]) == 4
        assert single_number([-3, 7, 7]) == -3
        ''',
        "Time O(n). Space O(1).",
        "- Every other number appears three times: count each bit position modulo 3.\n"
        "- Two numbers appear once: XOR everything to get `a ^ b`, pick any set bit, and split the numbers into two groups by that bit.\n"
        "- Missing number in 0..n: XOR all indexes and values together.",
    ),
    coding(
        "counting-bits", "Count the 1 Bits for 0 to n", "Easy", BITS, ["Bits", "DP"], ["dsa-bit-manipulation", "dsa-dynamic-programming"],
        "Return a list where position `i` holds the number of 1 bits in the binary form of `i`, for every i from 0 to n. Aim for O(n) overall.",
        r"""
        Input:  n = 5
        Output: [0, 1, 1, 2, 1, 2]     # 0, 1, 10, 11, 100, 101
        """,
        [
            "`bin(i).count('1')` works but costs O(log i) per number.",
            "`i >> 1` is i with its last bit removed, and you've already computed its answer.",
        ],
        "Reuse earlier answers. Shifting right drops the last bit, so `bits[i] = bits[i >> 1] + (i & 1)`: the bits of i // 2, plus 1 if i is odd. Another identity, `bits[i] = bits[i & (i - 1)] + 1`, works because `i & (i - 1)` clears the lowest set bit.",
        r'''
        def count_bits(n: int) -> list[int]:
            bits = [0] * (n + 1)
            for i in range(1, n + 1):
                bits[i] = bits[i >> 1] + (i & 1)     # bits of i // 2, plus i's last bit
            return bits


        assert count_bits(5) == [0, 1, 1, 2, 1, 2]
        assert count_bits(0) == [0]
        assert all(count_bits(64)[i] == bin(i).count("1") for i in range(65))
        ''',
        "Time O(n). Space O(n) for the output.",
        "- Python 3.10+ has `int.bit_count()` for a single number.\n"
        "- `x & (x - 1) == 0` tests whether x (> 0) is a power of two.\n"
        "- Real use: bitmask permissions, Bloom filters and population count in database bitmap indexes.",
    ),
]

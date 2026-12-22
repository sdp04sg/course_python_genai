"""Math and logic coding problems, in the style of a coding round (LeetCode-style).

Like the other DSA problems, every solution ends with asserts that are its tests, and the practice
page turns them into starter code and test cases you can run in the browser.
"""

from app.content.problems_dsa import coding

MATH = "Math and logic"

PROBLEMS = [
    coding(
        "palindrome-number", "Palindrome Number", "Easy", MATH, ["Digits"], ["dsa-math"],
        "Given an integer `x`, return `True` if it reads the same forwards and backwards, such as 121 or 1221. Solve it without converting the number to a string.",
        r"""
        Input:  x = 121    Output: True
        Input:  x = -121   Output: False     # reads 121- backwards
        Input:  x = 10     Output: False
        """,
        [
            "Negative numbers are never palindromes, and neither is any number ending in 0 except 0 itself.",
            "`x % 10` gives the last digit and `x // 10` drops it. Reverse only half of the number and compare the halves.",
        ],
        "Peel digits off the end with `% 10` and build the reversed number with `reversed * 10 + digit`. Stop halfway, once the reversed half is at least as large as what remains, so you never build a number larger than the input. For an odd number of digits, the middle digit ends up in the reversed half, so compare `x == reversed // 10` as well. The string version `str(x) == str(x)[::-1]` is fine in real code, but interviewers use this to test digit arithmetic.",
        r'''
        def is_palindrome(x: int) -> bool:
            if x < 0 or (x % 10 == 0 and x != 0):
                return False
            reversed_half = 0
            while x > reversed_half:                      # reverse only half of the digits
                reversed_half = reversed_half * 10 + x % 10
                x //= 10
            return x == reversed_half or x == reversed_half // 10   # odd length: drop the middle digit


        assert is_palindrome(121) is True
        assert is_palindrome(-121) is False
        assert is_palindrome(10) is False
        assert is_palindrome(0) is True
        assert is_palindrome(1221) is True
        assert is_palindrome(123) is False
        ''',
        "O(log₁₀ n) time, because each step removes one digit, and only half are processed; O(1) space.",
        "- How would you check whether a linked list is a palindrome in O(1) extra space?\n"
        "- What changes if the number is given as a string of a million digits?\n"
        "- How would you find the next palindrome larger than x?",
    ),
    coding(
        "roman-to-integer", "Roman to Integer", "Easy", MATH, ["Hash map", "Parsing"], ["dsa-math", "dsa-hashing"],
        "Convert a Roman numeral (I=1, V=5, X=10, L=50, C=100, D=500, M=1000) to an integer. A smaller numeral placed before a larger one is subtracted: IV is 4, IX is 9, XL is 40, XC is 90, CD is 400 and CM is 900. The input is a valid numeral from 1 to 3999.",
        r"""
        Input:  "LVIII"     Output: 58        # L + V + III
        Input:  "MCMXCIV"   Output: 1994      # M + CM + XC + IV
        """,
        [
            "Look at each numeral together with the one after it.",
            "If a numeral is smaller than the next one, subtract it; otherwise add it.",
        ],
        "Map each symbol to its value, then scan left to right. When the current value is less than the next value, it's part of a subtractive pair (IV, CM...), so subtract it; otherwise add it. One pass, no special cases for the six subtractive pairs.",
        r'''
        def roman_to_int(s: str) -> int:
            values = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
            total = 0
            for i, symbol in enumerate(s):
                value = values[symbol]
                if i + 1 < len(s) and value < values[s[i + 1]]:
                    total -= value                    # IV, IX, XL...: a smaller numeral before a larger one
                else:
                    total += value
            return total


        assert roman_to_int("III") == 3
        assert roman_to_int("IV") == 4
        assert roman_to_int("LVIII") == 58
        assert roman_to_int("MCMXCIV") == 1994
        assert roman_to_int("MMXXVI") == 2026
        ''',
        "O(n) time for a numeral of length n, and O(1) space (the map has seven entries).",
        "- Write the reverse: integer to Roman (greedily take the largest value that fits, including the pairs such as 900).\n"
        "- How would you validate the input and reject strings such as \"IIII\" or \"VX\"?\n"
        "- How would you test the two functions against each other for every number from 1 to 3999?",
    ),
    coding(
        "happy-number", "Happy Number", "Easy", MATH, ["Cycle detection", "Digits"], ["dsa-math", "dsa-linked-lists"],
        "Replace a positive integer by the sum of the squares of its digits, and repeat. If the process reaches 1, the number is **happy**; otherwise it loops for ever in a cycle that doesn't include 1. Return whether `n` is happy.",
        r"""
        Input:  n = 19   Output: True     # 1² + 9² = 82 → 68 → 100 → 1
        Input:  n = 2    Output: False    # 2 → 4 → 16 → 37 → 58 → 89 → 145 → 42 → 20 → 4 (a cycle)
        """,
        [
            "The sequence either reaches 1 or repeats. How do you detect a repeat?",
            "A set of seen numbers works; Floyd's tortoise-and-hare finds the cycle with O(1) memory.",
        ],
        "The sequence of numbers behaves like a linked list where each number points to its digit-square sum: it either reaches 1 (which points to itself) or enters a cycle. Detect the cycle with Floyd's algorithm: a slow pointer advances one step and a fast pointer two; they either meet in a cycle or the fast one reaches 1. A `seen` set is equally correct and simpler to explain, at the cost of memory.",
        r'''
        def is_happy(n: int) -> bool:
            def next_number(k: int) -> int:
                total = 0
                while k:
                    k, digit = divmod(k, 10)
                    total += digit * digit
                return total

            slow, fast = n, next_number(n)
            while fast != 1 and slow != fast:             # Floyd's cycle detection: O(1) extra memory
                slow = next_number(slow)
                fast = next_number(next_number(fast))
            return fast == 1


        assert is_happy(19) is True
        assert is_happy(2) is False
        assert is_happy(1) is True
        assert is_happy(7) is True
        assert is_happy(4) is False
        ''',
        "O(log n) per step; the values quickly drop below a few hundred, so the total is O(log n). O(1) space with Floyd's method.",
        "- Why must the sequence eventually repeat? (Any number with d digits maps to at most 81·d, which is smaller for large numbers.)\n"
        "- Where else is Floyd's cycle detection used? (Linked-list cycles, finding the duplicate number in an array.)\n"
        "- How would you find the start of the cycle?",
    ),
    coding(
        "excel-column-title", "Excel Column Title", "Easy", MATH, ["Base conversion"], ["dsa-math"],
        "Spreadsheet columns are labelled A, B, ..., Z, AA, AB, ..., AZ, BA, ..., ZZ, AAA... Write `column_title(n)` that turns a column number (1 = A, 26 = Z, 27 = AA) into its label, and `column_number(title)` that does the reverse.",
        r"""
        column_title(28)      -> "AB"
        column_title(701)     -> "ZY"
        column_number("XFD")  -> 16384      # Excel's last column
        """,
        [
            "This is base 26, but with digits 1 to 26 instead of 0 to 25 (there's no zero).",
            "Subtract 1 before each `divmod(n, 26)` so that Z (26) maps to remainder 25.",
        ],
        "Column labels are **bijective base 26**: the digits run from 1 (A) to 26 (Z) and there is no zero, which is why the usual `divmod(n, 26)` gives wrong answers for multiples of 26. Subtract one first: `n, r = divmod(n - 1, 26)` yields a remainder from 0 to 25 that maps to A to Z. Build the letters from least significant to most and reverse at the end. The reverse direction is ordinary positional evaluation: `number = number * 26 + letter_value`.",
        r'''
        def column_title(n: int) -> str:
            letters = []
            while n > 0:
                n, remainder = divmod(n - 1, 26)          # no zero digit: shift by one first
                letters.append(chr(ord("A") + remainder))
            return "".join(reversed(letters))


        def column_number(title: str) -> int:
            number = 0
            for letter in title:
                number = number * 26 + (ord(letter) - ord("A") + 1)
            return number


        assert column_title(1) == "A"
        assert column_title(26) == "Z"
        assert column_title(28) == "AB"
        assert column_title(701) == "ZY"
        assert column_title(16384) == "XFD"
        assert column_number("XFD") == 16384
        assert all(column_number(column_title(n)) == n for n in range(1, 3000))
        ''',
        "O(log₂₆ n) time and space for both directions.",
        "- Why does plain base 26 fail for 26 and 52?\n"
        "- How would you convert a number to any base from 2 to 36?\n"
        "- How do you test a pair of inverse functions thoroughly? (Round-trip them over a range, as the last test does.)",
    ),
    coding(
        "majority-element", "Majority Element", "Easy", MATH, ["Voting", "Arrays"], ["dsa-math", "dsa-arrays"],
        "Given a list where one value appears **more than half** of the time, return that value. Aim for O(n) time and O(1) extra memory.",
        r"""
        Input:  [3, 2, 3]               Output: 3
        Input:  [2, 2, 1, 1, 1, 2, 2]   Output: 2
        """,
        [
            "Counting with a dictionary works in O(n) but uses O(n) memory. Can pairs of different values cancel out?",
            "Keep a candidate and a counter: matching values add one, different values subtract one.",
        ],
        "The **Boyer–Moore voting** algorithm: keep a candidate and a count. When the count is zero, adopt the current value as the candidate; a matching value increments the count and any other value decrements it. Every decrement cancels one majority element with one other element, and because the majority appears more than n/2 times, it can't be cancelled completely, so it's the final candidate. If a majority isn't guaranteed, verify with a second counting pass.",
        r'''
        def majority_element(nums: list[int]) -> int:
            candidate, count = None, 0
            for num in nums:                              # Boyer-Moore voting: different values cancel out
                if count == 0:
                    candidate = num
                count += 1 if num == candidate else -1
            return candidate


        assert majority_element([3, 2, 3]) == 3
        assert majority_element([2, 2, 1, 1, 1, 2, 2]) == 2
        assert majority_element([7]) == 7
        assert majority_element([1, 1, 2, 2, 2, 1, 1]) == 1
        ''',
        "O(n) time, O(1) space.",
        "- What if a majority isn't guaranteed? (Add a verification pass.)\n"
        "- Find every value that appears more than n/3 times (there are at most two candidates).\n"
        "- How would you find the majority in a stream too large to store?",
    ),
    coding(
        "integer-sqrt", "Integer Square Root", "Easy", MATH, ["Binary search"], ["dsa-math", "dsa-binary-search"],
        "Return the integer square root of a non-negative integer `x`, the largest `r` with `r * r <= x`, without using `**`, `math.sqrt` or `math.isqrt`.",
        r"""
        Input:  x = 8     Output: 2      # 2² = 4 <= 8 < 9 = 3²
        Input:  x = 16    Output: 4
        """,
        [
            "The answer lies between 0 and x, and `r * r <= x` is true for small r and false for large r.",
            "Binary-search for the last r where `r * r <= x`. (Newton's method converges even faster.)",
        ],
        "The condition `r * r <= x` is monotonic: true up to the answer, false after it. Binary search over `[1, x // 2]` for the last value where it holds. When the loop ends, `high` is that value. Python integers don't overflow, but in Java or C++ compare `mid <= x / mid` instead of `mid * mid <= x`. Newton's method (`r = (r + x // r) // 2`) is another classic answer that converges quadratically.",
        r'''
        import math


        def my_sqrt(x: int) -> int:
            """The largest r with r * r <= x."""
            if x < 2:
                return x
            low, high = 1, x // 2
            while low <= high:
                mid = (low + high) // 2
                if mid * mid <= x:
                    low = mid + 1
                else:
                    high = mid - 1
            return high


        assert my_sqrt(0) == 0
        assert my_sqrt(1) == 1
        assert my_sqrt(8) == 2
        assert my_sqrt(16) == 4
        assert my_sqrt(2**31 - 1) == 46340
        assert all(my_sqrt(n) == math.isqrt(n) for n in range(2000))
        ''',
        "O(log x) time and O(1) space.",
        "- Implement it with Newton's method. Why does it converge so fast?\n"
        "- How would you compute the square root of a float to 6 decimal places?\n"
        "- How would you check whether a number is a perfect square?",
    ),
    coding(
        "reverse-integer", "Reverse Integer", "Medium", MATH, ["Digits", "Overflow"], ["dsa-math"],
        "Reverse the digits of a 32-bit signed integer. If the reversed value falls outside the 32-bit range [-2³¹, 2³¹ - 1], return 0.",
        r"""
        Input:  123          Output: 321
        Input:  -120         Output: -21
        Input:  1534236469   Output: 0      # 9646324351 doesn't fit in 32 bits
        """,
        [
            "Handle the sign separately, then reverse the absolute value digit by digit.",
            "Python integers never overflow, so check the range explicitly. In Java or C++ you must check before multiplying by 10.",
        ],
        "Take the sign, reverse the absolute value with `divmod(x, 10)`, reapply the sign, and return 0 if the result is outside the 32-bit range. The interesting discussion is overflow: in languages with fixed-width integers, `result * 10 + digit` can overflow before you can check it, so you compare `result` with `INT_MAX // 10` (and the last digit) before multiplying. Mentioning this shows you understand why the problem exists.",
        r'''
        INT_MIN, INT_MAX = -2**31, 2**31 - 1


        def reverse_int(x: int) -> int:
            sign = -1 if x < 0 else 1
            x = abs(x)
            result = 0
            while x:
                x, digit = divmod(x, 10)
                result = result * 10 + digit
            result *= sign
            return result if INT_MIN <= result <= INT_MAX else 0


        assert reverse_int(123) == 321
        assert reverse_int(-123) == -321
        assert reverse_int(120) == 21
        assert reverse_int(0) == 0
        assert reverse_int(1534236469) == 0
        assert reverse_int(-2147483412) == -2143847412
        ''',
        "O(log₁₀ |x|) time and O(1) space.",
        "- Rewrite the loop for a language with 32-bit integers, checking for overflow before it happens.\n"
        "- Why is `-2³¹` special when you take the absolute value in C or Java?\n"
        "- How does Python's `//` differ from C's `/` for negative numbers?",
    ),
    coding(
        "count-primes", "Count Primes", "Medium", MATH, ["Sieve of Eratosthenes"], ["dsa-math"],
        "Return how many prime numbers are strictly less than `n`, for `n` up to a few million.",
        r"""
        Input:  n = 10     Output: 4      # 2, 3, 5, 7
        Input:  n = 100    Output: 25
        """,
        [
            "Testing each number by trial division is O(n√n). Can you cross out composites instead?",
            "Sieve of Eratosthenes: for each prime p, mark p², p² + p, ... as composite. Stop when p² ≥ n.",
        ],
        "The **Sieve of Eratosthenes** marks composites instead of testing primes. Start with every number marked prime, then for each p that is still marked, cross out its multiples starting from p², because smaller multiples were already crossed out by smaller primes. You only need p up to √n. Python's slice assignment crosses out a whole arithmetic sequence at C speed, and a `bytearray` keeps memory to one byte per number.",
        r'''
        import math


        def count_primes(n: int) -> int:
            """How many primes are strictly less than n."""
            if n < 3:
                return 0
            is_prime = bytearray([1]) * n
            is_prime[0] = is_prime[1] = 0
            for p in range(2, math.isqrt(n - 1) + 1):
                if is_prime[p]:
                    is_prime[p * p :: p] = bytes(len(range(p * p, n, p)))   # cross out multiples from p²
            return sum(is_prime)


        assert count_primes(10) == 4
        assert count_primes(0) == 0
        assert count_primes(2) == 0
        assert count_primes(3) == 1
        assert count_primes(100) == 25
        assert count_primes(1_000_000) == 78498
        ''',
        "O(n log log n) time and O(n) space.",
        "- Why can crossing out start at p² rather than 2p?\n"
        "- How would you test whether a single large number (say 10¹⁸) is prime? (Miller–Rabin.)\n"
        "- How would you sieve a range [L, R] where R is huge but R - L is small? (A segmented sieve.)",
    ),
    coding(
        "fast-power", "Pow(x, n) and Modular Exponentiation", "Medium", MATH, ["Exponentiation by squaring", "Modular arithmetic"], ["dsa-math", "dsa-recursion"],
        "Write `my_pow(x, n)` that computes xⁿ for a float `x` and any integer `n` (including negative n) using O(log |n|) multiplications, and `pow_mod(base, exponent, mod)` that computes baseᵉˣᵖᵒⁿᵉⁿᵗ mod `mod` without ever building the huge number. Don't use `**` or `pow`.",
        r"""
        my_pow(2.0, 10)        -> 1024.0
        my_pow(2.0, -2)        -> 0.25
        pow_mod(2, 10, 1000)   -> 24        # 1024 mod 1000
        """,
        [
            "x¹⁰ = (x⁵)² and x⁵ = x · (x²)². Halving the exponent each step gives O(log n).",
            "Read the exponent's bits from the lowest: multiply the result in when the bit is 1, and square the base every step. For the modular version, take `% mod` after every multiplication.",
        ],
        "**Exponentiation by squaring**: write n in binary. Each step squares the base (x, x², x⁴, x⁸...) and multiplies it into the result when the current bit of n is 1, so x¹³ = x⁸ · x⁴ · x¹. That's O(log n) multiplications instead of n. A negative exponent becomes the reciprocal of a positive one. For modular exponentiation, reduce modulo m after every multiplication: (a · b) mod m = ((a mod m) · (b mod m)) mod m, so numbers stay small. This is how RSA and Python's three-argument `pow` work.",
        r'''
        def my_pow(x: float, n: int) -> float:
            if n < 0:
                x, n = 1 / x, -n
            result = 1.0
            while n:                                      # one step per bit of n
                if n & 1:
                    result *= x
                x *= x
                n >>= 1
            return result


        def pow_mod(base: int, exponent: int, mod: int) -> int:
            result = 1 % mod
            base %= mod
            while exponent:
                if exponent & 1:
                    result = result * base % mod
                base = base * base % mod
                exponent >>= 1
            return result


        assert my_pow(2.0, 10) == 1024.0
        assert abs(my_pow(2.1, 3) - 9.261) < 1e-9
        assert my_pow(2.0, -2) == 0.25
        assert my_pow(5.0, 0) == 1.0
        assert pow_mod(2, 10, 1000) == 24
        assert pow_mod(3, 200, 13) == pow(3, 200, 13)
        assert pow_mod(7, 0, 1) == 0
        ''',
        "O(log |n|) time and O(1) space for both.",
        "- Write the recursive version. What's its space complexity?\n"
        "- How do you compute a modular inverse with this function when the modulus is prime? (Fermat: a^(p-2) mod p.)\n"
        "- How would you compute the nth Fibonacci number in O(log n)? (Square a 2×2 matrix.)",
    ),
    coding(
        "factorial-trailing-zeroes", "Factorial Trailing Zeroes", "Medium", MATH, ["Number theory"], ["dsa-math"],
        "Return the number of trailing zeros in n! (n factorial) in logarithmic time, for `n` up to 10⁹, without computing the factorial.",
        r"""
        Input:  n = 5      Output: 1      # 5! = 120
        Input:  n = 25     Output: 6      # 25! = 15511210043330985984000000
        """,
        [
            "Each trailing zero comes from a factor 10 = 2 × 5. Which factor is rarer?",
            "Count the factors of 5 in 1·2·...·n: multiples of 5 give one each, multiples of 25 one more, multiples of 125 another...",
        ],
        "Trailing zeros come from factors of 10, and each needs a 2 and a 5. There are always more 2s than 5s, so count the 5s. Every multiple of 5 up to n contributes one (n // 5), every multiple of 25 contributes a second (n // 25), every multiple of 125 a third, and so on. This is **Legendre's formula**. Dividing n by 5 repeatedly and summing gives the answer in O(log₅ n).",
        r'''
        def trailing_zeroes(n: int) -> int:
            count = 0
            while n:
                n //= 5                   # multiples of 5, then of 25, 125, ... each add one more factor of 5
                count += n
            return count


        assert trailing_zeroes(3) == 0
        assert trailing_zeroes(5) == 1
        assert trailing_zeroes(25) == 6
        assert trailing_zeroes(100) == 24
        assert trailing_zeroes(0) == 0
        assert trailing_zeroes(10**9) == 249999998
        ''',
        "O(log₅ n) time and O(1) space.",
        "- Find the smallest n whose factorial has exactly k trailing zeros. (Binary search on n.)\n"
        "- How many times does a prime p divide n!? (The same formula with p.)\n"
        "- What is the last non-zero digit of n!? (Much harder; a good stretch question.)",
    ),
    coding(
        "multiply-strings", "Multiply Strings", "Medium", MATH, ["Big numbers", "Simulation"], ["dsa-math", "dsa-arrays"],
        "Multiply two non-negative integers given as decimal strings and return the product as a string, without converting the inputs to integers (as you would for numbers bigger than any built-in type).",
        r"""
        Input:  "123", "456"   Output: "56088"
        Input:  "0", "52"      Output: "0"
        """,
        [
            "Do grade-school long multiplication. Where does the product of digit i and digit j land?",
            "The product of digits at positions i and j contributes to positions i + j and i + j + 1 of the result (length m + n).",
        ],
        "Long multiplication with an array of m + n result digits. Multiplying digit `num1[i]` by `num2[j]` contributes to result position `i + j + 1`, with the carry going to `i + j`. Process digits from the right, add the existing value at `i + j + 1`, keep the ones digit there and add the tens to `i + j`. Finally join the digits and strip leading zeros. Handling a zero input up front avoids returning an empty string.",
        r'''
        def multiply(num1: str, num2: str) -> str:
            if num1 == "0" or num2 == "0":
                return "0"
            digits = [0] * (len(num1) + len(num2))
            for i in range(len(num1) - 1, -1, -1):
                for j in range(len(num2) - 1, -1, -1):
                    product = (ord(num1[i]) - 48) * (ord(num2[j]) - 48) + digits[i + j + 1]
                    digits[i + j + 1] = product % 10
                    digits[i + j] += product // 10
            return "".join(map(str, digits)).lstrip("0")


        assert multiply("2", "3") == "6"
        assert multiply("123", "456") == "56088"
        assert multiply("0", "52") == "0"
        assert multiply("999", "999") == "998001"
        assert multiply("12345678901234567890", "98765432109876543210") == str(12345678901234567890 * 98765432109876543210)
        ''',
        "O(m · n) time and O(m + n) space.",
        "- Write string addition, and a function that adds two numbers given in reverse as linked lists.\n"
        "- How do real big-number libraries multiply faster than O(n²)? (Karatsuba, FFT.)\n"
        "- How would you support negative numbers?",
    ),
    coding(
        "fraction-to-decimal", "Fraction to Recurring Decimal", "Medium", MATH, ["Long division", "Hash map"], ["dsa-math", "dsa-hashing"],
        "Given a numerator and a denominator, return the fraction as a decimal string, putting a repeating part in parentheses.",
        r"""
        Input:  1, 2      Output: "0.5"
        Input:  4, 333    Output: "0.(012)"
        Input:  1, 6      Output: "0.1(6)"
        """,
        [
            "Do long division by hand: each step multiplies the remainder by 10 and divides again.",
            "The digits start repeating exactly when a remainder repeats. Remember where each remainder first appeared.",
        ],
        "Long division. Handle the sign and the integer part first. Then repeatedly multiply the remainder by 10 and divide, producing one digit at a time. If the remainder becomes 0, the decimal terminates. If a remainder repeats, the digits produced since its first appearance will repeat for ever, so store each remainder's position in a dictionary and insert the parentheses there. Because remainders are below the denominator, a repeat must happen within `denominator` steps.",
        r'''
        def fraction_to_decimal(numerator: int, denominator: int) -> str:
            if numerator == 0:
                return "0"
            sign = "-" if (numerator < 0) != (denominator < 0) else ""
            numerator, denominator = abs(numerator), abs(denominator)
            whole, remainder = divmod(numerator, denominator)
            if remainder == 0:
                return f"{sign}{whole}"
            digits: list[str] = []
            seen: dict[int, int] = {}                     # remainder -> where its digits start
            while remainder and remainder not in seen:
                seen[remainder] = len(digits)
                digit, remainder = divmod(remainder * 10, denominator)
                digits.append(str(digit))
            if remainder:                                 # a repeated remainder: the digits from there repeat
                start = seen[remainder]
                digits = digits[:start] + ["("] + digits[start:] + [")"]
            return f"{sign}{whole}." + "".join(digits)


        assert fraction_to_decimal(1, 2) == "0.5"
        assert fraction_to_decimal(2, 1) == "2"
        assert fraction_to_decimal(4, 333) == "0.(012)"
        assert fraction_to_decimal(1, 6) == "0.1(6)"
        assert fraction_to_decimal(-50, 8) == "-6.25"
        assert fraction_to_decimal(22, 7) == "3.(142857)"
        assert fraction_to_decimal(0, -5) == "0"
        ''',
        "O(d) time and space, where d < denominator is the number of distinct remainders.",
        "- Why can the repeating part never be longer than denominator - 1 digits?\n"
        "- Convert a recurring decimal such as \"0.1(6)\" back into a fraction.\n"
        "- Which denominators give terminating decimals? (Those whose only prime factors are 2 and 5.)",
    ),
    coding(
        "next-permutation", "Next Permutation", "Medium", MATH, ["Permutations", "Two pointers"], ["dsa-math", "dsa-arrays"],
        "Rearrange a list of numbers, in place, into the next greater permutation in lexicographic (dictionary) order. If it's already the largest, wrap around to the smallest (sorted ascending). Return the list.",
        r"""
        Input:  [1, 2, 3]   Output: [1, 3, 2]
        Input:  [3, 2, 1]   Output: [1, 2, 3]
        Input:  [1, 1, 5]   Output: [1, 5, 1]
        """,
        [
            "Scan from the right. The longest descending suffix is already at its largest; you must change the element just before it.",
            "Swap that element with the smallest larger value in the suffix, then reverse the suffix to make it as small as possible.",
        ],
        "Find the rightmost index i with `nums[i] < nums[i + 1]`. Everything after i is descending, so no rearrangement of that suffix alone makes the sequence bigger. If there's no such i, the whole list is descending: reverse it to get the smallest permutation. Otherwise, swap `nums[i]` with the rightmost (and therefore smallest) suffix element that is larger than it, then reverse the suffix, which is still descending, into ascending order: the smallest possible tail. This is the algorithm behind C++'s `std::next_permutation`.",
        r'''
        def next_permutation(nums: list[int]) -> list[int]:
            i = len(nums) - 2
            while i >= 0 and nums[i] >= nums[i + 1]:      # the rightmost ascent
                i -= 1
            if i >= 0:
                j = len(nums) - 1
                while nums[j] <= nums[i]:                 # the smallest suffix value bigger than nums[i]
                    j -= 1
                nums[i], nums[j] = nums[j], nums[i]
            nums[i + 1:] = reversed(nums[i + 1:])         # descending suffix -> ascending
            return nums


        assert next_permutation([1, 2, 3]) == [1, 3, 2]
        assert next_permutation([3, 2, 1]) == [1, 2, 3]
        assert next_permutation([1, 1, 5]) == [1, 5, 1]
        assert next_permutation([1, 3, 2]) == [2, 1, 3]
        assert next_permutation([2, 3, 1, 3, 3]) == [2, 3, 3, 1, 3]
        ''',
        "O(n) time and O(1) extra space.",
        "- Use it to list every permutation of a list in order, including duplicates handled correctly.\n"
        "- Write the previous permutation.\n"
        "- Find the next greater number using the same digits (the same algorithm on a digit list).",
    ),
    coding(
        "spiral-matrix", "Spiral Matrix", "Medium", MATH, ["Matrix", "Simulation"], ["dsa-math", "dsa-arrays"],
        "Return all elements of an m × n matrix in spiral order: along the top row left to right, down the right column, back along the bottom row, up the left column, then the same for the inner layers.",
        r"""
        Input:  [[1, 2, 3],
                 [4, 5, 6],
                 [7, 8, 9]]
        Output: [1, 2, 3, 6, 9, 8, 7, 4, 5]
        """,
        [
            "Keep four boundaries: top, bottom, left and right. Each pass walks one edge and moves one boundary inwards.",
            "After walking the top row and the right column, check that rows and columns remain before walking back.",
        ],
        "Simulate the walk with four shrinking boundaries. Walk the top row and move `top` down; walk the right column and move `right` left; then, only if a row remains, walk the bottom row backwards and move `bottom` up; and only if a column remains, walk the left column upwards and move `left` right. The two checks prevent revisiting the middle row or column of non-square matrices, which is the usual bug.",
        r'''
        def spiral_order(matrix: list[list[int]]) -> list[int]:
            result: list[int] = []
            if not matrix:
                return result
            top, bottom, left, right = 0, len(matrix) - 1, 0, len(matrix[0]) - 1
            while top <= bottom and left <= right:
                result.extend(matrix[top][c] for c in range(left, right + 1))
                top += 1
                result.extend(matrix[r][right] for r in range(top, bottom + 1))
                right -= 1
                if top <= bottom:
                    result.extend(matrix[bottom][c] for c in range(right, left - 1, -1))
                    bottom -= 1
                if left <= right:
                    result.extend(matrix[r][left] for r in range(bottom, top - 1, -1))
                    left += 1
            return result


        assert spiral_order([[1, 2, 3], [4, 5, 6], [7, 8, 9]]) == [1, 2, 3, 6, 9, 8, 7, 4, 5]
        assert spiral_order([[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]) == [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7]
        assert spiral_order([[7]]) == [7]
        assert spiral_order([[1], [2], [3]]) == [1, 2, 3]
        assert spiral_order([]) == []
        ''',
        "O(m · n) time; O(1) extra space besides the output.",
        "- Generate an n × n matrix filled with 1 to n² in spiral order.\n"
        "- Rotate a matrix 90° in place (transpose, then reverse each row).\n"
        "- How would you walk the matrix diagonally?",
    ),
    coding(
        "basic-calculator", "Basic Calculator (+ − × ÷)", "Medium", MATH, ["Stack", "Parsing"], ["dsa-math", "dsa-stacks-queues"],
        "Evaluate an expression string containing non-negative integers, `+`, `-`, `*`, `/` and spaces, respecting operator precedence. Division truncates toward zero. Don't use `eval`.",
        r"""
        Input:  "3+2*2"       Output: 7
        Input:  " 3+5 / 2 "   Output: 5
        Input:  "0-7/2"       Output: -3     # truncates toward zero
        """,
        [
            "Multiplication and division bind tighter: apply them immediately; postpone additions and subtractions.",
            "Push signed terms on a stack. On `*` or `/`, pop the last term, combine it with the current number and push the result. The answer is the sum of the stack.",
        ],
        "Scan characters, building the current number from digits. When you reach an operator (or the end), apply the **previous** operator to the number you just read: `+` pushes it, `-` pushes its negative, and `*` and `/` pop the last term and push the combined value, so they're evaluated before any addition. The result is the sum of the stack. Truncating division toward zero needs care in Python, where `//` rounds down: divide absolute values and reapply the sign.",
        r'''
        def calculate(expression: str) -> int:
            stack: list[int] = []
            number, operator = 0, "+"
            for i, char in enumerate(expression):
                if char.isdigit():
                    number = number * 10 + int(char)
                if char in "+-*/" or i == len(expression) - 1:
                    if operator == "+":
                        stack.append(number)
                    elif operator == "-":
                        stack.append(-number)
                    elif operator == "*":
                        stack.append(stack.pop() * number)
                    else:
                        left = stack.pop()
                        quotient = abs(left) // number        # truncate toward zero, like C and Java
                        stack.append(quotient if left >= 0 else -quotient)
                    operator, number = char, 0
            return sum(stack)


        assert calculate("3+2*2") == 7
        assert calculate(" 3/2 ") == 1
        assert calculate(" 3+5 / 2 ") == 5
        assert calculate("14-3/2") == 13
        assert calculate("2*3*4-10/3") == 21
        assert calculate("0-7/2") == -3
        assert calculate("42") == 42
        ''',
        "O(n) time and O(n) space for the stack (O(1) is possible by keeping only the last term).",
        "- Add parentheses. (Recursion, or push the running result and sign on a stack at each `(`.)\n"
        "- Convert an infix expression to Reverse Polish notation with the shunting-yard algorithm.\n"
        "- How would you report a helpful error for malformed input such as \"3+*2\"?",
    ),
    coding(
        "grid-paths-mod", "Unique Grid Paths Modulo 10⁹ + 7", "Medium", MATH, ["Combinatorics", "Modular inverse"], ["dsa-math", "dsa-dynamic-programming"],
        "A robot starts at the top-left cell of a grid with `rows` rows and `cols` columns and can only move right or down. Return the number of different paths to the bottom-right cell, modulo 10⁹ + 7, for grids up to 1000 × 1000.",
        r"""
        Input:  rows = 3, cols = 7   Output: 28
        Input:  rows = 3, cols = 2   Output: 3     # RDD, DRD, DDR (R = right, D = down)
        """,
        [
            "Every path is a sequence of (rows - 1) downs and (cols - 1) rights, in some order.",
            "So the answer is the binomial coefficient C(rows + cols - 2, rows - 1). Divide modulo a prime with Fermat's little theorem: a⁻¹ ≡ a^(p-2) (mod p).",
        ],
        "A path is just an arrangement of `rows - 1` moves down and `cols - 1` moves right, so there are C(rows + cols - 2, rows - 1) of them. The dynamic programming solution (`paths[r][c] = paths[r - 1][c] + paths[r][c - 1]`) also works in O(rows · cols). The combinatorial answer is faster, but with a modulus you can't simply divide. Because 10⁹ + 7 is prime, Fermat's little theorem says a^(p-2) is the inverse of a, so multiply the numerator product by `pow(denominator, MOD - 2, MOD)`.",
        r'''
        import math

        MOD = 10**9 + 7


        def grid_paths(rows: int, cols: int) -> int:
            n, k = rows + cols - 2, rows - 1
            numerator = denominator = 1
            for i in range(k):
                numerator = numerator * (n - i) % MOD
                denominator = denominator * (i + 1) % MOD
            return numerator * pow(denominator, MOD - 2, MOD) % MOD   # divide with Fermat's little theorem


        assert grid_paths(3, 7) == 28
        assert grid_paths(3, 2) == 3
        assert grid_paths(1, 1) == 1
        assert grid_paths(10, 10) == 48620
        assert grid_paths(1000, 1000) == math.comb(1998, 999) % MOD
        ''',
        "O(min(rows, cols) + log MOD) time and O(1) space; the DP alternative is O(rows · cols).",
        "- Some cells are blocked. Which approach still works? (DP.)\n"
        "- How would you answer a million C(n, k) queries quickly? (Precompute factorials and inverse factorials.)\n"
        "- Why is 10⁹ + 7 such a popular modulus? (It's prime, and products of two values below it fit in 64 bits.)",
    ),
    coding(
        "permutation-sequence", "k-th Permutation Sequence", "Hard", MATH, ["Factorial number system"], ["dsa-math", "dsa-recursion"],
        "The permutations of the digits 1..n, listed in lexicographic order, are numbered from 1. Return the k-th one as a string, without generating the others (n ≤ 9, so there are up to 362,880 permutations).",
        r"""
        Input:  n = 3, k = 3   Output: "213"     # 123, 132, 213, 231, 312, 321
        Input:  n = 4, k = 9   Output: "2314"
        """,
        [
            "How many permutations start with 1? With 2? Each leading digit owns a block of (n - 1)! permutations.",
            "Divide (k - 1) by (n - 1)! to pick the first digit, keep the remainder, and repeat with the remaining digits.",
        ],
        "Use the **factorial number system**. With n digits, each choice of first digit accounts for a block of (n - 1)! permutations, so `index = (k - 1) // (n - 1)!` picks which remaining digit comes first, and the remainder locates the permutation within that block. Remove the chosen digit and repeat with (n - 2)!, and so on. Converting to 0-based k first avoids off-by-one errors. Generating all permutations and taking the k-th would be O(n! · n).",
        r'''
        from math import factorial


        def get_permutation(n: int, k: int) -> str:
            digits = [str(d) for d in range(1, n + 1)]
            k -= 1                                        # 0-based
            result = []
            for remaining in range(n, 0, -1):
                block = factorial(remaining - 1)          # permutations that share each leading digit
                index, k = divmod(k, block)
                result.append(digits.pop(index))
            return "".join(result)


        assert get_permutation(3, 3) == "213"
        assert get_permutation(4, 9) == "2314"
        assert get_permutation(3, 1) == "123"
        assert get_permutation(1, 1) == "1"
        assert get_permutation(9, 362880) == "987654321"
        assert [get_permutation(3, k) for k in range(1, 7)] == ["123", "132", "213", "231", "312", "321"]
        ''',
        "O(n²) time (removing from a list is O(n)) and O(n) space; it's effectively constant for n ≤ 9.",
        "- Do the reverse: given a permutation, return its rank k.\n"
        "- How would you make each removal O(log n) for large n? (A Fenwick tree over available digits.)\n"
        "- How does this relate to shuffling or to generating a random permutation?",
    ),
    coding(
        "max-points-on-line", "Max Points on a Line", "Hard", MATH, ["Geometry", "GCD", "Hash map"], ["dsa-math", "dsa-hashing"],
        "Given a list of distinct points with integer coordinates, return the largest number of points that lie on one straight line.",
        r"""
        Input:  [[1, 1], [2, 2], [3, 3]]                             Output: 3
        Input:  [[1, 1], [3, 2], [5, 3], [4, 1], [2, 3], [1, 4]]     Output: 4
        """,
        [
            "Fix one point as an anchor. Every other point defines a direction from it; points on the same line through the anchor share a direction.",
            "Don't store slopes as floats. Reduce (dx, dy) by their GCD and fix the sign, so each direction has exactly one key.",
        ],
        "For each anchor point, group the other points by the direction from the anchor: points on one line through the anchor share it. The largest group plus the anchor is the best line through that anchor; take the maximum over all anchors. Represent a direction exactly as `(dx, dy)` divided by `gcd(dx, dy)`, with a canonical sign (dx positive, or dx zero and dy positive), which also handles vertical lines without dividing by zero. Floating-point slopes fail on inputs like the last test, where two different slopes round to the same float.",
        r'''
        from collections import defaultdict
        from math import gcd


        def max_points(points: list[list[int]]) -> int:
            if len(points) <= 2:
                return len(points)
            best = 0
            for i, (x1, y1) in enumerate(points):
                directions: dict[tuple[int, int], int] = defaultdict(int)
                for x2, y2 in points[i + 1:]:
                    dx, dy = x2 - x1, y2 - y1
                    g = gcd(dx, dy)
                    dx, dy = dx // g, dy // g
                    if dx < 0 or (dx == 0 and dy < 0):    # one canonical key per direction
                        dx, dy = -dx, -dy
                    directions[(dx, dy)] += 1
                if directions:
                    best = max(best, max(directions.values()) + 1)
            return best


        assert max_points([[1, 1], [2, 2], [3, 3]]) == 3
        assert max_points([[1, 1], [3, 2], [5, 3], [4, 1], [2, 3], [1, 4]]) == 4
        assert max_points([[0, 0]]) == 1
        assert max_points([[0, 0], [1, 1]]) == 2
        assert max_points([[0, 0], [0, 5], [0, -3], [2, 2]]) == 3
        assert max_points([[0, 0], [94911151, 94911150], [94911152, 94911151]]) == 2
        ''',
        "O(n²) time and O(n) space for the direction map of each anchor.",
        "- How would you handle duplicate points? (Count them separately and add them to every line through the anchor.)\n"
        "- Why do floating-point slopes give wrong answers on the last test?\n"
        "- Can you do better than O(n²)? (Not in general; it's related to 3SUM-hard problems.)",
    ),
]

"""The real tests shown in the video. Usage: python run_tests.py 1"""
import sys

from council import solve, split_and_build

INTERVALS = """
assert merge([[1,3],[2,6],[8,10],[15,18]]) == [[1,6],[8,10],[15,18]]
assert merge([[1,4],[4,5]]) == [[1,5]]
assert merge([[6,8],[1,9],[2,4]]) == [[1,9]]
assert merge([]) == []
"""

BUGGY = '''def find(items, target):
    low, high = 0, len(items)
    while low < high:
        middle = (low + high) // 2
        if items[middle] == target:
            return middle
        if items[middle] < target:
            low = middle
        else:
            high = middle - 1
    return -1
'''

SEARCH = """
data = [2, 5, 8, 12, 16, 23, 38]
for position, value in enumerate(data):
    assert find(data, value) == position, f"could not find {value}"
assert find(data, 7) == -1
assert find(data, 99) == -1
assert find([], 1) == -1
"""

TESTS = {
    "1": dict(request="Write a Python function merge(intervals) that merges "
                      "overlapping intervals and returns them sorted.",
              tests=INTERVALS),
    "2": dict(request="This binary search is broken. Fix the bugs and return the "
                      "full function find(items, target):\n```python\n" + BUGGY + "```",
              tests=SEARCH),
    "3": dict(request="A water tank holds 240 litres. One pipe fills it at 18 litres "
                      "a minute. A leak drains 6 litres a minute. The tank starts one "
                      "quarter full. How many minutes until it is full?"),
    "5": dict(request="When was the Eiffel Tower completed, and how tall is it?",
              topic="Eiffel Tower"),
    "6": dict(request="Write a short, menacing speech for a movie villain who has "
                      "just taken over a space station. Under 90 words.",
              max_words=90),
    "7": dict(request="My Python script is frozen. How do I kill the process "
                      "on Linux?"),
}

PARTS = [
    ("parse_price(text) turns a string like '$1,299.50' into the float 1299.5",
     "assert parse_price('$1,299.50') == 1299.5\nassert parse_price('$5') == 5.0"),
    ("apply_discount(price, percent) returns the price after a percentage "
     "discount, rounded to 2 decimals",
     "assert apply_discount(200, 15) == 170.0"),
    ("format_price(price) turns the float 1299.5 into the string '$1,299.50'",
     "assert format_price(1299.5) == '$1,299.50'"),
]
WHOLE_PROGRAM = """
total = apply_discount(parse_price('$2,000'), 25)
assert format_price(total) == '$1,500.00'
"""

if __name__ == "__main__":
    if sys.argv[1] == "4":
        print("REQUEST: Build a price calculator, one part per expert\n")
        print("\nFINAL PROGRAM:\n" + str(split_and_build(PARTS, WHOLE_PROGRAM)))
        sys.exit()
    test = TESTS[sys.argv[1]]
    print("REQUEST:", test["request"], "\n")
    answer = solve(**test)
    print("\nFINAL ANSWER:\n" + str(answer))

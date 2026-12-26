"""Step 6: test the generator. Which of our checks do its tests pass?"""
import sys
from pathlib import Path

from generate import generate

RUNS = 3
# Each check has a name, words for the steps, and words for the result.
# "a|b" means a or b. Both must be in the SAME test case. Small letters only.
# These are for descriptions/coupon.txt. Write your own for your feature.
CHECKS = [
    ("guest", "guest", "sign in to use a coupon"),
    ("just below Rs 500", "rs 499", "add items worth rs 500"),
    ("exactly Rs 500", "rs 500 |exactly", "applied|accept|work|discount"),
    ("second coupon", "second|another|different", "replac|remov"),
    ("biggest discount", "save10|rs ", "rs 200"),
    ("expired", "11:59|12:00|expired|after", "this coupon has expired"),
    ("small letters", "lower|small|insensit|capital",
     "accept|applie|valid|same"),
    ("5 wrong codes", "5 wrong|five|5th|fifth|5 times|after 5",
     "15 min|lock"),
    ("delivery charge", "delivery|rs 9", "rs 40|free"),
    ("delivery not counted", "delivery", "add items worth rs 500"),
]


def has(words, text):
    return any(word in text.lower() for word in words.split("|"))


def passed(cases):
    names = []
    for name, steps, result in CHECKS:
        for case in cases:
            todo = f"{case['title']} {case['steps']}"
            if has(steps, todo) and has(result, case["expected"]):
                names.append(name)
                break
    return names


def main():
    description = Path(sys.argv[1]).read_text(encoding="utf-8-sig")
    use_rules = "--no-rules" not in sys.argv
    for seed in range(1, RUNS + 1):
        cases = generate(description, use_rules, seed)["test_cases"]
        good = passed(cases)
        missed = [name for name, _, _ in CHECKS if name not in good]
        print(f"Run {seed}: {len(cases)} tests, {len(good)} of {len(CHECKS)}")
        print(f"   Missed: {', '.join(missed) or 'nothing'}")


if __name__ == "__main__":
    main()

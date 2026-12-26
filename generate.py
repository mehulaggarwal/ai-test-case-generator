"""Step 5: give the rules and the description to the model, save a CSV."""
import csv
import json
import sys
from pathlib import Path

import ollama

from search_rules import find_rules

# Laptop with 8 GB of memory? Change this to "bonsai-2:4b".
MODEL = "qwen3.5:4b"
PROMPT = Path("prompt.txt").read_text(encoding="utf-8")

TEXT = {"type": "string"}
COLUMNS = ["title", "steps", "expected", "source"]
ANSWER_SHAPE = {
    "type": "object",
    "properties": {
        "test_cases": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {column: TEXT for column in COLUMNS},
                "required": COLUMNS,
            },
        },
        "questions": {"type": "array", "items": TEXT},
    },
    "required": ["test_cases", "questions"],
}


def ask_model(prompt, at_least=1, seed=1):
    # A small model sometimes repeats itself and never stops, or it stops
    # after one test. Then we try again with another seed.
    for attempt in range(5):
        reply = ollama.chat(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            format=ANSWER_SHAPE,
            think=False,
            options={
                "temperature": 0.2,
                "num_ctx": 8192,
                "num_predict": 4000,
                "seed": seed + attempt * 100,
            },
        )
        if reply.done_reason == "length":
            print("The answer was too long. Trying again...")
            continue
        answer = json.loads(reply.message.content)
        if len(answer["test_cases"]) >= at_least:
            return answer
        print("There were too few tests. Trying again...")
    raise SystemExit("It did not work 5 times. Describe a smaller feature.")


def make_prompt(description, rules):
    prompt = PROMPT.replace("{description}", description)
    return prompt.replace("{rules}", "\n\n".join(rules) or "(none)")


def get_rules(description):
    rules = [text for _, text in find_rules(description)]
    if not rules:
        raise SystemExit("No rules found. Run search_rules.py to see why.")
    return rules


def generate(description, use_rules=True, seed=1):
    rules = get_rules(description) if use_rules else []
    # We want at least one test for every rule.
    answer = ask_model(make_prompt(description, rules), len(rules), seed)

    # The model writes "source" itself, so check that the rule is real.
    # It may leave out the page name, so we look only for the last heading.
    names = [text.splitlines()[0].split(" > ")[-1] for text in rules]
    for case in answer["test_cases"]:
        if not any(name in case["source"] for name in names):
            case["source"] = "CHECK THIS: " + case["source"]
    return answer


def main():
    description = Path(sys.argv[1]).read_text(encoding="utf-8-sig")
    if "--prompt-only" in sys.argv:  # for people who use an AI chat
        text = make_prompt(description, get_rules(description))
        text += "\nAnswer as a table: title, steps, expected, source.\n"
        Path("full_prompt.txt").write_text(text, encoding="utf-8")
        print("Copy everything in full_prompt.txt into your AI chat.")
        return
    answer = generate(description, use_rules="--no-rules" not in sys.argv)

    # utf-8-sig helps Excel show signs like the rupee sign correctly.
    with open("test_cases.csv", "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(answer["test_cases"])

    for number, case in enumerate(answer["test_cases"], start=1):
        print(f"{number}. {case['title']}")
        print(f"   Expected: {case['expected']}")
        print(f"   Source:   {case['source']}")
    print("\nQuestions to ask your team:")
    for question in answer["questions"]:
        print(f"- {question}")


if __name__ == "__main__":
    main()

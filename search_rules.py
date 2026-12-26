"""Step 3: find the rules that belong to your description."""
import sys
from pathlib import Path

import chromadb

PER_SEARCH = 3  # how many rules to take for each line
TOO_FAR = 0.6  # a rule at this distance or more is dropped


def files_to_skip(description):
    """'Leave out: payment, returns' becomes payment.md and returns.md."""
    for line in description.splitlines():
        if line.lower().startswith("leave out:"):
            names = line.split(":", 1)[1].strip(" .").lower().split(",")
            names = [n.strip() for n in names if n.strip() not in ("", "none")]
            files = [n.removesuffix(".md") + ".md" for n in names]
            for file in files:
                if not Path("docs", file).exists():
                    raise SystemExit(f"Leave out: there is no docs/{file}")
            return files
    return []


def make_searches(description):
    """Every line is one search. The feature's name goes in front of it."""
    searches, feature = [], ""
    for line in description.splitlines():
        line = line.strip("- ")
        if not line or line.endswith(":"):
            continue
        if line.lower().startswith("leave out:"):
            continue
        text = line.split(": ", 1)[-1]
        if not feature:
            feature = text
            searches.append(feature)
        else:
            searches.append(f"{feature}: {text}")
    if not searches:
        raise SystemExit("The description is empty.")
    return searches


def find_rules(description):
    """Search for every line. Return (distance, rule), closest first."""
    client = chromadb.PersistentClient(path="chroma_db")
    rules = client.get_collection("rules")
    skip = files_to_skip(description)
    found = rules.query(
        query_texts=make_searches(description),
        n_results=PER_SEARCH,
        where={"file": {"$nin": skip}} if skip else None,
    )
    closest = {}
    for texts, distances in zip(found["documents"], found["distances"]):
        for text, distance in zip(texts, distances):
            if distance < closest.get(text, TOO_FAR):
                closest[text] = distance
    return sorted((distance, text) for text, distance in closest.items())


if __name__ == "__main__":
    # Give it a question in quotes, or a description file.
    question = sys.argv[1]
    if question.endswith(".txt"):
        question = Path(question).read_text(encoding="utf-8-sig")
    rules = find_rules(question)
    if not rules:
        print("No rule is close enough. Use the words of your documents.")
    for distance, text in rules:
        print(f"{distance:.2f}  {text.splitlines()[0]}")

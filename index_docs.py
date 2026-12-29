"""Step 1: read the product rules and store them in ChromaDB."""
import re
import textwrap
from pathlib import Path

import chromadb
from chromadb.utils.embedding_functions import OllamaEmbeddingFunction

MAX_CHARS = 450  # the embedding model reads only about 256 tokens


def cut(lines):
    """Cut long text into parts. Each part of a table gets its header."""
    part, header = [], []
    for line in lines:
        in_table = line.startswith("|")
        if not in_table:
            header = []
        elif len(header) < 2:
            header.append(line)
        for piece in textwrap.wrap(line, MAX_CHARS):
            if part and len("\n".join(part + [piece])) > MAX_CHARS:
                yield "\n".join(part)
                part = header[:] if in_table and line not in header else []
            part.append(piece)
    if part:
        yield "\n".join(part)


def split_by_heading(file):
    """Return a list of (name, text), like ("Coupons > Expiry", "...")."""
    page = file.stem.replace("-", " ").replace("_", " ").capitalize()
    headings = {}  # level -> text, so we know which heading we are under
    sections = [(page, [])]
    in_code = False
    for line in file.read_text(encoding="utf-8-sig").splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code  # a # inside a code sample is no heading
        found = re.match(r"(#{1,6})\s+(\S.*)", line)
        if found and not in_code:
            level = len(found[1])
            headings = {n: h for n, h in headings.items() if n < level}
            headings[level] = found[2].strip("#* ")
            names = [h for h in headings.values() if h.lower() != page.lower()]
            sections.append((" > ".join([page, *names]), []))
        elif line.strip():
            sections[-1][1].append(line.strip())
    if len(sections) == 1:
        print(f"{file.name}: no headings found, add ## lines")
    return [(name, text) for name, lines in sections for text in cut(lines)]


def main():
    # Read every file first. If one is broken, the old index stays as it is.
    paths = sorted(Path("docs").glob("*.md"))
    files = {path.name: split_by_heading(path) for path in paths}

    # all-minilm turns a text into 384 numbers. Ollama runs it for us.
    embed = OllamaEmbeddingFunction(model_name="all-minilm")
    embed(["test"])  # if this fails, the old index stays too

    client = chromadb.PersistentClient(path="chroma_db")
    if "rules" in [c.name for c in client.list_collections()]:
        client.delete_collection("rules")  # so deleted rules do not stay
    rules = client.create_collection(
        "rules",
        embedding_function=embed,
        configuration={"hnsw": {"space": "cosine"}},
    )
    for file_name, chunks in files.items():
        for number, (name, text) in enumerate(chunks, start=1):
            rules.add(
                ids=[f"{file_name} {number}"],
                documents=[f"{name}\n{text}"],
                metadatas=[{"file": file_name}],
            )
        print(f"{file_name}: {len(chunks)} chunks")
    print(f"Stored {rules.count()} chunks")


if __name__ == "__main__":
    main()

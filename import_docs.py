"""Before step 1: turn the files in inbox/ into .md files in docs/."""
import email
import unicodedata
from email import policy
from pathlib import Path

import mammoth
from bs4 import BeautifulSoup
from markdownify import markdownify
from pypdf import PdfReader

TYPES = [".docx", ".doc", ".html", ".pdf", ".md"]


def html_to_markdown(html):
    page = BeautifulSoup(html, "html.parser")
    for tag in page(["script", "style"]):
        tag.decompose()  # code of the page, not text for people
    text = str(page.body or page)
    return markdownify(text, heading_style="ATX", strip=["img"])


def read_confluence_doc(file):
    """Confluence's "Export to Word" is a web page packed like an email."""
    data = file.read_bytes()
    message = email.message_from_bytes(data, policy=policy.default)
    page = message.get_body(preferencelist=("html",))
    if page is None:
        raise ValueError("open it in Word and save it as .docx")
    return html_to_markdown(page.get_content())


def read_file(file):
    """Return the text of one file, with # in front of its headings."""
    kind = file.suffix.lower()
    if kind == ".doc":
        return read_confluence_doc(file)
    if kind == ".docx":
        with file.open("rb") as word_file:
            return html_to_markdown(mammoth.convert_to_html(word_file).value)
    if kind == ".html":
        return html_to_markdown(file.read_bytes())
    if kind == ".pdf":
        pages = PdfReader(file).pages
        return "\n\n".join(page.extract_text() for page in pages)
    return file.read_text(encoding="utf-8-sig")


def import_file(file):
    new_file = Path("docs", file.stem.lower().replace(" ", "-") + ".md")
    if file.suffix.lower() not in TYPES:
        return f"skipped, use {' '.join(TYPES)}"
    if new_file.exists():
        return f"skipped, {new_file} is already there"

    # Some PDFs store "fi" as one sign. This turns it back into letters.
    text = unicodedata.normalize("NFKC", read_file(file)).strip() + "\n"
    new_file.write_text(text, encoding="utf-8")

    headings = sum(line.startswith("#") for line in text.splitlines())
    if headings == 0:
        return f"{new_file}, no headings found, add ## lines"
    return f"{new_file}, {headings} headings"


def main():
    Path("docs").mkdir(exist_ok=True)
    for file in sorted(Path("inbox").iterdir()):
        if file.name.startswith((".", "~")):
            continue  # hidden files, and files that are open in Word
        try:
            print(f"{file.name}: {import_file(file)}")
        except Exception as error:  # one broken file must not stop the rest
            print(f"{file.name}: could not read it ({error})")


if __name__ == "__main__":
    main()

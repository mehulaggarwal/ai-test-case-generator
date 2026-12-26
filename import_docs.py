"""Before step 1: turn the files in inbox/ into .md files in docs/."""
import email
import io
import unicodedata
from email import policy
from pathlib import Path

from markitdown import MarkItDown

TYPES = [".docx", ".doc", ".html", ".pdf", ".md"]


def read_confluence_doc(file):
    """Confluence's "Export to Word" is a web page packed like an email."""
    data = file.read_bytes()
    message = email.message_from_bytes(data, policy=policy.default)
    page = message.get_body(preferencelist=("html",))
    if page is None:
        raise ValueError("open it in Word and save it as .docx")
    html = io.BytesIO(page.get_content().encode("utf-8"))
    return MarkItDown().convert_stream(html, file_extension=".html")


def import_file(file):
    new_file = Path("docs", file.stem.lower().replace(" ", "-") + ".md")
    if file.suffix.lower() not in TYPES:
        return f"skipped, use {' '.join(TYPES)}"
    if new_file.exists():
        return f"skipped, {new_file} is already there"

    if file.suffix.lower() == ".doc":
        text = read_confluence_doc(file).text_content
    else:
        text = MarkItDown().convert(file).text_content
    # Some PDFs store "fi" as one sign. This turns it back into letters.
    text = unicodedata.normalize("NFKC", text)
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

# AI test case generator

A small Python project that writes test cases from your own product rules.
The article that explains it, step by step:
https://tools.codekru.com/blog/build-ai-test-case-generator

The video that builds it from an empty folder (34 minutes):
https://youtu.be/nu83LX67VH8

## Set up

You need Python 3.12 or newer (https://www.python.org/downloads/) and
Ollama (https://ollama.com/download). Tested with Python 3.12 and 3.15.

Get the project: click the green Code button on GitHub, then Download ZIP,
and unzip it. Or, if you use git:

    git clone https://github.com/mehulaggarwal/ai-test-case-generator.git

Open a terminal in the project folder and run:

    python3 -m venv .venv
    source .venv/bin/activate

On Windows, these two lines are different:

    py -m venv .venv
    .venv\Scripts\activate

Then, on every computer. With 8 GB of memory or less, leave out the last line:

    pip install -r requirements.txt
    pip install --no-deps chromadb==1.5.9
    ollama pull all-minilm
    ollama pull qwen3.5:4b

all-minilm is a tiny model that finds the rules. qwen3.5:4b writes the tests.

Why --no-deps? ChromaDB also asks for onnxruntime, which may not support a new
Python for some months. We do not need it, because Ollama runs all-minilm.
The other packages that this project needs are in requirements.txt.

Laptop with 8 GB of memory? Use a smaller model. It needs a new version of
Ollama, so update Ollama first:

    ollama pull bonsai-2:4b

Then change the MODEL line in generate.py to this:

    MODEL = "bonsai-2:4b"

Bonsai often does not name the rule it used, and then you see CHECK THIS.
To fix it, open prompt.txt and find the line that starts with `- In "steps"`.
Put these three lines in its place. Do this only for Bonsai:

    - In "title", say what you test, like "6 photos are refused".
    - In "steps", write real values, like "Upload 6 photos".
    - In "source", copy the full name of the rule, like "Photos > Upload limit".

## Run

    python index_docs.py                           store the rules in docs/
    python search_rules.py descriptions/coupon.txt see which rules are found
    python generate.py descriptions/coupon.txt     write test_cases.csv
    python check_tests.py descriptions/coupon.txt  test the generator

The model needs about 4 GB of free memory, and bonsai-2:4b a little over
2 GB. If your laptop cannot run them, download only all-minilm. This writes
the prompt to full_prompt.txt, and you paste it into an AI chat:

    python generate.py descriptions/coupon.txt --prompt-only

## Without Ollama

If you may not install Ollama, ChromaDB can run the small model itself. Then
you need Python 3.14, because onnxruntime does not install on 3.15 yet
(December 2026). On a Mac with an Intel chip, use Python 3.12.

1. Make the .venv with that version: `python3.14 -m venv .venv`, or on Windows
   `py -3.14 -m venv .venv`.
2. Leave out both "ollama pull" lines. In place of the line with --no-deps,
   run `pip install chromadb==1.5.9 "tokenizers<1"`.
3. In index_docs.py, find the line that starts with `embed =`. Replace it with
   this one, and keep the four spaces in front:

       embed = chromadb.utils.embedding_functions.DefaultEmbeddingFunction()

4. Use generate.py with --prompt-only, as above.

## You used this project before 29 December 2026?

Download the project again into a new folder and follow the steps above. Copy
your own files from docs/ and descriptions/, then run python index_docs.py.

## Use your own documents

1. Delete the sample files in docs/, inbox/ and descriptions/.
2. Put .docx, .pdf, .html, .md or Confluence .doc files in inbox/.
3. Run python import_docs.py. It writes .md files to docs/.
4. Clean the new files: delete menus and footers, add missing ## headings.
5. Run python index_docs.py. Do this after every change in docs/.
6. Describe your feature in a new .txt file in descriptions/, and use that
   file name in the commands above.
7. Replace the checks in check_tests.py with your own.

import_docs.py never changes a file that is already in docs/. To import a
page again, delete its .md file first.

## Files

    docs/            your rules, one .md file for each page
    inbox/           files to import
    descriptions/    one .txt file for each feature
    prompt.txt       what we tell the model

## Licence

MIT. You can use, change and share this project. Keep the LICENSE file with it.

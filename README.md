# AI test case generator

A small Python project that writes test cases from your own product rules.
The article that explains it, step by step:
https://tools.codekru.com/blog/build-ai-test-case-generator

## Set up

You need Python 3.12 and Ollama (https://ollama.com/download).

Get the project: click the green Code button on GitHub, then Download ZIP,
and unzip it. Or, if you use git:

    git clone https://github.com/mehulaggarwal/ai-test-case-generator.git

Open a terminal in the project folder and run:

    python3.12 -m venv .venv           (Windows: py -3.12 -m venv .venv)
    source .venv/bin/activate          (Windows: .venv\Scripts\activate)
    pip install -r requirements.txt
    ollama pull qwen3.5:4b

Laptop with 8 GB of memory? Use a smaller model. Run this line instead of
the last one, and write MODEL = "bonsai-2:4b" in generate.py:

    ollama pull bonsai-2:4b

Bonsai often does not name the rule it used, and then you see CHECK THIS.
To fix it, open prompt.txt and replace the line that starts with
- In "steps" with these three lines. Do this only for Bonsai:

    - In "title", say what you test, like "6 photos are refused".
    - In "steps", write real values, like "Upload 6 photos".
    - In "source", copy the full name of the rule, like "Photos > Upload limit".

## Run

    python index_docs.py                           store the rules in docs/
    python search_rules.py descriptions/coupon.txt see which rules are found
    python generate.py descriptions/coupon.txt     write test_cases.csv
    python check_tests.py descriptions/coupon.txt  test the generator

The model needs about 4 GB of free memory, and bonsai-2:4b a little over
2 GB. If your laptop cannot run them, you do not need Ollama. This writes the
prompt to full_prompt.txt, and you paste it into an AI chat:

    python generate.py descriptions/coupon.txt --prompt-only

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

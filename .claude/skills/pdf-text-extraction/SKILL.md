---
name: pdf-text-extraction
description: Extract readable text from local PDF files for paper reading, note-taking, citation lookup, or codebase analysis. Use when Codex needs to parse a PDF in an offline/local workspace, especially before summarizing a paper, locating terminology, quoting short passages, or searching PDF contents; prefer Python PDF libraries and pip installation first, then fall back to local system PDF extractors.
---

# PDF Text Extraction

## Overview

Extract PDF text with a pragmatic local-first workflow. Prefer the machine's Python environment and install missing libraries with `pip` when network and permissions allow; if installation is unavailable, use the bundled script's local fallbacks.

## Workflow

1. Confirm the PDF path exists and is local.
2. Check for Python PDF libraries in this order: `pypdf`, `PyPDF2`, `pdfplumber`, `fitz`.
3. If no suitable library exists, try installing a lightweight parser:

```bash
python3 -m pip install --user pypdf
```

4. If `pip` fails because the environment is offline or restricted, use the bundled extractor. On macOS it can call the system PDFKit framework through `osascript` without requiring Python packages.
5. Save extracted text to `/tmp` or another scratch path when the user did not ask to create a note.
6. Use `rg` over the extracted text to locate terms and sections before answering detailed paper questions.

## Quick Start

```bash
python3 .claude/skills/pdf-text-extraction/scripts/extract_pdf_text.py Papers/example.pdf -o /tmp/example.txt
rg -n "Experience Memory|Asset Memory|Tool" /tmp/example.txt
```

The script prints which backend it used. Treat extraction layout as approximate: headers, footers, columns, equations, and figure captions may be interleaved, so verify important claims against nearby context.

## Script

Use `scripts/extract_pdf_text.py` for repeatable extraction. It supports:

- `pypdf` or `PyPDF2` when installed.
- macOS PDFKit through JavaScript for Automation when Python packages are unavailable.
- A final minimal `strings` fallback for rough triage.

When the user explicitly permits package installation and the script reports missing Python libraries, run `python3 -m pip install --user pypdf` and retry.

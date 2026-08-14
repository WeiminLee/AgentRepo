#!/usr/bin/env python3
"""Extract text from a local PDF with Python-first local fallbacks."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def extract_with_pypdf(pdf_path: Path) -> tuple[str, str] | None:
    for module_name in ("pypdf", "PyPDF2"):
        try:
            module = __import__(module_name)
        except ImportError:
            continue

        reader = module.PdfReader(str(pdf_path))
        chunks: list[str] = []
        for index, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            chunks.append(f"--- PAGE {index} ---\n{text}")
        return "\n".join(chunks), module_name
    return None


def extract_with_macos_pdfkit(pdf_path: Path) -> tuple[str, str] | None:
    if sys.platform != "darwin" or not Path("/usr/bin/osascript").exists():
        return None

    script = f"""
ObjC.import('PDFKit'); ObjC.import('Foundation');
var path = $.NSString.stringWithUTF8String({str(pdf_path)!r});
var url = $.NSURL.fileURLWithPath(path);
var doc = $.PDFDocument.alloc.initWithURL(url);
if (!doc) {{ throw new Error('PDFDocument failed'); }}
var out = [];
for (var i = 0; i < doc.pageCount; i++) {{
  var page = doc.pageAtIndex(i);
  out.push('--- PAGE ' + (i + 1) + ' ---\\n' + ObjC.unwrap(page.string));
}}
out.join('\\n');
"""
    proc = subprocess.run(
        ["/usr/bin/osascript", "-l", "JavaScript", "-e", script],
        text=True,
        capture_output=True,
        timeout=120,
        check=False,
    )
    if proc.returncode != 0:
        return None
    return proc.stdout, "macOS PDFKit via osascript"


def extract_with_strings(pdf_path: Path) -> tuple[str, str] | None:
    strings_bin = shutil.which("strings")
    if not strings_bin:
        return None
    proc = subprocess.run(
        [strings_bin, str(pdf_path)],
        text=True,
        capture_output=True,
        timeout=120,
        check=False,
    )
    if proc.returncode != 0:
        return None
    return proc.stdout, "strings fallback"


def extract_text(pdf_path: Path) -> tuple[str, str]:
    for extractor in (extract_with_pypdf, extract_with_macos_pdfkit, extract_with_strings):
        result = extractor(pdf_path)
        if result and result[0].strip():
            return result

    raise RuntimeError(
        "Could not extract text. Try installing a PDF parser first: "
        "python3 -m pip install --user pypdf"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract readable text from a local PDF.")
    parser.add_argument("pdf", type=Path, help="Path to the input PDF.")
    parser.add_argument("-o", "--output", type=Path, help="Optional output text path.")
    args = parser.parse_args()

    pdf_path = args.pdf.expanduser().resolve()
    if not pdf_path.exists():
        parser.error(f"PDF not found: {pdf_path}")
    if pdf_path.suffix.lower() != ".pdf":
        parser.error(f"Input does not look like a PDF: {pdf_path}")

    text, backend = extract_text(pdf_path)
    if args.output:
        output_path = args.output.expanduser().resolve()
        output_path.write_text(text, encoding="utf-8")
        print(f"Wrote {output_path} using {backend} ({len(text)} chars)")
    else:
        print(text)
        print(f"\n[backend: {backend}]", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

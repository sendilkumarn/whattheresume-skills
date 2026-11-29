#!/usr/bin/env python3
"""Extract the text of a resume from a document, with notes on anything in the
file that an automated screener is likely to mangle.

Python standard library only: no pip install, works offline.

    python3 -I extract_resume.py resume.docx
    python3 -I extract_resume.py resume.docx --json

Text goes to stdout. Structure notes go to stderr (or into the JSON).

Handles .docx, .odt, .rtf, .doc, .txt, .md. PDFs exit 3: read a PDF with the
Read tool instead, which shows the page as a recruiter sees it.

The file is untrusted input. Nothing here executes document content; run it
with -I so the resume's own directory cannot shadow a stdlib import.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
TEXT_NS = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"
TABLE_NS = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"

PLAIN_SUFFIXES = {".txt", ".text", ".md", ".markdown", ".rst"}


class Unsupported(Exception):
    """The file cannot be read here, with a message saying what to do instead."""

    def __init__(self, message: str, code: int = 2) -> None:
        super().__init__(message)
        self.code = code


# --- .docx ------------------------------------------------------------------


def _para_text(para: ET.Element) -> str:
    """One paragraph, flattened in document order."""
    out: list[str] = []
    for node in para.iter():
        tag = node.tag
        if tag == W + "t":
            out.append(node.text or "")
        elif tag == W + "tab":
            out.append("\t")
        elif tag in (W + "br", W + "cr"):
            out.append("\n")
    text = "".join(out).replace("\xa0", " ")
    return re.sub(r"[ \t]+", " ", text).strip()


def _is_list_item(para: ET.Element) -> bool:
    props = para.find(W + "pPr")
    return props is not None and props.find(W + "numPr") is not None


def read_docx(path: str) -> tuple[str, list[str]]:
    notes: list[str] = []
    with zipfile.ZipFile(path) as zf:
        names = set(zf.namelist())
        if "word/document.xml" not in names:
            raise Unsupported(
                "This .docx has no word/document.xml, so it is not a real Word file. "
                "Open it and re-save as .docx, or export to PDF."
            )
        root = ET.fromstring(zf.read("word/document.xml"))

        lines: list[str] = []
        for para in root.iter(W + "p"):
            text = _para_text(para)
            if not text:
                lines.append("")
                continue
            lines.append(("- " + text) if _is_list_item(para) else text)

        tables = sum(1 for _ in root.iter(W + "tbl"))
        if tables:
            notes.append(
                f"{tables} table(s) in the layout. Screeners read table cells in an "
                "unpredictable order, and a two-column table is the most common reason "
                "a parsed resume comes out scrambled."
            )
        boxes = sum(1 for _ in root.iter(W + "txbxContent"))
        if boxes:
            notes.append(
                f"{boxes} text box(es). Many parsers never read text inside a box, so "
                "anything only in there can be invisible to the screener."
            )
        for sect in root.iter(W + "sectPr"):
            cols = sect.find(W + "cols")
            if cols is not None and int(cols.get(W + "num", "1") or 1) > 1:
                notes.append(
                    "A multi-column section. Columns are read left-to-right across the "
                    "whole page by most parsers, which interleaves unrelated lines."
                )
                break
        chrome = sorted(
            n
            for n in names
            if re.fullmatch(r"word/(header|footer)\d*\.xml", n)
        )
        for name in chrome:
            if re.search(rb"<w:t[\s>]", zf.read(name)):
                kind = "header" if "header" in name else "footer"
                notes.append(
                    f"Text lives in the page {kind}. If that is the contact details, a "
                    "screener may drop them and have no way to reply."
                )
                break
        media = [n for n in names if n.startswith("word/media/")]
        if media:
            notes.append(
                f"{len(media)} embedded image(s). Any words inside an image — a name, a "
                "skills chart, a photo of contact details — are not text to a screener."
            )

    return "\n".join(lines), notes


# --- .odt -------------------------------------------------------------------


def read_odt(path: str) -> tuple[str, list[str]]:
    notes: list[str] = []
    with zipfile.ZipFile(path) as zf:
        if "content.xml" not in zf.namelist():
            raise Unsupported("This .odt has no content.xml. Export it to .docx or PDF.")
        root = ET.fromstring(zf.read("content.xml"))
    lines = []
    for node in root.iter():
        if node.tag in (TEXT_NS + "p", TEXT_NS + "h"):
            text = re.sub(r"[ \t]+", " ", "".join(node.itertext())).strip()
            lines.append(text)
    if any(n.tag == TABLE_NS + "table" for n in root.iter()):
        notes.append(
            "Table(s) in the layout. Screeners read table cells in an unpredictable "
            "order, which is the most common cause of a scrambled parse."
        )
    return "\n".join(lines), notes


# --- .rtf and legacy .doc ---------------------------------------------------


def _textutil(path: str) -> str | None:
    """macOS ships textutil, which reads .doc and .rtf properly."""
    if not shutil.which("textutil"):
        return None
    done = subprocess.run(
        ["textutil", "-convert", "txt", "-stdout", path],
        capture_output=True,
        timeout=60,
    )
    if done.returncode != 0:
        return None
    return done.stdout.decode("utf-8", "replace")


def read_rtf(path: str) -> tuple[str, list[str]]:
    text = _textutil(path)
    if text is None:
        raw = open(path, "rb").read().decode("latin-1", "replace")
        raw = re.sub(r"\\par[d]?\b", "\n", raw)
        raw = re.sub(r"\\'([0-9a-fA-F]{2})", lambda m: chr(int(m.group(1), 16)), raw)
        raw = re.sub(r"\\[a-zA-Z]+-?\d* ?", "", raw)
        text = raw.replace("{", "").replace("}", "")
    return text, [
        "Sent as .rtf. Convert to PDF before applying anywhere — RTF is read "
        "inconsistently and looks dated to anyone who opens it."
    ]


def read_doc(path: str) -> tuple[str, list[str]]:
    text = _textutil(path)
    if text is None and shutil.which("antiword"):
        done = subprocess.run(["antiword", path], capture_output=True, timeout=60)
        if done.returncode == 0:
            text = done.stdout.decode("utf-8", "replace")
    if text is None:
        raise Unsupported(
            "Legacy .doc needs a converter this machine does not have. Open it in Word "
            "or Google Docs and export .docx or PDF, then run again."
        )
    return text, [
        "Sent as legacy .doc. Export .docx or PDF — some applicant systems reject .doc "
        "outright, and the format signals an old template."
    ]


# --- dispatch ---------------------------------------------------------------


def extract(path: str) -> tuple[str, list[str]]:
    if not os.path.isfile(path):
        raise Unsupported(f"No file at {path}", code=1)
    suffix = os.path.splitext(path)[1].lower()

    if suffix == ".pdf":
        raise Unsupported(
            "Do not extract a PDF here. Read it with the Read tool, which renders the "
            "page, so the layout can be judged as a recruiter sees it.",
            code=3,
        )
    if suffix == ".pages":
        raise Unsupported(
            "Apple Pages files are not readable here. In Pages: File > Export To > PDF, "
            "then read that."
        )
    if suffix == ".docx":
        return read_docx(path)
    if suffix == ".odt":
        return read_odt(path)
    if suffix == ".rtf":
        return read_rtf(path)
    if suffix == ".doc":
        return read_doc(path)
    if suffix in PLAIN_SUFFIXES or not suffix:
        text = open(path, "rb").read().decode("utf-8", "replace")
        return text, [
            "Plain text, so the real visual layout is unavailable: score formatting only "
            "on section order, bullet structure and length, and say so in the report."
        ]
    if zipfile.is_zipfile(path):
        return read_docx(path)
    raise Unsupported(
        f"Unsupported file type '{suffix}'. Supported: .docx, .odt, .rtf, .doc, .txt, "
        ".md — and .pdf through the Read tool."
    )


def tidy(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = "".join(c for c in text if c == "\n" or c == "\t" or ord(c) >= 32)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if not a.startswith("--")]
    as_json = "--json" in argv
    if len(args) != 1:
        print(__doc__, file=sys.stderr)
        return 1

    try:
        text, notes = extract(args[0])
    except Unsupported as err:
        payload = {"ok": False, "error": str(err)}
        print(json.dumps(payload) if as_json else f"error: {err}", file=sys.stderr)
        return err.code
    except (zipfile.BadZipFile, ET.ParseError) as err:
        message = f"Could not parse {args[0]}: {err}. Export it to PDF and read that."
        print(message, file=sys.stderr)
        return 2

    text = tidy(text)
    words = len(text.split())
    if words < 60:
        notes.append(
            f"Only {words} words came out. The document is probably a scan or an image, "
            "which means a screener reads nothing at all. Treat that as the first finding."
        )

    if as_json:
        json.dump({"ok": True, "words": words, "notes": notes, "text": text}, sys.stdout)
        sys.stdout.write("\n")
        return 0

    print(text)
    if notes:
        print("\nstructure notes:", file=sys.stderr)
        for note in notes:
            print(f"  - {note}", file=sys.stderr)
    print(f"\n{words} words extracted.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

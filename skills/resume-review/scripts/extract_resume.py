#!/usr/bin/env python3
"""Extract resume text, report-ready structure notes and reviewer hints.

Python standard library only: no pip install, works offline.

    python3 -I extract_resume.py resume.docx
    python3 -I extract_resume.py resume.docx --json

Text goes to stdout; labelled notes and hints go to stderr. With --json,
stdout always contains a JSON object, including on errors.

Exit codes: 0 = extracted (possibly empty; check words and notes);
1 = file, decoding, converter or malformed-document error;
2 = usage, unsupported format or document safety limit;
3 = PDF: read the rendered page with the host's Read tool instead.

Handles .docx, .odt, .rtf, .doc, .txt, .md and extensionless text or ZIP files.
The file is untrusted input. Nothing here executes document content; run it
with -I so the resume's own directory cannot shadow a stdlib import.
"""

from __future__ import annotations

import argparse
import codecs
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
import zlib
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
TEXT_NS = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"
TABLE_NS = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
PLAIN_SUFFIXES = {".txt", ".text", ".md", ".markdown", ".rst"}
MAX_XML_BYTES = 25 * 1024 * 1024
Result = tuple[str, list[str], list[str]]


class Unsupported(Exception):
    """The file cannot be read here, with a message saying what to do instead."""

    def __init__(self, message: str, code: int = 2) -> None:
        super().__init__(message)
        self.code = code


def decode_text(data: bytes) -> str:
    # Check UTF-32 before UTF-16, whose BOM is a prefix of UTF-32 LE's.
    for bom, encoding in ((codecs.BOM_UTF32_LE, "utf-32"),
                          (codecs.BOM_UTF32_BE, "utf-32"),
                          (codecs.BOM_UTF16_LE, "utf-16"),
                          (codecs.BOM_UTF16_BE, "utf-16"),
                          (codecs.BOM_UTF8, "utf-8-sig")):
        if data.startswith(bom):
            return data.decode(encoding, "replace")
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("cp1252", "replace")


def read_xml(zf: zipfile.ZipFile, name: str) -> ET.Element:
    info = zf.getinfo(name)
    if info.file_size > MAX_XML_BYTES:
        raise Unsupported(f"{name} exceeds the 25 MB XML limit. Export to PDF.")
    with zf.open(info) as stream:
        data = stream.read(MAX_XML_BYTES + 1)
    if len(data) > MAX_XML_BYTES:
        raise Unsupported(f"{name} exceeds the 25 MB XML limit. Export to PDF.")
    # Removing NULs also recognises the declaration in UTF-16/32 XML.
    if re.search(rb"<!\s*(DOCTYPE|ENTITY)\b", data.replace(b"\x00", b""), re.I):
        raise Unsupported(f"{name} declares a DTD or entity. Export to PDF.")
    return ET.fromstring(data)


# --- .docx ------------------------------------------------------------------


def choose_alternates(root: ET.Element) -> None:
    """Word stores the same text box in Choice and Fallback; keep one copy."""
    for child in list(root):
        if child.tag == MC + "AlternateContent":
            branch = child.find(MC + "Choice")
            if branch is None:
                branch = child.find(MC + "Fallback")
            index = list(root).index(child)
            root.remove(child)
            if branch is not None:
                choose_alternates(branch)
                for offset, node in enumerate(list(branch)):
                    root.insert(index + offset, node)
        else:
            choose_alternates(child)


def _para_text(para: ET.Element) -> str:
    """Flatten one paragraph without pulling its nested text boxes into it."""
    out: list[str] = []

    def walk(node: ET.Element) -> None:
        if node.tag == W + "txbxContent":
            return
        if node.tag == W + "t":
            out.append(node.text or "")
        elif node.tag == W + "tab":
            out.append("\t")
        elif node.tag in (W + "br", W + "cr"):
            out.append("\n")
        else:
            for child in node:
                walk(child)

    walk(para)
    return re.sub(r" +", " ", "".join(out).replace("\xa0", " ")).strip()


def _is_list_item(para: ET.Element) -> bool:
    props = para.find(W + "pPr")
    return props is not None and props.find(W + "numPr") is not None


def read_docx(path: str) -> Result:
    notes: list[str] = []
    with zipfile.ZipFile(path) as zf:
        names = set(zf.namelist())
        if "word/document.xml" not in names:
            raise Unsupported("This .docx has no word/document.xml. Re-save as .docx or PDF.")
        root = read_xml(zf, "word/document.xml")
        choose_alternates(root)
        lines = []
        for para in root.iter(W + "p"):
            text = _para_text(para)
            # Nested box paragraphs are visited separately, once.
            if text:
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
            if cols is None:
                continue
            try:
                count = int(cols.get(W + "num", "1") or "1")
            except ValueError:
                notes.append("The section's column count is invalid; its layout cannot be determined.")
                continue
            if count > 1:
                notes.append(
                    "A multi-column section. Columns are read left-to-right across the "
                    "whole page by most parsers, which interleaves unrelated lines."
                )
                break
        for name in sorted(n for n in names if re.fullmatch(r"word/(header|footer)\d*\.xml", n)):
            chrome = read_xml(zf, name)
            if any((node.text or "").strip() for node in chrome.iter(W + "t")):
                kind = "header" if "header" in name else "footer"
                notes.append(
                    f"Text lives in the page {kind}. If that is the contact details, a "
                    "screener may drop them and have no way to reply."
                )
                break
        media = [n for n in names if n.startswith("word/media/") and not n.endswith("/")]
        if media:
            notes.append(
                f"{len(media)} embedded image(s). Any words inside an image — a name, a "
                "skills chart, a photo of contact details — are not text to a screener."
            )
    return "\n".join(lines), notes, []


# --- .odt -------------------------------------------------------------------


def _odt_text(node: ET.Element) -> str:
    out: list[str] = []
    size = 0

    def append(value: str) -> None:
        nonlocal size
        size += len(value)
        if size > MAX_XML_BYTES:
            raise Unsupported("ODT expanded text exceeds the 25 MB limit. Export to PDF.")
        out.append(value)

    def walk(element: ET.Element) -> None:
        append(element.text or "")
        for child in element:
            if child.tag == TEXT_NS + "tab":
                append("\t")
            elif child.tag == TEXT_NS + "line-break":
                append("\n")
            elif child.tag == TEXT_NS + "s":
                count = int(child.get(TEXT_NS + "c", "1"))
                if not 1 <= count <= MAX_XML_BYTES - size:
                    raise Unsupported("ODT space count exceeds the text limit. Export to PDF.")
                append(" " * count)
            else:
                walk(child)
            append(child.tail or "")

    walk(node)
    return "".join(out)


def read_odt(path: str) -> Result:
    notes: list[str] = []
    with zipfile.ZipFile(path) as zf:
        if "content.xml" not in zf.namelist():
            raise Unsupported("This .odt has no content.xml. Export it to .docx or PDF.")
        root = read_xml(zf, "content.xml")
    lines = []
    output_size = 0

    def walk(node: ET.Element, in_list: bool = False) -> None:
        nonlocal output_size
        in_list = in_list or node.tag == TEXT_NS + "list-item"
        if node.tag in (TEXT_NS + "p", TEXT_NS + "h"):
            text = _odt_text(node).strip()
            output_size += len(text)
            if output_size > MAX_XML_BYTES:
                raise Unsupported("ODT expanded text exceeds the 25 MB limit. Export to PDF.")
            lines.append(("- " + text) if in_list and text else text)
        else:
            for child in node:
                walk(child, in_list)

    walk(root)
    if any(n.tag == TABLE_NS + "table" for n in root.iter()):
        notes.append("Table(s) in the layout. Screeners may read table cells in an unpredictable order.")
    return "\n".join(lines), notes, []


# --- .rtf and legacy .doc ---------------------------------------------------


def _textutil(path: str) -> str | None:
    """macOS ships textutil, which reads .doc and .rtf properly."""
    if not shutil.which("textutil"):
        return None
    done = subprocess.run(["textutil", "-convert", "txt", "-stdout", os.path.abspath(path)],
                          capture_output=True, timeout=60)
    return decode_text(done.stdout) if done.returncode == 0 else None


def _rtf_fallback(raw: str) -> str:
    """Read common RTF text controls, excluding metadata destinations."""
    tokens = re.compile(r"\\([a-zA-Z]+)(-?\d+)? ?|\\'([0-9a-fA-F]{2})|\\([^a-zA-Z])|([{}])|([^\\{}]+)")
    skip = False
    uc = 1
    fallback = 0
    stack = []
    out = []
    destinations = {"fonttbl", "colortbl", "stylesheet", "info", "pict", "object",
                    "header", "footer", "filetbl", "listtable", "listoverridetable",
                    "generator", "fldinst", "datastore", "themedata", "xmlnstbl"}
    symbols = {"~": "\u00a0", "_": "-", "-": "", "\\": "\\", "{": "{", "}": "}"}
    words = {"par": "\n", "line": "\n", "tab": "\t", "bullet": "-",
             "emdash": "—", "endash": "–", "lquote": "‘", "rquote": "’",
             "ldblquote": "“", "rdblquote": "”"}
    binary_until = 0
    for match in tokens.finditer(raw):
        if match.start() < binary_until:
            continue
        word, number, hexcode, symbol, brace, plain = match.groups()
        if brace == "{":
            stack.append((skip, uc))
        elif brace == "}":
            if stack:
                skip, uc = stack.pop()
        elif symbol == "*" or word in destinations:
            skip = True
        elif word == "bin" and number:
            binary_until = match.end() + max(0, int(number))
        elif skip:
            continue
        elif word == "uc" and number:
            uc = max(0, int(number))
        elif word == "u" and number:
            out.append(chr(int(number) % 65536))
            fallback = uc
        elif word == "ansicpg" and number:
            # The fallback below intentionally supports Windows-1252 only.
            if number != "1252":
                raise Unsupported("The RTF fallback cannot read this code page. Export to PDF.")
        else:
            value = (bytes([int(hexcode, 16)]).decode("cp1252", "replace") if hexcode
                     else symbols.get(symbol, "") if symbol
                     else words.get(word, "") if word
                     else (plain or "").replace("\r", "").replace("\n", ""))
            if fallback:
                consumed = min(fallback, len(value))
                fallback -= consumed
                value = value[consumed:]
            out.append(value)
    # Combine RTF UTF-16 surrogate pairs without leaking unpaired surrogates.
    return "".join(out).encode("utf-16-le", "surrogatepass").decode("utf-16-le", "replace")


def read_rtf(path: str) -> Result:
    text = _textutil(path)
    hints = ["Sent as .rtf. Suggest exporting to PDF or .docx for consistent rendering."]
    if text is None:
        with open(path, "rb") as stream:
            raw = stream.read().decode("latin-1")
        text = _rtf_fallback(raw)
        hints.append("A crude RTF fallback was used; the text may be unreliable. Confirm quotes against the original or ask for a PDF.")
    return text, [], hints


def read_doc(path: str) -> Result:
    text = _textutil(path)
    if text is None and shutil.which("antiword"):
        done = subprocess.run(["antiword", os.path.abspath(path)], capture_output=True, timeout=60)
        if done.returncode == 0:
            text = decode_text(done.stdout)
    if text is None:
        raise Unsupported("Legacy .doc needs a converter this machine does not have. Export .docx or PDF.")
    return text, [], ["Sent as legacy .doc. Suggest exporting to .docx or PDF for consistent rendering."]


# --- dispatch ---------------------------------------------------------------


def extract(path: str) -> Result:
    if not os.path.isfile(path):
        raise Unsupported(f"No file at {path}", code=1)
    suffix = os.path.splitext(path)[1].lower()
    if suffix == ".pdf":
        raise Unsupported("Read a PDF with the host's Read tool to judge its rendered layout.", code=3)
    if suffix == ".pages":
        raise Unsupported("In Pages: File > Export To > PDF, then read that.")
    if suffix == ".docx":
        return read_docx(path)
    if suffix == ".odt":
        return read_odt(path)
    # Sniff before treating an extensionless attachment as plain text.
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as zf:
            names = set(zf.namelist())
        return read_odt(path) if "content.xml" in names else read_docx(path)
    if suffix == ".rtf":
        return read_rtf(path)
    if suffix == ".doc":
        return read_doc(path)
    if suffix in PLAIN_SUFFIXES or not suffix:
        with open(path, "rb") as stream:
            text = decode_text(stream.read())
        return text, [], [
            "Plain text, so the real visual layout is unavailable: score formatting only "
            "on section order, bullet structure and length, and say so in the report."
        ]
    raise Unsupported(f"Unsupported file type '{suffix}'. Use .docx, .odt, .rtf, .doc, .txt, .md or a rendered PDF.")


def tidy(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = "".join(c for c in text if c in "\n\t" or ord(c) >= 32)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


class Arguments(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        raise Unsupported(message)


def main(argv: list[str]) -> int:
    # Anything after -- is a filename, including a literal file named --json.
    options = argv[1:argv.index("--")] if "--" in argv else argv[1:]
    as_json = "--json" in options
    parser = Arguments(description=__doc__, allow_abbrev=False)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("path")
    try:
        args = parser.parse_args(argv[1:])
        text, notes, hints = extract(args.path)
        text = tidy(text)
    except (Unsupported, OSError, ValueError, LookupError, RuntimeError,
            zipfile.BadZipFile, zlib.error, ET.ParseError, subprocess.SubprocessError) as err:
        code = err.code if isinstance(err, Unsupported) else 1
        if as_json:
            print(json.dumps({"ok": False, "error": str(err), "code": code}))
        else:
            print(f"error: {err}", file=sys.stderr)
        return code

    if "\ufffd" in text:
        notes.append(f"{text.count(chr(0xfffd))} unreadable character(s). The encoding could not be read completely; ask for a PDF to confirm the text.")
    words = len(text.split())
    if words == 0:
        notes.append("No words came out. The document may be a scan or image with no machine-readable text.")
        hints.append("Stop and ask for a readable source before checking quotes or rewriting findings.")
    elif words < 60:
        hints.append(f"Short document: {words} words extracted. Confirm that nothing is trapped in an image; length alone does not show a scan.")

    if as_json:
        print(json.dumps({"ok": True, "words": words, "notes": notes, "hints": hints, "text": text}))
        return 0
    print(text)
    for label, items in (("structure notes", notes), ("reviewer hints", hints)):
        if items:
            print(f"\n{label}:", file=sys.stderr)
            for item in items:
                print(f"  - {item}", file=sys.stderr)
    print(f"\n{words} words extracted.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

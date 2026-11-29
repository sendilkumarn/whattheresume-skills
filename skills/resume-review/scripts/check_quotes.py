#!/usr/bin/env python3
"""Check that every quote in a review was copied from the resume verbatim.

    python3 -I check_quotes.py resume.txt resume-review.md
    cat pasted.txt | python3 -I check_quotes.py - resume-review.md

A finding is only actionable if its quote can be found on the page, and the
rewrite pass substitutes on that quote, so a paraphrase breaks both.

Exit codes: 0 = every quote matched; 1 = a quote mismatched or a finding had
no readable quote; 2 = usage, file or encoding error; 3 = no quotes or findings.
Only the verdict line goes to stdout; all human diagnostics go to stderr.

Whitespace, dash variants and curly quotes are normalised — extraction changes
those. Wording is not.

Takes a text source: .txt, or the output of extract_resume.py, or stdin. A
resume read as a PDF has no exact text source, so check those by eye against
the rendered page.
"""

from __future__ import annotations

import difflib
import pathlib
import re
import sys

# Finding quotes: the blockquote run directly under a numbered finding heading.
FINDING = re.compile(r"^ {0,3}###[ \t]+\d+\.[^\n]*", re.M)
# Strength quotes: "- > line", optionally continued on indented "> " lines.
STRENGTH = re.compile(r"^ {0,3}-[ \t]+>[ \t]?(.*)(?:\n|$)((?:[ \t]+>[^\n]*(?:\n|$))*)", re.M)

DASHES = dict.fromkeys(map(ord, "‐‑‒–—―−"), "-")
QUOTES = {
    ord("‘"): "'",
    ord("’"): "'",
    ord("“"): '"',
    ord("”"): '"',
    ord("•"): "-",
    ord("·"): "-",
    ord(" "): " ",
}


def norm(text: str) -> str:
    text = text.translate(DASHES).translate(QUOTES)
    return re.sub(r"\s+", " ", text).strip()


def unquote(block: str) -> str:
    return re.sub(r"^[ \t]*>[ \t]?", "", block, flags=re.M)


def quote_chunks(block: str) -> list[str]:
    return [chunk for chunk in re.split(r"\n[ \t]*\n", unquote(block)) if chunk.strip()]


def without_fences(review: str) -> str:
    """Quoted examples and rewrites in code fences are not finding headings."""
    lines = []
    fence = None
    for line in review.splitlines(keepends=True):
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if fence is None and marker:
            fence = marker.group(1)
            lines.append("\n")
        elif fence is not None:
            if re.fullmatch(r" {0,3}" + re.escape(fence[0]) + "{" + str(len(fence)) + r",}[ \t]*\n?", line):
                fence = None
            lines.append("\n")
        else:
            lines.append(line)
    return "".join(lines)


def quotes_in(review: str) -> list[tuple[str, list[str]]]:
    review = without_fences(review)
    found = []
    # Count headings independently: a malformed quote must never disappear
    # from both sides of the verdict's ratio.
    for heading in FINDING.finditer(review):
        remainder = review[heading.end():]
        boundary = re.search(r"^ {0,3}#{1,6}[ \t]+", remainder, re.M)
        body = remainder[:boundary.start()] if boundary else remainder
        block = re.match(r"\s*((?:[ \t]*>[^\n]*(?:\n|$))+)", body)
        found.append((heading.group().strip(), quote_chunks(block.group(1)) if block else []))
    for m in STRENGTH.finditer(review):
        found.append(("strength", quote_chunks("> " + m.group(1) + "\n" + m.group(2))))
    return found


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2

    source_path, review_path = argv[1], argv[2]
    try:
        source = (
            sys.stdin.read()
            if source_path == "-"
            else pathlib.Path(source_path).read_text(encoding="utf-8-sig")
        )
        review = pathlib.Path(review_path).read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 2

    haystack = norm(source)
    lines = [norm(line) for line in source.splitlines() if line.strip()]

    checked = quotes_in(review)
    if not checked:
        print(
            "error: no quotes found in the review. Findings must quote the resume in a "
            "blockquote under the heading — see "
            f"{pathlib.Path(__file__).resolve().parent.parent / 'references/report-format.md'}.",
            file=sys.stderr,
        )
        print("0/0 quotes verbatim.")
        return 3

    failures = 0
    for kind, chunks in checked:
        candidates = [norm(chunk) for chunk in chunks if norm(chunk)]
        if any(quote in haystack for quote in candidates):
            continue
        failures += 1
        if not candidates:
            print(f"MISSING QUOTE ({kind}): no readable verbatim blockquote.", file=sys.stderr)
            continue
        quote = candidates[0]
        print(f"NOT VERBATIM ({kind}): {quote[:120]}", file=sys.stderr)
        if failures <= 50:
            near = difflib.get_close_matches(quote[:2000], lines, 1, 0.5)
            print(f"  nearest in resume: {near[0][:120] if near else '(nothing close)'}", file=sys.stderr)

    total = len(checked)
    if failures:
        print(f"{total - failures}/{total} quotes verbatim.")
        print(
            f"Fix the {failures} failures above: "
            "copy the line from the resume character for character, or drop the finding.",
            file=sys.stderr,
        )
        return 1
    print(f"{total}/{total} quotes verbatim.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

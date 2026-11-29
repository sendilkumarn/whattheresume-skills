#!/usr/bin/env python3
"""Check that every quote in a review was copied from the resume verbatim.

    python3 -I check_quotes.py resume.txt resume-review.md
    cat pasted.txt | python3 -I check_quotes.py - resume-review.md

A finding is only actionable if its quote can be found on the page, and the
rewrite pass substitutes on that quote, so a paraphrase breaks both. Exit 0 if
every quote matched, 1 if any did not, with the nearest source line shown so
the finding can be fixed.

Whitespace, dash variants and curly quotes are normalised — extraction changes
those. Wording is not.

Takes a text source: .txt, or the output of extract_resume.py, or stdin. A
resume read as a PDF has no exact text source, so check those by eye against
the rendered page.
"""

from __future__ import annotations

import difflib
import re
import sys

# Finding quotes: the blockquote run directly under a numbered finding heading.
FINDING = re.compile(r"^###\s+\d+\..*?\n\n((?:>.*\n)+)", re.M)
# Strength quotes: "- > line", optionally continued on indented "> " lines.
STRENGTH = re.compile(r"^-\s+>\s?(.*)\n((?:[ \t]+>.*\n)*)", re.M)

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


def quotes_in(review: str) -> list[tuple[str, str]]:
    found = [("finding", unquote(m.group(1))) for m in FINDING.finditer(review)]
    for m in STRENGTH.finditer(review):
        found.append(("strength", m.group(1) + " " + unquote(m.group(2))))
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
            else open(source_path, encoding="utf-8", errors="replace").read()
        )
        review = open(review_path, encoding="utf-8", errors="replace").read()
    except OSError as err:
        print(f"error: {err}", file=sys.stderr)
        return 2

    haystack = norm(source)
    lines = [line for line in source.splitlines() if line.strip()]

    checked = quotes_in(review)
    if not checked:
        print(
            "error: no quotes found in the review. Findings must quote the resume in a "
            "blockquote under the heading — see references/report-format.md.",
            file=sys.stderr,
        )
        return 1

    failures = 0
    for kind, raw in checked:
        quote = norm(raw)
        if not quote or quote in haystack:
            continue
        failures += 1
        print(f"NOT VERBATIM ({kind}): {quote[:120]}")
        near = difflib.get_close_matches(quote, [norm(l) for l in lines], 1, 0.5)
        print(f"  nearest in resume: {near[0][:120] if near else '(nothing close)'}\n")

    total = len(checked)
    if failures:
        print(
            f"{total - failures}/{total} quotes verbatim. Fix the {failures} above: "
            "copy the line from the resume character for character, or drop the finding.",
            file=sys.stderr,
        )
        return 1
    print(f"{total}/{total} quotes verbatim.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

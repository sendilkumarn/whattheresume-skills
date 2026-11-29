#!/usr/bin/env python3
"""Write the canonical skill rules out to every harness's own rules path.

    python3 -I scripts/sync_rules.py            # write them
    python3 -I scripts/sync_rules.py --check    # fail if any is stale (CI)

One source — rules/using-whattheresume.md — and a copy at each path a harness
actually reads, because none of them agree on a filename. Generated copies
carry a header saying so; edit the source and re-run.

Harnesses that load `skills/*/SKILL.md` natively (Claude Code, Gemini CLI,
Cursor, Codex, Antigravity, Copilot, opencode) need none of this: they get the
skills through a manifest or a symlinked skills directory.
"""

from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCE = ROOT / "rules" / "using-whattheresume.md"

# path -> the harness that reads it, verified against each project's own docs.
TARGETS = {
    "GEMINI.md": "Gemini CLI (contextFileName in gemini-extension.json)",
    "QWEN.md": "Qwen Code (context.fileName default)",
    "CRUSH.md": "Crush (reads CRUSH.md, AGENTS.md, CLAUDE.md, GEMINI.md)",
    ".windsurf/rules/whattheresume.md": "Windsurf (.windsurf/rules/*.md)",
    ".clinerules/whattheresume.md": "Cline (.clinerules/ or .cline/rules/)",
    ".roo/rules/whattheresume.md": "Roo Code (.roo/rules/, recursive)",
}

HEADER = (
    "<!-- Generated from rules/using-whattheresume.md by scripts/sync_rules.py.\n"
    "     Read by: {who}.\n"
    "     Edit the source, not this copy, then run the script. -->\n\n"
)


def rendered(rel: str) -> str:
    return HEADER.format(who=TARGETS[rel]) + SOURCE.read_text(encoding="utf-8")


def main(argv: list[str]) -> int:
    if not SOURCE.is_file():
        print(f"error: {SOURCE} is missing", file=sys.stderr)
        return 2
    check = "--check" in argv
    stale: list[str] = []

    for rel in TARGETS:
        path = ROOT / rel
        want = rendered(rel)
        have = path.read_text(encoding="utf-8") if path.is_file() else None
        if have == want:
            continue
        if check:
            stale.append(f"{rel} ({'missing' if have is None else 'out of date'})")
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(want, encoding="utf-8")
        print(f"{'wrote' if have is None else 'updated'} {rel}")

    if stale:
        print(
            "stale rules copies — run `python3 -I scripts/sync_rules.py`:\n  - "
            + "\n  - ".join(stale),
            file=sys.stderr,
        )
        return 1
    print(f"ok — {len(TARGETS)} rules copies match {SOURCE.relative_to(ROOT)}.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

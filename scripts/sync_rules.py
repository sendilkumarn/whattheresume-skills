#!/usr/bin/env python3
"""Write the canonical skill rules out to every harness's own rules path.

    python3 -I scripts/sync_rules.py            # write them
    python3 -I scripts/sync_rules.py --check    # fail if any is stale (CI)

One source — shared/skill-rules.md — and a copy at each path a harness actually
reads, because none of them agree on a filename. Generated copies carry a
header saying so; edit the source and re-run.

The source lives in shared/ and not in rules/ on purpose: `rules/` is a
reserved directory in Antigravity, where every file is loaded as a rule and
anything not named AGENTS.md or GEMINI.md needs a `trigger:` key in its
frontmatter. A source file sitting there is a validation error. So rules/ holds
exactly one generated copy, rules/AGENTS.md, which Antigravity loads as plain
always-on markdown.

Harnesses that load `skills/*/SKILL.md` natively (Claude Code, Gemini CLI,
Cursor, Codex, Antigravity, Copilot, opencode) need none of this for the skills
themselves: they get those through a manifest or a symlinked skills directory.
"""

from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCE = ROOT / "shared" / "skill-rules.md"

# path -> the harness that reads it, verified against each project's own docs.
TARGETS = {
    "GEMINI.md": "Gemini CLI (contextFileName in gemini-extension.json)",
    "QWEN.md": "Qwen Code (context.fileName default)",
    "CRUSH.md": "Crush (reads CRUSH.md, AGENTS.md, CLAUDE.md, GEMINI.md)",
    "rules/AGENTS.md": "Antigravity (plugins load rules only from rules/)",
    ".windsurf/rules/whattheresume.md": "Windsurf (.windsurf/rules/*.md)",
    ".clinerules/whattheresume.md": "Cline (.clinerules/ or .cline/rules/)",
    ".roo/rules/whattheresume.md": "Roo Code (.roo/rules/, recursive)",
}

HEADER = (
    "<!-- Generated from shared/skill-rules.md by scripts/sync_rules.py.\n"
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

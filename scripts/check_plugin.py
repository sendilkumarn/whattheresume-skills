#!/usr/bin/env python3
"""Check that every manifest, skill and command in this plugin agrees.

    python3 -I scripts/check_plugin.py

Six manifests describe the same plugin because no single file is valid for
every loader, and each schema is closed to its own field set. This keeps the
shared fields identical, every declared path real, and every skill and command
well formed. Exit 0 if clean, 1 with a list otherwise.

Standard library only, so it runs in CI with no install step.
"""

from __future__ import annotations

import importlib.util
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

# Agent Plugins 1.0.0 closes the root manifest to these fields.
SPEC_FIELDS = {
    "$schema", "name", "version", "description", "author", "homepage",
    "repository", "license", "keywords", "extensions",
}
# cursor/plugins schemas/plugin.schema.json sets additionalProperties: false.
CURSOR_FIELDS = {
    "name", "displayName", "description", "version", "minClientVersions",
    "author", "publisher", "homepage", "repository", "license", "logo",
    "keywords", "category", "tags", "commands", "agents", "skills", "rules",
    "hooks", "variables", "mcpServers",
}
# antigravity.google/schemas/v1/plugin.json sets additionalProperties: false.
ANTIGRAVITY_FIELDS = {
    "$schema", "name", "displayName", "description", "version", "logo",
    "author", "suggestedPrompts", "homepage", "license", "keywords",
    "repository", "skills", "disabled", "extensions",
}

MANIFESTS = [
    "plugin.json",
    ".claude-plugin/plugin.json",
    ".cursor-plugin/plugin.json",
    ".codex-plugin/plugin.json",
    ".antigravity-plugin/plugin.json",
    "gemini-extension.json",
]
MARKETPLACES = [
    ".claude-plugin/marketplace.json",
    ".cursor-plugin/marketplace.json",
    ".agents/plugins/marketplace.json",
]
# Paths where a harness looks for `skills/*/SKILL.md`; each is a link to skills/.
SKILL_LINKS = {
    ".agents/skills": "Agent Plugins, GitHub Copilot, opencode",
    ".github/skills": "GitHub Copilot (project skills)",
    ".claude/skills": "Claude Code (project skills)",
    ".opencode/skills": "opencode",
}
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

problems: list[str] = []


def fail(where: str, message: str) -> None:
    problems.append(f"{where}: {message}")


def load(rel: str) -> dict | None:
    path = ROOT / rel
    if not path.is_file():
        fail(rel, "missing")
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as err:
        fail(rel, f"invalid JSON — {err}")
        return None


def check_shared_fields(files: dict[str, dict]) -> None:
    """name, version, description and keywords must match everywhere."""
    for field in ("name", "version", "description"):
        seen: dict[str, list[str]] = {}
        for rel, data in files.items():
            if field in data:
                seen.setdefault(str(data[field]), []).append(rel)
        if len(seen) > 1:
            detail = " vs ".join(
                f"{sorted(where)} = {value[:60]!r}" for value, where in seen.items()
            )
            fail(field, f"differs across manifests — {detail}")

    keywords = {rel: data["keywords"] for rel, data in files.items() if "keywords" in data}
    for rel, value in keywords.items():
        if sorted(value) != sorted(set(value)):
            fail(rel, "keywords contain duplicates")
    distinct = {tuple(sorted(v)) for v in keywords.values()}
    if len(distinct) > 1:
        fail("keywords", f"differ across {sorted(keywords)}")


def check_field_sets(files: dict[str, dict]) -> None:
    closed = {
        "plugin.json": ("Agent Plugins 1.0.0", SPEC_FIELDS),
        ".cursor-plugin/plugin.json": ("Cursor", CURSOR_FIELDS),
        ".antigravity-plugin/plugin.json": ("Antigravity", ANTIGRAVITY_FIELDS),
    }
    for rel, (schema, allowed) in closed.items():
        data = files.get(rel)
        if not data:
            continue
        extra = set(data) - allowed
        if extra:
            fail(rel, f"{schema} rejects unknown field(s): {sorted(extra)}")


def check_paths(files: dict[str, dict]) -> None:
    for rel, data in files.items():
        candidates = [data.get("logo"), data.get("skills"), data.get("commands")]
        interface = data.get("interface", {})
        if isinstance(interface, dict):
            candidates += [interface.get("logo"), interface.get("composerIcon")]
        for value in candidates:
            if isinstance(value, str) and not (ROOT / value.lstrip("./")).exists():
                fail(rel, f"declares {value!r}, which does not exist")
    context = files.get("gemini-extension.json", {}).get("contextFileName")
    if isinstance(context, str) and not (ROOT / context).is_file():
        fail("gemini-extension.json", f"contextFileName {context!r} does not exist")


def check_marketplaces(name: str) -> None:
    for rel in MARKETPLACES:
        data = load(rel)
        if not data:
            continue
        plugins = data.get("plugins")
        if not isinstance(plugins, list) or len(plugins) != 1:
            fail(rel, "must list exactly one plugin")
            continue
        entry = plugins[0]
        if entry.get("name") != name:
            fail(rel, f"plugin name {entry.get('name')!r} should be {name!r}")
        if entry.get("source") != "./":
            fail(rel, f"source should be './', got {entry.get('source')!r}")


def frontmatter(path: pathlib.Path) -> dict[str, str] | None:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        return None
    fields: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if re.match(r"^[A-Za-z_-]+:", line):
            key, _, value = line.partition(":")
            fields[key.strip()] = value.strip()
    return fields


def check_skills() -> list[str]:
    found = []
    skills = ROOT / "skills"
    if not skills.is_dir():
        fail("skills/", "missing")
        return found
    for folder in sorted(p for p in skills.iterdir() if p.is_dir()):
        rel = f"skills/{folder.name}/SKILL.md"
        skill = folder / "SKILL.md"
        if not skill.is_file():
            fail(rel, "missing — a skill folder needs a SKILL.md")
            continue
        found.append(folder.name)
        fields = frontmatter(skill)
        if fields is None:
            fail(rel, "no YAML frontmatter")
            continue
        if fields.get("name") != folder.name:
            fail(rel, f"frontmatter name {fields.get('name')!r} != folder {folder.name!r}")
        if not SLUG.match(folder.name):
            fail(rel, "folder name must be lowercase-with-dashes")
        description = fields.get("description", "")
        if len(description) < 40:
            fail(rel, "description must say what it does AND when to use it")
        if len(description) > 1024:
            fail(rel, f"description is {len(description)} chars; keep it under 1024")
        for nested in folder.iterdir():
            if nested.is_dir() and (nested / "SKILL.md").is_file():
                fail(rel, f"nested skill in {nested.name}/ — loaders only look one level down")
    return found


def check_commands() -> None:
    commands = ROOT / "commands"
    if not commands.is_dir():
        return
    md = {p.stem for p in commands.glob("*.md")}
    toml = {p.stem for p in commands.glob("*.toml")}
    for stem in sorted(md - toml):
        fail(f"commands/{stem}.md", "has no .toml twin for Gemini CLI")
    for stem in sorted(toml - md):
        fail(f"commands/{stem}.toml", "has no .md twin for Claude Code and Cursor")
    for path in sorted(commands.glob("*.md")):
        fields = frontmatter(path)
        if not fields or not fields.get("description"):
            fail(f"commands/{path.name}", "needs a description in its frontmatter")
    for path in sorted(commands.glob("*.toml")):
        text = path.read_text(encoding="utf-8")
        if not re.search(r"^description\s*=", text, re.M):
            fail(f"commands/{path.name}", "needs a description key")
        if not re.search(r"^prompt\s*=", text, re.M):
            fail(f"commands/{path.name}", "needs a prompt key")
        if "$ARGUMENTS" in text:
            fail(f"commands/{path.name}", "uses $ARGUMENTS; Gemini CLI wants {{args}}")


def check_skill_links() -> None:
    """Every harness path must point at the one skills/ tree, not a stale copy."""
    canonical = (ROOT / "skills").resolve()
    for rel, who in SKILL_LINKS.items():
        path = ROOT / rel
        if not path.exists():
            fail(rel, f"missing — {who} looks for skills here")
            continue
        if not path.is_symlink():
            fail(rel, f"should be a symlink to ../skills, not a copy ({who})")
            continue
        if path.resolve() != canonical:
            fail(rel, f"resolves to {path.resolve()}, not {canonical}")


def check_rules_in_sync() -> None:
    """The per-harness rules copies are generated; stale ones silently drift."""
    sync = ROOT / "scripts" / "sync_rules.py"
    source = ROOT / "rules" / "using-whattheresume.md"
    if not source.is_file():
        fail("rules/using-whattheresume.md", "missing — it is the source for every copy")
        return
    if not sync.is_file():
        fail("scripts/sync_rules.py", "missing")
        return
    spec = importlib.util.spec_from_file_location("sync_rules", sync)
    module = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True  # importing a sibling script must leave no __pycache__
    spec.loader.exec_module(module)
    for rel in module.TARGETS:
        path = ROOT / rel
        if not path.is_file():
            fail(rel, "missing — run scripts/sync_rules.py")
        elif path.read_text(encoding="utf-8") != module.rendered(rel):
            fail(rel, "out of date — run scripts/sync_rules.py")


def main() -> int:
    files = {rel: data for rel in MANIFESTS if (data := load(rel)) is not None}
    if files:
        check_shared_fields(files)
        check_field_sets(files)
        check_paths(files)
        name = files.get("plugin.json", {}).get("name", "")
        if name:
            check_marketplaces(name)
    skills = check_skills()
    check_skill_links()
    check_commands()
    check_rules_in_sync()

    if problems:
        print(f"{len(problems)} problem(s):\n", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        return 1
    print(
        f"ok — {len(files)} manifests agree, {len(skills)} skills "
        f"({', '.join(skills)}), {len(SKILL_LINKS)} skill paths linked, "
        "commands paired, rules copies in sync."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

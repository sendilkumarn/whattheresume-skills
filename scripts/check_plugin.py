#!/usr/bin/env python3
"""Check that every manifest, skill and command in this plugin agrees.

    python3 -I scripts/check_plugin.py

Six manifests describe the same plugin because no single file is valid for
every loader, and each schema is closed to its own field set. This keeps the
shared fields identical, every declared path real, and every skill and command
well formed. Exit 0 if clean, 1 with a list otherwise.

It also enforces the published rule sets this plugin targets, so compliance is
checked rather than asserted:

  * Anthropic Agent Skills — MUST: a `name` that is <=64 characters, matches
    `^[a-z0-9]+(-[a-z0-9]+)*$` and contains neither "anthropic" nor "claude";
    a `description` that is non-empty, <=1024 characters and free of XML tags.
    SHOULD: a SKILL.md body under 500 lines, and a table of contents in any
    `references/` file over 100 lines.
  * Gemini CLI — two skills must not describe the same trigger surface.
  * Agent Plugins 1.0.0, Cursor, Antigravity, Codex — closed field sets.
  * opencode and GitHub Copilot — a skill's id comes from its directory, which
    is why frontmatter `name` must keep matching the folder name.

Standard library only, so it runs in CI with no install step.
"""

from __future__ import annotations

import importlib.util
import itertools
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
# Codex's manifest struct, as read out of the binary. Unlike the three schemas
# above it is not closed: Codex ignores what it does not model instead of
# rejecting the file, so a typo is silent. Splitting "known" from "tolerated"
# is what lets us fail on a typo without deleting the listing metadata that
# the officially published `clerk` plugin carries too.
CODEX_FIELDS = {
    "name", "version", "description", "skills", "mcpServers", "hooks",
    "interface", "extensions",
}
CODEX_TOLERATED = {
    "$schema", "author", "homepage", "repository", "license", "keywords",
}
CODEX_INTERFACE_FIELDS = {
    "displayName", "longDescription", "developerName", "capabilities",
    "websiteUrl", "termsOfServiceUrl", "defaultPrompt", "brandColor",
    "composerIcon", "screenshots",
}
# Same deal one level down. `websiteURL` only differs from the modelled
# `websiteUrl` in case, and `logo` duplicates `composerIcon`; both are inert.
CODEX_INTERFACE_TOLERATED = {
    "shortDescription", "category", "websiteURL", "logo",
}

ROOT_MANIFEST = "plugin.json"
MANIFESTS = [
    ROOT_MANIFEST,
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
NAME_MAX = 64
DESCRIPTION_MAX = 1024
# Anthropic reserves its own names so a third-party skill cannot impersonate one.
RESERVED_IN_NAME = ("anthropic", "claude")
XML_TAG = re.compile(r"</?[A-Za-z][A-Za-z0-9:._-]*(?:\s[^<>]*)?/?>")

SKILL_BODY_MAX_LINES = 500
REFERENCE_TOC_THRESHOLD = 100

# A path a SKILL.md points at, matched on its trailing component so the check
# holds whether the file writes a bare `references/x.md`, a sibling's
# `../resume-review/scripts/x.py`, or a quoted absolute-ish
# `"<this skill's directory>/scripts/x.py"`.
SKILL_ASSET = re.compile(
    r"(?:(?:\.\./|skills/)(?P<sibling>[a-z0-9][a-z0-9-]*)/)?"
    r"(?P<kind>references|scripts)/"
    r"(?P<file>[A-Za-z0-9_][A-Za-z0-9_.-]*\.(?:md|py))"
)
TOC_LINK = re.compile(r"^\s*(?:[-*+]|\d+\.)\s.*\]\(#", re.M)
TOC_HEADING = re.compile(
    r"^#{1,4}\s+.*\b(?:contents|in this file|on this page|what.s here)\b",
    re.I | re.M,
)

# Gemini CLI's rule is that two skills must not trigger on the same request.
# The heuristic: Jaccard overlap of the distinctive words in each description.
# The four real descriptions peak at 0.11 (resume-review vs cover-letter), so
# 0.45 leaves four times that headroom while still catching the case that
# matters — a pair sharing nearly half its vocabulary, which no router can
# tell apart.
DESCRIPTION_OVERLAP_MAX = 0.45
STOPWORDS = frozenset("""
about also an and are as asks at be been built but by can every for from has
have her his how if in into is it its need needs of on only or our own post
that the their them then there these they this to use used uses using want
wants what when where which who will with you your someone specific
""".split())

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
        ROOT_MANIFEST: ("Agent Plugins 1.0.0", SPEC_FIELDS),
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

    codex = files.get(".codex-plugin/plugin.json")
    if not codex:
        return
    unknown = set(codex) - CODEX_FIELDS - CODEX_TOLERATED
    if unknown:
        fail(
            ".codex-plugin/plugin.json",
            f"field(s) {sorted(unknown)} are neither in Codex's manifest struct "
            f"{sorted(CODEX_FIELDS)} nor among the extras it tolerates "
            f"{sorted(CODEX_TOLERATED)} — most likely a typo, since Codex drops "
            "what it does not recognise instead of complaining",
        )
    interface = codex.get("interface")
    if isinstance(interface, dict):
        unknown = set(interface) - CODEX_INTERFACE_FIELDS - CODEX_INTERFACE_TOLERATED
        if unknown:
            fail(
                ".codex-plugin/plugin.json",
                f"interface field(s) {sorted(unknown)} are neither modelled by "
                f"Codex {sorted(CODEX_INTERFACE_FIELDS)} nor among the tolerated "
                f"extras {sorted(CODEX_INTERFACE_TOLERATED)} — most likely a typo",
            )


def declared_path(rel: str, value: str) -> pathlib.Path | None:
    """Resolve a manifest path against the plugin root, refusing to escape it.

    `removeprefix`, not `lstrip`: lstrip takes a *character set*, so it eats
    every leading dot and slash — '.agents/skills' becomes 'agents/skills'
    (a false failure) and '../../etc/passwd' becomes 'etc/passwd' (a traversal
    that quietly resolves to something inside the repo and passes).
    """
    candidate = (ROOT / value.removeprefix("./")).resolve()
    if candidate != ROOT and ROOT not in candidate.parents:
        fail(rel, f"declares {value!r}, which resolves outside the plugin root")
        return None
    return candidate


def check_paths(files: dict[str, dict]) -> None:
    for rel, data in files.items():
        candidates = [data.get("logo"), data.get("skills"), data.get("commands")]
        interface = data.get("interface", {})
        if isinstance(interface, dict):
            candidates += [interface.get("logo"), interface.get("composerIcon")]
        for value in candidates:
            if not isinstance(value, str):
                continue
            resolved = declared_path(rel, value)
            if resolved is not None and not resolved.exists():
                fail(rel, f"declares {value!r}, which does not exist")
    context = files.get("gemini-extension.json", {}).get("contextFileName")
    if isinstance(context, str) and not (ROOT / context).is_file():
        fail("gemini-extension.json", f"contextFileName {context!r} does not exist")


def check_marketplaces(name: str | None) -> None:
    """Every catalog must list the same plugin under the same marketplace id.

    The top-level `name` is the marketplace half of `<plugin>@<marketplace>`:
    Codex derives the install id from it, so a catalog that disagrees breaks
    every documented install command on that host.
    """
    catalog_ids: dict[str, list[str]] = {}
    for rel in MARKETPLACES:
        data = load(rel)
        if not data:
            continue
        catalog_id = data.get("name")
        if isinstance(catalog_id, str) and catalog_id:
            catalog_ids.setdefault(catalog_id, []).append(rel)
        else:
            fail(rel, "has no top-level 'name' — it is the marketplace id in "
                      "`<plugin>@<marketplace>`")
        plugins = data.get("plugins")
        if not isinstance(plugins, list) or len(plugins) != 1:
            fail(rel, "must list exactly one plugin")
            continue
        entry = plugins[0]
        if name and entry.get("name") != name:
            fail(rel, f"plugin name {entry.get('name')!r} should be {name!r}")
        if entry.get("source") != "./":
            fail(rel, f"source should be './', got {entry.get('source')!r}")
    if len(catalog_ids) > 1:
        detail = " vs ".join(
            f"{sorted(where)} = {cid!r}" for cid, where in sorted(catalog_ids.items())
        )
        fail(
            "marketplace name",
            "catalogs disagree on the marketplace id, so `<plugin>@<marketplace>` "
            f"differs per host — {detail}",
        )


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


def body_after_frontmatter(text: str) -> str:
    match = re.match(r"^---\n.*?\n---\n", text, re.S)
    return text[match.end():] if match else text


def distinctive_words(description: str) -> set[str]:
    return {
        word
        for word in re.findall(r"[a-z]{4,}", description.lower())
        if word not in STOPWORDS
    }


def has_toc(text: str) -> bool:
    """A table of contents near the top: a link list, or a Contents heading."""
    head = "\n".join(text.splitlines()[:40])
    return len(TOC_LINK.findall(head)) >= 2 or bool(TOC_HEADING.search(head))


def check_skill_name(rel: str, name: str, folder: str) -> None:
    if name != folder:
        fail(rel, f"frontmatter name {name!r} != folder {folder!r} — opencode and "
                  "Copilot derive the skill id from the directory, so they must match")
    if not SLUG.match(folder):
        fail(rel, "folder name must be lowercase-with-dashes")
    if not SLUG.match(name):
        fail(rel, f"name {name!r} must match {SLUG.pattern}")
    if len(name) > NAME_MAX:
        fail(rel, f"name is {len(name)} chars; the limit is {NAME_MAX}")
    for reserved in RESERVED_IN_NAME:
        if reserved in name.lower():
            fail(rel, f"name contains the reserved word {reserved!r}")


def check_skill_description(rel: str, description: str) -> None:
    if not description:
        fail(rel, "description is required")
        return
    if len(description) > DESCRIPTION_MAX:
        fail(rel, f"description is {len(description)} chars; the limit is {DESCRIPTION_MAX}")
    if tags := XML_TAG.findall(description):
        fail(rel, f"description contains XML tag(s): {sorted(set(tags))}")
    if len(description) < 40:
        fail(rel, "description must say what it does AND when to use it")


def check_skill_assets(rel: str, folder: pathlib.Path, text: str) -> None:
    """Every references/*.md and scripts/*.py a SKILL.md names must exist."""
    for match in SKILL_ASSET.finditer(text):
        sibling = match.group("sibling")
        base = (ROOT / "skills" / sibling) if sibling else folder
        target = base / match.group("kind") / match.group("file")
        if not target.is_file():
            shown = match.group(0)
            fail(rel, f"points at {shown!r}, which does not exist "
                      f"(looked for {target.relative_to(ROOT)})")


def check_skills() -> list[str]:
    found: list[str] = []
    descriptions: dict[str, str] = {}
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
        text = skill.read_text(encoding="utf-8")
        fields = frontmatter(skill)
        if fields is None:
            fail(rel, "no YAML frontmatter")
            continue

        check_skill_name(rel, fields.get("name", ""), folder.name)
        description = fields.get("description", "")
        check_skill_description(rel, description)
        descriptions[folder.name] = description

        lines = len(body_after_frontmatter(text).splitlines())
        if lines > SKILL_BODY_MAX_LINES:
            fail(rel, f"body is {lines} lines; keep it under "
                      f"{SKILL_BODY_MAX_LINES} and move detail into references/")

        check_skill_assets(rel, folder, text)

        for reference in sorted((folder / "references").glob("*.md")):
            ref_text = reference.read_text(encoding="utf-8")
            ref_lines = len(ref_text.splitlines())
            if ref_lines > REFERENCE_TOC_THRESHOLD and not has_toc(ref_text):
                fail(
                    str(reference.relative_to(ROOT)),
                    f"is {ref_lines} lines (over {REFERENCE_TOC_THRESHOLD}) and has "
                    "no table of contents near the top, so the agent cannot skim "
                    "to the section it needs",
                )

        for nested in folder.iterdir():
            if nested.is_dir() and (nested / "SKILL.md").is_file():
                fail(rel, f"nested skill in {nested.name}/ — loaders only look one level down")

    for a, b in itertools.combinations(sorted(descriptions), 2):
        words_a, words_b = distinctive_words(descriptions[a]), distinctive_words(descriptions[b])
        union = words_a | words_b
        if not union:
            continue
        overlap = len(words_a & words_b) / len(union)
        if overlap > DESCRIPTION_OVERLAP_MAX:
            fail(
                f"skills/{a} + skills/{b}",
                f"descriptions overlap {overlap:.0%} (limit "
                f"{DESCRIPTION_OVERLAP_MAX:.0%}); they would trigger on the same "
                f"request — shared words: {sorted(words_a & words_b)}",
            )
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
    """Every harness path must point at the one skills/ tree, not a stale copy.

    This runs against the repo, where the links are real. An *installed* copy
    is a different thing: `gemini extensions install` rewrites them to absolute
    paths into the clone, and Codex's install drops them and leaves empty
    directories. We deliberately do not soften the check for that case — this
    script is the repo's CI gate, where a broken link is a genuine defect, and
    a check that passes on a half-installed tree would stop reporting the one
    thing it exists to catch. The limitation is documented instead; see
    README.md and AGENTS.md.
    """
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
    if not sync.is_file():
        fail("scripts/sync_rules.py", "missing")
        return
    spec = importlib.util.spec_from_file_location("sync_rules", sync)
    module = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True  # importing a sibling script must leave no __pycache__
    spec.loader.exec_module(module)
    if not module.SOURCE.is_file():
        fail(
            str(module.SOURCE.relative_to(ROOT)),
            "missing — it is the source for every generated rules copy",
        )
        return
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
        if files.get(ROOT_MANIFEST, {}).get("license") == "MIT" and not (ROOT / "LICENSE").is_file():
            fail("LICENSE", "missing — the plugin declares the MIT license")
    name = files.get(ROOT_MANIFEST, {}).get("name") or ""
    if not name:
        fail(
            ROOT_MANIFEST,
            "missing, or has no 'name' — it is the plugin id every catalog must "
            "list, so without it nothing below can be verified",
        )
    # Always run: the catalogs must agree with each other even when the root
    # manifest cannot say what they should agree on.
    check_marketplaces(name or None)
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

# whattheresume-skills

Four job-search skills, packaged as one plugin for every agent harness. The
repo root is the plugin root.

**Using the skills** rather than changing them? Read
[rules/using-whattheresume.md](rules/using-whattheresume.md) — the router and
the rules that hold across all four. The rest of this file is about changing
the repo.

## Structure

```
skills/                           one folder per skill, flat
commands/                         *.md for Claude Code and Cursor, *.toml for Gemini CLI
rules/using-whattheresume.md      the canonical cross-skill rules — ONE source
assets/logo.svg                   referenced by the Cursor, Codex and Antigravity manifests
examples/                         a real run, so the output format is concrete
scripts/check_plugin.py           keeps everything below consistent
scripts/sync_rules.py             generates the per-harness rules copies
```

Three groups of harness wiring, because harnesses fall into three kinds:

**1. Reads a plugin manifest.** Each schema is closed to its own field set, so
no single file is valid for every loader:

```
plugin.json                       Agent Plugins 1.0.0
.claude-plugin/plugin.json        Claude Code
.cursor-plugin/plugin.json        Cursor
.codex-plugin/plugin.json         Codex — also carries the OpenAI listing metadata
.antigravity-plugin/plugin.json   Antigravity; takes precedence over plugin.json there
gemini-extension.json             Gemini CLI
```

Marketplace catalogs, each listing the one `whattheresume` plugin at `./`:
`.claude-plugin/marketplace.json`, `.cursor-plugin/marketplace.json`,
`.agents/plugins/marketplace.json`.

**2. Scans a directory for `SKILL.md`.** One symlink each, never a copy:

```
.agents/skills   -> ../skills    Agent Plugins hosts, GitHub Copilot, opencode
.github/skills   -> ../skills    GitHub Copilot project skills
.claude/skills   -> ../skills    Claude Code project skills
.opencode/skills -> ../skills    opencode
```

**3. Loads one context or rules file.** Generated from
`rules/using-whattheresume.md` by `scripts/sync_rules.py`, each with a header
saying so:

```
GEMINI.md                             Gemini CLI (its contextFileName)
QWEN.md                               Qwen Code
CRUSH.md                              Crush
.windsurf/rules/whattheresume.md      Windsurf
.clinerules/whattheresume.md          Cline
.roo/rules/whattheresume.md           Roo Code
```

`skills/` is flat on purpose: loaders only look one level down, so a category
folder would hide every skill inside it.

`python3 -I scripts/check_plugin.py` checks all three groups — shared manifest
fields, closed field sets, declared paths, symlink targets, skill frontmatter,
command pairing, and whether the generated rules copies are stale. It runs in
CI.

## Adding a harness

1. Find out which of the three kinds it is from its own docs. Do not guess a
   path: a rules file at the wrong path fails silently, which is worse than no
   support at all.
2. Kind 1 — add the manifest, and its allowed field set to `check_plugin.py`
   if the schema is closed. Kind 2 — add the symlink and a line in
   `SKILL_LINKS`. Kind 3 — add the path to `TARGETS` in `sync_rules.py` and
   run it.
3. Run `python3 -I scripts/check_plugin.py`, then add the harness to the
   README's support table with the doc you verified it against.

## Conventions

- **Python, stdlib only.** The skills must work offline with no `pip install`.
  Run anything that touches a resume with `python3 -I`: resumes are untrusted
  input and the flag keeps their directory off the import path.
- **No network in a skill.** Nothing in `skills/` may fetch, search for, or
  upload a resume, a name or an employer. This is a hard rule, not a default.
- **`SKILL.md` stays short.** It is the workflow: inputs, how to load them, the
  order of the work, how to deliver. Rubrics, craft rules and output templates
  go in `references/`, which the SKILL.md tells the agent to read at the point
  it is needed.
- **One skill per deliverable**, not per step. The resume review is one skill
  because it is one coherent piece of work.
- **Frontmatter**: `name` matching the folder, a `description` that names both
  what it does and when to use it (that sentence is the whole trigger), plus
  `license` and `metadata.author`/`metadata.version`.
- **Cross-skill paths** are relative — `../resume-review/references/rubric.md`
  — and valid because all four skills ship in one plugin. Say "(it ships in
  this plugin)" where one is used, so a reader of a single copied folder knows
  what is missing.
- **Never hand-edit a generated rules copy.** The header says which script
  owns it; `check_plugin.py` fails on a stale one.
- **Never copy `skills/`.** A second tree drifts. Symlink it.
- **Commands come in pairs.** Every `commands/x.md` has an `x.toml` twin with
  the same description: `$ARGUMENTS` in the markdown, `{{args}}` in the TOML.
  `check_plugin.py` fails on an unpaired one.

## Changing a skill

1. Edit the `SKILL.md` or its `references/`. For a cross-skill rule, edit
   `rules/using-whattheresume.md` and run `python3 -I scripts/sync_rules.py` —
   never edit a generated copy.
2. Run `python3 -I scripts/check_plugin.py`.
3. Re-run the skill against `examples/sample-resume.txt` and check the output
   still matches `references/report-format.md`.
4. For `resume-review`, verify the quotes:
   `python3 -I skills/resume-review/scripts/check_quotes.py examples/sample-resume.txt <report.md>`
5. Bump `metadata.version` in the skill, and the plugin version in every
   manifest if the change is user-visible.

## Keeping the rubric honest against the app

The review mirrors the contract in `../whattheresume`. When either moves, move
both:

| Here | In the app |
|---|---|
| `skills/resume-review/references/rubric.md` — categories, calibration | `lib/report-schema.ts` (`CATEGORY_BRIEFS`, `CATEGORY_KEYS`) |
| `skills/resume-review/references/rubric.md` — the reviewer's stance | `lib/providers/prompt.ts` (`SYSTEM_PROMPT`) |
| `skills/resume-review/references/report-format.md` — section order | `lib/report-schema.ts` (`ResumeReportSchema` key order) |
| Grade bands | `components/grade-mark.tsx` (`GRADE_NOTE`) |

The app splits the review across specialist sub-agents in
`lib/providers/subagent-schemas.ts` for latency. The skill does not: one
in-session pass has the whole document in context, which is better for the
cross-section judgements the strategy section depends on.

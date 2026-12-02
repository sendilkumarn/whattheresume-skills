# whattheresume-skills

Five job-search skills, packaged as one plugin for every agent harness. The
repo root is the plugin root.

**Using the skills** rather than changing them? Read
[shared/skill-rules.md](shared/skill-rules.md) — the router and
the rules that hold across all five. The rest of this file is about changing
the repo.

## Structure

```
skills/                           one folder per skill, flat
commands/                         *.md for Claude Code and Cursor, *.toml for Gemini CLI
shared/skill-rules.md            the canonical cross-skill rules — ONE source
rules/AGENTS.md                   generated Antigravity always-on rules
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
`shared/skill-rules.md` by `scripts/sync_rules.py`, each with a header
saying so:

```
rules/AGENTS.md                       Antigravity (plugin rules directory)
GEMINI.md                             Gemini CLI (its contextFileName)
QWEN.md                               Qwen Code
CRUSH.md                              Crush
.windsurf/rules/whattheresume.md      Windsurf
.clinerules/whattheresume.md          Cline
.roo/rules/whattheresume.md           Roo Code
```

The symlinks above are the repository contract. Gemini installation can turn
them into absolute links and Codex installation can leave empty directories.
Use `gemini extensions link` for local development, and keep a stable checkout
for cross-harness use. `check_plugin.py` intentionally rejects broken links
even in an installed copy; it validates the source repository.

Antigravity loads only `rules/AGENTS.md`; a second `rules/GEMINI.md` would load
the same instructions twice, so it is not generated. Root `GEMINI.md` stays
for Gemini CLI. The installed validator reports four accepted warnings: root
`AGENTS.md` and `GEMINI.md` are for other hosts (the generated rule is loaded),
commands serve other hosts, and its dedicated manifest overrides `plugin.json`.
Do not use
`agy plugin validate --strict` as a gate.

`skills/` is flat on purpose: loaders only look one level down, so a category
folder would hide every skill inside it.

`python3 -I scripts/check_plugin.py` checks all three groups — shared manifest
fields, closed field sets, declared paths, symlink targets, skill frontmatter,
command pairing, and whether the generated rules copies are stale. It runs in
CI on Ubuntu and macOS with Python 3.10 and 3.14. `make check` also runs the
script and evaluation-harness regressions, the rules sync check, and
Antigravity/Gemini validators when installed. `make check-install` goes further:
it exports the repository with `git archive`, installs that with `agy` into a
throwaway `HOME`, and fails unless all five skills load and the extraction
helper runs from the installed copy — what someone who clones actually gets,
rather than whatever is lying in the working tree. Antigravity's CLI is not on a
public package registry, so unlike the Gemini, Codex and Claude Code jobs it
cannot run in CI; Cursor ships no headless install command at all, so that row
of the support table rests on its manifest schema alone. Missing external tools
are skips.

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

- **Python, stdlib only.** The helpers work offline with no `pip install`.
  Run anything that touches a resume with `python3 -I`: resumes are untrusted
  input and the flag keeps their directory off the import path.
- **No candidate research or uploads.** Python helpers never use the network.
  Skill workflows never search for or upload candidate details or employers.
  The sole fetch exception is a job-post URL supplied by the candidate, as
  stated in `shared/skill-rules.md`.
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
  — and valid because all five skills ship in one plugin. Say "(it ships in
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
   `shared/skill-rules.md` and run `python3 -I scripts/sync_rules.py` —
   never edit a generated copy.
2. Run `python3 -I scripts/check_plugin.py`.
3. Re-run the skill against `examples/sample-resume.txt` and check the output
   still matches `references/report-format.md`.
4. For `resume-review`, verify the quotes:
   `python3 -I skills/resume-review/scripts/check_quotes.py examples/sample-resume.txt <report.md>`
5. Bump `metadata.version` in the skill, and the plugin version in every
   manifest if the change is user-visible.

## The rubric is the source

`skills/resume-review/references/rubric.md` holds the categories, the
calibration and the grade bands, and `references/report-format.md` holds the
section order. Nothing else defines them: this repository is the whole
contract, so a change to either is a change to the review itself and wants a
behaviour scenario rather than a note about keeping two copies in step.

## The vendor list is observable behaviour only

`skills/ats-tailor/scripts/detect_ats.py` holds the host and path patterns, and
`references/ats-parsers.md` holds what each family's form and parser do. Both
are written from the outside: the URL, the form a candidate fills in, the file
types the upload accepts, what the parser puts back on the screen. Nothing in
either is a claim about a vendor's internals, and the reference says in its own
words that the page in front of the candidate overrules it.

So: adding a vendor means adding its host pattern, a test row in
`AtsDetectionChecks`, and a section or a line in the right family — never a
guess about its scoring. A pattern is anchored on a label boundary so a
lookalike host cannot match it; there is a test for that, and it should stay.
The script never fetches a URL, and `test_a_url_is_never_fetched_and_stdin_works`
fails if an import that could appears in it.

The review is one in-session pass on purpose. Splitting it across specialist
sub-agents would buy latency at the cost of the cross-section judgements the
strategy section depends on, which need the whole document in one context.

## Release

The gate is in `CHANGELOG.md`: the behaviour scenarios run on at least two
models with the dated evidence committed under `releases/`, before a tag. A
green CI run establishes packaging, never skill quality.

`releases/` holds two things per tag: the dated evidence from the graded
scenario run, and the notes published with the GitHub release, as
`releases/v<version>.md`. The notes are written here and passed to
`gh release create --notes-file`, so the published text is reviewable in the
repository rather than typed into a web form.

`LISTINGS.md` holds the listing copy and the submission rows, one source for
every host, so the plugin is not described differently in each. It carries the
same rule as the harness wiring: do not guess a submission path, verify it in
the host's own docs.

After publishing or updating `sendilkumarn/whattheresume-skills`, verify each
documented remote installation from a clean directory. Local marketplace paths
and `gemini extensions link` work for local development.

Behavior evaluations are separate from offline CI. See `EVALUATING.md` and
`scripts/run_eval.py`; retain per-expectation evidence and never treat an
unavailable model or an unreviewed answer as passing.

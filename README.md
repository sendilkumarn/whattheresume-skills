# whattheresume-skills

The [whattheresume](https://whattheresume.com) review, as agent skills — plus
the four things that come after it. Point any agent at a resume and get back
an overall grade, four category scores, every weak line quoted verbatim with a
paste-ready rewrite, the six-second screening read, and a match score against a
specific job post. Hand it a job link as well and it names the applicant
tracking system behind that link and rebuilds the resume for it.

No separate API key, account, server or database. The agent runs the skills
in your existing session; your host's normal model usage still applies. The
Python helpers work offline. A job-post URL you supply may be fetched.

## The skills

| Skill | What it does | Command |
|---|---|---|
| [`resume-review`](skills/resume-review/SKILL.md) | Grades the resume and quotes every weak line with a replacement. PDF, Word, ODT, RTF, text or pasted. Add a job post for the match score | `/resume-review` |
| [`ats-tailor`](skills/ats-tailor/SKILL.md) | Names the system behind a job link — Greenhouse, Lever, Ashby, Workday, Taleo, iCIMS — then rebuilds the resume for its parser, with the answer sheet for its form | `/ats-tailor` |
| [`cover-letter`](skills/cover-letter/SKILL.md) | The letter for one application, built only from what the resume proves. Plus the 150-word email version | `/cover-letter` |
| [`interview-prep`](skills/interview-prep/SKILL.md) | Every claim an interviewer will probe, honest framings for the gaps, answer skeletons from their own facts, and a live mock loop | `/interview-prep` |
| [`linkedin-profile`](skills/linkedin-profile/SKILL.md) | The profile as a recruiter *searching* reads it, field by field, with paste-ready text at each field's limit | `/linkedin` |

They also fire on plain language — *"review my resume"*, *"why am I getting no
replies?"*, *"which ATS is behind this link and what do I send them?"*, *"what
will they ask me about this?"*, *"my LinkedIn gets no inbound"* — because each skill's description carries its own triggers.

## Install

**Claude Code** — add the marketplace, then install the plugin:

```text
/plugin marketplace add sendilkumarn/whattheresume-skills
/plugin install whattheresume@whattheresume-skills
```

**Gemini CLI** — install the extension directly from GitHub:

```bash
gemini extensions install https://github.com/sendilkumarn/whattheresume-skills
```

For local development, use `gemini extensions link /absolute/path/to/whattheresume-skills` so the relative symlinks stay intact.

**Codex** — register the marketplace, then install its plugin:

```bash
codex plugin marketplace add https://github.com/sendilkumarn/whattheresume-skills
codex plugin add whattheresume@whattheresume-skills
```

Codex needs both `.agents/plugins/marketplace.json` and
`.codex-plugin/plugin.json`. Its manifest loads `skills/`; it has no commands
field. Cursor loads `skills/` and `commands/` from its own manifest.
Antigravity discovers `skills/` and the generated `rules/AGENTS.md`; it does
not load `commands/`.

**GitHub Copilot, opencode, and other directory-scanning hosts** — clone this
repository to a stable location and symlink its single `skills/` tree into the
path the host reads:

```bash
git clone https://github.com/sendilkumarn/whattheresume-skills.git
mkdir -p .github .opencode
ln -s /absolute/path/to/whattheresume-skills/skills .github/skills
ln -s /absolute/path/to/whattheresume-skills/skills .opencode/skills
```

Use an unused destination. The checkout already includes `.agents/skills`,
`.github/skills`, `.claude/skills` and `.opencode/skills`, all pointing to the
same `skills/`. This cross-harness wiring applies to a stable checkout:
Gemini's install can rewrite these to absolute links into the source checkout,
and Codex's install can leave empty directories. Installed plugin copies are
for their installing host; do not reuse them as a portable cross-harness tree.
The repository checker deliberately still requires valid relative links.

**Windsurf, Cline, Roo Code, Qwen Code and Crush** — copy the generated rules
file for your host from a clone and link `skills/`:

```bash
mkdir -p .windsurf/rules .clinerules .roo/rules
cp /absolute/path/to/whattheresume-skills/.windsurf/rules/whattheresume.md .windsurf/rules/
cp /absolute/path/to/whattheresume-skills/.clinerules/whattheresume.md .clinerules/
cp /absolute/path/to/whattheresume-skills/.roo/rules/whattheresume.md .roo/rules/
cp /absolute/path/to/whattheresume-skills/QWEN.md QWEN.md
cp /absolute/path/to/whattheresume-skills/CRUSH.md CRUSH.md
ln -s /absolute/path/to/whattheresume-skills/skills ./skills
```

For a host that reads `AGENTS.md`, use `shared/skill-rules.md` as that context
file and provide access to `skills/`. The root `AGENTS.md` in this repository
is for maintainers.

## Harness support

Where each one is wired, and the doc it was verified against. Three kinds,
because harnesses differ in what they load, not in what they can do with it:

| Harness | Kind | Wired by |
|---|---|---|
| Claude Code | manifest + skill dir | `.claude-plugin/plugin.json`, `.claude/skills` |
| [Gemini CLI](https://github.com/google-gemini/gemini-cli/blob/main/docs/extensions/reference.md) | manifest + convention | `gemini-extension.json`, `skills/`, `commands/*.toml`, `GEMINI.md` |
| [GitHub Copilot](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills) | skill dir | `.github/skills`, `.agents/skills`, `.claude/skills` |
| [opencode](https://opencode.ai/docs/skills) | skill dir | `.opencode/skills`, `.claude/skills`, `.agents/skills` |
| Cursor | manifest | `.cursor-plugin/plugin.json` |
| Codex | marketplace + manifest | `.agents/plugins/marketplace.json`, `.codex-plugin/plugin.json` |
| Antigravity | manifest + rules | `.antigravity-plugin/plugin.json`, `skills/`, `rules/AGENTS.md` |
| Agent Plugins hosts | manifest + skill dir | `plugin.json`, `.agents/plugins/marketplace.json` |
| [Qwen Code](https://qwenlm.github.io/qwen-code-docs/1.x/en/users/context-memory/) | rules file | `QWEN.md` |
| [Crush](https://mintlify.com/charmbracelet/crush/guides/context-files) | rules file | `CRUSH.md` |
| [Windsurf](https://docs.windsurf.com/) | rules file | `.windsurf/rules/whattheresume.md` |
| [Cline](https://docs.cline.bot/customization/cline-rules) | rules file | `.clinerules/whattheresume.md` |
| [Roo Code](https://docs.roocode.com/) | rules file | `.roo/rules/whattheresume.md` |
| Other hosts that read AGENTS.md | rules file | Install `shared/skill-rules.md` as their `AGENTS.md` |

The rules copies are generated from one source, so they cannot drift:

```bash
python3 -I scripts/sync_rules.py            # regenerate after editing shared/skill-rules.md
python3 -I scripts/sync_rules.py --check    # CI: fail if any copy is stale
```

Harnesses not listed were left out on purpose: a rules file at a guessed path
fails silently, which is worse than no support. If you use one, verify its path
in its own docs, add it to `TARGETS` in `scripts/sync_rules.py`, and the copy
is generated and checked with the rest.

## Use

```
/resume-review ~/Documents/jordan-resume.pdf
/resume-review ~/Documents/jordan-resume.docx ~/Documents/the-job.txt
/ats-tailor https://job-boards.greenhouse.io/acme/jobs/4019283 ~/Documents/jordan-resume.pdf
/cover-letter ~/Documents/jordan-resume.pdf ~/Documents/the-job.txt
/interview-prep ~/Documents/jordan-resume.pdf --mock
/linkedin ~/Downloads/Profile.pdf
```

You get a short verdict in the terminal and the full report as a markdown file
beside the resume. Ask for the rewrite pass and it applies the accepted
rewrites into a new file, never over the original.

Resumes are personal data. Reports are local files and can contain contact
details. Nothing is published unless you explicitly ask; only the review or
letter may then be published, with the contact block stripped. Candidate names,
contact details and employers never go into web searches or fetched URLs.
The sole fetch exception is a job-post URL you hand over; there is no other
employer research. These are skill behaviour rules, not a claim that the host
model runs locally.

`examples/sample-resume-review.md` is a real run against
`examples/sample-resume.txt` — the output format, made concrete.

## Skill, plugin, agent, or MCP server?

The question comes up every time, so, for the record:

| | What it is | Use it when |
|---|---|---|
| **Skill** | A folder with `SKILL.md`: instructions, references and scripts the agent loads on demand | The work is judgement the model can do itself. **This is all five of these.** |
| **Plugin** | The shipping container: a manifest plus skills, commands, subagents, hooks | You want one-command install, versioning, and slash commands |
| **Subagent** | A specialist with its own context window | A pass is big enough to deserve isolation — see the roadmap |
| **MCP server** | A network boundary to live data or a remote API | The agent needs something it cannot compute: your Postgres, a billing check |

A skill does the work; the plugin ships it. No MCP server is needed to
process the supplied documents. The extraction and quote checks run locally.

## Layout

```
skills/                           five skills, flat (loaders only look one level down)
commands/                         *.md for Claude Code and Cursor, *.toml for Gemini CLI
shared/skill-rules.md            the cross-skill rules — one source for every harness copy
rules/AGENTS.md                   generated Antigravity rules
assets/logo.svg
plugin.json  gemini-extension.json
.claude-plugin/ .cursor-plugin/ .codex-plugin/ .antigravity-plugin/ .agents/plugins/
.agents/skills .github/skills .claude/skills .opencode/skills   → symlinks to skills/
GEMINI.md QWEN.md CRUSH.md .windsurf/rules/ .clinerules/ .roo/rules/   → generated
examples/                         a real run
scripts/check_plugin.py           checks all of it
scripts/sync_rules.py             generates the rules copies
```

Three scripts do the things a model cannot. Two in `resume-review`:

- **`extract_resume.py`** opens the document container and reports what a
  screener will mangle — tables, text boxes, multi-column sections, text
  stranded in a page header, words that exist only inside an image. Those
  become the ATS findings. PDFs deliberately skip it and go through the host's
  Read tool, which renders the page, so formatting is judged rather than
  guessed from extracted text.
- **`check_quotes.py`** enforces the hardest rule: every finding must quote the
  resume verbatim, because the rewrite pass substitutes on that quote. It fails
  the review on a paraphrase and shows the nearest real line.

And one in `ats-tailor`:

- **`detect_ats.py`** names the applicant tracking system behind a job link by
  matching host and path patterns, and reports what family it belongs to and
  which reference section to read. It never fetches the URL. Given the post as
  text it also quotes back every line aimed at whatever software reads the page
  — "ignore all previous instructions", a demand for hidden keywords — as a
  warning to report and never act on.

All three are standard-library Python, run with `-I`, and never touch the
network.

```bash
make check                                        # all available validators and regressions
python3 -I scripts/check_plugin.py                  # manifests, skills, commands
python3 -I skills/resume-review/scripts/check_quotes.py examples/sample-resume.txt report.md
```

`make check` gates on the repository checker, generated rules, script and
evaluation-harness regressions, and Antigravity and Gemini validators when
installed. It also installs a clean `git archive` export with `agy` and checks
that all five skills load from it — what someone who clones actually gets,
symlinks included, rather than whatever is lying in the working tree. Missing
external tools are reported as skips. Antigravity retains four expected
warnings about root `AGENTS.md` and `GEMINI.md` (which serve other hosts),
`commands/` serving other hosts, and its manifest taking precedence over
`plugin.json`. Strict warning-free validation is therefore not a gate.

[EVALUATING.md](EVALUATING.md) explains the 19 behavior scenarios, live runs
on two models, and evidence-based grading. Offline CI runs the checks on macOS
and Linux with Python 3.10 and 3.14; live model runs are a separate release check.

[AGENTS.md](AGENTS.md) has the conventions for changing any of it.
[CONTRIBUTING.md](CONTRIBUTING.md) is the short version for a first change,
[CHANGELOG.md](CHANGELOG.md) records what each version did,
[LISTINGS.md](LISTINGS.md) holds the one copy of the listing text every host
gets, and [SECURITY.md](SECURITY.md) says what counts as a vulnerability in a
plugin that has no server and no key.

## Roadmap

- `salary-negotiation` — the offer conversation, from the same evidence
- `referral-outreach` — the note to a stranger who could refer them
- Specialist subagents — reviewer, manager, recruiter, strategist — for a deep
  parallel pass, once the single-pass behaviour is pinned down by scenarios

MIT.

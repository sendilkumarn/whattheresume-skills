# whattheresume-skills

The [whattheresume](https://whattheresume.com) review, as agent skills — plus
the three things that come after it. Point any agent at a resume and get back
an overall grade, four category scores, every weak line quoted verbatim with a
paste-ready rewrite, the six-second screening read, and a match score against a
specific job post.

No API key, no server, no database. The agent *is* the model, so the review
runs wherever the skills are installed, offline, for free.

## The skills

| Skill | What it does | Command |
|---|---|---|
| [`resume-review`](skills/resume-review/SKILL.md) | Grades the resume and quotes every weak line with a replacement. PDF, Word, ODT, RTF, text or pasted. Add a job post for the match score | `/resume` |
| [`cover-letter`](skills/cover-letter/SKILL.md) | The letter for one application, built only from what the resume proves. Plus the 150-word email version | `/cover-letter` |
| [`interview-prep`](skills/interview-prep/SKILL.md) | Every claim an interviewer will probe, honest framings for the gaps, answer skeletons from their own facts, and a live mock loop | `/interview-prep` |
| [`linkedin-profile`](skills/linkedin-profile/SKILL.md) | The profile as a recruiter *searching* reads it, field by field, with paste-ready text at each field's limit | `/linkedin` |

They also fire on plain language — *"review my resume"*, *"why am I getting no
replies?"*, *"what will they ask me about this?"*, *"my LinkedIn gets no
inbound"* — because each skill's description carries its own triggers.

## Install

**Claude Code**

```bash
/plugin marketplace add sendilkumarn/whattheresume-skills
/plugin install whattheresume
```

**Gemini CLI**

```bash
gemini extensions install https://github.com/sendilkumarn/whattheresume-skills
```

**GitHub Copilot, opencode, and anything else that scans for `SKILL.md`**

```bash
git clone https://github.com/sendilkumarn/whattheresume-skills
cp -r whattheresume-skills/skills/* ~/.copilot/skills/        # Copilot, personal
cp -r whattheresume-skills/skills/* .github/skills/           # Copilot, one repo
cp -r whattheresume-skills/skills/* ~/.config/opencode/skills/ # opencode, global
cp -r whattheresume-skills/skills/* .opencode/skills/         # opencode, one project
cp -r whattheresume-skills/skills/* ~/.claude/skills/         # Claude Code, all projects
```

**Cursor, Codex, Antigravity**

The manifest each one reads is already in the repo, pointing at the same
`skills/` and `commands/`. Add this repo as a plugin source in whichever you
use; the install flow moves between versions, so follow the host's current
plugin docs rather than a command pasted here.

**Windsurf, Cline, Roo Code, Qwen Code, Crush, and other rules-file agents**

These load one markdown file rather than scanning for skills, so copy the rules
file to the path yours reads and the skills alongside it:

```bash
cp whattheresume-skills/rules/using-whattheresume.md .windsurf/rules/   # Windsurf
cp whattheresume-skills/rules/using-whattheresume.md .clinerules/       # Cline
cp whattheresume-skills/rules/using-whattheresume.md .roo/rules/        # Roo Code
cp whattheresume-skills/rules/using-whattheresume.md QWEN.md            # Qwen Code
cp whattheresume-skills/rules/using-whattheresume.md CRUSH.md           # Crush
cp -r whattheresume-skills/skills ./skills                              # the skills it points at
```

For any harness not listed: if it reads `AGENTS.md`, the rules file's content
works there too; if it scans a skills directory, copy `skills/` into it.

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
| Codex | manifest | `.codex-plugin/plugin.json` |
| Antigravity | manifest | `.antigravity-plugin/plugin.json` |
| Agent Plugins hosts | manifest + skill dir | `plugin.json`, `.agents/plugins/marketplace.json` |
| [Qwen Code](https://qwenlm.github.io/qwen-code-docs/1.x/en/users/context-memory/) | rules file | `QWEN.md` |
| [Crush](https://mintlify.com/charmbracelet/crush/guides/context-files) | rules file | `CRUSH.md` |
| [Windsurf](https://docs.windsurf.com/) | rules file | `.windsurf/rules/whattheresume.md` |
| [Cline](https://docs.cline.bot/customization/cline-rules) | rules file | `.clinerules/whattheresume.md` |
| [Roo Code](https://docs.roocode.com/) | rules file | `.roo/rules/whattheresume.md` |
| Amp, Zed, Jules, Aider, anything AGENTS.md | rules file | `AGENTS.md` → the rules file |

The rules copies are generated from one source, so they cannot drift:

```bash
python3 -I scripts/sync_rules.py            # regenerate after editing rules/using-whattheresume.md
python3 -I scripts/sync_rules.py --check    # CI: fail if any copy is stale
```

Harnesses not listed were left out on purpose: a rules file at a guessed path
fails silently, which is worse than no support. If you use one, verify its path
in its own docs, add it to `TARGETS` in `scripts/sync_rules.py`, and the copy
is generated and checked with the rest.

## Use

```
/resume ~/Documents/jordan-resume.pdf
/resume ~/Documents/jordan-resume.docx ~/Documents/the-job.txt
/cover-letter ~/Documents/jordan-resume.pdf ~/Documents/the-job.txt
/interview-prep ~/Documents/jordan-resume.pdf --mock
/linkedin ~/Downloads/Profile.pdf
```

You get a short verdict in the terminal and the full report as a markdown file
beside the resume. Ask for the rewrite pass and it applies the accepted
rewrites into a new file, never over the original.

Resumes are personal data, so the skills keep everything local: nothing is
published, pasted or searched for unless you ask. That includes the company —
no skill here will search for an employer, which is what turns a quiet job
search into a logged one.

`examples/sample-resume-review.md` is a real run against
`examples/sample-resume.txt` — the output format, made concrete.

## Skill, plugin, agent, or MCP server?

The question comes up every time, so, for the record:

| | What it is | Use it when |
|---|---|---|
| **Skill** | A folder with `SKILL.md`: instructions, references and scripts the agent loads on demand | The work is judgement the model can do itself. **This is all four of these.** |
| **Plugin** | The shipping container: a manifest plus skills, commands, subagents, hooks | You want one-command install, versioning, and slash commands |
| **Subagent** | A specialist with its own context window | A pass is big enough to deserve isolation — see the roadmap |
| **MCP server** | A network boundary to live data or a remote API | The agent needs something it cannot compute: your Postgres, a billing check |

A skill does the work; the plugin exists only to ship it. An MCP server would
be the wrong tool here — none of this needs data the documents do not already
contain, and a resume should not cross a network boundary to be read.

## Layout

```
skills/                           four skills, flat (loaders only look one level down)
commands/                         *.md for Claude Code and Cursor, *.toml for Gemini CLI
rules/using-whattheresume.md      the cross-skill rules — one source for every harness copy
assets/logo.svg
plugin.json  gemini-extension.json
.claude-plugin/ .cursor-plugin/ .codex-plugin/ .antigravity-plugin/ .agents/plugins/
.agents/skills .github/skills .claude/skills .opencode/skills   → symlinks to skills/
GEMINI.md QWEN.md CRUSH.md .windsurf/rules/ .clinerules/ .roo/rules/   → generated
examples/                         a real run
scripts/check_plugin.py           checks all of it
scripts/sync_rules.py             generates the rules copies
```

Two scripts in `resume-review` do the things a model cannot:

- **`extract_resume.py`** opens the document container and reports what a
  screener will mangle — tables, text boxes, multi-column sections, text
  stranded in a page header, words that exist only inside an image. Those
  become the ATS findings. PDFs deliberately skip it and go through the host's
  Read tool, which renders the page, so formatting is judged rather than
  guessed from extracted text.
- **`check_quotes.py`** enforces the hardest rule: every finding must quote the
  resume verbatim, because the rewrite pass substitutes on that quote. It fails
  the review on a paraphrase and shows the nearest real line.

Both are standard-library Python, run with `-I`, and never touch the network.

```bash
python3 -I scripts/check_plugin.py                  # manifests, skills, commands
python3 -I skills/resume-review/scripts/check_quotes.py examples/sample-resume.txt report.md
```

[AGENTS.md](AGENTS.md) has the conventions for changing any of it, including
the table that keeps the rubric in step with the app's
`lib/report-schema.ts` and `lib/providers/prompt.ts`.

## Roadmap

- `salary-negotiation` — the offer conversation, from the same evidence
- `referral-outreach` — the note to a stranger who could refer them
- Specialist subagents mirroring the app's `lib/providers/subagent-schemas.ts`
  (reviewer, manager, recruiter, strategist, merger) for a deep parallel pass

MIT.

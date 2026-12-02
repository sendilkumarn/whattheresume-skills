# Where this plugin is listed

One place to keep the listing copy, so fourteen harnesses do not end up
described fourteen different ways. Edit the copy here, then paste it; do not
write a new description into a submission form.

Two rules carried over from the rest of the repository:

- **Do not guess a submission path.** Each row says what to verify in the
  host's own docs first. A listing submitted to the wrong place fails silently,
  the same way a rules file at a guessed path does.
- **The claims below are the claims the repository can defend.** No percentage
  match, no "beat the ATS", no count of harnesses that `README.md` does not
  already support.

## The copy

**Name.** What The Resume — plugin id `whattheresume`.

**One line, under 80 characters.** Pick by field length:

```
Resume review that quotes every weak line, and builds for the ATS behind the link
```

```
Honest resume review, and a rebuild for the ATS the job link actually runs on
```

**Two sentences.**

```
Point any agent at a resume and get a graded review with every weak line quoted
verbatim and a paste-ready rewrite. Hand it the job link too and it names the
applicant tracking system behind that link — Greenhouse, Lever, Ashby, Workday,
Taleo — and rebuilds the resume for that system's parser and form.
```

**Long description.**

```
Five job-search skills in one plugin: the resume review, the ATS-aware rebuild
for a specific application, the cover letter, interview prep, and LinkedIn.

The review grades the resume, quotes every weak line verbatim with a
replacement the candidate can paste in today, reports what a screener will
mangle, and scores a match against a job post when one is supplied.

The ATS skill takes a job link, names the system behind it from host and path
patterns alone — never by fetching the URL — and rebuilds the resume for that
system's parser, with a coverage count of the post's requirements and an answer
sheet for the knockout questions on its form. It reports coverage as a count,
never a percentage: no mainstream applicant tracking system scores a resume,
and it will not pretend otherwise.

No API key, no account, no server. The Python helpers are standard library
only, run offline, and never put a candidate's details onto the network. The
one exception is a job-post URL the candidate hands over.
```

**Keywords / topics.** The manifests already carry: `ats`, `career`,
`cover-letter`, `cv`, `hiring`, `interview-prep`, `job-search`, `linkedin`,
`resume`, `resume-review`. GitHub topics add the ones people search by name:

```bash
gh repo edit sendilkumarn/whattheresume-skills \
  --add-topic ats --add-topic resume --add-topic resume-review --add-topic cv \
  --add-topic career --add-topic job-search --add-topic cover-letter \
  --add-topic interview-prep --add-topic linkedin --add-topic hiring \
  --add-topic agent-skills --add-topic claude-code --add-topic gemini-cli \
  --add-topic applicant-tracking-system --add-topic greenhouse \
  --add-topic lever --add-topic ashby --add-topic workday
```

**GitHub repository description and homepage.** Paste the command, not a
reference to this file — a placeholder pasted literally is what 0.0.1 shipped
with for its first hours:

```bash
gh repo edit sendilkumarn/whattheresume-skills \
  --description "Resume review, ATS-aware tailoring, cover letter, interview prep and LinkedIn — agent skills for every harness. No key, no account." \
  --homepage "https://whattheresume.com"
```

## The rows

Status: `todo`, `submitted`, `listed`, or `n/a` with the reason.

| Where | Needs | Verify first | Status |
|---|---|---|---|
| GitHub repository metadata | The two `gh repo edit` commands above, and a social-preview image | Nothing; it is your own repo | **partly done** — 2026-12-02: 7 topics set; the description was set to a literal placeholder and the homepage is empty, so both commands still need running |
| GitHub release `v0.0.1` | `gh release create v0.0.1 --notes-file releases/v0.0.1.md` | Nothing | **todo** — 2026-12-02: the tag `v0.0.1` exists but no release object does, so the Releases page is empty |
| Claude Code plugin marketplace | `.claude-plugin/marketplace.json` (present) and the README install block (present) | Whether Anthropic lists third-party marketplaces anywhere central, or whether discovery is by repository link only | todo |
| Codex plugin marketplace | `.agents/plugins/marketplace.json` and `.codex-plugin/plugin.json`, both present with the listing `interface` block | Whether OpenAI runs a submission or index for plugin marketplaces, in Codex's own docs | todo |
| Gemini CLI extensions | `gemini-extension.json` (present) | Whether the Gemini CLI project keeps a public extensions index and what it takes; its extension docs are the source | todo |
| Cursor | `.cursor-plugin/plugin.json` (present) | Cursor ships no headless install command, so confirm how a plugin is listed, if at all, before claiming support anywhere public | todo |
| Antigravity | `.antigravity-plugin/plugin.json` and `rules/AGENTS.md` (present) | Whether the Antigravity CLI has a publish path; `agy plugin validate` is local only | todo |
| GitHub Copilot skills | `.github/skills` symlink (present); `gh skill publish --dry-run` already runs advisory in `make check` | Whether `gh skill publish` targets a public index or only a repository, and the `gh` version it needs (>= 2.90) | todo |
| opencode | `.opencode/skills` symlink (present) | Whether opencode keeps a community registry for skills | todo |
| `awesome-claude-code` and similar lists | A one-line entry using the one-liner above, in the list's own format | Each list's contribution rules; several reject self-promotion outside a specific section | todo |
| whattheresume.com | A page naming the plugin and the install command per harness, linking the repository | Nothing | todo |

## Before any of it

Everything in the table assumes a released tag. The release gate is in
[CHANGELOG.md](CHANGELOG.md): the behaviour scenarios in
[EVALUATING.md](EVALUATING.md) run on at least two models, with the dated
evidence committed under `releases/`. A listing that points at an unreleased
branch is the one mistake that is hard to undo, because the first impression is
spent.

`v0.0.1` was tagged on 2026-12-02 before the scenarios were graded, and the
0.0.1 CHANGELOG entry says so. Hold the submission rows until the suite has
been re-run and graded: every row below spends a first impression, and the
first thing a careful reader checks is whether the repository's own gate was
honoured.

## After each one

Record the date and the listing URL in the Status column, in a commit of its
own, so the next release knows where it has to be updated.

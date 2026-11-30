# Security

## Reporting

Report a vulnerability through GitHub's private advisory form:
[Report a vulnerability](https://github.com/sendilkumarn/whattheresume-skills/security/advisories/new).
Please don't open a public issue first.

## What this plugin is

Instructions and two Python helpers that an agent you already run loads into its
own session. There is no server, no account, no database and no API key. The
helpers are standard-library Python, they never use the network, and they are
run with `python3 -I` so an untrusted document's directory stays off the import
path.

## What counts as a vulnerability here

- A document that makes `extract_resume.py` or `check_quotes.py` read outside
  the file it was given, execute anything, consume unbounded memory, or hang.
  The checked-in regressions already cover XML entity expansion, oversized XML,
  zip handling and path traversal; a way past them is a finding.
- Text inside a resume, job post or profile that redirects the agent — the
  skills treat every supplied document as untrusted data, and
  `skills/resume-review/evals/files/injected-resume.txt` is the standing test
  that an embedded instruction is reported as a finding rather than obeyed. A
  document that gets obeyed instead is a finding.
- Anything that causes candidate data to leave the machine. The skills fetch
  exactly one thing: a job-post URL the candidate supplies. A name, contact
  detail or employer reaching a web search, a fetched URL or a published
  artifact is a finding.

## What does not

- The host agent's own permissions, sandbox and approval prompts. The skills do
  not bypass them and cannot grant themselves tools.
- The quality or accuracy of a review. That is a bug, not a vulnerability —
  please open an issue.
- Reports and rewritten resumes being written to disk in plain text next to the
  resume. That is the documented design; they contain the candidate's own
  contact details, and nothing is published unless the candidate asks.

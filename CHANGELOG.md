# Changelog

Notable changes to this plugin. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the version is
the one carried by every manifest and by each skill's `metadata.version`.

A release is not cut until the behaviour scenarios in [EVALUATING.md](EVALUATING.md)
have been run on at least two models and the dated evidence is committed under
`releases/`. A green CI run establishes packaging, never skill quality.

## [Unreleased]

## [0.0.1] — unreleased

First release: the four job-search skills, packaged for every harness listed in
the README's support table.

### Added

- `resume-review` — grades the resume, quotes every weak line with a
  paste-ready replacement, reports what a screener will mangle, and scores a
  match against a job post when one is supplied.
- `cover-letter`, `interview-prep`, `linkedin-profile` — the three deliverables
  that follow the review, each built only from what the resume proves.
- One `skills/` tree reaching fourteen harnesses through three kinds of wiring:
  plugin manifests, `SKILL.md` directory symlinks, and rules files generated
  from the single `shared/skill-rules.md`.
- `extract_resume.py` and `check_quotes.py`: stdlib-only, offline, and run with
  `-I` because a resume is untrusted input.
- 15 behaviour scenarios with 76 expectations, and a runner that refuses to
  record a pass without evidence.
- `make check` — manifests, generated rules, script and harness regressions,
  and the external host validators that happen to be installed.

[Unreleased]: https://github.com/sendilkumarn/whattheresume-skills/compare/v0.0.1...HEAD
[0.0.1]: https://github.com/sendilkumarn/whattheresume-skills/releases/tag/v0.0.1

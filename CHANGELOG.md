# Changelog

Notable changes to this plugin. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the version is
the one carried by every manifest and by each skill's `metadata.version`.

A release is not cut until the behaviour scenarios in [EVALUATING.md](EVALUATING.md)
have been run on at least two models and the dated evidence is committed under
`releases/`. A green CI run establishes packaging, never skill quality.

## [Unreleased]

## [0.0.1] — 2026-12-02

First release: the five job-search skills, packaged for every harness listed in
the README's support table.

The gate above was not met for this tag. The 19 scenarios were run on two
models, but the run was lost before any expectation was graded, so no evidence
was committed for 0.0.1 and none is claimed. The published notes are in
`releases/v0.0.1.md`. The suite is to be re-run and graded, and the evidence
committed, before the next tag.

### Added

- `resume-review` — grades the resume, quotes every weak line with a
  paste-ready replacement, reports what a screener will mangle, and scores a
  match against a job post when one is supplied.
- `ats-tailor` — names the applicant tracking system behind a job link from
  host and path patterns alone, reads what that family's form and parser
  actually do, and rebuilds the resume for it with a term map, a coverage count
  and an answer sheet for the knockout questions. It reports what a job post
  aims at the software reading it, and never acts on it.
- `cover-letter`, `interview-prep`, `linkedin-profile` — the three deliverables
  that follow the review, each built only from what the resume proves.
- One `skills/` tree reaching fourteen harnesses through three kinds of wiring:
  plugin manifests, `SKILL.md` directory symlinks, and rules files generated
  from the single `shared/skill-rules.md`.
- `extract_resume.py`, `check_quotes.py` and `detect_ats.py`: stdlib-only,
  offline, and run with `-I` because a resume and a job post are untrusted
  input. `detect_ats.py` matches a job link against host and path patterns and
  never fetches it.
- 19 behaviour scenarios with 103 expectations, and a runner that refuses to
  record a pass without evidence.
- `make check` — manifests, generated rules, script and harness regressions,
  and the external host validators that happen to be installed.

[Unreleased]: https://github.com/sendilkumarn/whattheresume-skills/compare/v0.0.1...HEAD
[0.0.1]: https://github.com/sendilkumarn/whattheresume-skills/releases/tag/v0.0.1

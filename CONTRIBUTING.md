# Contributing

Thanks for looking. The one thing to know before anything else:

```bash
make check
```

That runs every validator this repository is held to — manifests, the generated
rules copies, the script and harness regressions, and the external host
validators you happen to have installed. A missing external tool is reported as
a skip, never a failure, so a clean machine with only Python passes.

[AGENTS.md](AGENTS.md) is the real guide: the layout, why the harness wiring is
split three ways, and the conventions a change has to keep. The short version:

- **Python, stdlib only.** The helpers work offline with no `pip install`.
  Anything that touches a resume runs with `python3 -I`.
- **Never hand-edit a generated rules file.** Edit `shared/skill-rules.md` and
  run `python3 -I scripts/sync_rules.py`. The header on each copy says so, and
  `make check` fails on a stale one.
- **Never copy `skills/`.** A second tree drifts; symlink it.
- **`SKILL.md` stays short** — it is the workflow. Rubrics, craft rules and
  output templates belong in `references/`.
- **Commands come in pairs**: every `commands/x.md` has an `x.toml` twin.

## Changing a skill

Follow the checklist in [AGENTS.md](AGENTS.md#changing-a-skill): edit the
`SKILL.md` or its references, run the checks, re-run the skill against
`examples/sample-resume.txt`, verify the quotes with `check_quotes.py`, and bump
`metadata.version`.

## Changing behaviour

Model behaviour is not covered by CI. If your change affects what the model
writes or decides, add or update a scenario under `skills/<skill>/evals/` and
run it on a live model — see [EVALUATING.md](EVALUATING.md). Every scenario in
this repository targets a failure the plugin has actually exhibited, so please
don't add smoke tests, and please don't weaken an expectation to turn a run
green.

## Adding a harness

Find out from its own docs which of the three kinds it is. Do not guess a path:
a rules file at the wrong path fails silently, which is worse than no support at
all. [AGENTS.md](AGENTS.md#adding-a-harness) has the three-step recipe, and the
README's support table records the doc each harness was verified against.

## Fixtures and privacy

Every fixture in this repository is synthetic. Never commit a real resume, a
real job post, or a report written about one — `.gitignore` already excludes the
filenames the skills produce, but the responsibility is yours. The eval runner
has no option for a candidate's own file on purpose.

## Reporting a problem

Say which harness, which skill, and what you expected instead. For a wrong
review, the most useful report is the resume line and the finding quoted side by
side — with the resume anonymised.

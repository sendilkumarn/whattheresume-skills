# The report

1. [In the conversation](#in-the-conversation)
2. [The file](#the-file)
3. [Rules for the file](#rules-for-the-file)

Two deliverables: a short summary in the conversation, and the full report as a
markdown file they can work through.

## In the conversation

Short. They can read the file for detail; what they need here is the verdict
and where to start.

```
**62/100 · C — Needs work** · reviewed as senior backend engineer

> Solid platform experience hidden behind bullets that describe duties
> instead of results.

Impact & Scale 48 · Domain Mastery 71 · Ownership & Execution 64 · Learning Agility 66

Do these first:
1. Rewrite the four Acme bullets to lead with the outcome — all four currently start with "Responsible for".
2. Move the Kafka migration to the top of that role; it is the strongest thing on the page and it is last.
3. Cut the summary or make it specific — three lines currently prove nothing.

Full report with every quote and rewrite: ./jordan-reyes-resume-review.md
```

Then offer the rewrite pass in one line. Do not restate the findings in the
conversation — the file holds them, and repeating them buries the three fixes
that matter.

## The file

`<resume-basename>-review.md`, written beside the resume. Sections in this
order; drop any section that does not apply rather than padding it.

````markdown
# Resume review — {name from the resume, or the filename}

{YYYY-MM-DD} · Reviewed as: **{inferred role and seniority}** · Source: {file name or "pasted text"}

## {score}/100 · {grade} — {verdict: Send it | Close | Needs work | Rework it | Start over}

> {headline: the one sentence a hiring manager would say after ten seconds}

{Two or three sentences on where this resume stands. Your verdict, never the
candidate's own summary copied back.}

## Scorecard

| | Score | Verdict | Why |
|---|---|---|---|
| Impact & Scale | {n} | {three to six words} | {one or two sentences of evidence} |
| Domain Mastery | {n} | | |
| Ownership & Execution | {n} | | |
| Learning Agility | {n} | | |
| **Against the role** | {n} | | {only with a job post or target role} |

## Do these first

1. {The action, specific enough to start now}
2. …

## Findings

### 1. {Where it is — e.g. "Experience — Acme Corp"} · {critical | important | polish}

> {The text, copied verbatim from the resume}

**Problem.** {What is wrong, one or two sentences.}

**Rewrite.**
> {The replacement line, paste-ready.}

### 2. …

## What's working

- > {verbatim line that lands}

  {Why it works, one sentence.}

- > {a quote that takes two lines on the page — first line}
  > {its second line, the `>` indented to sit under the first}

  {Why it works, one sentence.}

## The six-second screen

**What a recruiter walks away believing.** {One or two sentences.}

**Does it survive the screen?** {One sentence.}

**Automated screening: {Parses cleanly | At risk}**

- {Each concrete structural risk, or "Nothing structural at risk." Nothing vague.}

## Against the job post

*{Role title and company, if known}* — **{n}/100**

{One sentence on whether this application is worth sending as it stands.}

**The biggest lever:** {the single change that would most improve the odds here}

### Already proved

| Requirement | Your evidence |
|---|---|
| {from the post} | {the resume text that satisfies it} |

### Gaps

| Requirement | | How to close it |
|---|---|---|
| {from the post} | {critical \| important \| polish} | {close it, or reframe it honestly} |

### Terms the post uses that your resume never does

{Comma-separated. Add only where true — note that explicitly.}

## Strategy

**Positioning.** {The one story this resume should tell, two or three sentences.}

**Lead with.**
- {What to move up, and why it wins}

**Cut or bury.**
- {What to lose, and what it currently costs}

**Roles you genuinely win.**
- {Role or company type}

**Interview risk.** {What they will probe hardest, and how to be ready.}
````

## Rules for the file

- Every finding quotes the resume verbatim, in a blockquote, so the candidate
  can find the line by searching for it.
- **The blockquote directly under a finding heading is the verbatim quote, and
  it holds the quote and nothing else** — no ellipsis, no commentary, no
  `*(note)*`. It is the text the rewrite pass substitutes on, so anything extra
  in it breaks the substitution and the quote check. A quote that takes two
  lines on the page is two `>` lines, still nothing else.
- **Two `>` lines are one line that wrapped, never two bullets.** Where a
  finding covers two separate lines of the resume, put a bare `>` line between
  them so each is its own quote:

  ```
  > Participated in code reviews and agile ceremonies
  >
  > Utilized various technologies to solve complex problems
  ```

  Run together, they become a line the resume does not contain — the bullet
  marker between them is missing — so the substitution has no target and the
  quote check fails on text the candidate can see with their own eyes.
- A note that belongs with a rewrite goes in its own chunk of the rewrite
  blockquote, separated from the pasteable text by a bare `>` line, so the two
  are never one run:

  ```
  > Infrastructure: AWS (ECS, RDS, S3), Docker, Jenkins
  >
  > *(delete the "Other" line entirely)*
  ```

- A strength quote is `- > line`, continued on indented `> ` lines where the
  quote runs to more than one line of the page, then a blank line and the one
  sentence on why it works.
- Every finding has a rewrite. No exceptions, no "consider revising".
- Findings run most severe first, not in page order.
- No section invented to look thorough. No job-post section without a job post.
- **1,200 words of prose, maximum.** Prose is every word outside the
  blockquotes, the tables and the headings: the verdict paragraph, the numbered
  fixes, each **Problem.**, the sentences under "What's working", the screening
  answers, the strategy. The quotes and rewrites are the content and do not
  count; the commentary around them does, and it is the part that grows. Count
  it before handing the file over.

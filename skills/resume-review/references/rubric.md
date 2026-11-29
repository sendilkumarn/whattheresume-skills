# The rubric

1. [The one standard: the role it is aiming at](#the-one-standard-the-role-it-is-aiming-at)
2. [The four categories](#the-four-categories)
3. [Scoring calibration](#scoring-calibration)
4. [Grade bands](#grade-bands)
5. [Finding severity](#finding-severity)
6. [The screening read](#the-screening-read)
7. [With a job post: the two extra dimensions](#with-a-job-post-the-two-extra-dimensions)
8. [The strategy read](#the-strategy-read)

How to score a resume, and what the scores mean. Read this before putting a
number on anything.

## The one standard: the role it is aiming at

Infer the role and seniority from the document itself — "senior backend
engineer", "first product designer at a seed startup", "new-grad data analyst"
— and judge everything against that. A staff engineer and a new graduate are
not held to the same bar, and a resume that is excellent for one is a failure
for the other.

Judge each category on evidence in the document, not on how the resume
describes itself. A candidate who claims ownership without shipping anything
scores low on ownership. A long tool list with no depth scores low on domain
mastery.

## The four categories

Each is scored 0-100 on its own, with one or two sentences of evidence quoting
or pointing at the actual page.

### Impact & Scale
Do results carry numbers and magnitude — how much changed, for how many, at
what size?

| Scores low | Scores high |
|---|---|
| Duties, not outcomes: "responsible for the billing service" | Outcome with a measured delta: "cut checkout p99 from 2.4s to 310ms" |
| Unanchored numbers: "improved performance by 40%" (of what, from what?) | Magnitude that places the work: traffic, revenue, headcount, data volume |
| Verbs that hide the result: helped, supported, participated, assisted | The scale of the system or audience is legible without asking |
| Every bullet the same size, so nothing stands out as the big one | The single biggest thing they have done is unmissable |

A number that cannot be checked is still evidence of thinking in outcomes, but
a vague percentage with no baseline reads as padding. Mark it.

### Domain Mastery
Is there real depth in a field, or a tour of tools with no centre of gravity?

| Scores low | Scores high |
|---|---|
| A skills section of 40 technologies, none visible in the experience | The hard problems of one domain show up in the bullets |
| Every job sounds like the same generic job | Specific, correct vocabulary used the way practitioners use it |
| Buzzwords with no mechanism: "leveraged AI/ML to drive synergy" | Trade-offs named: why this approach, what it cost |
| Tools listed at the same weight as things built | Depth somewhere, even if the surface is narrow |

Breadth is not mastery. A list is not a claim. If a technology appears only in
the skills section and never in the work, it is decoration.

### Ownership & Execution
Did they own outcomes end to end and ship them, or participate in someone
else's work?

| Scores low | Scores high |
|---|---|
| "Worked on", "contributed to", "was part of a team that" | "Designed, built and shipped X, which now does Y" |
| Projects with no ending — no launch, no adoption, no result | Launches with dates, users, or a post-launch number |
| Seniority claimed in the title but not visible in the bullets | Scope that grows across the timeline |
| No sign of anything hard being carried through a setback | Evidence of operating it after shipping, not just building it |

### Learning Agility
Is there evidence of moving into unfamiliar ground and getting good at it
quickly?

| Scores low | Scores high |
|---|---|
| Five years of the same work described five times | A visible jump into a new domain, language or function, then results in it |
| A certifications list standing in for applied learning | Picked up a stack and shipped in it inside a quarter |
| No progression in scope or difficulty | Promotion, or scope growth, with the work behind it shown |

## Scoring calibration

The same 0-100 scale for category scores and the overall score. 0 is unusable,
60 is mediocre, 100 is flawless.

| Band | What it means |
|---|---|
| 90-100 | Would be shortlisted at a top employer on the page alone. Rare. |
| 85-89 | Ready to send. Nothing here is holding them back. |
| 70-84 | Good, with specific fixable gaps. Fix them before applying. |
| 55-69 | Mediocre. It will be skimmed and set aside. Most real resumes are here. |
| 40-54 | Actively costing them interviews they could win. |
| 20-39 | Needs a rewrite, not edits. |
| 0-19 | Unusable: unreadable, unparseable, or empty of evidence. |

**Most real resumes land in the 55-69 band.** That is the single statement of
it; every other file points here rather than repeating it. Reserve 85 and above
for pages that are genuinely ready to send. Do not inflate to be kind. An
inflated score is the one outcome that actively harms them: they send the page
unchanged, hear nothing, and never learn why.

Do not round every category to the same number. Spread that is honest is
useful; a flat 65 across four categories means nothing was actually judged.

**The overall score and the four categories.** The overall is a judgement, not
an average — a resume can be worth less than the sum of four decent categories,
or more. But it must sit within about ±10 of the mean of the four, and if it
does not, the two-or-three-sentence verdict has to say why in plain terms.

## Grade bands

| Score | Grade | Verdict |
|---|---|---|
| 85-100 | A | Send it |
| 70-84 | B | Close |
| 55-69 | C | Needs work |
| 40-54 | D | Rework it |
| 0-39 | F | Start over |

## Finding severity

| Severity | Test |
|---|---|
| `critical` | Costs them the screen on its own. Unparseable layout, missing contact details, no evidence of the claimed level, a typo in their own job title, a two-page wall with no outcome in it. |
| `important` | Visibly weakens a strong candidate. Duty-shaped bullets, unanchored numbers, a buried best achievement, a summary that says nothing. |
| `polish` | Worth fixing once the above are done. Inconsistent tense, date formatting, a stale skills line, a section ordered suboptimally. |

Lead with critical. If everything is `polish`, the review is too soft — look
again at whether the page actually proves the level it claims.

## The screening read

Two questions, answered concretely.

**The six-second skim.** What does someone glancing at this page actually walk
away believing about this candidate? Not what the resume hopes they believe.
Name the belief in one sentence, then say whether the resume survives a first
screen.

**The automated screener.** Does a parser read this cleanly? Be concrete about
what breaks it — never "may have ATS issues":

- Multi-column layouts and tables used for layout: read across the page, which
  interleaves unrelated lines.
- Text boxes, headers and footers: often dropped entirely. Contact details in a
  header mean no way to reply.
- Words inside images or charts: invisible. A skills graphic says nothing.
- Non-standard section names: "My Journey" instead of "Experience".
- Dates in a format with no year, or no dates at all.
- A file format the system rejects: legacy `.doc`, `.pages`, a scan.

The user-facing `notes` from `extract_resume.py` are evidence for this section —
carry the ones that apply into it, in the script's own words. The `hints` it
prints alongside them are addressed to the reviewer, not the candidate: act on
them and keep them out of the report entirely. Write
**Automated screening: Parses cleanly** only when nothing structural is at
risk; otherwise write **Automated screening: At risk** and list what breaks.

## With a job post: the two extra dimensions

Skip both entirely when no job post or target role was given. Never invent a
target.

**Role match (0-100).** How well this resume fits *this* post. List the
requirements the resume already proves, each with the resume text that proves
it. List the gaps it fails to evidence, each with a severity and a way to close
or honestly reframe it. Name the post's own terms that never appear in the
resume — worth adding only where true. Be strict: a gap the candidate cannot
honestly claim is still a gap.

**Role effectiveness (0-100).** A different question from the category scores:
how well does this resume serve the single goal of landing *this* role, and
what is the one change that would most improve its odds? A strong resume aimed
at the wrong story scores well on categories and badly here.

## The strategy read

Not line edits. The part a candidate cannot get from a proofreader:

- **Positioning** — the one story this resume should tell to be competitive,
  in two or three sentences. Judge their actual trajectory, not a template.
- **Emphasise** — what to move up or lead with, and why it wins.
- **De-emphasise** — what to cut, shorten or bury, and what it currently costs.
- **Roles to target** — where this profile is genuinely strong. Be honest if
  the roles they are aiming at are not those.
- **Interview risk** — the thing an interviewer will probe hardest, and how to
  be ready for it.

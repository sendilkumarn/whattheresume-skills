# Resume review — Jordan Reyes

2026-11-29 · Reviewed as: **Mid-level backend engineer (Software Engineer II → Senior)** · Source: sample-resume.txt

## 37/100 · F — Start over

> Four and a half years of real backend work described as if someone else did it.

Nothing on this page is false and nothing on it is evidence. Every bullet names a duty rather than a result, there is not one number anywhere in the experience section, and the summary spends the most valuable three lines on phrases a recruiter has read ten thousand times. The career underneath is fine — two companies, a promotion, backend ownership — which is why this is a rewrite rather than a rework: the material exists, the page just never asks Jordan what happened.

## Scorecard

| | Score | Verdict | Why |
|---|---|---|---|
| Impact & Scale | 22 | No results at all | Not a single number appears in either role — no latency, no volume, no users, no time saved. "Improving performance of the order pipeline" is the strongest claim on the page and carries no before or after. |
| Domain Mastery | 41 | Tools listed, depth hidden | Twenty technologies in Skills, four of which (Word, Excel, PowerPoint, Postman) are not skills; the backend work that would prove real depth is described in one clause about "API development using Node.js". |
| Ownership & Execution | 29 | Participated, did not own | Helped, assisted, participated, shadowed, was responsible for. Only one bullet on the page ("Built internal tools") says Jordan built a thing, and nothing says what happened after it shipped. |
| Learning Agility | 33 | A migration mentioned, never claimed | A legacy-to-cloud migration is the one visible move into unfamiliar ground and it is one word — "helped" — long. |

## Do these first

1. Put a number in every bullet of the Nimbus role. Latency, request volume, number of services, deploy frequency, dollars — whatever is true. One number per bullet turns this page from unverifiable into credible.
2. Rewrite the order-pipeline bullet first. Performance work with a measured delta is the single most hireable thing here and it is currently the vaguest line on the page.
3. Delete the summary, "Participated in code reviews and agile ceremonies", "Utilized various technologies to solve complex problems", the References section, and the Weather App. That is nine lines of space bought back for free.
4. Replace every helped/assisted/participated with the real scope. If Jordan did not lead it, name what they did own inside it.
5. Cut Skills to what is visible in the experience, grouped, and drop Microsoft Office and "strong communication skills" entirely.

## Findings

### 1. Experience — Nimbus Logistics · critical

> Hard-working and detail-oriented software engineer with a passion for technology and
> a proven track record of success. Team player who thinks outside the box and is
> responsible for delivering high-quality solutions in fast-paced environments.

**Problem.** The one piece of senior-signalling work on the page, and "worked on improving" claims neither the work nor the outcome: a reader cannot tell whether latency moved 2% or 20x. Unclaimed, it leaves no evidence anywhere of the level this resume is aiming at, which is what makes it critical rather than weak.

**Rewrite.**
> Backend engineer, 4 years on Node.js order and logistics systems at [Nimbus scale — e.g. 2M orders/month]. Owned the order pipeline through a legacy-to-AWS migration and the performance work that followed.

### 2. Experience — Nimbus Logistics · critical

> - Worked on improving performance of the order pipeline

**Problem.** This is almost certainly the best thing Jordan has done and it is the weakest line on the page. "Worked on improving" claims neither the work nor the outcome, so a reader cannot tell whether latency moved 2% or 20x.

**Rewrite.**
> - Cut order-pipeline p99 latency from [X]s to [Y]ms by [the actual change — batching, indexing, caching, queue rework], holding through [N]x peak-season volume

### 3. Summary · important

> - Responsible for the backend services team's API development using Node.js

**Problem.** "Responsible for" is the phrase hiring managers read as "was in the room". Worse, it is ambiguous about seniority: it could mean Jordan led the team's API work or sat on the team that did it. Ambiguity at an SE II → Senior boundary always resolves downward.

**Rewrite.**
> - Designed and shipped [N] REST services behind the Nimbus order flow, serving [X]M requests/day with [Y]% availability

### 4. Experience — Nimbus Logistics · important

> - Helped migrate legacy services to the cloud

**Problem.** A cloud migration is senior-signalling work and "helped" gives it away. No count of services, no platform, no downtime, no outcome — the reader cannot tell whether this was two cron jobs or the whole estate.

**Rewrite.**
> - Migrated [N] legacy services to AWS with [no customer-visible downtime / under [X] minutes of planned downtime], cutting deploy time from [X] to [Y]

### 5. Skills — Other · important

> Other: Microsoft Word, Excel, PowerPoint, strong communication skills

**Problem.** Listing Microsoft Word as a skill for a backend engineering role actively lowers the reader's estimate of the candidate, and "strong communication skills" is a claim nobody has ever disbelieved into an interview. Cut the line; it costs more than it adds.

**Rewrite.**
> Infrastructure: AWS (ECS, RDS, S3), Docker, Jenkins
>
> *(delete the "Other" line entirely)*

### 6. Experience — Nimbus Logistics · important

> - Participated in code reviews and agile ceremonies

**Problem.** Every engineer at every company does this. A bullet that cannot distinguish the candidate from the entire field is dead space in the most valuable section of the resume.

**Rewrite.**
> *(cut, and use the line for the on-call or reliability work that is currently missing)*
>
> - Owned on-call for [N] services, cutting [paging volume / mean time to recovery] from [X] to [Y] by [the actual fix]

### 7. Experience — Brightline Retail Systems · important

> - Assisted senior engineers with database optimization tasks
> - Fixed many bugs in the checkout flow

**Problem.** "Assisted" and "many" are the two words doing the most damage on this page. Query optimisation and checkout bugs are both measurable by nature — rows scanned, query time, defect rate, conversion — so vagueness here reads as nothing having been measured.

**Rewrite.**
> - Cut the slowest checkout query from [X]s to [Y]ms by [adding a composite index / removing an N+1], after profiling the [N] worst endpoints
> - Closed [N] checkout defects over [X] months, including [the one that mattered and what it was costing]

### 8. Projects · polish

> Weather App - an app that shows the weather

**Problem.** A tutorial project on a resume with four years of professional experience signals that there was nothing better to list. The portfolio site has the same problem; neither carries evidence the jobs do not already provide.

**Rewrite.**
> *(cut the Projects section — four years of employment outranks it. If something self-directed belongs here, it needs a link and a number: users, stars, or a problem it solved for someone other than Jordan.)*

### 9. References · polish

> REFERENCES
> Available upon request

**Problem.** Universally assumed since roughly 1995. Two lines spent saying nothing on a page that has no room to spare.

**Rewrite.**
> *(delete both lines)*

### 10. Education · polish

> GPA 3.4

**Problem.** Fine at graduation, noise four years in — and 3.4 is not high enough to carry the line. The Summer 2018 internship entry ("Shadowed the platform team and helped with documentation") has the same problem: it is the weakest work on the page and it is the last thing a reader sees in Experience.

**Rewrite.**
> B.S. Computer Science, San Jose State University, 2019
>
> *(drop the GPA line and the internship entry; Brightline already appears above)*

## What's working

- > jordan.reyes@email.com | (555) 010-2284 | San Jose, CA | linkedin.com/in/jordanreyes

  Everything a recruiter needs on one line, in the body text where a parser will actually find it. Keep it exactly where it is.

- > Software Engineer II — Nimbus Logistics, San Jose, CA
  > March 2022 - Present

  Title, employer, location, full dates with months, reverse chronological, consistent between both roles. The scaffolding is right, which is why this is a rewrite of the content rather than a rebuild of the page.

- > - Built internal tools for the operations team

  The only bullet that leads with a strong verb and names something owned end to end. It still needs a number and the tool's actual job, but the shape is the one every other bullet should copy.

## The six-second screen

**What a recruiter walks away believing.** Four years at two unremarkable companies, probably competent, nothing to point at. The reader reaches the Skills section having learned no fact about what Jordan can do.

**Does it survive the screen?** No. In a stack with any numbers in it, this page loses on contrast alone — and the Microsoft Office line gives a skimming reader a reason to stop.

**Automated screening: Parses cleanly**

- Standard section names, one column, real dates with years, no tables or graphics in the text as supplied.
- The resume was supplied as plain text, so the real visual layout could not be assessed — spacing, font, margins, page count and alignment are all unjudged here. Re-run the review against the PDF that actually gets sent.
- Keyword coverage is the live risk rather than parsing: the experience section names one language and one framework, so a screener filtering on anything else finds it only in the Skills list.

## Strategy

**Positioning.** The order pipeline is the story. Jordan has spent four years inside the systems that take money and move goods for a logistics company, through a cloud migration and the performance work on the other side of it — that is a specific, well-paid specialism, and the resume currently presents it as generic Node.js work. Lead with the pipeline, the migration, and the numbers attached to both.

**Lead with.**
- The order pipeline performance work, rewritten with a measured before and after. It is the only line on the page that could carry a senior title.
- The legacy-to-cloud migration, claimed at its real scope. Migration experience is scarce and companies pay for it.
- Scale in the Nimbus one-liner — orders per month, requests per day, number of services. Scale is what the reader is guessing at and cannot find.

**Cut or bury.**
- The summary as written: three lines of cliché in the most-read position.
- The Projects section and the 2018 internship: both make the reader think there was nothing stronger to show.
- The Office and soft-skills line, the References section, the GPA: nine lines that currently cost credibility and return nothing.

**Roles you genuinely win.**
- Backend engineer at a logistics, supply-chain, fulfilment or marketplace company, where the order pipeline is the product and that experience is directly transferable.
- Mid-to-senior backend roles on Node/TypeScript services at Series B–D companies, where migration experience is immediately useful.
- Platform or internal-tools teams — the one genuinely owned thing on the page is internal tooling for an operations team.

**Interview risk.** The first question will be "tell me about the performance work", and there is no number on the page to anchor it. Walk in with the real figures — what was slow, how it was found, what the fix was, what it moved — and the same for the migration: how many services, what broke, what Jordan personally decided. If those numbers genuinely do not exist because nothing was measured, that is the honest answer and it is also the gap to close in the next six months, because a senior title is hard to win without it.

---

*Produced by the `resume-review` skill from `examples/sample-resume.txt`, the
whattheresume app's deliberately-weak fixture. Every quote in this file is
verbatim from that source — `check_quotes.py` passes 13/13.*

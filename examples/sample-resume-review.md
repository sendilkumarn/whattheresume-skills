# Resume review — Jordan Reyes

2026-11-29 · Reviewed as: **Mid-level backend engineer (Software Engineer II → Senior)** · Source: sample-resume.txt

## 37/100 · F — Start over

> Four and a half years of real backend work described as if someone else did it.

Nothing on this page is false and nothing on it is evidence. Every bullet names a duty rather than a result, no number appears anywhere in the experience section, and the summary spends the most-read three lines on phrases a recruiter has seen ten thousand times. The career underneath is fine — two companies, a promotion, backend ownership — so starting over means rewriting every line, not changing what Jordan has done: the material exists, the page just never asks what happened.

## Scorecard

| | Score | Verdict | Why |
|---|---|---|---|
| Impact & Scale | 22 | No results at all | No number in either role — no latency, no volume, no users, no time saved. "Improving performance of the order pipeline" is the strongest claim on the page and carries no before or after. |
| Domain Mastery | 41 | Tools listed, depth hidden | Twenty technologies in Skills, four of them Office apps; the backend depth that would prove mastery is one clause about "API development using Node.js". |
| Ownership & Execution | 29 | Participated, did not own | Helped, assisted, participated, shadowed, responsible for. One bullet says Jordan built a thing, and nothing says what happened after it shipped. |
| Learning Agility | 33 | A migration mentioned, never claimed | The legacy-to-cloud migration is the one visible move into unfamiliar ground and it is one word — "helped" — long. |

## Do these first

1. Put a number in every Nimbus bullet — latency, request volume, services, deploy frequency, dollars. One number per bullet turns this page from unverifiable into credible.
2. Rewrite the order-pipeline bullet first. Performance work with a measured delta is the most hireable thing here and it is currently the vaguest line.
3. Delete the summary, "Participated in code reviews and agile ceremonies", "Utilized various technologies to solve complex problems", References and the Weather App. Nine lines bought back for free.
4. Replace every helped/assisted/participated with the real scope. If Jordan did not lead it, name what they did own inside it.
5. Cut Skills to what the experience shows, grouped, and drop Microsoft Office and "strong communication skills".

## Findings

### 1. Experience — Nimbus Logistics · critical

> - Worked on improving performance of the order pipeline

**Problem.** The one piece of senior-signalling work on the page, and "worked on improving" claims neither the work nor the outcome: a reader cannot tell whether latency moved 2% or 20x. Unclaimed, it leaves no evidence anywhere of the level this resume is aiming at, which is what makes it critical rather than weak.

**Rewrite.**
> - Cut order-pipeline p99 latency from [X]s to [Y]ms by [the actual change — batching, indexing, caching, queue rework], holding through [N]x peak-season volume

### 2. Experience — Nimbus Logistics · critical

> - Responsible for the backend services team's API development using Node.js

**Problem.** "Responsible for" reads as "was in the room", and it is ambiguous at exactly the wrong boundary: Jordan either led the team's API work or sat on the team that did it. No bullet resolves it, so a Software Engineer II claiming team-level API ownership offers no evidence of the claimed level — and that ambiguity always resolves downward.

**Rewrite.**
> - Designed and shipped [N] REST services behind the Nimbus order flow, serving [X]M requests/day with [Y]% availability

### 3. Summary · important

> Hard-working and detail-oriented software engineer with a passion for technology and
> a proven track record of success. Team player who thinks outside the box and is
> responsible for delivering high-quality solutions in fast-paced environments.

**Problem.** Three lines at the top of the page — the only part guaranteed to be read — that would fit any engineer alive. "Proven track record of success" with no proof beneath it reads as padding, and "thinks outside the box" dates the template.

**Rewrite.**
> Backend engineer, 4 years on Node.js order and logistics systems at [Nimbus scale — e.g. 2M orders/month]. Owned the order pipeline through a legacy-to-AWS migration and the performance work that followed.

### 4. Experience — Nimbus Logistics · important

> - Helped migrate legacy services to the cloud

**Problem.** A cloud migration is senior-signalling work and "helped" gives it away. No count of services, no platform, no downtime, no outcome: the reader cannot tell whether this was two cron jobs or the whole estate.

**Rewrite.**
> - Migrated [N] legacy services to AWS with [no customer-visible downtime / under [X] minutes of planned downtime], cutting deploy time from [X] to [Y]

### 5. Skills — Other · important

> Other: Microsoft Word, Excel, PowerPoint, strong communication skills

**Problem.** Listing Microsoft Word as a skill for a backend role lowers the reader's estimate of the candidate, and "strong communication skills" has never been disbelieved into an interview. The line costs more than it adds.

**Rewrite.**
> Infrastructure: AWS (ECS, RDS, S3), Docker, Jenkins
>
> *(delete the "Other" line entirely)*

### 6. Experience — Nimbus Logistics · important

> - Participated in code reviews and agile ceremonies

**Problem.** Every engineer at every company does this. A bullet that cannot distinguish the candidate from the entire field is dead space in the most valuable section of the page.

**Rewrite.**
> *(cut, and spend the line on the on-call or reliability work that is currently missing)*
>
> - Owned on-call for [N] services, cutting [paging volume / mean time to recovery] from [X] to [Y] by [the actual fix]

### 7. Experience — Brightline Retail Systems · important

> - Assisted senior engineers with database optimization tasks
> - Fixed many bugs in the checkout flow

**Problem.** "Assisted" and "many" do the most damage on this page. Query optimisation and checkout bugs are measurable by nature — rows scanned, query time, defect rate, conversion — so vagueness here reads as nothing having been measured.

**Rewrite.**
> - Cut the slowest checkout query from [X]s to [Y]ms by [adding a composite index / removing an N+1], after profiling the [N] worst endpoints
> - Closed [N] checkout defects over [X] months, including [the one that mattered and what it was costing]

### 8. Projects · polish

> Weather App - an app that shows the weather

**Problem.** A tutorial project on a resume with four years of professional experience signals that there was nothing better to list. The portfolio site is no different.

**Rewrite.**
> *(cut the Projects section — four years of employment outranks it. If something self-directed belongs here, it needs a link and a number: users, stars, or a problem it solved for someone other than Jordan.)*

### 9. References · polish

> REFERENCES
> Available upon request

**Problem.** Universally assumed since roughly 1995. Two lines saying nothing on a page that has no room to spare.

**Rewrite.**
> *(delete both lines)*

### 10. Education · polish

> GPA 3.4

**Problem.** Fine at graduation, noise four years in, and 3.4 is not high enough to carry the line. The Summer 2018 internship entry is the same problem: the weakest work on the page, and the last thing a reader sees in Experience.

**Rewrite.**
> B.S. Computer Science, San Jose State University, 2019
>
> *(drop the GPA line and the internship entry; Brightline already appears above)*

## What's working

- > jordan.reyes@email.com | (555) 010-2284 | San Jose, CA | linkedin.com/in/jordanreyes

  Everything a recruiter needs on one line, in body text where a parser will actually find it. Keep it exactly where it is.

- > Software Engineer II — Nimbus Logistics, San Jose, CA
  > March 2022 - Present

  Title, employer, location, full dates with months, reverse chronological, consistent across both roles. The scaffolding is right; what has to change is every line inside it.

- > - Built internal tools for the operations team

  The only bullet that leads with a strong verb and names something owned end to end. It needs a number and the tool's actual job, but the shape is the one every other bullet should copy.

## The six-second screen

**What a recruiter walks away believing.** Four years at two unremarkable companies, probably competent, nothing to point at. The reader reaches Skills having learned no fact about what Jordan can do.

**Does it survive the screen?** No. In a stack with any numbers in it this page loses on contrast alone, and the Microsoft Office line gives a skimming reader a reason to stop.

**Automated screening: Parses cleanly**

- Standard section names, one column, real dates with years, no tables or graphics in the text as supplied.
- Supplied as plain text, so the real visual layout could not be assessed — spacing, font, margins, page count and alignment are all unjudged. Re-run against the PDF that actually gets sent.
- Keyword coverage is the live risk rather than parsing: the experience section names one language and one framework, so a screener filtering on anything else finds it only in Skills.

## Strategy

**Positioning.** The order pipeline is the story. Four years inside the systems that take money and move goods for a logistics company, through a cloud migration and the performance work after it, is a specific and well-paid specialism, and this page presents it as generic Node.js work. Lead with the pipeline, the migration, and the numbers on both.

**Lead with.**
- The order-pipeline performance work, with a measured before and after. It is the only line that could carry a senior title.
- The legacy-to-cloud migration at its real scope. Migration experience is scarce and companies pay for it.
- Scale in the Nimbus one-liner — orders per month, requests per day, services. Scale is what the reader is guessing at and cannot find.

**Cut or bury.**
- The summary: three lines of cliché in the most-read position.
- Projects and the 2018 internship: both suggest there was nothing stronger to show.
- The Office and soft-skills line, References, the GPA: nine lines that cost credibility and return nothing.

**Roles you genuinely win.**
- Backend engineer at a logistics, supply-chain, fulfilment or marketplace company, where the order pipeline is the product.
- Mid-to-senior backend roles on Node/TypeScript services at Series B–D companies, where migration experience is immediately useful.
- Platform or internal-tools teams — the one genuinely owned thing here is internal tooling.

**Interview risk.** The first question will be "tell me about the performance work", and there is no number on the page to anchor it. Walk in with the real figures — what was slow, how it was found, what the fix was, what it moved — and the same for the migration. If nothing was measured, say so: that is also the gap to close, because a senior title is hard to win without it.

---

*Produced by the `resume-review` skill from `examples/sample-resume.txt`, the
whattheresume app's deliberately-weak fixture. Every quote in this file is
verbatim from that source — `check_quotes.py` passes 13/13.*

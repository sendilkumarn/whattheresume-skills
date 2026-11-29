---
name: linkedin-profile
description: Reviews and rewrites a LinkedIn profile for the two audiences it actually has — the recruiter running a search, who never sees it unless the keywords match, and the human skimming the top third before deciding to reply. Field-by-field, paste-ready. Use when someone wants their LinkedIn reviewed, a better headline or About section, more recruiter messages, or their profile aligned with a resume or a target role.
license: MIT
metadata:
  author: whattheresume
  version: 0.2.1
---

# Review a LinkedIn profile

A resume is read by one person who already chose to open it. A profile has two
audiences and loses to each one differently:

- **The recruiter running a search** never sees the profile at all unless its
  words match the query. Invisibility is the first way a profile fails, and no
  amount of good writing fixes a profile that does not surface.
- **The human who does land on it** reads the top third — photo, headline,
  current role, the first two lines of About — and decides from that whether to
  read on or move to the next of forty tabs.

So the review runs field by field, in order of leverage, and every finding
comes back as text they can paste into the field it belongs to.

## 1. Get the profile

Ask for one of these, in this order of preference:

1. **The PDF export** — on their profile: *More → Save to PDF*. Read it with
   the Read tool. Closest to what a human sees.
2. **The Profile and Positions data files** — *Settings → Data privacy → Get a
   copy of your data*, then select those two categories rather than the larger
   archive. Selected categories arrive in about ten minutes, and `Profile.csv`
   and `Positions.csv` give the exact field contents. **Do not ask them for the
   larger archive.** It takes up to a day (some categories are listed as
   available within 48 hours) and includes messages, connections and account
   history that a profile review does not need. Ask them to share only the
   Profile and Positions files and remove any birth date or address fields
   they do not want reviewed. The timing and categories are documented in
   [LinkedIn's data-download help](https://www.linkedin.com/help/linkedin/answer/a1339364).
3. **Pasted sections** — headline, About, each role, skills. Ask for the
   headline and About verbatim at minimum; those two carry most of the score.

**Do not fetch their profile from the web.** LinkedIn blocks it, and putting
their name into a search or a URL fetch puts their job search on the record.
If they paste a profile URL, ask for the export instead and say why in one line.

Also ask, in the same message:

| Input | Why it changes the review |
|---|---|
| The target role | Every keyword decision follows from it |
| Open or quiet search | A quiet search rules out a public availability announcement; explain the privacy limits before recommending recruiter-only visibility |
| Their resume, if they have one | Profile and resume must not contradict each other on dates, titles or scope |

## 2. Score it on the right four things

Paths below are relative to the directory holding this SKILL.md. Resolve them
against this file's own location, not the working directory — the working
directory is the candidate's project.

The resume rubric does not transfer. Score these four, 0-100 each. For the
letter grade, read the grade-band table in
`<this skill's directory>/../resume-review/references/rubric.md` and use that
table only (it ships in this plugin). Its calibration, categories, severity
definitions and screening read are about a resume:

| | What it measures |
|---|---|
| **Discoverability** | Would this profile appear in the searches a recruiter for the target role actually runs? Are the role's own terms present in the headline, the About, the job titles and the skills — the fields search weights most? |
| **First impression** | Photo, banner, headline, current role, first two lines of About. What a stranger believes after four seconds. |
| **Evidence** | Does the experience prove the claim, with numbers and mechanisms, the way a resume must? Outcome, mechanism, number — the standard `references/fields.md` sets for Experience. |
| **Credibility** | Recommendations, endorsements on the skills that matter, a visible trail of real work, a complete history with no unexplained holes. |

Then an overall score, its grade from those bands, and a one-line verdict.
Calibrate to profiles, not resumes. An untouched default — title at company in
the headline, an empty or third-person About, duties in the experience, no
banner — is a C: nothing in it is wrong, and nothing in it makes a recruiter
stop. Weight Discoverability hardest, because the other three only matter once
the profile surfaces, and a profile that surfaces for the wrong terms scores
below one that is plainer and findable.

## 3. Review field by field

Read `references/fields.md` before writing. It carries each field's job, its
limits — marked as LinkedIn's published ones or as observed editor behaviour —
and what fails. Work in this order — it is the order of leverage, not
the order they appear on screen:

1. **Headline** — the single highest-leverage field on LinkedIn. It follows
   their name everywhere: search results, comments, invitations, messages.
   Give three variants.
2. **About** — the first two lines are what shows before "see more". Those two
   lines matter more than the rest of the section combined.
3. **Experience** — current role first, with the same evidence standard as a
   resume: outcome, mechanism, number.
4. **Skills** — the search surface. Order decides which ones a reader sees
   before expanding the section; all of them feed search.
5. **Photo, banner, custom URL, Featured** — cheap, fast, and usually ignored.
6. **Recommendations, endorsements, activity** — the credibility layer.
7. **Open to work, title alignment, headline/resume contradictions** — the
   consistency pass.

## 4. Deliver it

Write `<name>-linkedin-profile.md` beside the resume (or in the working
directory), where `<name>` is the profile owner or the basename of the file
they handed over — so two profiles reviewed in one directory do not overwrite
each other. If that path already exists for a different input, add a numeric
suffix. Resume reviews use `<resume-name>-review.md`; interview prep checks
that exact name.
Structure the file so each block can be pasted into the field it names:

- The scorecard and the one-line verdict.
- **Do these first** — up to five, ordered. On most profiles the headline and
  the first two lines of About are two of them.
- **Field by field.** For each: the current text quoted verbatim, what it costs
  them, and the replacement, in a fenced block at the field's character limit
  so it can be copied straight in. Three variants for the headline.
- **Keywords you are missing** — the terms a recruiter for this role searches
  that the profile never uses. Only ones they can honestly claim, and say which
  field each belongs in.
- **Delete these** — dead sections, stale skills, a decade-old volunteer entry,
  anything inflating a claim the experience does not support.

In the conversation print the scorecard, the three headline variants, and the
first five fixes. The file carries the rest.

Same rules as the resume: nothing invented, every critique quoting the profile
verbatim, and placeholders in `[brackets]` for numbers only they know. And:

- **Nothing is published.** A resume, review, letter or profile never goes
  anywhere with a URL — no artifact, gist or paste — unless the candidate
  explicitly asks. If they do ask, publish the review or the letter only, never
  the resume itself, with the contact block stripped, and say what you left out.

## 5. Keep it consistent with the resume

If a resume is available, check the two against each other and report any
mismatch as a finding — these get noticed in reference checks and they cost
offers:

- Dates that disagree, including month boundaries.
- A title on one that is not on the other.
- Scope inflated on the profile relative to the resume, or the reverse.
- An employer on the resume missing from the profile with no explanation.

Where they disagree, the honest version wins. Fix both to match it.

## Hard rules

- **Nothing about the candidate goes onto the network.** Never put their name,
  email, phone number or employer into a web search or a fetched URL. One
  exception, and only one: a job-post URL the candidate hands you may be
  fetched, because they chose to share it. Nothing else about the employer is
  researched — no company search, no news lookup, no "about us" page.
- **Never fetch their profile.** LinkedIn blocks it anyway. Ask for the export.
- **Never invent** a number, a project, a recommendation, or a skill.
- **Quote verbatim** when critiquing a field, so they can find it.
- **Respect the limits** in `references/fields.md`. A rewrite that does not fit
  the field cannot be used. LinkedIn changes them; if a field rejects the text,
  trim to what it accepts rather than arguing with it.
- **Write in first person.** A profile in third person reads as a press release
  about someone who is not in the room.

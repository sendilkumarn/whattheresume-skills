# What each system actually does with the resume

## Contents

1. [What an ATS does, and what it does not](#what-an-ats-does-and-what-it-does-not)
2. [The two families](#the-two-families)
3. [Greenhouse](#greenhouse)
4. [Lever](#lever)
5. [Ashby](#ashby)
6. [SmartRecruiters](#smartrecruiters)
7. [Workable](#workable)
8. [The other modern boards](#the-other-modern-boards)
9. [Workday](#workday)
10. [Oracle Taleo](#oracle-taleo)
11. [iCIMS](#icims)
12. [SAP SuccessFactors](#sap-successfactors)
13. [Oracle HCM, Kenexa BrassRing, Avature, Cornerstone and the payroll suites](#oracle-hcm-kenexa-brassring-avature-cornerstone-and-the-payroll-suites)
14. [Eightfold and Phenom](#eightfold-and-phenom)
15. [Boards and aggregators](#boards-and-aggregators)
16. [When nothing matches](#when-nothing-matches)

Read the section the detector names, plus
[What an ATS does](#what-an-ats-does-and-what-it-does-not) and
[The two families](#the-two-families). Skip the rest.

Everything here is observable from the outside: the URL, the form a candidate
fills in, the file types the upload accepts, what the parser puts back on the
screen. None of it is a claim about a vendor's internals, and all of it can
change without notice. **The page in front of the candidate overrules this
file.** Say so when it matters, and never promise a candidate a behaviour they
can check in thirty seconds and find different.

## What an ATS does, and what it does not

Four real behaviours, and they are the only four worth building for:

1. **It parses the file into fields.** Name, contact details, then a list of
   jobs with employer, title and dates, then education. A parser that fails
   drops a job, merges two, or files a skill as an employer. This is where a
   two-column layout costs an interview.
2. **Recruiters search it.** The usual screen is a keyword search over the
   stored resume text plus the form fields, filtered by location and work
   authorisation. Matching the post's own words matters because a human types
   those words into that box.
3. **It asks knockout questions.** Years of experience, authorisation, salary,
   notice, location, a degree. An answer below a threshold can end the
   application before any human sees the file, and no resume wording repairs it.
4. **It stores the application.** The record recruiters work from is the form
   plus the file — and in the enterprise family, mostly the form.

What no mainstream ATS does: give the resume a percentage score that decides
the candidate's fate. "ATS score: 68%" comes from resume-scanner products, not
from Greenhouse or Workday. Two systems — see
[Eightfold and Phenom](#eightfold-and-phenom) — do rank applicants with their
own models, and that is worth naming when it is one of them. Everywhere else,
a human with a search box is the filter. Tell the candidate that plainly: it
is the difference between tailoring the resume and stuffing it.

Never claim a parse failed without evidence. The structural notes from
`extract_resume.py` (it ships in this plugin, under `resume-review/scripts/`)
are the evidence.

## The two families

**Modern boards** — Greenhouse, Lever, Ashby, SmartRecruiters, Workable and
the rest. One page, a file upload, a handful of questions, sometimes a
one-field "why this role". The uploaded file is what a human reads, so the
file's wording and layout carry the whole application.

**Enterprise forms** — Workday, Taleo, iCIMS, SuccessFactors, Oracle HCM and
the payroll suites. An account, then a long multi-step form. Parsing prefills
it badly and the candidate corrects it by hand. The *form* becomes the
searchable record, so the resume's job is to make the form fast and consistent
to fill — and every title, employer and date must match the file exactly,
because a mismatch between the two is a question in the first screen.

Two consequences for the build, both in `build.md`: the enterprise family
needs plain, short, unambiguous job blocks far more than it needs prose, and
it needs an explicit answer sheet for the form.

## Greenhouse

`boards.greenhouse.io/<company>/jobs/<id>`,
`job-boards.greenhouse.io/<company>/jobs/<id>`, or the job board embedded in a
careers page with "Powered by Greenhouse" at the foot.

- One page: name, email, phone, resume upload (PDF or Word, and often a plain
  "paste as text" box), optional cover letter, then the employer's own custom
  questions. Those questions are where the knockouts live.
- The upload is parsed into the profile and the file is kept and read.
- Recruiters screen in Greenhouse's own list view and search across
  applications. Custom question answers show up beside the resume.
- Build for a human reader: the file is seen. Keep the post's exact terms in
  the lines that prove them.

## Lever

`jobs.lever.co/<company>/<uuid>`, and `jobs.eu.lever.co` for some tenants.

- Short form, resume upload, optional links (LinkedIn, GitHub, portfolio) and
  the employer's extra questions. Lever's autofill reads the uploaded file.
- The link fields are real screening surface: a portfolio or repository link
  left blank is a silent loss on an engineering or design application.
- Same build as Greenhouse, plus: fill every link field the form offers.

## Ashby

`jobs.ashbyhq.com/<company>/<uuid>`, often with `/application` at the end.

- Short, structured application; the parsed resume is shown back for
  correction, so a mangled parse is visible and fixable before submitting.
  Tell the candidate to read that preview — it is a free check that the file
  parsed.
- Employers lean on structured questions and scorecards, so the knockout
  answers matter as much as the file.

## SmartRecruiters

`jobs.smartrecruiters.com/<company>/<id>` or `careers.smartrecruiters.com`.

- Upload or build-a-profile, parsed into fields the candidate can correct.
- Offers social and "apply with" imports; those imports parse worse than a
  clean file upload. Prefer the file.

## Workable

`apply.workable.com/<company>/j/<id>` or `<company>.workable.com`.

- One page, resume upload, a few employer questions. Parsing prefills name,
  contact, experience and education.
- Accepts PDF and Word; the file is read by a human afterwards.

## The other modern boards

Teamtailor, Breezy HR, Recruitee, Pinpoint, Rippling ATS, Gem, Dover, JazzHR,
BambooHR, Jobvite, Comeet and Polymer behave the same way to a candidate: one
short form, one file, a few questions, and a human who reads the file. Build
to the universal rules in `build.md`, answer the questions in the answer sheet,
and do not invent vendor-specific advice for them.

Two notes worth keeping:

- **BambooHR and JazzHR** forms are often the smallest of all — sometimes name,
  email and file only. Everything rests on the file.
- **Jobvite and Dover** sometimes add a screening questionnaire that is longer
  than the application. Treat its answers as part of the deliverable.

## Workday

`<tenant>.wd<N>.myworkdayjobs.com/...`, `<tenant>.myworkdaysite.com`, usually
with `/job/` in the path. The largest employers in the enterprise family.

- A candidate account per employer, then a multi-step form: My Information,
  My Experience, Application Questions, Voluntary Disclosures, Review.
- "Autofill with Resume" parses the upload into Experience and Education. It
  is routinely wrong — merged roles, mangled dates, a skill filed as an
  employer. The candidate must read every prefilled field and correct it.
- The form is the record. Recruiters filter on its fields, so a title or a
  date that differs between the form and the file is a visible inconsistency.
- Dates are month and year pickers; "present" is a checkbox. A resume with
  seasons or bare years ("Summer 2019", "2021") makes the candidate guess, and
  the guess is what gets stored.
- Build: one unambiguous employer, title and month-year range per role; plain
  bullets; no tables, columns or text boxes; and an answer sheet covering
  location, work authorisation, sponsorship, salary and notice, because the
  form will ask.

## Oracle Taleo

`<tenant>.taleo.net/careersection/...`, still common in large and public-sector
employers.

- The oldest parser a candidate will meet, and the least forgiving: tables,
  multi-column layouts, headers and footers, text boxes and graphics all
  degrade the extraction.
- Long form, an account, knockout questions, and a resume-text field.
- Build: the most conservative file possible — single column, standard section
  headings (Experience, Education, Skills), no graphics, nothing in a page
  header or footer. If both are offered, `.docx` is the safer upload here.

## iCIMS

`careers-<company>.icims.com` or `<company>.icims.com`, with `/jobs/` in the
path.

- Account, parsed profile, a form the candidate corrects, and a questionnaire.
- Same conservative build as Taleo, and the same need for an answer sheet.

## SAP SuccessFactors

`career<N>.successfactors.com` / `.eu`, `<tenant>.sapsf.com`, `jobs.sap.com`.

- Account plus a long form; the parse prefills it and the candidate fixes it.
- Often asks for country-specific fields and a locale-formatted phone number.
  Hand the candidate those answers in the answer sheet rather than letting the
  form surprise them.

## Oracle HCM, Kenexa BrassRing, Avature, Cornerstone and the payroll suites

`*.oraclecloud.com/hcmUI/CandidateExperience`, `*.brassring.com`,
`*.avature.net`, `*.csod.com`, and the payroll-suite recruiting modules —
UKG/UltiPro, ADP, Paycom, Paylocity, ClearCompany.

All enterprise-family: account, long form, conservative parser, knockout
questions. Build as for Workday and Taleo. Do not claim more than that about
any of them; their behaviour varies by tenant configuration more than by
vendor.

## Eightfold and Phenom

`<company>.eightfold.ai/careers`, or a careers site whose page credits Phenom.

- These rank and recommend candidates with the vendor's own models before a
  recruiter opens the list, and surface "similar jobs" and match reasons.
- What that changes: relevance of real experience, stated plainly, is worth
  more than keyword count. A model reading for meaning is not fooled by a
  skills wall, and a skills wall is the thing a human screener dislikes.
- What it does not change: nothing here justifies inventing experience, and no
  wording trick raises a model's ranking reliably. Say that if the candidate
  asks for one.

## Boards and aggregators

LinkedIn, Indeed, Glassdoor, ZipRecruiter, Monster, Dice, Otta, Built In,
Wellfound, Welcome to the Jungle, Seek, Naukri, StepStone, Totaljobs,
Simplify, Hiring Cafe.

These are not applicant tracking systems. A posting there either forwards to
the employer's real application or collects a quick apply on their behalf.

- Ask the candidate for the apply link the board forwards to, then detect
  again. The form behind it decides the build.
- If they only have the board link, build to the universal rules and say so.
- "Easy Apply" style flows send a stored profile and the attached file with no
  tailoring surface at all, which is worth telling them: for a job they want,
  the employer's own form is the better route.

## When nothing matches

Plenty of employers run a custom careers site, a small vendor, or an email
application. Nothing matched means exactly that — not that there is no ATS.

- Do not guess a vendor from the company's size or industry, and do not fetch
  anything to find out.
- Build to the universal rules in `build.md`: they are the intersection of
  every parser above.
- Say in the delivery which system could not be identified and which checks
  that cost, so the candidate knows what was assumed.
- If they can tell you what the apply page asks for — an upload, a form, an
  email with an attachment — that answer is worth more than any guess, so ask
  for it once.

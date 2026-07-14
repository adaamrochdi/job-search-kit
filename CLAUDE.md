# job-search-kit — AI-assisted job search

Tooling to (1) **find** recent job postings on a site the user names and report
their ATS fit, and (2) **tailor** the user's CV to a chosen posting for maximum
ATS match. Discovery and tailoring are two separate, manual steps: `/find-jobs`
surfaces leads cheaply, then the user picks which ones are worth a tailored CV
via `/tailor-cv`. Finding never tailors; tailoring never invents.

## About the candidate (FILL THIS IN — skills read it every run)

> Replace every `<angle-bracket>` value with your own facts. Keep the labels —
> the skills look them up by name. Delete this quote block when done.

- **Name:** `<First Last>`
- **Profile:** `<one line, e.g. "backend engineer, MSc in CS, 2 years of experience in fintech">`
- **Seniority:** `<junior / new-grad / N years of experience>`
- **Seeking:** `<contract type, e.g. CDI / permanent / internship>` in `<country or city>` from `<date>`
- **Target roles:** `<3–5 role families, e.g. "backend engineering", "data engineering", "ML engineering">`
- **CV languages:** `<e.g. FR + EN, or EN only>`
- **PDF file name:** `<cv_First_LAST.pdf — what /tailor-cv names every compiled PDF>`
- **Claimable headline titles:** `<the job titles you may honestly put as the CV headline, and what evidences each; e.g. "Software Engineer (always true); Data Scientist (DS-tagged projects)". Titles implying seniority or experience you don't have are never claimable.>`
- **pdflatex path:** `<full path to pdflatex, e.g. C:\Users\you\AppData\Local\Programs\MiKTeX\miktex\bin\x64\pdflatex.exe — leave as "overleaf" to skip local compiles>`

## Hard rules (always, not just inside the skills)

- **Never invent CV content.** Every bullet, skill, and keyword must trace to
  `PROJECTS.md` or the master CV. If a job wants something the candidate hasn't
  done, it's a *gap* to report — never a line on the CV.
- **`PROJECTS.md`** is the only source for new project bullets/keywords (real,
  verifiable projects, each with bullets in every CV language and an
  ATS-keyword list). Its "Known gaps (do not claim)" / "Claim precisely"
  sections are the authority on what the candidate does *not* have — score gaps
  against them, never from memory.
- **Master CVs**, same content/layout in each CV language, all one page and
  ATS-hardened (T1 fontenc, text labels not icons, no photo, glyphtounicode):
  - `cvMasterFr.tex` — French master.
  - `cvMasterAng.tex` — English master.
  Pick the one matching the output language. Preserve each file's packages,
  macros, ATS hardening, and contact details. The **Projects** section is what
  gets swapped per job. Keep the masters in sync: a real change to one (new
  role, fixed fact) should be mirrored in the other. (If the candidate uses
  only one language, the other master may be absent — skip the sync check.)
- **Output language** follows the posting, within the candidate's CV languages.
- **Compile locally to verify one page.** Use the pdflatex path from the
  profile above; run `pdflatex --jobname=<PDF file name minus .pdf> cv.tex`
  (twice) and confirm the log says 1 page before reporting. The `.tex` stays
  Overleaf-compatible too. If the profile says `overleaf`, skip local compiles
  and tell the user to verify the page count there.
- **Match the master's voice.** The master CVs are hand-written by the
  candidate and are the style reference: reuse/lightly edit their existing
  bullets, keep tool lists in project headings short, write terse one-claim
  bullets. Don't reword the Experience bullets they wrote by hand (reorder
  only). See "Sound human" below.

## Sound human, never AI-generated (CRITICAL)

The CV and any cover letter must read like the candidate wrote them — plain,
concrete, technical. Anything that screams "ChatGPT wrote this" is a hard fail.

- **No em-dashes or en-dashes in prose.** Never use `—` / `–` (or `---` / `--`)
  as a sentence connector inside a bullet, the profile summary, or a cover
  letter. Use a comma, a period, or parentheses instead. (Exception: the
  template's existing *date ranges* and label separators like `2023 --- 2026`
  are standard CV typography — leave those as-is. The ban is about *written
  sentences*, not layout.)
- **No AI buzzword verbs/adjectives.** Avoid: leverage, spearhead, utilize,
  delve, robust, seamless(ly), cutting-edge, state-of-the-art, passionate,
  comprehensive, holistic, synergy, facilitate, streamline, foster, empower,
  unlock, elevate, tailored, bespoke, meticulous, results-driven, "proven track
  record", "deep dive", "best-in-class", "showcase", "underscore", "testament
  to". FR equivalents too (e.g. "exploiter pleinement", "à la pointe", "force
  de proposition", over-used "robuste"/"dynamique"/"optimiser"). Use the plain,
  specific verb for what was actually done (built, wrote, fixed, measured,
  shipped, cut, sped up...).
- **No AI sentence shapes.** Avoid "not only X but also Y", forced
  rule-of-three lists, and every bullet sharing the same gerund template. Vary
  it like a person.
- **Plain ASCII punctuation, no decoration.** No emoji, no smart/curly quotes,
  no fancy symbols beyond what the template already uses.
- **Concrete over generic.** Real numbers, real tools, real outcomes — never
  vague impact-speak.

## How to find jobs

Use the **`/find-jobs`** skill (`.claude/skills/find-jobs/SKILL.md`). Called
with **one** site, e.g. `/find-jobs welcometothejungle` or `/find-jobs
linkedin` (optional extra keywords after the site). It does site-scoped
WebSearch on that one site only (no multi-site sweep), keeps only postings from
the **last month** (flags `date unknown`, never guesses), estimates ATS fit
(Strong / Moderate / Weak) against `PROJECTS.md`, and writes:
- a per-run report `applications/leads/report-<site>-<date>.txt`, and
- appended rows in `applications/leads.csv` (deduped by link).

It **never tailors a CV.** Most boards (LinkedIn / Indeed / Glassdoor / WTTJ /
JobTeaser) block automated fetch behind a login wall or 403, so it works from
search snippets (converting relative snippet dates to `~YYYY-MM-DD`), may fetch
the employer's own careers/ATS copy of an already-found posting for full text
and date (enrichment of a found lead, not a second site), and marks
snippet-only leads "paste full text to tailor".

## How to tailor a CV

Use the **`/tailor-cv`** skill (`.claude/skills/tailor-cv/SKILL.md`) — it owns
the full workflow (analyze posting → select content → write
`applications/<slug>/` folder → log to `applications/applications.csv`). Cover
letters are produced only on explicit request.

## How to log an employer's response

Use the **`/log-response`** skill (`.claude/skills/log-response/SKILL.md`) when
the user gets a reply (rejection, interview invite, offer, or other message) to
an application already in `applications/applications.csv`. It matches the reply
to the right row, updates that row's `status`, and appends a short dated note,
never inventing anything beyond what the user pasted or described. It doesn't
draft replies, touch any CV, or create calendar events.

## Two trackers (don't conflate)

- `applications/leads.csv` — discovery output from `/find-jobs`; rows start
  with `status = lead`, and `/tailor-cv` flips a lead to `applied` when it
  produces a CV for it. These are candidates the user has *not* necessarily
  acted on.
- `applications/applications.csv` — applications and outreach, written by
  `/tailor-cv` when a CV is produced: `status` = `applied`, or `outreach` when
  there was no posting (networking, referral, dossier). Later transitions
  (`rejected` / `interview` / `offer`) are made by `/log-response`, or by hand.

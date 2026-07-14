---
name: find-jobs
description: >-
  Discover recent job postings on ONE job site the user names (e.g. /find-jobs
  linkedin, /find-jobs welcometothejungle) and report them with the candidate's
  estimated ATS fit. Site-scoped WebSearch on the named board only, plus
  optional enrichment fetches of the employer's own copy of a found posting.
  Last-month postings only. Writes a report.txt and appends to
  applications/leads.csv. Does NOT tailor CVs — that stays a separate manual
  step run with /tailor-cv on the offers the user picks.
allowed-tools: WebSearch, WebFetch, Read, Grep, Glob, Write, Edit
---

# /find-jobs — Discover postings on one site, report ATS fit

You search **one** job site that the user names, keep only postings from the
**last month**, estimate the candidate's ATS fit for each, and write a report
plus a row per offer in `applications/leads.csv`. You **do not** generate or
tailor any CV — the user reads the report and runs `/tailor-cv` themselves on
the offers worth it.

## Invocation

`/find-jobs <site> [extra keywords]`

- `<site>` — one job board, normally one of the known sites in the table below.
  If the user names a board that isn't in the table, proceed anyway: resolve
  its domain, probe **one** fetch to classify it gated/clean, and say in the
  report that it was an unlisted site.
- Optional free-text after the site narrows the search (e.g.
  `/find-jobs apec computer vision`, `/find-jobs linkedin backend Go`).
- If no site is given, ask which one (list the known sites) and stop. Discovery
  searches **only** the named site — never sweep multiple sites. (Fetching the
  employer's own copy of a posting already found on the named site is allowed —
  see step 3. That is enrichment of a found lead, not a second-site sweep.)

**This table is the single source of truth for fetch behavior** — the steps
below refer to it instead of restating it. Edit it for your market: add the
boards you use, drop the ones you don't.

| site name            | `site:` scope                 | fetch reality                          |
|----------------------|-------------------------------|----------------------------------------|
| `linkedin`           | `site:linkedin.com/jobs`      | gated (login/JS wall) — snippet only   |
| `welcometothejungle` / `wttj` | `site:welcometothejungle.com` | 403 — snippet only            |
| `jobteaser`          | `site:jobteaser.com`          | 403 — snippet only                     |
| `apec`               | `site:apec.fr`                | try a fetch; may block — fall back to snippet |
| `indeed`             | `site:indeed.com OR site:fr.indeed.com` | gated — snippet only         |
| `glassdoor`          | `site:glassdoor.com OR site:glassdoor.fr` | gated — snippet only       |
| `hellowork`          | `site:hellowork.com`          | try a fetch; may block — fall back to snippet |
| `monster`            | `site:monster.fr OR site:monster.com` | mixed                          |

**Don't fight a wall.** On a board the table marks gated/403, don't burn fetch
calls on its job pages — work from snippets plus the enrichment step. On an
unmarked or unlisted board, try at most one probe fetch; if it 403s or returns
a sign-in shell, treat it as gated for the rest of the run.

## Who we're searching for (the fit corpus)

Candidate profile: see **"About the candidate" in CLAUDE.md** (always in
context) — seniority, contract type, location, availability, and target roles
are all defined there. This is the profile to match offers against — do **not**
put it in any output as if it were an offer.

**Read `PROJECTS.md` at the start of every run.** Its per-project `Tags` and
`ATS keywords` lists, plus the master CV skills, are the ground truth for
scoring fit. Its **"Known gaps (do not claim)"** and **"Claim precisely"**
sections are the authority on what the candidate does *not* have — score gaps
against those sections, never from memory.

## Workflow

1. **Read sources.** Read `PROJECTS.md` in full, including the Known gaps /
   Claim precisely sections. (You don't need the master `.tex` files for
   scoring, but you may open one if you need the exact skills list to judge a
   gap.)

2. **Build the search.** Resolve the site to its `site:` scope, then build a
   query matrix from the **Target roles** in CLAUDE.md: one query per role
   family, in **each CV language** (e.g. 5 role families x FR + EN = 10
   queries), each combining the role, the seniority, and the contract type
   from the profile — e.g. for a junior seeking a CDI:
   `software engineer Python junior CDI` / `ingénieur logiciel Python junior CDI`.
   Fold in any extra keywords from the invocation.

   Run the queries with **WebSearch** as parallel batches, and dedupe result
   links across queries before scoring. Add extra variations only while they
   keep surfacing new postings — if two consecutive variations add nothing new,
   stop. Keep results that are actual job postings on the named site; discard
   aggregator/list pages, company "careers" hubs with no specific role, and
   anything off the named domain.

3. **Get a date and detail per offer.** For each candidate posting:
   - **Fetch per the table.** When a board is fetchable, give WebFetch an
     extraction prompt — ask for title, company, date posted, location,
     contract type, must-haves, and nice-to-haves in one pass — instead of
     fetching raw and re-reading.
   - **Snippet dates are evidence, not guesses.** Convert a relative date
     visible in the search snippet ("il y a 3 semaines", "2 weeks ago") into an
     absolute date counted back from today and record it as
     `~YYYY-MM-DD (snippet)`. Use `date unknown` only when neither snippet nor
     page gives any date signal. **Never fabricate a date or a company with no
     source.**
   - **Enrich gated leads from the employer's own posting.** For each kept
     offer from a gated board, you may run **one** extra WebSearch for
     `"<job title>" <company>` scoped to employer/ATS domains (the company's
     careers page, boards.greenhouse.io, jobs.lever.co, jobs.ashbyhq.com,
     *.teamtailor.com, myworkdayjobs.com, jobs.smartrecruiters.com) and fetch
     that page for the full text and posted date. Keep the original board link
     as the lead's `job_link`; put the canonical link in the report; a fit
     scored from the full text is not snippet-only.
   - When an offer stays snippet-only, keep the link and mark it
     `paste full text to tailor`.

4. **Recency + screening filter.** Compute the cutoff as one month before
   today; `~` snippet dates count as real dates. **Keep only** offers posted on
   or after the cutoff; drop anything clearly older. Offers with `date unknown`
   are **kept but flagged** (the user decides). Also **drop**: postings whose
   contract type is plainly not what the profile seeks (e.g. internships when
   the profile seeks a permanent role), and postings outside the profile's
   target location that aren't remote-compatible. **Keep but flag**: near-miss
   contract types (e.g. fixed-term when seeking permanent), and offers whose
   location or contract can't be confirmed — flag, don't guess. In the report,
   name every dropped category with at least one example.

5. **Estimate ATS fit (no CV produced).** Compare the posting's hard skills /
   tools / domain terms against `PROJECTS.md` keywords + tags and the master
   skills. Assign:
   - **Strong** — the role's core domain matches at least one project tag, most
     identifiable must-haves are in the corpus, and there is no explicit
     disqualifier.
   - **Moderate** — partial overlap; some must-haves missing.
   - **Weak** — little overlap, or the role mainly wants things the candidate
     hasn't done.

   Tie-breakers:
   - An explicit experience requirement clearly above the candidate's
     seniority (per the profile) caps fit at Moderate and goes first in gaps.
   - Snippet evidence that is **title-only** caps fit at Moderate.
   - When two levels are both defensible, choose the **lower** and say why.

   When scored from full text, show the fraction: `Strong (6/8 must-haves)`.
   When scored from a snippet only, append `(snippet-only, low confidence)` —
   be honest that the score is provisional until the full text is read. List
   the **biggest gaps** (must-haves the corpus can't honestly satisfy), judged
   against the Known gaps / Claim precisely sections.

6. **Write the report** to
   `applications/leads/report-<site>-<YYYY-MM-DD>.txt` (today's date; create
   the `applications/leads/` folder if needed; **if the file already exists,
   use `-run2`, `-run3`, ... — never overwrite an earlier run's report**).
   Plain text, one block per offer:

   ```
   find-jobs report — <site> — <YYYY-MM-DD>
   Searched: <the scope + keywords used>
   Kept N offers (last month). Dropped M: <each category, with an example>.

   1. <Job title> — <Company>
      Link:      <url>
      Canonical: <employer/ATS url, when found>
      Posted:    <YYYY-MM-DD | ~YYYY-MM-DD (snippet) | date unknown>
      Location:  <city / remote | unconfirmed>
      Contract:  <contract type | unconfirmed>
      Fit:       <Strong|Moderate|Weak> [(6/8 must-haves) | (snippet-only, low confidence)]
      Gaps:      <biggest missing must-haves, or "none notable">
      Tailor:    <"fetches clean" | "paste full text to tailor">

   2. ...
   ```

   Follow CLAUDE.md writing rules in the report: plain ASCII, no em-/en-dashes
   as sentence connectors, no AI buzzwords, concrete over vague.

7. **Append to the leads tracker.** Append one row per kept offer to
   `applications/leads.csv`. Create the file with this header if it doesn't
   exist:

   ```
   date_found,site,company,job_title,job_link,date_posted,location,contract,fit_level,confidence,gaps,status
   ```

   - `date_found` = today; `site` = the searched site; `date_posted` = the
     date, `~date (snippet)`, or `date unknown`; `location` / `contract` = what
     was confirmed, else blank; `fit_level` = Strong/Moderate/Weak with **no
     suffixes** (that's what `confidence` is for); `confidence` = `full` or
     `snippet`; `gaps` = short list; `status` = `lead` (`/tailor-cv` flips it
     to `applied` when a CV is produced for the lead).
   - **Quote** any field containing a comma. Don't rewrite existing rows.
   - **Dedupe:** skip any offer whose link — compared ignoring query strings
     and tracking parameters — is already in `leads.csv` or in
     `applications/applications.csv` (already applied). Also compare
     company + title (case-insensitive) against both files: on a match with a
     different URL, keep the offer but mark it `possible duplicate of
     <existing row>` in the report instead of silently re-adding it. Mention
     skipped duplicates in the report.

8. **Report back to the user** in chat: which site + queries were searched, how
   many offers kept vs dropped (and why), the standout Strong fits, which leads
   were enriched with a canonical employer posting, the report file path, how
   many rows were added to `leads.csv` (and any dups skipped), and the reminder
   that the next step is theirs: run `/tailor-cv` on the offers worth it.

## Guardrails

- **One site per run.** Discovery only on the named site; no multi-site sweep.
  Employer-page enrichment of an already-found lead (step 3) is allowed and is
  not a sweep.
- **Last month only.** Drop older offers; snippet-derived `~` dates count as
  dates; flag `date unknown`, never guess with no source.
- **Never invent** an offer, company, title, or date. If a posting can't be
  confirmed on the named site, leave it out.
- **No CV work here.** This skill never writes, tailors, or compiles a CV. It
  produces `report.txt` + `leads.csv` rows and stops. Tailoring is the user's
  separate `/tailor-cv` step.
- **Honest fit.** Score against what the candidate has actually done
  (`PROJECTS.md` + the master); when in doubt between two levels, pick the
  lower. Name gaps candidly; don't inflate a Weak fit to look better.
- **Human writing.** The report must read like the user's own notes — plain,
  specific, no AI-sounding filler (see CLAUDE.md).

---
name: tailor-cv
description: >-
  Tailor the candidate's CV to a specific job posting to maximize ATS keyword
  match, drawing ONLY from real content in PROJECTS.md and the master CVs
  (never invent). Use when the user provides a job posting (pasted text, a
  file path, or a URL) and wants a tailored CV, an ATS-optimized resume, or a
  per-job application. Detects the posting's language and outputs the matching
  CV language.
---

# /tailor-cv — Tailor the CV to a job posting

You produce a one-page, ATS-optimized version of the candidate's CV (see
"About the candidate" in CLAUDE.md) for a specific job posting. You **select
and reorder** real content; you **never fabricate**.

## Inputs

The job posting arrives as one of:
- **Pasted text** in the command arguments → use directly.
- **A file path** (e.g. `job.txt`, `.md`, `.pdf`) → read it.
- **A URL** → fetch it with WebFetch. Note: several boards (LinkedIn, Indeed,
  WTTJ, JobTeaser especially) gate postings behind login, JS, or a 403, so a
  fetch may return a sign-in shell or fail — if so, ask the user to paste the
  text or save it to a file.

**No posting? (networking, referral, consulting dossier, speculative
outreach.)** If the user wants a CV or artifact without a posting, don't
block: skip the posting analysis, pick the narrative the user names (or ask
which), and in step 4 write `context.md` (who it's for, what was requested,
what was sent) instead of `job.txt` and `match-report.md`. Log it in step 6
with `status = outreach`.

If neither a posting nor an outreach context is supplied, ask for one and stop.

## Source-of-truth files (read these every run)

- `CLAUDE.md` "About the candidate" — name, PDF file name, claimable headline
  titles, pdflatex path, CV languages.
- `PROJECTS.md` — the **superset catalog** of real, verifiable projects. Each
  has narrative tags, an ATS-keyword list, and ready-to-use bullets in each CV
  language. **This is the only place new project content may come from.**
  Never write a bullet or keyword not grounded here (or in the master). Its
  **"Known gaps (do not claim)"** and **"Claim precisely"** sections are the
  authority for the Gaps list and for what the Skills section may surface.
- **The master CVs** (LaTeX, same content/layout, ATS-hardened: T1 fontenc,
  text labels not icons, no photo, glyphtounicode). Tailor from the one
  matching the output language:
  - `cvMasterFr.tex` — French master.
  - `cvMasterAng.tex` — English master.
  Their fixed sections (Heading, Profile, Experience, Education, Skills,
  Certifications) are the scaffold. The **Projects** section is what you swap
  per job. Keep all macros, packages, and contact details exactly as-is.

## Workflow

1. **Read sources + sync check.** Read `PROJECTS.md` in full and **every**
   master present (you tailor from one, but the check needs all). Cross-check
   before tailoring:
   - the masters still mirror each other: same section structure, same
     Experience bullet counts, same contact and availability lines (skip this
     when only one master exists);
   - every project in the masters' Projects section exists in `PROJECTS.md`;
   - no factual conflicts (counts, dates, rankings) between a master bullet and
     its catalog entry.
   **Report any drift in chat and continue — never auto-edit a master.**

2. **Analyze the posting.** Determine:
   - **Output language** — the posting's language, within the candidate's CV
     languages. This selects the master and the bullet language from
     `PROJECTS.md`, so no on-the-fly translation of the fixed sections is
     needed. **If the posting mixes languages** (common shape: an EN title over
     a local-language body), the language of the
     requirements/responsibilities body wins, not the title. Near 50/50,
     default to the language of the candidate's target market (per CLAUDE.md)
     unless the posting says to apply in the other. If the posting's language
     isn't one of the CV languages, tell the user and ask which master to use.
     Regardless of the CV language, keep the posting's literal terms for
     exact-string ATS matching — an EN title like "Machine Learning Engineer"
     may be mirrored verbatim in a local-language CV's headline when genuinely
     true.
   - **ATS keywords** the filter will scan for: hard skills, tools, languages,
     frameworks, domain terms, and key responsibilities. Extract the literal
     terms.
   - **Dominant narrative(s)** — map the role to the tags defined in
     `PROJECTS.md`. Note which one to **lead** with.
   - **Job title / headline terms** — capture the posting's literal job title
     and the words it repeats.
   - **Must-have requirements** vs. nice-to-haves.

3. **Select content (no invention).**
   - Rank the catalog projects by overlap of their ATS keywords + tags with the
     posting. Pick the subset that fits **one page** — usually the number of
     projects the master's layout holds (typically 3); use one more or fewer
     only if length clearly allows.
   - **Honor the flagship.** If a `PROJECTS.md` entry is marked
     **Always include: yes**, it stays in the Projects section of **every**
     tailored CV regardless of the role, because it is the candidate's
     strongest credibility signal. Keep it even when its topic isn't the job's
     narrative — just don't lead with it unless the narrative fits, and pick
     the bullet subset that best matches the posting (reuse the master's
     bullets for it). So the usual pick is the flagship **plus** the catalog
     projects that best overlap the posting.
   - For each selected project, choose the **bullet subset** that maximizes
     keyword overlap. You may lightly trim/merge real bullets for length, but
     the claim must stay true to `PROJECTS.md`.
   - **Reorder** the Projects section to lead with the job's narrative.
   - **Headline & title (high impact):** retitle the headline line (the
     master's `\textit{\textbf{...}}` title) to mirror the posting's job
     title, but only from the **Claimable headline titles** list in CLAUDE.md —
     a title is claimable only if that list says so. Titles implying experience
     or seniority the candidate doesn't hold are **not** claimable — keep the
     master's title and mirror the posting's title in the Profile sentence
     instead. Rewrite the Profile summary to echo the posting's title and top
     must-haves. Never claim a title or seniority the candidate doesn't hold;
     keep the availability line and all contact details.
   - **Exact-string matching:** ATS filters often match literally. When the
     posting and the corpus express the **same** thing with different wording
     (e.g. "vision par ordinateur" vs "computer vision"), prefer the posting's
     exact term — but only when both are genuinely true and synonymous; never
     swap in a term that changes the meaning.
   - **Skills section:** reorder and surface job-relevant skills that are
     **already true** — present in the master's skills list or evidenced by a
     selected project's keywords. You may add a keyword **only** if it is
     grounded in `PROJECTS.md`/the master. Never add an unevidenced skill.
   - **Profile / Experience:** you may re-emphasize or rephrase existing real
     content to foreground what the job cares about. No new claims, no changed
     dates/employers/contact info. **Don't reword the Experience bullets the
     candidate wrote by hand** — reorder them if it helps the narrative, but
     keep their exact phrasing unless asked otherwise.
   - **Write in the candidate's voice (the master CV is the style reference).**
     New project bullets must read like the ones the candidate wrote, not like
     AI output:
     - **Reuse or lightly edit the master's existing bullets** wherever a
       project already appears there. Prefer the candidate's wording over a
       fresh rewrite; pull from `PROJECTS.md` only when the master has no
       bullet for it, and trim those to the master's length.
     - **Short tool list in the heading** — a few names, like the master. Don't
       dump 6+ tools into the `\emph{}`.
     - **Terse, one-claim bullets.** One idea per bullet, plain verb, matching
       the master's punctuation style. No stacking 5 keywords into a line, no
       "end-to-end platform of pipelines..." padding, no buzzwords (see
       CLAUDE.md "Sound human").
   - **Honest framing:** judge honesty against `PROJECTS.md` "Known gaps (do
     not claim)" and "Claim precisely". Never imply a gap away.

4. **Write output** to a per-job folder `applications/<slug>/`:
   - **Slug** = `company-role`, lowercase kebab-case. If the company is
     confidential or unknown, use `<domain>-<role>`. **If the folder already
     exists, do not overwrite it** — it may hold a CV already sent; confirm
     reuse with the user or suffix `-2`.
   - `cv.tex` — the tailored CV (valid LaTeX built from the master).
   - `match-report.md` — see below.
   - `job.txt` — the posting text, with the source URL + date applied at the
     top (so the folder is self-contained and auditable later). For outreach
     runs, `context.md` replaces `job.txt` and `match-report.md`.
   - `lettre.md` / `cover-letter.md` — **only if the user asked** for a cover
     letter (see "Cover letter" below). Other side artifacts (LinkedIn
     message, skills dossier) follow the same rule: only on explicit request,
     same no-invention and voice rules, and named in the tracker notes.

5. **Validate the LaTeX**, then **compile it locally and confirm one page.**
   First eyeball the generated `cv.tex`:
   - braces `{}` balanced; no stray unescaped `&`, `%`, `#`, `_`, `$`;
   - every `\begin{...}` / `…ListStart` has its matching `\end{...}` / `…ListEnd`;
   - only macros that exist in the master are used (no invented commands);
   - `\begin{document}` … `\end{document}` intact, accents still UTF-8.

   Then compile with the pdflatex from the CLAUDE.md profile (twice, for
   stable layout) from the job folder. Keep the source as `cv.tex` but name
   the PDF per the profile's **PDF file name** via `--jobname` (example on
   Windows/PowerShell):
   ```
   $pdflatex = "<pdflatex path from CLAUDE.md>"
   & $pdflatex --enable-installer --interaction=nonstopmode --jobname=<PDF file name minus .pdf> cv.tex   # run twice
   ```
   (If the profile says `overleaf`, skip the compile, hand off the `.tex`, and
   tell the user to verify the page count on Overleaf.)

   The `Output written on <name>.pdf (N pages, ...)` line must say **1 page**.
   If it says 2, the overflow is usually a *threshold* effect: the skills
   block is one indivisible `\item`, so when it can't fit at the bottom of
   page 1 the whole skills+certifications block jumps to page 2 (leaving a big
   gap). Trim a few lines (shorten the longest bullets, drop the
   least-relevant project's weakest bullet, tighten skills lines to one line
   each) and recompile until it's 1 page. Fix any LaTeX error the log reports
   before handing off.

   **Verify the text layer** (this is what the ATS actually parses): extract
   it with `pdftotext <name>.pdf -` (pdftotext ships with MiKTeX in the same
   bin folder; if it's missing, open the PDF with the Read tool instead) and
   confirm the name, the email, and the top ~8 posting keywords from the
   coverage table appear intact — accents included. Record the result in
   `match-report.md`; if a term is mangled or missing, investigate before
   handing off.

   After the page count and text layer check out, delete the compile clutter
   (`*.aux`, `*.out`, `*.log`) from the job folder.

6. **Log the application** by appending one row to
   `applications/applications.csv`
   (header: `date_applied,company,job_title,job_link,cv_tex_path,status,notes`).
   Use today's date, the company and title from the posting, the source link
   (or blank if pasted — but see the join below), the path to the new
   `cv.tex`, `status` = `applied` (or `outreach` when there was no posting),
   and notes naming any side artifacts. Quote any field containing a comma.
   Don't rewrite existing rows.

   **Join back to the leads tracker:** look the posting up in
   `applications/leads.csv` — match by URL first (ignoring query strings),
   else by case-insensitive company + title. If exactly one row matches: reuse
   its `job_link` in `applications.csv` when the user gave none, and update
   that row's `status` from `lead` to `applied` — change only that one field,
   leave every other row untouched. If several rows match, change none and say
   so.

7. **Report to the user**: the chosen language, the lead narrative, projects
   included (and which were dropped + why), estimated keyword coverage, honest
   gaps the posting wants that the corpus lacks, the tracker rows written
   (`applications.csv` + any `leads.csv` status flip), the confirmed page
   count from the local compile, and the PDF text-layer check result.

## Cover letter (only on request)

Do **not** generate a cover letter by default. Produce one only when the user
explicitly asks (e.g. "with a cover letter", "et une lettre de motivation", or
a `--cover-letter` flag). When asked, write `lettre.md` (FR) or
`cover-letter.md` (EN) into the job folder:
- **Natural, human, first-person** — no template boilerplate, no "I am writing
  to apply for...". Sound like the candidate, not a form letter.
- Match the posting's language; ~3 short paragraphs (hook → 1–2 concrete proof
  points from real experience/projects → fit + availability).
- **Grounded only in real content** (the master CV + `PROJECTS.md`) — same
  no-invention rule as the CV. Reference specific real work, not generic
  claims.

## match-report.md contents

- **Job:** title / company / language detected / lead narrative.
- **Keyword coverage:** two tables — **must-haves** first, then nice-to-haves —
  of the posting's key ATS terms → `covered (where)` / `partial` / `missing`
  (plain text labels, no emoji), with a summary line:
  `N of M must-haves covered (K partial)`.
- **PDF text layer:** the step-5 verification result (terms checked; all
  present, or which failed).
- **Projects included** and the catalog bullets each maps to.
- **Projects excluded** and why.
- **Gaps** — must-haves the real corpus cannot honestly satisfy (per
  `PROJECTS.md` Known gaps), with a candid note (don't paper over them).
- **Suggestions** — true content worth emphasizing in a cover letter /
  interview.

## Guardrails

- **Never invent.** Every bullet and keyword traces to `PROJECTS.md` or the
  master CV. If the job wants something the candidate hasn't done, it goes in
  *Gaps*, not the CV.
- **One page.** Trim to fit; these are options, not an all-of-the-above dump.
  Verify it with the local compile (step 5) — don't just eyeball the `.tex`.
- **Preserve the LaTeX scaffold** — packages, macros, contact info, ATS
  hardening.
- **Voice:** new bullets must read like the master (the candidate's
  hand-written CV), not like AI. Reuse their phrasing, short tool lists, terse
  one-claim bullets. See step 3 and CLAUDE.md "Sound human, never
  AI-generated".
- **Never overwrite an existing application folder**, and never rewrite
  existing tracker rows (the single `leads.csv` status flip in step 6 is the
  only permitted in-place change).
- **Compilation:** use the pdflatex path from CLAUDE.md with
  `--jobname=<PDF file name minus .pdf>` (step 5), confirm the page count and
  the text layer. The `.tex` stays Overleaf-compatible, so the user can also
  compile it there.

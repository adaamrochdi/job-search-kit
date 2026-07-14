# job-search-kit

An AI-assisted job search workflow for [Claude Code](https://claude.com/claude-code).
Three skills drive the whole loop:

- **`/find-jobs <site>`** — searches ONE job board you name, keeps only postings
  from the last month, scores your ATS fit against your real project catalog,
  and writes a report plus rows in a leads tracker. It never touches your CV.
- **`/tailor-cv <posting>`** — takes a job posting (pasted text, file, or URL)
  and produces a one-page, ATS-optimized LaTeX CV built ONLY from things you
  have actually done. It compiles the PDF locally, verifies the text layer an
  ATS would parse, writes a match report with honest gaps, and logs the
  application.
- **`/log-response <reply>`** — records an employer's reply (rejection,
  interview, offer) against the right tracker row.

The core rule everywhere: **never invent CV content**. Every bullet and keyword
must trace to your `PROJECTS.md` catalog or your master CV. If a job wants
something you haven't done, it's reported as a gap, never written on the CV.

## What you need

- [Claude Code](https://claude.com/claude-code) (the skills live in `.claude/skills/`).
- A LaTeX distribution to compile locally — [MiKTeX](https://miktex.org/) on
  Windows or TeX Live elsewhere. (You can compile on
  [Overleaf](https://www.overleaf.com/) instead; the `.tex` files stay
  Overleaf-compatible, you just lose the automatic page-count check.)

## Setup (once, ~30 minutes)

Everything personal lives in four files. Fill them in and the skills do the rest.

1. **`CLAUDE.md` — the candidate profile.** Replace every `<angle-bracket>`
   field in the "About the candidate" section: name, target roles, contract
   type, availability, CV languages, claimable headline titles, and your
   `pdflatex` path.
2. **`cvMasterFr.tex` / `cvMasterAng.tex` — your master CVs.** Write your real
   CV into the placeholder sections (both files are already ATS-hardened:
   T1 font encoding, text labels instead of icons, no photo, glyphtounicode).
   Keep both files in sync — same content, two languages. If you only apply in
   one language, delete the master you don't need.
3. **`PROJECTS.md` — your project catalog.** One entry per real, verifiable
   project: tags, ATS keywords, and ready-to-use bullets in each CV language.
   Also fill the "Known gaps (do not claim)" section — it is what keeps the
   tailoring honest.
4. Open the repo in Claude Code and run `/find-jobs <some board>` to test.


## Daily use

```
/find-jobs linkedin              # or apec, hellowork, welcometothejungle, ...
# read applications/leads/report-<site>-<date>.txt, pick the offers worth it
/tailor-cv <paste the posting, or give a URL / file path>
# send the compiled PDF from applications/<company-role>/
/log-response <paste the employer's reply when it arrives>
```

Two trackers, don't conflate them:

- `applications/leads.csv` — discovery output from `/find-jobs` (`status = lead`).
- `applications/applications.csv` — actual applications written by `/tailor-cv`
  (`status = applied` / `outreach`, later `rejected` / `interview` / `offer`
  via `/log-response`).

`python build_dashboard.py` bakes both trackers plus every application folder
into a single offline `dashboard.html`.

## Notes

- The kit was built for the **French market** (FR/EN bilingual, CDI-oriented,
  French job boards in the `/find-jobs` table). It generalizes: edit the site
  table in `.claude/skills/find-jobs/SKILL.md` and the profile fields in
  `CLAUDE.md` for another market.
- The "Sound human" section of `CLAUDE.md` is load-bearing: it stops the model
  from writing CV bullets and cover letters that read as AI-generated. Keep it.

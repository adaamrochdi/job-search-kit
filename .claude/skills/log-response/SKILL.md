---
name: log-response
description: >-
  Record an employer's reply (rejection, interview invite, offer, or other
  message) to an application already tracked in applications/applications.csv.
  Use when the user pastes or describes an email/message they received back
  from a job they applied to. Matches it to the right tracker row, updates
  that row's status, and appends a short dated note. Never drafts a reply,
  never touches the CV, never invents details beyond what the user gave.
allowed-tools: Read, Edit, Grep, Glob
---

# /log-response — Record an employer's reply

You update **one row** of `applications/applications.csv` to reflect a reply
the user received. You never draft a response, never touch a CV, and never
invent anything the message didn't say.

## Invocation

`/log-response <pasted email/message, or a plain description>`

E.g. paste the rejection email text, or just say "Acme rejected me" /
"Acme wants to schedule a call next Tuesday".

If nothing is given, ask the user to paste the message or describe what
happened, and stop.

## Workflow

1. **Read `applications/applications.csv`.**

2. **Match to a row.** Search by company name and job title
   (case-insensitive, partial match is fine) or by `job_link` if the message
   contains one. Then:
   - **One match** — proceed with it.
   - **Several matches** (e.g. two roles at the same company) — list them and
     ask the user which one.
   - **No match** — check `applications/leads.csv` for the same company/title
     in case it's a lead that never got a formal `/tailor-cv` pass. If still
     nothing, ask the user whether to add a new `applications.csv` row now,
     using only facts they actually gave (company, title, link if any) —
     never fabricate a `job_link` or `cv_tex_path`; leave those blank if
     unknown.

3. **Classify the reply.** From the message content or the user's
   description, determine the type:
   - **rejected** — explicit no / "we won't move forward" / "profil ne
     correspond pas" etc.
   - **interview** — invited to a call, screen, technical test, or in-person
     round.
   - **offer** — an actual offer of the role.
   - **other** — anything else (request for more info, acknowledgment of
     receipt, ghosting follow-up). For "other", leave `status` unchanged and
     just add a note.

   If the message is genuinely ambiguous between two types, ask rather than
   guessing.

4. **Update the tracker — that row only.**
   - Set `status` to `rejected` / `interview` / `offer` (leave as-is for
     "other").
   - Append to `notes` (don't overwrite what's already there — append with
     `; ` as a separator, matching the existing style) a short dated summary:
     `<TYPE> <YYYY-MM-DD>: <one-line factual recap>`. Pull the recap straight
     from what the user pasted/said — a next interview date/time/format if
     they gave one, the stated rejection reason if any, nothing they didn't
     say.
   - Every other row and every other field of this row stays untouched.

5. **Report back**: which row was matched (company + title), the status
   change (old -> new, or "unchanged" for "other"), and the note text added.
   For an **interview**, mention that adding it to the calendar is a separate
   step they can ask for — don't create a calendar event unless explicitly
   asked.

## Guardrails

- **Never invent.** Response content, dates, interview format, or rejection
  reasons must come from what the user pasted or said — never assume or infer
  beyond that.
- **Single-row edits only.** Touch exactly the matched row; never rewrite or
  reformat the rest of `applications.csv`.
- **Ask on ambiguity** — multiple matching rows, unclear reply type, or no
  match at all — instead of guessing.
- **Quote** any field containing a comma.
- **No side effects.** This skill doesn't draft a reply email, doesn't touch
  any CV, and doesn't create calendar events unless explicitly asked.
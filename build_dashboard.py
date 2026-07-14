#!/usr/bin/env python3
"""Build a self-contained dashboard.html for the job-search-kit project.

Reads applications/applications.csv and applications/leads.csv, gathers each
application folder's compiled PDF + match report (+ cover letter), and bakes
everything into a single offline HTML file you can double-click to open.

Re-run after each /find-jobs or /tailor-cv:

    python build_dashboard.py

The data is inlined (no fetch / no server needed). PDFs are referenced by
relative path, so keep dashboard.html at the repo root next to applications/.
"""

from __future__ import annotations

import csv
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
APPS_CSV = ROOT / "applications" / "applications.csv"
LEADS_CSV = ROOT / "applications" / "leads.csv"
OUT = ROOT / "dashboard.html"


# --------------------------------------------------------------------------- #
# Minimal markdown -> HTML (covers what match-report.md / lettre.md actually use:
# headings, pipe tables, bullet lists, bold, inline code, hr, paragraphs).
# --------------------------------------------------------------------------- #
def _inline(text: str) -> str:
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"`(.+?)`", r"<code>\1</code>", text)
    return text


def md_to_html(md: str) -> str:
    lines = md.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    i = 0
    in_list = False

    def close_list() -> None:
        nonlocal in_list
        if in_list:
            out.append("</ul>")
            in_list = False

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # table: header row then |---| separator
        if stripped.startswith("|") and i + 1 < len(lines) and re.match(
            r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]
        ):
            close_list()
            header = [c.strip() for c in stripped.strip("|").split("|")]
            out.append('<table class="md"><thead><tr>')
            out.extend(f"<th>{_inline(c)}</th>" for c in header)
            out.append("</tr></thead><tbody>")
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                out.append("<tr>")
                out.extend(f"<td>{_inline(c)}</td>" for c in cells)
                out.append("</tr>")
                i += 1
            out.append("</tbody></table>")
            continue

        if not stripped:
            close_list()
            i += 1
            continue

        m = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if m:
            close_list()
            level = len(m.group(1))
            out.append(f"<h{level}>{_inline(m.group(2))}</h{level}>")
            i += 1
            continue

        if re.match(r"^---+$", stripped):
            close_list()
            out.append("<hr>")
            i += 1
            continue

        m = re.match(r"^[-*]\s+(.*)$", stripped)
        if m:
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append(f"<li>{_inline(m.group(1))}</li>")
            i += 1
            continue

        close_list()
        out.append(f"<p>{_inline(stripped)}</p>")
        i += 1

    close_list()
    return "\n".join(out)


def read_text(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8")
    except Exception:
        try:
            return p.read_text(encoding="latin-1")
        except Exception:
            return ""


def rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def norm_company(name: str) -> str:
    name = name.lower()
    name = re.sub(r"\(.*?\)", "", name)
    name = re.sub(r"[^a-z0-9 ]", "", name)
    for stop in (" next", " france", " ai", " group", " groupe"):
        if name.endswith(stop):
            name = name[: -len(stop)]
    return name.strip()


# --------------------------------------------------------------------------- #
# Gather data
# --------------------------------------------------------------------------- #
def load_applications() -> list[dict]:
    rows: list[dict] = []
    with APPS_CSV.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if not (r.get("company") or "").strip():
                continue
            tex = (r.get("cv_tex_path") or "").strip()
            folder = (ROOT / tex).parent if tex else None
            pdf = report_html = letter_html = ""
            if folder and folder.is_dir():
                pdf_path = next(folder.glob("cv_*.pdf"), None)
                if pdf_path is not None:
                    pdf = rel(pdf_path)
                mr = folder / "match-report.md"
                if mr.exists():
                    report_html = md_to_html(read_text(mr))
                lt = folder / "lettre.md"
                if lt.exists():
                    letter_html = md_to_html(read_text(lt))
            rows.append(
                {
                    "date": (r.get("date_applied") or "").strip(),
                    "company": (r.get("company") or "").strip(),
                    "title": (r.get("job_title") or "").strip(),
                    "link": (r.get("job_link") or "").strip(),
                    "status": (r.get("status") or "").strip(),
                    "notes": (r.get("notes") or "").strip(),
                    "pdf": pdf,
                    "folder": rel(folder) if folder and folder.is_dir() else "",
                    "report": report_html,
                    "letter": letter_html,
                }
            )
    return rows


def load_leads(applied_companies: set[str], applied_links: set[str]) -> list[dict]:
    rows: list[dict] = []
    with LEADS_CSV.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if not (r.get("company") or "").strip():
                continue
            link = (r.get("job_link") or "").strip()
            company = (r.get("company") or "").strip()
            fit = (r.get("fit_level") or "").strip()
            applied = (
                norm_company(company) in applied_companies or (link and link in applied_links)
            )
            rows.append(
                {
                    "date": (r.get("date_found") or "").strip(),
                    "site": (r.get("site") or "").strip(),
                    "company": company,
                    "title": (r.get("job_title") or "").strip(),
                    "link": link,
                    "posted": (r.get("date_posted") or "").strip(),
                    "fit": fit,
                    "fit_bucket": fit.split()[0] if fit else "Unknown",
                    "gaps": (r.get("gaps") or "").strip(),
                    "status": (r.get("status") or "").strip(),
                    "applied": applied,
                }
            )
    return rows


def build_stats(apps: list[dict], leads: list[dict]) -> dict:
    fit_counts: dict[str, int] = {}
    for l in leads:
        fit_counts[l["fit_bucket"]] = fit_counts.get(l["fit_bucket"], 0) + 1
    return {
        "applied": len(apps),
        "leads": len(leads),
        "leads_applied": sum(1 for l in leads if l["applied"]),
        "sites": sorted({l["site"] for l in leads if l["site"]}),
        "fit": fit_counts,
        "with_letter": sum(1 for a in apps if a["letter"]),
    }


# --------------------------------------------------------------------------- #
# HTML
# --------------------------------------------------------------------------- #
TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>job-search-kit dashboard</title>
<style>
:root {
  --bg:#0f1419; --panel:#1a212b; --panel2:#222b38; --line:#2c3848;
  --text:#e6edf3; --muted:#8b98a8; --accent:#4aa3ff;
  --strong:#3fb950; --moderate:#d29922; --weak:#f85149; --unknown:#6e7681;
}
* { box-sizing:border-box; }
body { margin:0; font:14px/1.5 -apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;
  background:var(--bg); color:var(--text); }
header { padding:18px 24px; border-bottom:1px solid var(--line); background:var(--panel); }
h1 { margin:0 0 4px; font-size:18px; }
.sub { color:var(--muted); font-size:13px; }
.stats { display:flex; flex-wrap:wrap; gap:10px; margin-top:14px; }
.stat { background:var(--panel2); border:1px solid var(--line); border-radius:8px;
  padding:8px 14px; min-width:90px; }
.stat .n { font-size:20px; font-weight:700; }
.stat .l { color:var(--muted); font-size:11px; text-transform:uppercase; letter-spacing:.04em; }
.tabs { display:flex; gap:4px; padding:12px 24px 0; border-bottom:1px solid var(--line);
  background:var(--panel); }
.tab { padding:8px 16px; cursor:pointer; border:1px solid transparent; border-bottom:none;
  border-radius:8px 8px 0 0; color:var(--muted); }
.tab.active { background:var(--bg); color:var(--text); border-color:var(--line); }
.wrap { padding:18px 24px; }
.controls { display:flex; flex-wrap:wrap; gap:8px; margin-bottom:14px; align-items:center; }
input[type=search], select { background:var(--panel2); border:1px solid var(--line);
  color:var(--text); border-radius:6px; padding:7px 10px; font-size:13px; }
input[type=search] { min-width:240px; }
.split { display:grid; grid-template-columns:1fr 1fr; gap:16px; align-items:start; }
@media (max-width:1100px){ .split { grid-template-columns:1fr; } }
table { width:100%; border-collapse:collapse; }
th, td { text-align:left; padding:8px 10px; border-bottom:1px solid var(--line);
  vertical-align:top; }
th { color:var(--muted); font-size:11px; text-transform:uppercase; letter-spacing:.04em;
  cursor:pointer; user-select:none; white-space:nowrap; }
tbody tr { cursor:pointer; }
tbody tr:hover { background:var(--panel2); }
tbody tr.sel { background:#1d2c3e; }
a { color:var(--accent); text-decoration:none; }
a:hover { text-decoration:underline; }
.badge { display:inline-block; padding:2px 8px; border-radius:20px; font-size:11px;
  font-weight:600; white-space:nowrap; }
.fit-Strong { background:rgba(63,185,80,.18); color:var(--strong); }
.fit-Moderate { background:rgba(210,153,34,.18); color:var(--moderate); }
.fit-Weak { background:rgba(248,81,73,.18); color:var(--weak); }
.fit-Unknown { background:rgba(110,118,129,.2); color:var(--unknown); }
.pill { background:var(--panel2); border:1px solid var(--line); color:var(--muted);
  padding:2px 8px; border-radius:20px; font-size:11px; }
.pill.app { background:rgba(74,163,255,.16); color:var(--accent); border-color:transparent; }
.muted { color:var(--muted); }
.gaps { color:var(--muted); font-size:12.5px; max-width:380px; }
.pane { position:sticky; top:14px; }
.pane .pdf { width:100%; height:78vh; border:1px solid var(--line); border-radius:8px;
  background:#fff; }
.pane h3 { margin:0 0 8px; font-size:15px; }
.pane .placeholder { color:var(--muted); padding:40px; text-align:center;
  border:1px dashed var(--line); border-radius:8px; }
.docbtns { display:flex; gap:8px; margin:8px 0 12px; }
.docbtns button { background:var(--panel2); border:1px solid var(--line); color:var(--text);
  border-radius:6px; padding:6px 12px; cursor:pointer; font-size:12.5px; }
.docbtns button.on { border-color:var(--accent); color:var(--accent); }
.report { background:var(--panel); border:1px solid var(--line); border-radius:8px;
  padding:4px 16px 12px; max-height:78vh; overflow:auto; }
.report h1 { font-size:16px; } .report h2 { font-size:14px; border-bottom:1px solid var(--line);
  padding-bottom:4px; } .report h3 { font-size:13px; }
.report table.md { font-size:12.5px; margin:8px 0; }
.report code { background:var(--panel2); padding:1px 5px; border-radius:4px; font-size:12px; }
.report hr { border:0; border-top:1px solid var(--line); }
.hidden { display:none; }
.count { color:var(--muted); font-size:12px; margin-left:auto; }
</style>
</head>
<body>
<header>
  <h1>job-search-kit dashboard <span class="sub">— generated __GENDATE__</span></h1>
  <div class="stats" id="stats"></div>
</header>
<div class="tabs">
  <div class="tab active" data-tab="apps">Applications</div>
  <div class="tab" data-tab="leads">Leads</div>
</div>

<div class="wrap" id="tab-apps">
  <div class="controls">
    <input type="search" id="appSearch" placeholder="Filter company / role / status...">
    <span class="count" id="appCount"></span>
  </div>
  <div class="split">
    <div>
      <table id="appTable">
        <thead><tr>
          <th data-k="date">Date</th><th data-k="company">Company</th>
          <th data-k="title">Role</th><th data-k="status">Status</th>
        </tr></thead>
        <tbody></tbody>
      </table>
    </div>
    <div class="pane" id="appPane">
      <div class="placeholder">Select an application to preview its CV and match report.</div>
    </div>
  </div>
</div>

<div class="wrap hidden" id="tab-leads">
  <div class="controls">
    <input type="search" id="leadSearch" placeholder="Filter company / role / gaps...">
    <select id="fitFilter"><option value="">All fits</option>
      <option>Strong</option><option>Moderate</option><option>Weak</option></select>
    <select id="siteFilter"><option value="">All sites</option></select>
    <select id="appliedFilter"><option value="">Applied or not</option>
      <option value="yes">Applied</option><option value="no">Not yet</option></select>
    <span class="count" id="leadCount"></span>
  </div>
  <table id="leadTable">
    <thead><tr>
      <th data-k="fit_bucket">Fit</th><th data-k="company">Company</th>
      <th data-k="title">Role</th><th data-k="site">Site</th>
      <th data-k="gaps">Gaps</th><th data-k="applied">Status</th>
    </tr></thead>
    <tbody></tbody>
  </table>
</div>

<script>
const APPS = __APPS__;
const LEADS = __LEADS__;
const STATS = __STATS__;

const esc = s => (s||"").replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));

// ---- stats ----
const fitOrder = ["Strong","Moderate","Weak","Unknown"];
const fitStats = fitOrder.filter(f=>STATS.fit[f]).map(f=>`${f} ${STATS.fit[f]}`).join(" · ");
document.getElementById('stats').innerHTML = [
  ['Applied', STATS.applied],
  ['Leads', STATS.leads],
  ['Leads acted on', STATS.leads_applied],
  ['Cover letters', STATS.with_letter],
  ['Sites', STATS.sites.length],
].map(([l,n])=>`<div class="stat"><div class="n">${n}</div><div class="l">${l}</div></div>`).join('')
 + `<div class="stat"><div class="n" style="font-size:13px;line-height:2.1">${fitStats}</div><div class="l">Lead fit</div></div>`;

// ---- tabs ----
document.querySelectorAll('.tab').forEach(t=>t.onclick=()=>{
  document.querySelectorAll('.tab').forEach(x=>x.classList.remove('active'));
  t.classList.add('active');
  document.getElementById('tab-apps').classList.toggle('hidden', t.dataset.tab!=='apps');
  document.getElementById('tab-leads').classList.toggle('hidden', t.dataset.tab!=='leads');
});

// ---- generic sort ----
function makeSort(getRows, render){
  let key=null, dir=1;
  return th=>{
    const k=th.dataset.k;
    dir = key===k ? -dir : 1; key=k;
    getRows().sort((a,b)=>{
      let x=a[k], y=b[k];
      if(typeof x==='boolean'){x=x?1:0;y=y?1:0;}
      x=(x??'').toString().toLowerCase(); y=(y??'').toString().toLowerCase();
      return x<y?-dir:x>y?dir:0;
    });
    render();
  };
}

// ---- applications ----
let appView = APPS.slice(), selApp = null;
const appBody = document.querySelector('#appTable tbody');
function renderApps(){
  const q = document.getElementById('appSearch').value.toLowerCase();
  const rows = appView.filter(a =>
    (a.company+a.title+a.status+a.notes).toLowerCase().includes(q));
  document.getElementById('appCount').textContent = `${rows.length} / ${APPS.length}`;
  appBody.innerHTML = rows.map(a=>{
    const i = APPS.indexOf(a);
    return `<tr data-i="${i}" class="${i===selApp?'sel':''}">
      <td class="muted">${esc(a.date)}</td>
      <td><strong>${esc(a.company)}</strong></td>
      <td>${esc(a.title)}${a.link?` <a href="${esc(a.link)}" target="_blank" title="Open posting">&#8599;</a>`:''}</td>
      <td><span class="pill ${a.status==='applied'?'app':''}">${esc(a.status)}</span></td>
    </tr>`;
  }).join('');
  appBody.querySelectorAll('tr').forEach(tr=>tr.onclick=()=>selectApp(+tr.dataset.i));
}
function selectApp(i){
  selApp=i; renderApps();
  const a=APPS[i], pane=document.getElementById('appPane');
  const hasPdf=!!a.pdf, hasReport=!!a.report, hasLetter=!!a.letter;
  pane.innerHTML = `<h3>${esc(a.company)} — ${esc(a.title)}</h3>
    ${a.notes?`<p class="muted">${esc(a.notes)}</p>`:''}
    <div class="docbtns">
      ${hasPdf?`<button data-d="pdf" class="on">CV (PDF)</button>`:''}
      ${hasReport?`<button data-d="report">Match report</button>`:''}
      ${hasLetter?`<button data-d="letter">Cover letter</button>`:''}
      ${a.folder?`<a class="pill" href="${esc(a.folder)}/" target="_blank" style="align-self:center">Open folder</a>`:''}
    </div>
    <div id="docview"></div>`;
  const views={
    pdf: hasPdf?`<iframe class="pdf" src="${esc(a.pdf)}#view=FitH"></iframe>`
               :`<div class="placeholder">No compiled PDF found.</div>`,
    report: `<div class="report">${hasReport?a.report:'<p class="muted">No match report.</p>'}</div>`,
    letter: `<div class="report">${hasLetter?a.letter:'<p class="muted">No cover letter.</p>'}</div>`,
  };
  const dv=pane.querySelector('#docview');
  const show=d=>{dv.innerHTML=views[d];
    pane.querySelectorAll('.docbtns button').forEach(b=>b.classList.toggle('on',b.dataset.d===d));};
  pane.querySelectorAll('.docbtns button').forEach(b=>b.onclick=()=>show(b.dataset.d));
  show(hasPdf?'pdf':hasReport?'report':'letter');
}
document.getElementById('appSearch').oninput=renderApps;
document.querySelectorAll('#appTable th').forEach(th=>th.onclick=makeSort(()=>appView,renderApps).bind(null,th));

// ---- leads ----
const leadBody=document.querySelector('#leadTable tbody');
let leadView=LEADS.slice();
const siteSel=document.getElementById('siteFilter');
STATS.sites.forEach(s=>{const o=document.createElement('option');o.textContent=s;siteSel.appendChild(o);});
function renderLeads(){
  const q=document.getElementById('leadSearch').value.toLowerCase();
  const fit=document.getElementById('fitFilter').value;
  const site=document.getElementById('siteFilter').value;
  const ap=document.getElementById('appliedFilter').value;
  const rows=leadView.filter(l=>
    (l.company+l.title+l.gaps).toLowerCase().includes(q)
    && (!fit||l.fit_bucket===fit) && (!site||l.site===site)
    && (!ap || (ap==='yes')===l.applied));
  document.getElementById('leadCount').textContent=`${rows.length} / ${LEADS.length}`;
  leadBody.innerHTML=rows.map(l=>`<tr>
    <td><span class="badge fit-${l.fit_bucket}">${esc(l.fit_bucket)}</span></td>
    <td><strong>${esc(l.company)}</strong></td>
    <td>${esc(l.title)}${l.link?` <a href="${esc(l.link)}" target="_blank" title="Open posting">&#8599;</a>`:''}</td>
    <td class="muted">${esc(l.site)}</td>
    <td class="gaps">${esc(l.gaps)}</td>
    <td>${l.applied?'<span class="pill app">applied</span>':'<span class="pill">lead</span>'}</td>
  </tr>`).join('');
}
['leadSearch','fitFilter','siteFilter','appliedFilter'].forEach(id=>{
  const el=document.getElementById(id); el.oninput=renderLeads; el.onchange=renderLeads;});
document.querySelectorAll('#leadTable th').forEach(th=>th.onclick=makeSort(()=>leadView,renderLeads).bind(null,th));

renderApps(); renderLeads();
if(APPS.length) selectApp(0);
</script>
</body>
</html>
"""


def main() -> None:
    apps = load_applications()
    applied_companies = {norm_company(a["company"]) for a in apps}
    applied_links = {a["link"] for a in apps if a["link"]}
    leads = load_leads(applied_companies, applied_links)
    stats = build_stats(apps, leads)

    from datetime import date

    html_out = (
        TEMPLATE.replace("__APPS__", json.dumps(apps, ensure_ascii=False))
        .replace("__LEADS__", json.dumps(leads, ensure_ascii=False))
        .replace("__STATS__", json.dumps(stats, ensure_ascii=False))
        .replace("__GENDATE__", date.today().isoformat())
    )
    OUT.write_text(html_out, encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)}  ({len(apps)} applications, {len(leads)} leads)")


if __name__ == "__main__":
    main()

"""
assemble.py — composes diagnose-out/diagnosis.html from per-pass artifacts.

Output is a self-contained, single-file HTML report. The file embeds its own
findings + annotations as JSON inside a <script type="application/json"> tag.
The repo owner opens the file in any browser, fills in `Confirmed` and `Notes`
per finding, then clicks "Save annotated HTML" — JavaScript regenerates the
full document with annotations baked into the embedded JSON, and triggers a
download. The owner emails that file back; /slice-candidates extracts the
embedded JSON to drive the backlog.

This script reads:
  $OUT/sections/*.md          (per-pass prose, written by subagents)
  $OUT/findings/*.yaml        (per-pass structured findings)
  $OUT/summary/*.md           (per-pass one-paragraph self-summaries)
  $OUT/diagnosis.html         (prior run, optional — for state carryover)

It writes:
  $OUT/diagnosis.html         (new master, single self-contained HTML file)
  $OUT/diagnosis.prev.html    (rotated prior, if there was one)

Never reads or writes anything in the analyzed repo itself.
"""

from __future__ import annotations

import argparse
import html as htmlmod
import json
import re
import shutil
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import yaml

PASS_ORDER = [
    "01-intent",
    "02-architecture",
    "03a-dead-code",
    "03b-duplicates",
    "03c-size-outliers",
    "03d-half-wired",
    "03e-contradictions",
    "03f-layering",
    "03g-dead-config",
    "03h-test-coverage",
    "04-ai-bloat",
]

REQUIRED_FIELDS = (
    "id", "pass", "category", "severity", "blast_radius", "reversibility",
    "title", "description", "evidence", "suggested_action",
    "effort_estimate", "slice_candidate",
)

SEVERITY_RANK = {"critical": 4, "high": 3, "medium": 2, "low": 1}


# ---------------------------------------------------------------------------
# Loading inputs
# ---------------------------------------------------------------------------


def load_findings(findings_dir: Path) -> list[dict]:
    by_id: dict[str, dict] = {}
    if not findings_dir.exists():
        return []
    for path in sorted(findings_dir.glob("*.yaml")):
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8")) or []
        except yaml.YAMLError as exc:
            raise SystemExit(f"YAML parse failure in {path}: {exc}")
        if not isinstance(data, list):
            raise SystemExit(f"{path}: top level must be a YAML list")
        for entry in data:
            missing = [f for f in REQUIRED_FIELDS if f not in entry]
            if missing:
                raise SystemExit(
                    f"{path}: finding missing fields {missing}: "
                    f"{entry.get('id', '<no-id>')}"
                )
            by_id[entry["id"]] = entry
    return sorted(
        by_id.values(),
        key=lambda f: (-SEVERITY_RANK.get(f["severity"], 0), f["id"]),
    )


def parse_prior_state(prior_html: Path) -> dict:
    """Extract embedded JSON state from a prior diagnosis.html.

    Returns the parsed state dict, or an empty dict if not found.
    """
    if not prior_html.exists():
        return {}
    text = prior_html.read_text(encoding="utf-8")
    m = re.search(
        r'<script\s+type="application/json"\s+id="diagnose-data">(.*?)</script>',
        text,
        re.DOTALL,
    )
    if not m:
        return {}
    raw = m.group(1).strip()
    # JSON inside script tags may have escaped </script> — undo.
    raw = raw.replace("<\\/script>", "</script>")
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {}


def read_optional(path: Path) -> str:
    if path.exists():
        return path.read_text(encoding="utf-8").rstrip() + "\n"
    return ""


# ---------------------------------------------------------------------------
# Minimal markdown -> HTML converter (subset used by pass templates)
# ---------------------------------------------------------------------------


def md_to_html(text: str) -> str:
    """Convert a constrained markdown subset to HTML.

    Supports: headings (##/###/####), paragraphs, bullet lists,
    pipe tables, fenced code blocks, inline code, bold, italic, links, hr.
    """
    if not text or not text.strip():
        return ""
    lines = text.splitlines()
    out: list[str] = []
    i = 0
    in_list = False
    in_code = False
    in_table = False
    table_rows: list[list[str]] = []
    para_buf: list[str] = []

    def inline(s: str) -> str:
        s = htmlmod.escape(s)
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", s)
        s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
        return s

    def flush_para() -> None:
        nonlocal para_buf
        if para_buf:
            joined = " ".join(p.strip() for p in para_buf)
            out.append(f"<p>{inline(joined)}</p>")
            para_buf = []

    def flush_table() -> None:
        nonlocal table_rows, in_table
        if not table_rows:
            in_table = False
            return
        header = table_rows[0]
        body = table_rows[2:] if len(table_rows) > 2 else []
        out.append('<table class="md-table">')
        out.append("<thead><tr>")
        for cell in header:
            out.append(f"<th>{inline(cell)}</th>")
        out.append("</tr></thead>")
        if body:
            out.append("<tbody>")
            for row in body:
                out.append("<tr>")
                for cell in row:
                    out.append(f"<td>{inline(cell)}</td>")
                out.append("</tr>")
            out.append("</tbody>")
        out.append("</table>")
        table_rows = []
        in_table = False

    def close_list() -> None:
        nonlocal in_list
        if in_list:
            out.append("</ul>")
            in_list = False

    while i < len(lines):
        line = lines[i]
        # Fenced code block
        if line.strip().startswith("```"):
            flush_para()
            close_list()
            if in_table:
                flush_table()
            if in_code:
                out.append("</code></pre>")
                in_code = False
            else:
                out.append('<pre><code class="code-block">')
                in_code = True
            i += 1
            continue
        if in_code:
            out.append(htmlmod.escape(line))
            i += 1
            continue
        # Heading
        m = re.match(r"^(#{1,6})\s+(.+)$", line)
        if m:
            flush_para()
            close_list()
            if in_table:
                flush_table()
            level = len(m.group(1))
            out.append(f"<h{level}>{inline(m.group(2))}</h{level}>")
            i += 1
            continue
        # Horizontal rule
        if re.match(r"^---+$", line.strip()):
            flush_para()
            close_list()
            if in_table:
                flush_table()
            out.append("<hr>")
            i += 1
            continue
        # Table row
        if line.strip().startswith("|") and line.strip().endswith("|"):
            flush_para()
            close_list()
            in_table = True
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            table_rows.append(cells)
            i += 1
            continue
        else:
            if in_table:
                flush_table()
        # List item
        m = re.match(r"^(\s*)[-*]\s+(.+)$", line)
        if m:
            flush_para()
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append(f"<li>{inline(m.group(2))}</li>")
            i += 1
            continue
        else:
            close_list()
        # Blank line ends paragraph
        if not line.strip():
            flush_para()
            i += 1
            continue
        # Default: accumulate paragraph
        para_buf.append(line)
        i += 1

    flush_para()
    close_list()
    if in_table:
        flush_table()
    if in_code:
        out.append("</code></pre>")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# HTML rendering
# ---------------------------------------------------------------------------


CSS = """
:root {
  --bg: #ffffff;
  --fg: #1c1f24;
  --muted: #6b7180;
  --border: #d8dce3;
  --accent: #2f4eda;
  --critical: #b91c1c;
  --high: #c2410c;
  --medium: #b45309;
  --low: #4b5563;
  --new: #1e40af;
  --persisting: #4b5563;
  --resolved: #047857;
  --code-bg: #f4f5f8;
  --row-hover: #f7f8fb;
}
* { box-sizing: border-box; }
body {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  font-size: 15px;
  line-height: 1.55;
  color: var(--fg);
  background: var(--bg);
  margin: 0;
  padding: 0;
}
header {
  position: sticky;
  top: 0;
  background: var(--bg);
  border-bottom: 1px solid var(--border);
  padding: 16px 24px;
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
  z-index: 10;
}
header h1 { margin: 0; font-size: 20px; flex: 0 0 auto; }
header .meta { color: var(--muted); font-size: 13px; flex: 1 1 auto; }
header .actions { display: flex; align-items: center; gap: 12px; }
button {
  background: var(--accent);
  color: white;
  border: 0;
  padding: 8px 14px;
  border-radius: 4px;
  font-size: 14px;
  cursor: pointer;
}
button:hover { opacity: 0.92; }
#save-status { font-size: 13px; color: var(--muted); }
#save-status.dirty { color: var(--high); }
#save-status.saved { color: var(--resolved); }
main { max-width: 1100px; margin: 0 auto; padding: 24px; }
section { margin-bottom: 36px; }
h1, h2, h3, h4 { line-height: 1.25; }
h2 { font-size: 22px; border-bottom: 1px solid var(--border); padding-bottom: 6px; }
h3 { font-size: 18px; }
h4 { font-size: 16px; color: var(--muted); }
code { background: var(--code-bg); padding: 1px 5px; border-radius: 3px; font-size: 0.92em; }
pre { background: var(--code-bg); padding: 12px; border-radius: 4px; overflow-x: auto; }
pre code { background: transparent; padding: 0; }
.md-table {
  border-collapse: collapse;
  margin: 12px 0;
  font-size: 14px;
  width: 100%;
}
.md-table th, .md-table td {
  border: 1px solid var(--border);
  padding: 6px 10px;
  vertical-align: top;
  text-align: left;
}
.md-table th { background: var(--code-bg); }
.exec-line {
  font-size: 14px;
  color: var(--muted);
  margin-bottom: 14px;
}
.pass-summary {
  font-size: 14px;
  margin-bottom: 6px;
}
.pass-summary .pass-name {
  font-weight: 600;
  color: var(--accent);
}
.finding-detail {
  border-left: 3px solid var(--border);
  padding: 10px 14px;
  margin: 12px 0;
  background: var(--code-bg);
  border-radius: 0 4px 4px 0;
}
.finding-detail h4 { margin: 0 0 6px 0; color: var(--fg); }
.finding-detail .meta-line { font-size: 13px; color: var(--muted); margin-bottom: 8px; }
.finding-detail ul { margin: 6px 0; }
.findings-table {
  border-collapse: collapse;
  width: 100%;
  font-size: 13px;
}
.findings-table th, .findings-table td {
  border: 1px solid var(--border);
  padding: 8px 10px;
  vertical-align: top;
  text-align: left;
}
.findings-table th { background: var(--code-bg); position: sticky; top: 56px; z-index: 5; }
.findings-table tr:hover { background: var(--row-hover); }
.findings-table .id-col { font-family: ui-monospace, SFMono-Regular, monospace; font-size: 12px; white-space: nowrap; }
.findings-table .title-col { min-width: 280px; }
.findings-table textarea {
  width: 220px;
  min-height: 44px;
  font: inherit;
  border: 1px solid var(--border);
  border-radius: 3px;
  padding: 4px 6px;
  resize: vertical;
}
.findings-table select {
  font: inherit;
  border: 1px solid var(--border);
  border-radius: 3px;
  padding: 4px 6px;
}
.badge {
  display: inline-block;
  padding: 2px 7px;
  border-radius: 10px;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.02em;
  text-transform: uppercase;
  color: white;
}
.badge.new { background: var(--new); }
.badge.persisting { background: var(--persisting); }
.badge.resolved { background: var(--resolved); }
.sev-critical { color: var(--critical); font-weight: 600; }
.sev-high { color: var(--high); font-weight: 600; }
.sev-medium { color: var(--medium); font-weight: 600; }
.sev-low { color: var(--low); }
.hint {
  background: #fff8db;
  border: 1px solid #f7d660;
  padding: 8px 12px;
  border-radius: 4px;
  font-size: 14px;
}
details summary { cursor: pointer; color: var(--accent); }
details[open] summary { margin-bottom: 6px; }
@media print {
  header, button, #save-status { display: none !important; }
}
"""


JS_TEMPLATE = """
(function () {
  const dataEl = document.getElementById('diagnose-data');
  if (!dataEl) return;
  let raw = dataEl.textContent.trim();
  // Undo any escape that protected </script>
  raw = raw.replace(/<\\\\\\//g, '</');
  let data;
  try { data = JSON.parse(raw); } catch (e) { console.error('Bad embedded JSON', e); return; }
  data.annotations = data.annotations || {};

  const localKey = 'diagnose:' + (data.generated || 'unknown');

  function setStatus(text, cls) {
    const s = document.getElementById('save-status');
    s.textContent = text;
    s.className = cls || '';
  }

  function applyAnnotation(id, anno) {
    const row = document.querySelector('tr[data-finding-id="' + cssEscape(id) + '"]');
    if (!row) return;
    const sel = row.querySelector('select.confirmed');
    const txt = row.querySelector('textarea.notes');
    if (sel) sel.value = anno.confirmed || '';
    if (txt) txt.value = anno.notes || '';
  }

  function cssEscape(s) {
    return String(s).replace(/[^a-zA-Z0-9_-]/g, '\\\\$&');
  }

  // Initial load: prefer embedded JSON.
  Object.entries(data.annotations).forEach(([id, anno]) => applyAnnotation(id, anno));

  // Restore any unsaved draft from localStorage if newer than embedded.
  try {
    const stored = localStorage.getItem(localKey);
    if (stored) {
      const parsed = JSON.parse(stored);
      if (parsed && parsed.annotations && Object.keys(parsed.annotations).length) {
        Object.entries(parsed.annotations).forEach(([id, anno]) => applyAnnotation(id, anno));
        setStatus('Restored unsaved draft from this browser. Click Save annotated HTML to commit.', 'dirty');
      }
    }
  } catch (e) { /* ignore */ }

  function collect() {
    const out = {};
    document.querySelectorAll('tr[data-finding-id]').forEach(row => {
      const id = row.dataset.findingId;
      const sel = row.querySelector('select.confirmed');
      const txt = row.querySelector('textarea.notes');
      const conf = sel ? sel.value : '';
      const notes = txt ? txt.value : '';
      if (conf || notes) out[id] = { confirmed: conf, notes: notes };
    });
    return out;
  }

  let dirty = false;
  let saveTimer = null;
  function markDirty() {
    dirty = true;
    setStatus('Unsaved changes', 'dirty');
    clearTimeout(saveTimer);
    saveTimer = setTimeout(() => {
      try {
        localStorage.setItem(localKey, JSON.stringify({ annotations: collect() }));
      } catch (e) {}
    }, 500);
  }

  document.querySelectorAll('select.confirmed, textarea.notes').forEach(el => {
    el.addEventListener('change', markDirty);
    el.addEventListener('input', markDirty);
  });

  document.getElementById('save-btn').addEventListener('click', () => {
    data.annotations = collect();
    // Re-serialize state into the embedded script tag, escaping </script>.
    const json = JSON.stringify(data, null, 2).replace(/<\\//g, '<\\\\/');
    dataEl.textContent = json;

    const html = '<!DOCTYPE html>\\n' + document.documentElement.outerHTML;
    const blob = new Blob([html], { type: 'text/html' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'diagnosis.html';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);

    try { localStorage.removeItem(localKey); } catch (e) {}
    dirty = false;
    setStatus('Saved (downloaded). Replace the original with the downloaded copy and send back.', 'saved');
  });

  window.addEventListener('beforeunload', e => {
    if (dirty) {
      e.preventDefault();
      e.returnValue = '';
    }
  });
})();
"""


def safe_str(v) -> str:
    """Coerce arbitrary YAML-loaded values to a clean string.

    YAML parses unquoted `yes`/`no` as booleans; cast to lowercase string so
    downstream HTML escaping and dropdown matching work uniformly.
    """
    if v is None:
        return ""
    if isinstance(v, bool):
        return "yes" if v else "no"
    return str(v)


def esc(v) -> str:
    return htmlmod.escape(safe_str(v))


def severity_class(s) -> str:
    s = safe_str(s)
    return f"sev-{s}" if s in {"critical", "high", "medium", "low"} else ""


def format_evidence_inline(ev: list[dict]) -> str:
    parts = []
    for e in ev:
        path = esc(e.get("path", ""))
        lines = esc(e.get("lines", ""))
        loc = f"{path}:{lines}".rstrip(":")
        parts.append(f"<code>{loc}</code>")
    return "; ".join(parts)


def render_finding_detail(f: dict) -> str:
    ev_items = []
    for e in f.get("evidence", []):
        path = esc(e.get("path", ""))
        lines = esc(e.get("lines", ""))
        note = esc(e.get("note", ""))
        loc = f"{path}:{lines}".rstrip(":")
        ev_items.append(f"<li><code>{loc}</code> — {note}</li>")
    desc = esc(safe_str(f.get("description", "")).rstrip()).replace("\n", "<br>")
    sugg = esc(safe_str(f.get("suggested_action", "")).rstrip()).replace("\n", "<br>")
    title = esc(f["title"])
    sev = esc(f.get("severity", ""))
    blast = esc(f.get("blast_radius", ""))
    rev = esc(f.get("reversibility", ""))
    eff = esc(f.get("effort_estimate", ""))
    sc = esc(f.get("slice_candidate", ""))
    fid = esc(f["id"])
    return (
        f'<div class="finding-detail" id="detail-{fid}">'
        f"<h4>{fid} — {title}</h4>"
        f'<div class="meta-line">'
        f'Severity: <span class="{severity_class(f.get("severity", ""))}">{sev}</span> &nbsp; • &nbsp; '
        f"Blast: {blast} &nbsp; • &nbsp; Reversibility: {rev} &nbsp; • &nbsp; "
        f"Effort: {eff} &nbsp; • &nbsp; Slice candidate: {sc}"
        f"</div>"
        f"<p><strong>Evidence:</strong></p><ul>{''.join(ev_items)}</ul>"
        f"<p>{desc}</p>"
        f"<p><strong>Suggested action:</strong> {sugg}</p>"
        f"</div>"
    )


def render_findings_row(f: dict, anno: dict, status: str) -> str:
    badge_class = {"NEW": "new", "PERSISTING": "persisting"}.get(status, "")
    raw_sev = f.get("severity", "")
    sev_class = severity_class(raw_sev)
    sev = esc(raw_sev)
    title = esc(f["title"])
    fid = esc(f["id"])
    cat = esc(f.get("category", ""))
    blast = esc(f.get("blast_radius", ""))
    eff = esc(f.get("effort_estimate", ""))
    ev = format_evidence_inline(f.get("evidence", []))
    desc_short = esc(
        safe_str(f.get("description", "")).strip().split("\n")[0][:240]
    )
    confirmed = esc(anno.get("confirmed", ""))
    notes = esc(anno.get("notes", ""))
    confirmed_options = ""
    for val in ("", "yes", "no", "defer"):
        sel = " selected" if val == confirmed else ""
        label = "--" if val == "" else val
        confirmed_options += f'<option value="{val}"{sel}>{label}</option>'
    return (
        f'<tr data-finding-id="{fid}">'
        f'<td class="id-col">{fid}</td>'
        f'<td><span class="badge {badge_class}">{status}</span></td>'
        f"<td>{cat}</td>"
        f'<td><span class="{sev_class}">{sev}</span></td>'
        f"<td>{blast}</td>"
        f"<td>{eff}</td>"
        f'<td class="title-col"><strong>{title}</strong><br>'
        f'<span style="color:var(--muted)">{desc_short}</span><br>'
        f'<small>{ev}</small></td>'
        f'<td><select class="confirmed">{confirmed_options}</select></td>'
        f'<td><textarea class="notes" rows="2">{notes}</textarea></td>'
        f"</tr>"
    )


def render_resolved_row(fid: str, anno: dict) -> str:
    fid_e = esc(fid)
    confirmed = esc(anno.get("confirmed", ""))
    notes = esc(anno.get("notes", ""))
    return (
        f'<tr><td class="id-col">{fid_e}</td>'
        f"<td>{confirmed}</td><td>{notes}</td></tr>"
    )


def assemble(out_dir: Path) -> None:
    sections_dir = out_dir / "sections"
    findings_dir = out_dir / "findings"
    summary_dir = out_dir / "summary"
    diagnosis_path = out_dir / "diagnosis.html"
    prev_path = out_dir / "diagnosis.prev.html"

    for d in (sections_dir, findings_dir, summary_dir):
        if not d.exists():
            raise SystemExit(f"Required directory missing: {d}")

    findings = load_findings(findings_dir)
    prior_state = parse_prior_state(diagnosis_path)
    prior_anno: dict[str, dict] = prior_state.get("annotations", {}) or {}
    prior_finding_ids: set[str] = set()
    for f in prior_state.get("findings", []) or []:
        if isinstance(f, dict) and "id" in f:
            prior_finding_ids.add(f["id"])
    for fid in prior_state.get("resolved_finding_ids", []) or []:
        prior_finding_ids.add(fid)

    current_ids = {f["id"] for f in findings}
    resolved_ids = sorted(prior_finding_ids - current_ids)

    findings_by_pass: dict[str, list[dict]] = {p: [] for p in PASS_ORDER}
    for f in findings:
        findings_by_pass.setdefault(f["pass"], []).append(f)

    # Compose executive summary (per-pass one-paragraph self-summaries).
    exec_blocks_html = []
    for p in PASS_ORDER:
        path = summary_dir / f"{p}.md"
        if path.exists():
            text = path.read_text(encoding="utf-8").strip()
            exec_blocks_html.append(
                f'<div class="pass-summary">'
                f'<span class="pass-name">{esc(p)}</span> — '
                f"{esc(text)}</div>"
            )
    exec_summary_html = (
        "\n".join(exec_blocks_html)
        if exec_blocks_html
        else "<p><em>No per-pass summaries produced.</em></p>"
    )

    # Stats.
    sev_counts = Counter(f["severity"] for f in findings)
    new_count = sum(1 for f in findings if f["id"] not in prior_anno)
    persisting_count = len(findings) - new_count
    verdict_line = (
        f"{len(findings)} findings — "
        f"{sev_counts.get('critical', 0)} critical, "
        f"{sev_counts.get('high', 0)} high, "
        f"{sev_counts.get('medium', 0)} medium, "
        f"{sev_counts.get('low', 0)} low. "
        f"{new_count} new, {persisting_count} persisting, "
        f"{len(resolved_ids)} resolved since last run."
    )

    # Compose ordered prose sections (markdown -> HTML), with per-finding details.
    sections_html_parts: list[str] = []
    for p in PASS_ORDER:
        section_md = read_optional(sections_dir / f"{p}.md")
        if not section_md.strip():
            continue
        sections_html_parts.append(md_to_html(section_md))
        for f in findings_by_pass.get(p, []):
            sections_html_parts.append(render_finding_detail(f))
    sections_html = "\n".join(sections_html_parts)

    # Findings table.
    if findings:
        rows = []
        for f in findings:
            anno = prior_anno.get(f["id"], {})
            status = "PERSISTING" if f["id"] in prior_anno else "NEW"
            rows.append(render_findings_row(f, anno, status))
        findings_table_html = (
            '<table class="findings-table">'
            "<thead><tr>"
            "<th>ID</th><th>Status</th><th>Cat</th><th>Sev</th>"
            "<th>Blast</th><th>Effort</th><th>Title / Description / Evidence</th>"
            "<th>Confirmed</th><th>Notes</th></tr></thead>"
            f"<tbody>{''.join(rows)}</tbody></table>"
        )
    else:
        findings_table_html = "<p><em>No findings produced by this run.</em></p>"

    # Resolved table.
    if resolved_ids:
        rrows = "".join(
            render_resolved_row(fid, prior_anno.get(fid, {})) for fid in resolved_ids
        )
        resolved_table_html = (
            '<table class="findings-table">'
            "<thead><tr><th>ID</th><th>Prior Confirmed</th><th>Prior Notes</th>"
            "</tr></thead>"
            f"<tbody>{rrows}</tbody></table>"
        )
    else:
        resolved_table_html = "<p><em>None.</em></p>"

    # Embedded JSON state — single source of truth for /slice-candidates.
    state = {
        "version": 1,
        "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "findings": findings,
        "annotations": {
            f["id"]: prior_anno[f["id"]]
            for f in findings
            if f["id"] in prior_anno
        },
        "resolved_finding_ids": resolved_ids,
    }
    json_state = json.dumps(state, indent=2, default=str)
    # Escape </script> sequences so the embedded JSON cannot prematurely close.
    json_state_safe = json_state.replace("</", "<\\/")

    generated = state["generated"]
    meta = (
        f"Generated {esc(generated)} &nbsp;•&nbsp; "
        f"{esc(verdict_line)}"
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Codebase Diagnosis</title>
<style>{CSS}</style>
</head>
<body>
<header>
  <h1>Codebase Diagnosis</h1>
  <div class="meta">{meta}</div>
  <div class="actions">
    <button id="save-btn" type="button">Save annotated HTML</button>
    <span id="save-status"></span>
  </div>
</header>
<main>
<section class="exec-summary">
<h2>Executive summary</h2>
{exec_summary_html}
</section>

<section class="passes">
{sections_html}
</section>

<section class="findings">
<h2>Findings index</h2>
<p class="hint">Set <strong>Confirmed</strong> to <code>yes</code> for any finding you want acted on (or <code>no</code> / <code>defer</code>), and add free-form <strong>Notes</strong>. Click <strong>Save annotated HTML</strong> at the top to download a copy with your annotations baked in. Send that file back.</p>
{findings_table_html}
</section>

<section class="resolved">
<h2>Resolved since last run</h2>
{resolved_table_html}
</section>
</main>

<script type="application/json" id="diagnose-data">{json_state_safe}</script>
<script>{JS_TEMPLATE}</script>
</body>
</html>
"""

    if diagnosis_path.exists():
        shutil.copy2(diagnosis_path, prev_path)
    diagnosis_path.write_text(html, encoding="utf-8")

    print(verdict_line)
    print(f"Wrote: {diagnosis_path}")
    if prev_path.exists():
        print(f"Rotated prior to: {prev_path}")


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Assemble diagnose-out/diagnosis.html"
    )
    ap.add_argument("--out", required=True, help="Path to diagnose-out directory")
    args = ap.parse_args()
    assemble(Path(args.out).resolve())


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as exc:
        print(f"assemble.py failed: {exc}", file=sys.stderr)
        sys.exit(2)

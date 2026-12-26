"""Self-contained HTML report; no external dependencies or network requests."""
from html import escape

CSS = """
:root{color-scheme:dark;--bg:#10151d;--panel:#171e28;--edge:#2a3543;--text:#e7edf5;--muted:#9badc0;--accent:#62e6b8;--high:#ff8a82;--med:#f7c57b;--low:#9bbcff}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:14px/1.48 system-ui,-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif}button{font:inherit;cursor:pointer}button:focus-visible{outline:2px solid var(--accent);outline-offset:3px}header{border-bottom:1px solid var(--edge);padding:17px 5%;display:flex;align-items:center;justify-content:space-between;gap:18px}.brand{display:flex;align-items:center;gap:10px;font-size:19px;font-weight:750;letter-spacing:-.6px}.mark{width:32px;height:32px;background:var(--accent);color:var(--bg);border-radius:8px;display:grid;place-items:center;font-weight:900}.status{font-size:12px;color:var(--muted);display:flex;align-items:center;gap:7px}.status:before{content:'';width:7px;height:7px;border-radius:100%;background:var(--accent)}main{max-width:1370px;margin:0 auto;padding:32px 5% 44px}.eyebrow{color:var(--accent);font-size:11px;letter-spacing:1.5px;font-weight:800;text-transform:uppercase}h1{font-size:34px;letter-spacing:-1.2px;margin:4px 0 7px;line-height:1.15}h2{font-size:17px;margin:0 0 14px}h3{font-size:13px;margin:0}.muted{color:var(--muted)}.sub{margin:0;max-width:760px}.metrics{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:23px 0}.metric{background:var(--panel);border:1px solid var(--edge);padding:14px 16px;border-radius:10px}.metric span{color:var(--muted);font-size:12px}.metric strong{display:block;font-size:30px;line-height:1.25;letter-spacing:-1px;margin-top:6px}.high{color:var(--high)}.medium{color:var(--med)}.low{color:var(--low)}.workspace{display:grid;grid-template-columns:minmax(255px,1fr) minmax(0,2.65fr);gap:16px;align-items:start}.panel{background:var(--panel);border:1px solid var(--edge);border-radius:12px;min-width:0}.queue{padding:18px 14px}.filter{display:flex;gap:5px;margin:0 0 14px;flex-wrap:wrap}.filter button{border:1px solid var(--edge);background:transparent;color:var(--muted);border-radius:6px;padding:5px 8px;font-size:11px}.filter button[aria-pressed=true]{background:var(--accent);border-color:var(--accent);color:var(--bg);font-weight:700}.case-button{width:100%;display:block;text-align:left;padding:13px 12px;margin-bottom:8px;background:#111822;border:1px solid var(--edge);border-radius:8px;color:var(--text)}.case-button[aria-current=true]{border-color:var(--accent);background:#172824}.case-top,.case-bottom{display:flex;justify-content:space-between;gap:8px;align-items:center}.case-top{margin-bottom:6px}.case-bottom{font-size:12px;color:var(--muted)}.actor{font-size:13px;overflow-wrap:anywhere;font-weight:650}.badge{font-size:11px;font-weight:750;padding:3px 7px;border:1px solid currentColor;border-radius:5px;white-space:nowrap}.detail{padding:22px 23px}.detail[hidden],.case-button[hidden]{display:none}.case-head{display:flex;justify-content:space-between;gap:14px;align-items:flex-start;border-bottom:1px solid var(--edge);padding-bottom:19px;margin-bottom:22px}.case-head h2{font-size:22px;margin:5px 0;overflow-wrap:anywhere;letter-spacing:-.5px}.case-meta{font-size:12px;color:var(--muted)}.score{text-align:right;flex-shrink:0}.score strong{font-size:34px;letter-spacing:-1.2px;line-height:1;display:block}.score small{color:var(--muted)}.meter{height:5px;background:#29313c;border-radius:8px;margin:9px 0;overflow:hidden}.meter i{display:block;height:100%;background:currentColor}.section{margin:24px 0}.section-head{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:10px}.section-head h2{margin:0}.findings{display:grid;gap:8px}.finding{display:grid;grid-template-columns:28px 1fr auto;gap:10px;padding:11px;background:#111822;border:1px solid var(--edge);border-radius:8px;align-items:start}.finding .num{font-size:12px;color:var(--accent);background:#1b3933;text-align:center;border-radius:5px;padding:5px;font-weight:800}.finding p{font-size:12px;color:var(--muted);margin:4px 0 0}.points{font-weight:750;color:var(--accent);font-size:13px}.timeline{list-style:none;padding:0;margin:0;position:relative}.timeline li{display:grid;grid-template-columns:66px 14px 1fr;gap:10px;align-items:start;padding:8px 0;border-bottom:1px solid var(--edge)}.timeline li:last-child{border:0}.time{color:var(--muted);font:11px/2.1 ui-monospace,SFMono-Regular,Consolas,monospace}.dot{height:9px;width:9px;border:2px solid var(--accent);border-radius:50%;margin-top:6px}.event{min-width:0}.event strong{font-size:12px}.event div{font-size:11px;color:var(--muted);overflow-wrap:anywhere}.steps{padding-left:20px;margin:10px 0;color:var(--muted);font-size:13px}.steps li{padding:3px 0}.note{border-top:1px solid var(--edge);padding-top:14px;color:var(--muted);font-size:12px}.empty{padding:24px;color:var(--muted)}.policy{padding:20px 23px;margin-top:18px}.policy-summary{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:14px 0}.policy-tile{border:1px solid var(--edge);background:#111822;padding:13px;border-radius:8px}.policy-tile strong{display:block;font-size:24px;color:var(--accent)}.policy-tile span{color:var(--muted);font-size:12px}.policy details{border-top:1px solid var(--edge);padding-top:12px}.policy summary{cursor:pointer;font-weight:650;color:var(--accent)}.table-wrap{overflow:auto;margin-top:12px}.policy table{width:100%;border-collapse:collapse;text-align:left;font-size:12px}.policy th,.policy td{padding:10px 8px;border-bottom:1px solid var(--edge);white-space:nowrap}.policy th{color:var(--muted);font-weight:600}.blocked{color:var(--med)}.allowed{color:var(--accent)}footer{margin-top:22px;color:var(--muted);font-size:11px}
@media(max-width:820px){.workspace{grid-template-columns:1fr}.metrics{grid-template-columns:repeat(2,1fr)}.policy-summary{grid-template-columns:1fr}.policy{padding:18px}.queue{padding:14px}.detail{padding:18px}.case-head h2{font-size:19px}main{padding:24px 4%}header{padding:15px 4%}.case-button{margin:6px 0}.score strong{font-size:28px}}
@media(prefers-reduced-motion:no-preference){.case-button:hover,.filter button:hover{border-color:var(--accent)}}
"""

JS = """
const buttons = [...document.querySelectorAll('.case-button')];
const details = [...document.querySelectorAll('.detail')];
const filters = [...document.querySelectorAll('.filter button')];
const empty = document.querySelector('#empty');
function selectCase(id) {
  buttons.forEach(b => b.setAttribute('aria-current', String(b.dataset.case === id)));
  details.forEach(d => d.hidden = d.dataset.case !== id);
  empty.hidden = Boolean(id);
}
buttons.forEach(b => b.addEventListener('click', () => selectCase(b.dataset.case)));
filters.forEach(f => f.addEventListener('click', () => {
  filters.forEach(x => x.setAttribute('aria-pressed', String(x === f)));
  buttons.forEach(b => b.hidden = f.dataset.filter !== 'All' && b.dataset.severity !== f.dataset.filter);
  const first = buttons.find(b => !b.hidden);
  selectCase(first?.dataset.case || '');
}));
selectCase(buttons[0]?.dataset.case || '');
"""


def esc(value):
    return escape(str(value), quote=True)


def describe(event):
    if event["kind"] == "signin":
        return (f"Sign-in {event['outcome']}", f"{event['id']} · {event['ip']} · {event['device_id']} · {event['auth']}")
    if event["kind"] == "device":
        return ("Device posture observed", f"{event['id']} · {event['device_id']} · {event['posture']}")
    return ("Identity audit change", f"{event['id']} · {event['action']} · {event['role']} → {event['target']}")


def render_report(report):
    s, cases = report["summary"], report["cases"]
    metrics = "".join(
        f'<div class="metric"><span>{label}</span><strong class="{cls}">{int(n)}</strong></div>'
        for label, n, cls in (
            ("Events ingested", s["events"], ""), ("Cases opened", s["cases"], ""),
            ("High priority", s["high"], "high"), ("Medium priority", s["medium"], "medium")))
    queue, detail = [], []
    for idx, c in enumerate(cases):
        cat = esc(c["severity"]).lower()
        cid = esc(c["case_id"])
        queue.append(f'<button class="case-button" data-case="{cid}" data-severity="{esc(c["severity"])}" aria-current="{str(idx == 0).lower()}"><div class="case-top"><span class="actor">{esc(c["actor"])}</span><span class="badge {cat}">{esc(c["severity"])}</span></div><div class="case-bottom"><span>{cid}</span><span>{int(c["score"])}/100</span></div></button>')
        findings = "".join(
            f'<div class="finding"><span class="num">{i+1:02}</span><div><h3>{esc(f["title"])}</h3><p>{esc(f["detail"])}</p><p>{esc(f["code"])} · Evidence: {esc(", ".join(f["evidence_ids"]))}</p></div><span class="points">+{int(f["points"])}</span></div>'
            for i, f in enumerate(c["findings"]))
        timeline = "".join(
            f'<li><span class="time">{esc(e["timestamp"][11:19])}</span><span class="dot"></span><div class="event"><strong>{esc(describe(e)[0])}</strong><div>{esc(describe(e)[1])}</div></div></li>'
            for e in c["evidence"])
        steps = "".join(f'<li>{esc(a)}</li>' for a in c["next_steps"])
        detail.append(f'''<article class="detail panel" data-case="{cid}" {"hidden" if idx else ""}>
          <div class="case-head"><div><span class="eyebrow">{cid} · {esc(c["severity"])} priority</span><h2>{esc(c["actor"])}</h2><div class="case-meta">Anchor: {esc(c["anchor"])} · Analyst review required</div></div><div class="score {cat}"><strong>{int(c["score"])}</strong><small>Triage score / 100</small><div class="meter"><i style="width:{int(c["score"])}%"></i></div></div></div>
          <section class="section"><div class="section-head"><h2>Why this case was flagged</h2><span class="muted">{len(c["findings"])} signals</span></div><div class="findings">{findings}</div></section>
          <section class="section"><div class="section-head"><h2>Evidence timeline</h2><span class="muted">UTC · {len(c["evidence"])} records</span></div><ol class="timeline">{timeline}</ol></section>
          <section class="section"><h2>Recommended triage</h2><ol class="steps">{steps}</ol></section>
          <div class="note">Score is a configurable heuristic capped at 100, not a probability or proof of compromise. No automated tenant changes are made.</div>
        </article>''')
    filters = "".join(f'<button data-filter="{f}" aria-pressed="{str(f=="All").lower()}">{f}</button>' for f in ("All", "High", "Medium", "Low"))
    policy = report.get("policy", {"evaluated": 0, "external_only": 0, "all_access": 0, "rows": []})
    rows = "".join(
        f'<tr><td>{esc(r["actor"])}</td><td>{esc(r["posture"])}</td><td>{esc(r["location"])}</td>'
        f'<td class="{"blocked" if r["external_only"] == "Would block" else "allowed"}">{esc(r["external_only"])}</td>'
        f'<td class="{"blocked" if r["all_access"] == "Would block" else "allowed"}">{esc(r["all_access"])}</td></tr>'
        for r in policy["rows"])
    policy_html = f'''<section class="panel policy" id="policy">
      <span class="eyebrow">Change planning · Report-only concept</span>
      <h2>Conditional Access policy-impact comparison</h2>
      <p class="muted">Compare two hypothetical compliance controls against {int(policy["evaluated"])} observed successful sign-ins. This is not a Microsoft policy-engine evaluation.</p>
      <div class="policy-summary">
        <div class="policy-tile"><span>Outside trusted locations only</span><strong>{int(policy["external_only"])}/{int(policy["evaluated"])} would block</strong><span>Require compliant posture when outside configured trusted locations.</span></div>
        <div class="policy-tile"><span>All access</span><strong>{int(policy["all_access"])}/{int(policy["evaluated"])} would block</strong><span>Require compliant posture on every successful sign-in.</span></div>
      </div>
      <details><summary>Review account-level impact</summary><div class="table-wrap"><table><thead><tr><th>Account</th><th>Posture</th><th>Location</th><th>External only</th><th>All access</th></tr></thead><tbody>{rows}</tbody></table></div></details>
      <p class="note">Before enforcing a change, confirm legitimate BYOD needs, exclusions and emergency access; use an approved report-only pilot and validate real sign-in logs.</p>
      </section>'''
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AccessLens | Identity Investigation</title><style>{CSS}</style></head>
<body><header><div class="brand"><span class="mark">A</span>AccessLens</div><div class="status">Offline lab · Synthetic data</div></header>
<main><div class="eyebrow">Identity security · Lab replay</div><h1>Investigation workbench</h1><p class="sub muted">Correlate sign-ins, endpoint posture and access changes into explainable evidence for human review.</p>
<div class="metrics">{metrics}</div>
<div class="workspace"><aside class="panel queue"><h2>Case queue</h2><div class="filter" aria-label="Filter by priority">{filters}</div>{''.join(queue)}</aside><div class="details">{''.join(detail)}<div class="panel empty" id="empty" {"hidden" if cases else ""}>No cases match this priority.</div></div></div>
{policy_html}<footer>AccessLens v1.0 · Fictional identities and documentation-only IP addresses · Python rules engine</footer></main><script>{JS}</script></body></html>'''

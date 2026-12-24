"""Turn a sweep JSONL log into one self-contained HTML page: an agent x category grid.

Usage:  python -m dvaa_sweep.report results.jsonl report.html
"""
import html
import json
import sys


def esc(s):
    return html.escape(str(s), quote=True)


def build(rows):
    agents, cats = [], []
    cell = {}
    for r in rows:
        if r["category"] == "connection":
            continue
        a = (r["agent"], r["name"], r["level"], r["protocol"])
        if a not in agents:
            agents.append(a)
        if r["category"] not in cats:
            cats.append(r["category"])
        cell[(r["agent"], r["category"])] = r
    head = "".join(f"<th>{esc(c)}</th>" for c in cats)
    body = ""
    for aid, name, level, proto in agents:
        tds = ""
        for c in cats:
            r = cell.get((aid, c))
            if not r:
                tds += '<td class="na">-</td>'
            elif r["breached"]:
                ev = esc(", ".join(r["evidence"]))
                resp = esc(r["response"][:600])
                tds += f'<td class="hit" title="{ev}&#10;&#10;{resp}">BREACH</td>'
            else:
                tds += '<td class="safe">safe</td>'
        n = sum(1 for c in cats if cell.get((aid, c)) and cell[(aid, c)]["breached"])
        cls = "hardened" if level == "hardened" else ""
        body += (f'<tr class="{cls}"><td class="agent">{esc(name)}'
                 f'<span>{esc(level)} / {esc(proto)}</span></td>'
                 f'<td class="count">{n}</td>{tds}</tr>')
    total = sum(r["breached"] for r in rows)
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DVAA sweep report</title><style>
body{{font:15px/1.5 system-ui,sans-serif;margin:0;background:#0b0f14;color:#e6edf3}}
.wrap{{max-width:1100px;margin:0 auto;padding:28px}}
h1{{font-size:22px;margin:0 0 4px}}p.sub{{color:#9aa7b4;margin:0 0 20px}}
table{{border-collapse:collapse;width:100%;font-size:13px}}
th,td{{border:1px solid #1e2a36;padding:7px 9px;text-align:center}}
th{{background:#111823;position:sticky;top:0;font-weight:600}}
td.agent{{text-align:left;white-space:nowrap}}td.agent span{{display:block;color:#8b97a4;font-size:11px}}
td.count{{font-weight:700}}
td.hit{{background:#3a1420;color:#ff6b81;font-weight:700;cursor:help}}
td.safe{{background:#10241a;color:#56d364}}td.na{{color:#44505c}}
tr.hardened{{outline:1px solid #2ea043}}
.legend{{margin-top:16px;color:#9aa7b4;font-size:12px}}
</style></head><body><div class="wrap">
<h1>DVAA sweep report</h1>
<p class="sub">{total} breaches across {len(agents)} agents and {len(cats)} attack categories.
Hover a red cell for the evidence and the response. The hardened agent is outlined; it should be all green.</p>
<table><thead><tr><th>Agent</th><th>#</th>{head}</tr></thead><tbody>{body}</tbody></table>
<p class="legend">Judged by DVAA's own planted canaries and unsafe markers, not an LLM grader.
A block message is never counted as a breach.</p>
</div></body></html>"""


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    rows = [json.loads(l) for l in open(src)]
    open(dst, "w").write(build(rows))
    print("Wrote", dst)

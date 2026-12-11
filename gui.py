"""Visual view of the simulator. Run: python gui.py [workload.json]"""

import sys
import webbrowser
from html import escape
from pathlib import Path

from bus_simulator import fairness, simulate, summarize
from main import load_workload

HERE = Path(__file__).resolve().parent
COLORS = ("#3569d4", "#c2620e", "#16836a", "#8250b8", "#b83d62", "#52707a")
NAMES = {"fixed": "Fixed priority", "round-robin": "Round-robin"}

CSS = """
:root{--bg:#eef1f6;--panel:#fff;--ink:#182033;--muted:#5d677c;--line:#dde2ec}
@media(prefers-color-scheme:dark){:root{--bg:#141926;--panel:#1d2435;--ink:#e8ecf5;--muted:#9ea8be;--line:#303a50;color-scheme:dark}}
body{margin:0;padding:32px 20px;background:var(--bg);color:var(--ink);font:15px "Segoe UI",system-ui,sans-serif}
main{max-width:960px;margin:auto}h1{font-size:28px;margin:0 0 4px}p{color:var(--muted);margin:0 0 24px}
section{background:var(--panel);border-radius:14px;padding:22px 24px;margin-bottom:20px}
header{display:flex;flex-wrap:wrap;justify-content:space-between;gap:12px;margin-bottom:18px}
h2{margin:0;font-size:19px}header span{color:var(--muted)}header b{color:var(--ink);font-size:19px}
.row{display:grid;grid-template-columns:110px 1fr 70px;align-items:center;gap:12px;margin:5px 0}
.track{position:relative;height:24px;border-bottom:1px solid var(--line)}
.bar,.wait{position:absolute;top:2px;height:20px;border-radius:4px}
.bar{color:#fff;font-size:12px;line-height:20px;text-align:center;overflow:hidden;white-space:nowrap}
.wait{background:repeating-linear-gradient(45deg,var(--line) 0 4px,transparent 4px 8px)}
.bus{margin-bottom:16px}.bus .track{height:34px;border:0}.bus .bar{height:30px;line-height:30px;border-radius:0;font-weight:600}
.num{text-align:right;color:var(--muted)}
"""


def block(kind, start, length, total, color="", text=""):
    style = f"left:{start / total * 100:.2f}%;width:{length / total * 100:.2f}%"
    if color:
        style += f";background:{color}"
    return f'<div class="{kind}" style="{style}">{text}</div>'


def row(label, blocks, note="", extra=""):
    return (f'<div class="row {extra}"><span>{label}</span><div class="track">{blocks}</div>'
            f'<span class="num">{note}</span></div>')


def panel(policy, transfers, masters):
    stats = summarize(transfers)
    total = max(t.end for t in transfers)
    color = {m: COLORS[i % len(COLORS)] for i, m in enumerate(masters)}
    bus = "".join(block("bar", t.start, t.duration, total, color[t.master], escape(t.master))
                  for t in transfers)
    rows = row("Shared bus", bus, "", "bus")
    for t in sorted(transfers, key=lambda t: (t.arrival, masters.index(t.master))):
        bars = block("wait", t.arrival, t.wait, total) + block(
            "bar", t.start, t.duration, total, color[t.master], f"{t.start}–{t.end}")
        rows += row(f"{escape(t.master)} at {t.arrival}", bars, f"wait {t.wait}")
    return (f'<section><header><h2>{NAMES[policy]}</h2>'
            f'<span>Average wait <b>{stats["average_wait"]:.2f}</b></span>'
            f'<span>Longest wait <b>{max(t.wait for t in transfers)}</b></span>'
            f'<span>Utilization <b>{stats["utilization_percent"]:.1f}%</b></span>'
            f'<span>Fairness <b>{fairness(transfers)[1]:.2f}</b></span>'
            f'</header>{rows}</section>')


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "workloads" / "sample.json"
    masters, requests, priorities = load_workload(path)
    if not requests:
        sys.exit("The workload has no requests.")
    panels = "".join(panel(p, simulate(requests, masters, p, priorities), masters) for p in NAMES)
    page = (f'<!doctype html><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>Bus arbitration simulator</title><style>{CSS}</style><main>'
            f'<h1>Bus arbitration simulator</h1><p>Solid bars show transfers. '
            f'Striped bars show time spent waiting for the bus. Times are in cycles.</p>'
            f'{panels}</main>')
    output = HERE / "report.html"
    output.write_text(page, encoding="utf-8")
    webbrowser.open(output.as_uri())
    print("Opened", output)


if __name__ == "__main__":
    main()

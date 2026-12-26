"""Dashboard for pipeline runs. Uses the Task 02 validator before starting."""

import html
import json
import os
import sys
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from validate import FIELDS, InputError, check, load

STYLE = """
body{font-family:system-ui,sans-serif;margin:0;background:#0b1224;color:#e2e8f0}
header{padding:28px 20px;background:linear-gradient(120deg,#7c3aed,#2563eb,#0891b2)}
header h1{margin:0;font-size:26px}header p{margin:6px 0 0;opacity:.85}
main{max-width:900px;margin:auto;padding:20px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:12px}
.card,.panel{background:#16213b;border:1px solid #26344f;border-radius:14px;
  padding:16px}
.card b{display:block;font-size:28px;color:#38bdf8}.panel{margin-top:16px}
.bar{display:flex;align-items:center;gap:10px;margin:8px 0}.bar span{width:90px}
.bar i{height:12px;border-radius:6px;background:linear-gradient(90deg,#7c3aed,#22d3ee)}
.wrap{overflow-x:auto}table{width:100%;border-collapse:collapse;white-space:nowrap}
th,td{padding:9px 10px;border-bottom:1px solid #26344f;text-align:left}
.tag{padding:2px 10px;border-radius:99px;font-size:13px}
.card:nth-child(n){color:#fff;border:0}.card b{color:#fff!important}
.card:nth-child(1){background:#7c3aed}.card:nth-child(2){background:#2563eb}
.card:nth-child(3){background:#475569}.card:nth-child(4){background:#15803d}
.card:nth-child(5){background:#b45309}
.bar:nth-of-type(1) i{background:#22d3ee}.bar:nth-of-type(2) i{background:#a78bfa}
.bar:nth-of-type(3) i{background:#4ade80}.bar:nth-of-type(4) i{background:#fbbf24}
th{color:#67e8f9}h3{color:#c4b5fd}tr:nth-child(even) td{background:#1b2947}
#q{width:100%;box-sizing:border-box;padding:12px;border-radius:10px;font-size:16px;
  border:2px solid #7c3aed;background:#0b1224;color:#fff}
.chips button{margin:10px 8px 10px 0;padding:8px 16px;border:0;border-radius:99px;
  background:linear-gradient(90deg,#7c3aed,#2563eb);color:#fff;cursor:pointer}
.open{background:#14532d}.pending{background:#713f12}.closed{background:#334155}
"""


SCRIPT = """
const box = document.getElementById("q");
function filter() {
  const text = box.value.toLowerCase();
  document.querySelectorAll("table tr").forEach((row, i) => {
    if (i) row.hidden = !row.textContent.toLowerCase().includes(text);
  });
}
box.addEventListener("input", filter);
document.querySelectorAll(".chips button").forEach(button => {
  button.onclick = () => { box.value = button.dataset.q; filter(); };
});
"""


def cell(field, value):
    text = html.escape(str(value))
    if field == "status":
        return f"<td><span class='tag {text}'>{text}</span></td>"
    return f"<td>{text}</td>"


def render(records):
    total = len(records)
    average = sum(int(r["duration_seconds"]) for r in records) / total
    cards = [("Total runs", total), ("Avg duration", f"{average:.1f}s")]
    cards += sorted(Counter(r["status"] for r in records).items())
    card_html = "".join(
        f"<div class='card'><b>{v}</b>{html.escape(str(k).capitalize())}</div>"
        for k, v in cards
    )
    stages = Counter(r["stage"] for r in records)
    top = max(stages.values())
    bars = "".join(
        f"<div class='bar'><span>{html.escape(k)}</span>"
        f"<i style='width:{v / top * 60:.0f}%'></i>{v}</div>"
        for k, v in stages.most_common()
    )
    head = "".join(f"<th>{f}</th>" for f in FIELDS)
    rows = "".join(
        "<tr>" + "".join(cell(f, r[f]) for f in FIELDS) + "</tr>" for r in records
    )
    return f"""<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Delivery Pipeline Demo</title><style>{STYLE}</style></head><body>
<header><h1>🚀 Delivery Pipeline Demo</h1>
<p>Synthetic practice data · by Saniya Pathan</p></header><main>
<div class="cards">{card_html}</div>
<div class="panel"><h3>Runs by stage</h3>{bars}</div>
<div class="panel wrap"><input id="q" placeholder="🔍 Search runs...">
<div class="chips"><button data-q="">All</button><button data-q="open">Open</button>
<button data-q="pending">Pending</button><button data-q="closed">Closed</button></div>
<table><tr>{head}</tr>{rows}</table></div>
</main><script>{SCRIPT}</script></body></html>"""


def make_handler(records):
    page = render(records).encode()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/":
                self.reply(200, "text/html; charset=utf-8", page)
            elif self.path == "/health":
                body = json.dumps({"status": "ok", "records": len(records)}).encode()
                self.reply(200, "application/json", body)
            else:
                self.reply(404, "text/plain", b"not found")

        def reply(self, code, content_type, body):
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    return Handler


def main():
    path = os.environ.get("DATA_FILE", "data/original/practice-data.csv")
    try:
        records = load(path)
    except InputError as error:
        print(f"FAIL (input): {error}")
        return 2
    errors = check(records)
    if errors:
        print("FAIL:\n" + "\n".join(f"  - {e}" for e in errors))
        return 1
    port = int(os.environ.get("PORT", "8000"))
    print(f"Loaded {len(records)} records. Listening on port {port}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", port), make_handler(records)).serve_forever()


if __name__ == "__main__":
    sys.exit(main())

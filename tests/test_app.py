import json
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.request import urlopen

from app import main, make_handler, render
from validate import load

ROOT = Path(__file__).resolve().parents[1]
ROWS = load(ROOT / "data" / "original" / "practice-data.csv")


def test_page_shows_every_run():
    page = render(ROWS)
    assert all(row["run_id"] in page for row in ROWS)


def test_health_endpoint():
    server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(ROWS))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        url = f"http://127.0.0.1:{server.server_port}/health"
        with urlopen(url) as reply:
            assert json.load(reply) == {"status": "ok", "records": 24}
    finally:
        server.shutdown()
        server.server_close()


def test_app_refuses_bad_data(monkeypatch):
    bad = ROOT / "data" / "samples" / "synthetic_constraint_violation.csv"
    monkeypatch.setenv("DATA_FILE", str(bad))
    assert main() == 1

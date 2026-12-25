"""Local web app for the AI Risk Manager prototype.

Run:  python3 app.py
Then open http://localhost:8000

Standard library only. All data is synthetic and generated locally.
"""

from __future__ import annotations

import json
import os
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

from risk_engine import generate_cases, evaluate, score_case

BASE = os.path.dirname(os.path.abspath(__file__))
STATIC = os.path.join(BASE, "static")

CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".svg": "image/svg+xml",
}


class Handler(BaseHTTPRequestHandler):
    def _send(self, body: bytes, content_type: str, status: int = 200):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self, payload, status: int = 200):
        self._send(json.dumps(payload).encode(), "application/json", status)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if path == "/api/cases":
            params = parse_qs(parsed.query)
            seed = int(params.get("seed", ["42"])[0])
            count = min(int(params.get("count", ["600"])[0]), 2000)
            cases = generate_cases(count=count, seed=seed)
            # Show the most interesting cases first: highest score.
            shown = sorted(cases, key=lambda c: -c.score)[:40]
            self._json({
                "synthetic": True,
                "metrics": evaluate(cases),
                "cases": [asdict(c) for c in shown],
            })
            return
        if path == "/":
            path = "/index.html"
        file_path = os.path.normpath(os.path.join(STATIC, path.lstrip("/")))
        if not file_path.startswith(STATIC) or not os.path.isfile(file_path):
            self._json({"error": "not found"}, 404)
            return
        ext = os.path.splitext(file_path)[1]
        with open(file_path, "rb") as fh:
            self._send(fh.read(), CONTENT_TYPES.get(ext, "application/octet-stream"))

    def do_POST(self):
        if urlparse(self.path).path != "/api/score":
            self._json({"error": "not found"}, 404)
            return
        length = int(self.headers.get("Content-Length", 0))
        try:
            features = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            self._json({"error": "invalid JSON"}, 400)
            return
        score, decision, signals = score_case(features)
        self._json({
            "score": score,
            "decision": decision,
            "signals": [asdict(s) for s in signals],
        })

    def log_message(self, *args):  # keep the terminal quiet
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"AI Risk Manager running at http://localhost:{port}")
    print("All data is synthetic. Press Ctrl+C to stop.")
    server.serve_forever()

#!/usr/bin/env python3
"""Local preview of ../site with clean URLs, like GitHub Pages (/portfolio -> portfolio.html).

  python3 serve.py   -> http://localhost:8765
"""
import http.server, os
from pathlib import Path

SITE = Path(__file__).parent.parent / "site"
PORT = int(os.environ.get("PORT", 8765))


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(SITE), **k)

    def send_head(self):
        path = self.path.split("?")[0].split("#")[0]
        if not path.endswith("/") and "." not in path.rsplit("/", 1)[-1]:
            path += ".html"
        target = SITE / path.lstrip("/")
        if not target.exists():
            path = "/fr/404.html" if path.startswith("/fr/") else "/404.html"
        self.path = path
        return super().send_head()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


if __name__ == "__main__":
    print(f"http://localhost:{PORT}")
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()

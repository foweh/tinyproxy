"""
tinyproxy — 50-line universal AI API proxy
Zero dependencies. One file. Any model.

Usage:
  python tinyproxy.py                  # default: DeepSeek
  python tinyproxy.py 8080             # custom port
  TINYPROXY_UPSTREAM=https://api.openai.com python tinyproxy.py
"""
import json, os, sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.request import Request, urlopen
from urllib.error import HTTPError

UPSTREAM = os.environ.get("TINYPROXY_UPSTREAM", "https://api.deepseek.com/anthropic")

class Handler(BaseHTTPRequestHandler):
    def _proxy(self, method="POST"):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length)) if length > 0 else {}

        # fix: DeepSeek rejects system role in messages[] — move to top-level
        msgs = body.get("messages", [])
        sys_msg = next((m["content"] for m in msgs if m.get("role") == "system"), None)
        if sys_msg:
            body["system"] = sys_msg
            body["messages"] = [m for m in msgs if m.get("role") != "system"]

        url = UPSTREAM + (self.path[4:] if self.path.startswith("/v1/") else self.path)
        data = json.dumps(body).encode() if body else None
        key = self.headers.get("Authorization", "").replace("Bearer ", "")

        req = Request(url, data=data, method=method)
        req.add_header("Content-Type", "application/json")
        req.add_header("Authorization", f"Bearer {key}")

        try:
            resp = urlopen(req, timeout=300)
            self.send_response(resp.status)
            self.send_header("Content-Type",
                resp.headers.get("Content-Type", "application/json"))
            self.end_headers()
            while chunk := resp.read(8192):
                self.wfile.write(chunk)
        except HTTPError as e:
            self.send_response(e.code)
            self.end_headers()
            self.wfile.write(e.read())

    def do_POST(self):
        self._proxy("POST")

    def do_GET(self):
        if self.path == "/health":
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'{"status":"ok"}')
            return
        self._proxy("GET")

    def log_message(self, *args):
        pass  # quiet proxy

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    print(f"tinyproxy :: http://127.0.0.1:{port} -> {UPSTREAM}")
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()

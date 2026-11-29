"""Serve the local demo and route its requests to the two running services."""

import argparse
import http.client
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


FRONTEND = Path(__file__).resolve().parent / "frontend"
PAGES = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/desk.css": ("desk.css", "text/css; charset=utf-8"),
    "/desk.js": ("desk.js", "text/javascript; charset=utf-8"),
}
ENDPOINTS = {
    ("GET", "/api/items"): (8002, "/items"),
    ("GET", "/api/loans/me"): (8002, "/loans/me"),
    ("POST", "/api/borrow"): (8003, "/borrow"),
    ("POST", "/api/return"): (8003, "/return"),
}


class DemoHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        page = PAGES.get(self.path)
        if page is not None:
            filename, content_type = page
            self.respond(200, (FRONTEND / filename).read_bytes(), content_type)
            return
        self.forward()

    def do_POST(self):
        self.forward()

    def forward(self):
        destination = ENDPOINTS.get((self.command, self.path))
        if destination is None:
            self.problem(404, "That endpoint does not exist.")
            return

        headers = {"Accept": "application/json"}
        authorization = self.headers.get("Authorization")
        if authorization:
            headers["Authorization"] = authorization

        body = None
        if self.command == "POST":
            raw_length = self.headers.get("Content-Length", "0")
            if not raw_length.isascii() or not raw_length.isdecimal() or len(raw_length) > 5:
                self.problem(400, "Invalid request body length.")
                return
            length = int(raw_length)
            if length > 16_384:
                self.problem(413, "Request body is too large.")
                return
            body = self.rfile.read(length)
            headers["Content-Type"] = self.headers.get("Content-Type", "application/json")

        port, path = destination
        connection = http.client.HTTPConnection("127.0.0.1", port, timeout=4)
        try:
            connection.request(self.command, path, body=body, headers=headers)
            upstream = connection.getresponse()
            status = upstream.status
            content_type = upstream.getheader("Content-Type", "application/json; charset=utf-8")
            response_body = upstream.read()
        except (OSError, http.client.HTTPException):
            self.problem(502, f"The service on port {port} is unavailable.")
            return
        finally:
            connection.close()
        self.respond(status, response_body, content_type)

    def problem(self, status, msg):
        self.respond(status, json.dumps({"detail": msg}).encode("utf-8"))

    def respond(self, status, body, content_type="application/json; charset=utf-8"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8010)
    args = parser.parse_args()
    with ThreadingHTTPServer((args.host, args.port), DemoHandler) as server:
        print(f"Library desk demo at http://{args.host}:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass

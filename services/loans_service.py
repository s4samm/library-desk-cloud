"""Serve the equipment catalog and a student's current loans."""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from botocore.exceptions import BotoCoreError, ClientError

from shared.config import LOANS_PORT


class LoansHandler(BaseHTTPRequestHandler):
    def send_json(self, status, payload):
        body = json.dumps(payload, default=str).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_json(200, {"ok": True})

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/health":
            self.send_json(200, {"ok": True, "service": "loans", "port": LOANS_PORT})
            return
        if url.path not in ("/items", "/loans"):
            self.send_json(404, {"ok": False, "error": "Endpoint not found"})
            return

        student_id = parse_qs(url.query).get("student_id", [""])[0].strip()
        if url.path == "/loans" and not student_id:
            self.send_json(400, {"ok": False, "error": "student_id is required"})
            return

        try:
            # Connect to DynamoDB only when a route needs it.
            from shared.db import list_all_items
            items = list_all_items()
        except (BotoCoreError, ClientError):
            self.send_json(503, {"ok": False, "error": "Could not load library items"})
            return

        if url.path == "/items":
            self.send_json(200, {"ok": True, "items": items})
            return

        loans = [
            item for item in items
            if item.get("status") == "borrowed"
            and item.get("holder_student_id") == student_id
        ]
        self.send_json(200, {"ok": True, "loans": loans})


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", LOANS_PORT), LoansHandler) as server:
        print(f"Loans Service listening on http://127.0.0.1:{LOANS_PORT}")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass

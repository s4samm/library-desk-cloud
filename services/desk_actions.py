"""Borrow and return library equipment."""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from botocore.exceptions import BotoCoreError, ClientError

from shared.config import ACTIONS_PORT


def read_id(data, field):
    value = data.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a nonempty string")
    value.encode("utf-8")
    return value.strip()


class DeskHandler(BaseHTTPRequestHandler):
    def send_json(self, status, payload):
        body = json.dumps(payload, default=str).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def send_error_json(self, status, message):
        self.send_json(status, {"ok": False, "error": message})

    def read_action(self):
        length = int(self.headers.get("Content-Length", "0"))
        if not 1 <= length <= 4096:
            raise ValueError("Invalid request body length")

        data = json.loads(self.rfile.read(length).decode("utf-8"))
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object")

        return read_id(data, "item_id"), read_id(data, "student_id")

    def do_OPTIONS(self):
        self.send_json(200, {"ok": True})

    def do_GET(self):
        if self.path.partition("?")[0] == "/health":
            self.send_json(200, {"ok": True, "service": "desk", "port": ACTIONS_PORT})
        else:
            self.send_error_json(404, "Endpoint not found")

    def do_POST(self):
        path = self.path.partition("?")[0]
        if path not in ("/borrow", "/return"):
            self.send_error_json(404, "Endpoint not found")
            return

        try:
            item_id, student_id = self.read_action()
        except (ValueError, RecursionError):
            self.send_error_json(400, "Send a JSON object with item_id and student_id strings")
            return

        try:
            # Connect to DynamoDB only when an action needs it.
            from shared.db import borrow_items, get_student, return_item

            if not get_student(student_id):
                self.send_error_json(404, "Student not found")
                return

            if path == "/borrow":
                result = borrow_items(item_id, student_id)
                success_status = 201
            else:
                result = return_item(item_id, student_id)
                success_status = 200
        except (BotoCoreError, ClientError):
            self.send_error_json(503, "Could not update the item")
            return

        self.send_json(success_status if result["ok"] else 409, result)


if __name__ == "__main__":
    with ThreadingHTTPServer(("0.0.0.0", ACTIONS_PORT), DeskHandler) as server:
        print(f"Borrow / Return Service listening on port {ACTIONS_PORT}")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass

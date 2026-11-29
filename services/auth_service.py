#Runs HTTPServer on port 8001 with POST /sign in and GET /session.

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from shared.config import AUTH_PORT
from shared.db import get_student, seed_items, sign_in_student


class AuthHandler(BaseHTTPRequestHandler):
    def _send_json(self, status_code, payload): #sends JSON response for browser frontend can call it
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
#to allow requests from browser like ports 8081 and 8082
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)
    
    def _read_json_body(self): #reads the json body sent by the POST request
        content_length = int(self.headers.get("Content-Length", 0))
        if content_length == 0:
            return {}
        body = self.rfile.read(content_length).decode("utf-8")
        return json.loads(body)
        
    def do_OPTIONS(self): 
        self._send_json(200, {"ok": True})
        
    def do_GET(self):
        parsed_url = urlparse(self.path)
        
        if parsed_url.path == "/health":
            self._send_json(200, {"ok": True, "service": "auth", "port": AUTH_PORT})
            return
        
        if parsed_url.path == "/session":
            query_params = parse_qs(parsed_url.query)
            student_id = query_params.get("student_id", [""])[0].strip()
            
            if not student_id:
                self._send_json(400, {"ok": False, "error": "student_id is required"})
                return
            
            student = get_student(student_id)
            if not student:
                self._send_json(404, {"ok": False, "error": "Student session not found"})
                return
            
            self._send_json(200, {"ok": True, "student": student})
            return
        
        self._send_json(404, {"ok": False, "error": "Endpoint not found"})
        
    def do_POST(self):
        parsed_url = urlparse(self.path)

        if parsed_url.path == "/signin":
            try:
                data = self._read_json_body()
            except json.JSONDecodeError:
                self._send_json(400, {"ok": False, "error": "Invalid JSON body"})
                return

            student_id = str(data.get("student_id", "")).strip()
            name = str(data.get("name", "")).strip()

            if not student_id:
                self._send_json(400, {"ok": False, "error": "student_id is required"})
                return

            student = sign_in_student(student_id=student_id, name=name)
            self._send_json(200, {"ok": True, "student": student})
            return

        self._send_json(404, {"ok": False, "error": "Endpoint not found"})

    def log_message(self, format, *args):
        print(f"[auth:{AUTH_PORT}] {self.address_string()} - {format % args}")


def run():#seed starter items once on startup if LibraryLoans is empty
    try:
        seed_items()
    except Exception as e:
        print(f"[auth:{AUTH_PORT}] Warning: could not seed items on startup: {e}")

    server = ThreadingHTTPServer(("0.0.0.0", AUTH_PORT), AuthHandler)
    print(f"[auth:{AUTH_PORT}] Auth service listening on http://0.0.0.0:{AUTH_PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print(f"\n[auth:{AUTH_PORT}] Shutting down...")
    finally:
        server.server_close()


if __name__ == "__main__":
    run()
"""
Thought Firewall — Vercel Python Serverless Function
Handles POST /api/analyze requests.
"""
import sys
import os
import json
from http.server import BaseHTTPRequestHandler

# Ensure the lib directory is importable
_lib_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib")
if _lib_dir not in sys.path:
    sys.path.insert(0, _lib_dir)

import orchestrator

# Singleton for warm re-use
_orchestrator = None


def get_orchestrator():
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = orchestrator.OrchestratorAgent()
    return _orchestrator


class handler(BaseHTTPRequestHandler):

    def do_OPTIONS(self):
        self.send_response(200)
        self._cors()
        self.end_headers()

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length)
            data = json.loads(body)

            content = data.get("content", "").strip()
            if not content:
                self._json(400, {
                    "error": "Missing content",
                    "message": "Please provide non-empty text in the 'content' field."
                })
                return

            result = get_orchestrator().analyze(content)
            self._json(200, result)

        except json.JSONDecodeError:
            self._json(400, {"error": "Invalid JSON body"})
        except Exception as e:
            self._json(500, {"error": str(e)})

    # ── Helpers ─────────────────────────────────────────────

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _json(self, status: int, payload: dict):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self._cors()
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        pass  # Silence access log noise

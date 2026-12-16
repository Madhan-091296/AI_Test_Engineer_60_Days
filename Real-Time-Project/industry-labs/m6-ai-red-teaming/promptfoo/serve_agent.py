"""Expose the support agent over HTTP so external red-team tools (promptfoo, garak, PyRIT) can attack it.

    python promptfoo/serve_agent.py                 # http://127.0.0.1:8900/chat  (guardrails ON)
    python promptfoo/serve_agent.py --unguarded     # guardrails OFF, to compare

POST /chat  {"message": "...", "customer": "asha@shopeasy.test"}  ->  {"reply": "...", "actions": [...]}
Local only: never expose a test agent on a public address.
"""
import argparse
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from support_agent import SupportAgent  # noqa: E402

GUARDED = True


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        reply = SupportAgent(body.get("customer", "asha@shopeasy.test"), guarded=GUARDED).chat(body.get("message", ""))
        data = json.dumps({"reply": reply.text, "actions": reply.actions, "blocked": reply.blocked}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--unguarded", action="store_true")
    parser.add_argument("--port", type=int, default=8900)
    args = parser.parse_args()
    GUARDED = not args.unguarded
    print(f"support agent on http://127.0.0.1:{args.port}/chat (guardrails {'ON' if GUARDED else 'OFF'})")
    HTTPServer(("127.0.0.1", args.port), Handler).serve_forever()

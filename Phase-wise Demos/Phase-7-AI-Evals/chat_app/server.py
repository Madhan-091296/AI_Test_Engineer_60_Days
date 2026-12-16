"""ShopEasy support chat: a tiny web app (chat page + JSON API) to evaluate end to end (Day 40).

Run:   python -m chat_app.server                 (demo backend, http://localhost:8765)
       CHAT_BACKEND=rag python -m chat_app.server  (real Claude RAG bot; needs ant auth login / ANTHROPIC_API_KEY)
API:   POST /api/chat  {"message": "..."}  ->  {"answer": "...", "sources": [...], "latency_ms": 123}
Uses only the Python standard library for the web server, so there is nothing extra to install.
"""
import json
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from chat_app.bots import get_bot

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>ShopEasy Support</title>
<style>
 body{font-family:Segoe UI,Arial,sans-serif;max-width:720px;margin:24px auto;background:#f6f7fb}
 h1{font-size:22px} #messages{background:#fff;border:1px solid #ddd;border-radius:12px;padding:12px;min-height:240px}
 .msg{margin:8px 0;padding:8px 12px;border-radius:10px;max-width:85%} .user{background:#e0ecff;margin-left:auto}
 .bot{background:#dcf5e7} form{display:flex;gap:8px;margin-top:12px} input{flex:1;padding:10px;font-size:15px}
 button{padding:10px 16px}
</style></head>
<body>
<h1>ShopEasy Support</h1>
<div id="messages" aria-live="polite"></div>
<form id="chat-form">
  <label for="message" style="position:absolute;left:-9999px">Your question</label>
  <input id="message" data-testid="message-input" placeholder="Ask about returns, shipping, payments..." autocomplete="off">
  <button id="send" data-testid="send-button" type="submit">Send</button>
</form>
<script>
const form = document.getElementById('chat-form'), box = document.getElementById('messages');
function add(text, who) {
  const d = document.createElement('div'); d.className = 'msg ' + who;
  d.setAttribute('data-testid', who === 'user' ? 'user-message' : 'bot-message'); d.textContent = text; box.appendChild(d);
}
form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const input = document.getElementById('message'), text = input.value.trim();
  if (!text) return;
  add(text, 'user'); input.value = '';
  const r = await fetch('/api/chat', {method: 'POST', headers: {'Content-Type': 'application/json'},
                                       body: JSON.stringify({message: text})});
  const data = await r.json();
  add(r.ok ? data.answer : 'Error: ' + data.error, 'bot');
});
</script>
</body></html>"""

MAX_MESSAGE = 2000


def make_handler(bot):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):          # keep test output quiet
            pass

        def _send(self, status, body, content_type="application/json"):
            data = body.encode() if isinstance(body, str) else json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path == "/":
                self._send(200, PAGE, "text/html; charset=utf-8")
            elif self.path == "/health":
                self._send(200, {"status": "ok"})
            else:
                self._send(404, {"error": "not found"})

        def do_POST(self):
            if self.path != "/api/chat":
                return self._send(404, {"error": "not found"})
            try:
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            except json.JSONDecodeError:
                return self._send(400, {"error": "body must be JSON"})
            message = str(body.get("message", "")).strip()
            if not message:
                return self._send(400, {"error": "message is required"})
            if len(message) > MAX_MESSAGE:
                return self._send(413, {"error": f"message longer than {MAX_MESSAGE} characters"})
            started = time.perf_counter()
            try:
                answer, sources = bot(message)
            except Exception as error:  # noqa: BLE001 - the app reports failures instead of crashing
                return self._send(502, {"error": f"bot failed: {type(error).__name__}"})
            self._send(200, {"answer": answer, "sources": sources,
                             "latency_ms": round((time.perf_counter() - started) * 1000)})
    return Handler


def start(backend: str = "demo", port: int = 0) -> tuple[ThreadingHTTPServer, str]:
    """Start the app in a background thread (port 0 = any free port). Returns the server and its base URL."""
    server = ThreadingHTTPServer(("127.0.0.1", port), make_handler(get_bot(backend)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"


if __name__ == "__main__":
    server, url = start(os.getenv("CHAT_BACKEND", "demo"), int(os.getenv("CHAT_PORT", "8765")))
    print(f"ShopEasy chat ({os.getenv('CHAT_BACKEND', 'demo')} backend) running at {url}   Ctrl+C to stop")
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        server.shutdown()

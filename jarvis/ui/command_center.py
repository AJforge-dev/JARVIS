"""JARVIS 3.0 Command Center — Lightweight Stark HUD at http://localhost:8000."""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import psutil

from jarvis.core.guardian import get_audit_logs

HTML_HUD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>J.A.R.V.I.S. 3.0 — Command Center</title>
<style>
  body { background: #070b14; color: #e2e8f0; font-family: system-ui, sans-serif; margin: 0; padding: 24px; }
  h1 { color: #00d4ff; letter-spacing: 2px; margin-bottom: 4px; }
  .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 16px; margin-top: 20px; }
  .card { background: #0f172a; border: 1px solid #1e293b; border-radius: 12px; padding: 16px; }
  .metric { font-size: 28px; font-weight: 700; color: #38bdf8; }
  pre { background: #020617; padding: 12px; border-radius: 8px; overflow-x: auto; font-size: 12px; }
</style>
</head>
<body>
  <h1>J.A.R.V.I.S. 3.0 // COMMAND CENTER</h1>
  <p>Autonomous Monster Mode &bull; Guardian Active</p>
  <div class="grid">
    <div class="card"><div>CPU Usage</div><div class="metric" id="cpu">--%</div></div>
    <div class="card"><div>Memory Usage</div><div class="metric" id="ram">--%</div></div>
    <div class="card"><div>Disk Usage</div><div class="metric" id="disk">--%</div></div>
  </div>
  <div class="card" style="margin-top:16px;">
    <div>Guardian Mode Audit Log</div>
    <pre id="logs">Loading...</pre>
  </div>
<script>
async function refresh() {
  const res = await fetch('/api/status');
  const data = await res.json();
  document.getElementById('cpu').textContent = data.cpu + '%';
  document.getElementById('ram').textContent = data.ram + '%';
  document.getElementById('disk').textContent = data.disk + '%';
  document.getElementById('logs').textContent = JSON.stringify(data.logs, null, 2);
}
refresh();
setInterval(refresh, 2000);
</script>
</body>
</html>"""


class _HUDHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/api/status":
            payload = {
                "cpu": psutil.cpu_percent(interval=0.1),
                "ram": psutil.virtual_memory().percent,
                "disk": psutil.disk_usage("/").percent,
                "logs": get_audit_logs(10).get("logs", []),
            }
            body = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_HUD.encode("utf-8"))

    def log_message(self, format: str, *args: object) -> None:
        return  # Keep silent


def start_command_center(port: int = 8000) -> None:
    server = HTTPServer(("127.0.0.1", port), _HUDHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()

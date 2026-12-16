# J.A.R.V.I.S. 3.0 — Performance Benchmark Report
**Commit:** `19504c8` | **Date:** 2026-12-16

| Metric | Measured Value | Notes |
|---|---|---|
| Isolated Pytest Suite Runtime | `0.68s` (12 tests) | Measured via `.venv/bin/pytest` |
| Startup Time (Full Daemon) | `NOT TESTED` | Headless daemon not launched in audit |
| LLM Response Latency | `NOT TESTED` | Requires live Ollama server |
| Voice Recognition Accuracy (EN/TA) | `NOT TESTED` | Requires microphone & `faster-whisper` |
| Wake-Word Detection Accuracy | `NOT TESTED` | Requires microphone & `openwakeword` |
| CPU / RAM Utilization (Idle Daemon) | `NOT TESTED` | Requires live daemon run |
| 24-Hour Stability Trial | `NOT TESTED` | Out of scope for isolated audit |

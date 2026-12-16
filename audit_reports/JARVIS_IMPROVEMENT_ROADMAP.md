# J.A.R.V.I.S. 3.0 — Improvement Roadmap

- **P0 — Critical Security (Completed in `19504c8`):** Emergency stop enforcement, secure mesh defaults, fail-closed speaker ID, shell gate, audit redaction.
- **P1 — Core Reliability:** Add JSON schema validation in `ToolRegistry.execute()`, workspace-scoped file access, and `jarvis doctor` preflight CLI.
- **P2 — Performance:** Lazy-load heavy AI/GUI adapters (`faster-whisper`, `TTS`, `pyautogui`) so CLI/headless mode starts in <1s.
- **P3 — Autonomous Mission Mode:** Replace static plan in `jarvis/core/mission.py` with a SQLite-backed state machine (`PLANNED -> RUNNING -> WAITING_APPROVAL -> COMPLETED`) and human approval gates.
- **P4 — UX & Hardware:** Add interactive Emergency Stop & Approval buttons to Command Center (`http://localhost:8000`) and validate ESP32/Raspberry Pi/Home Assistant on live hardware.

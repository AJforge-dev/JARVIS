# J.A.R.V.I.S. 2.0 — Monster Mode (Cross-Platform Silent AI)

A headless, cross-platform, local-LLM-powered J.A.R.V.I.S. that runs silently in the background on **Windows, macOS, Linux, and Raspberry Pi OS**, with **cross-device Mesh control** and **OCR/GUI screen automation**.

## Quick Start

1. **Install Ollama & pull a local model:**
   ```bash
   ollama pull qwen2.5:7b   # Use qwen2.5:3b on Raspberry Pi
   ```
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Test in CLI mode:**
   ```bash
   python main.py --cli
   ```
4. **Run silently ("Black Magic" background mode):**
   - **Linux / Raspberry Pi OS:** `bash installers/linux_systemd.sh`
   - **macOS:** `bash installers/macos_launchd.sh`
   - **Windows:** Double-click `installers/windows_silent.vbs` (or add it to `shell:startup`).

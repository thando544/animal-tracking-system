Animal Tracking System - Easy Setup Guide
=========================================

This system detects animals, vehicles, and people using webcams or IP cameras. No coding needed!

Requirements:
- Windows 10/11 PC with USB ports (for webcams).
- Internet (first run downloads models).
- Python 3.11+ (free from python.org - download and install with "Add to PATH" checked).

Quick Start (5-10 minutes first time):
1. Extract this ZIP to a folder (e.g., Desktop\Animal-Tracking).
2. Plug in your webcams (USB) or note IP camera URLs (from manual).
3. Double-click 'setup.bat' - it installs everything automatically. Wait for "Setup complete!".
   - If error: Ensure Python is installed and restart your PC.
4. Edit 'config.json' if needed (with Notepad):
   - For multiple webcams: Change "camera_sources": [0] to [0,1].
   - For IP camera: Change to ["rtsp://username:password@192.168.1.100:554/stream"].
   - Save and close.
5. Double-click 'run.bat' - the system starts!
   - Window shows camera feeds with detections (green boxes for animals).
   - Press 'q' to quit.
   - Logs save to 'data/detections/' for review.

Tips:
- First run: May take 1-2 min to load YOLO model.
- Add cameras: Edit config.json, then run 'run.bat --cameras 0 1' in Command Prompt (optional advanced).
- Issues? Check Windows Camera privacy (Settings > Privacy > Camera > Allow desktop apps).
- Customize detections: Edit "tracked_classes" in config.json (e.g., add "elephant").

Support: Contact [your email] for help. Enjoy tracking! 
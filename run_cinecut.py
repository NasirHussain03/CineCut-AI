import os
import sys
import shutil
import subprocess
import time
import signal
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = ROOT_DIR / "backend"
FRONTEND_DIR = ROOT_DIR / "frontend"

def check_system_tools():
    print("\n🔍 Checking System Prerequisites...")
    ffmpeg_path = shutil.which("ffmpeg")
    ffprobe_path = shutil.which("ffprobe")
    
    if not ffmpeg_path:
        print("❌ FFmpeg was not found in PATH!")
        print("   Please install FFmpeg:")
        print("   - Windows (winget): winget install Gyan.FFmpeg")
        print("   - Windows (choco):  choco install ffmpeg")
        print("   - Or download from: https://ffmpeg.org/download.html and add to PATH.")
        sys.exit(1)
    else:
        print(f"✅ FFmpeg found: {ffmpeg_path}")

    if not ffprobe_path:
        print("❌ FFprobe was not found in PATH!")
        sys.exit(1)
    else:
        print(f"✅ FFprobe found: {ffprobe_path}")

    # Check node and npm
    npm_path = shutil.which("npm")
    if not npm_path:
        print("⚠️ npm was not found. Please install Node.js from https://nodejs.org/")
    else:
        print(f"✅ npm found: {npm_path}")

def start_servers():
    check_system_tools()

    print("\n🚀 Starting CineCut AI Workstation...\n")
    banner = """
===================================================================
🎬 CineCut AI — Automated Movie Summary & Video Recap Generator
===================================================================
   • Backend API:      http://127.0.0.1:8000
   • API Docs:         http://127.0.0.1:8000/docs
   • Studio UI:        http://127.0.0.1:5173
   • Media Storage:    backend/data
   • Neural TTS:       Edge-TTS (Free)
   • Video Engine:     FFmpeg Local Filtergraph
===================================================================
"""
    print(banner)

    # 1. Start Backend Server
    backend_env = os.environ.copy()
    backend_env["PYTHONPATH"] = str(BACKEND_DIR)
    
    backend_proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8000"],
        cwd=str(BACKEND_DIR),
        env=backend_env
    )
    print("▶️  FastAPI Backend started on PID", backend_proc.pid)

    # 2. Start Frontend Dev Server
    frontend_proc = None
    if shutil.which("npm"):
        # On Windows, npm is a .cmd
        npm_cmd = "npm.cmd" if os.name == "nt" else "npm"
        frontend_proc = subprocess.Popen(
            [npm_cmd, "run", "dev"],
            cwd=str(FRONTEND_DIR)
        )
        print("▶️  Vite Frontend started on PID", frontend_proc.pid)

    print("\n👉 Open your browser at http://127.0.0.1:5173 to start creating movie recaps!")
    print("Press Ctrl+C to terminate both servers.\n")

    try:
        while True:
            time.sleep(1)
            if backend_proc.poll() is not None:
                print("Backend exited unexpectedly with code", backend_proc.returncode)
                break
            if frontend_proc and frontend_proc.poll() is not None:
                print("Frontend exited unexpectedly with code", frontend_proc.returncode)
                break
    except KeyboardInterrupt:
        print("\n🛑 Shutting down CineCut AI servers...")
    finally:
        if backend_proc and backend_proc.poll() is None:
            backend_proc.terminate()
            backend_proc.wait()
        if frontend_proc and frontend_proc.poll() is None:
            frontend_proc.terminate()
            frontend_proc.wait()
        print("Done. Goodbye!")

if __name__ == "__main__":
    start_servers()

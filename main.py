"""
main.py — PyCharm'da shu faylni Run qiling (yashil ▶): backend (8000) va sayt (5500) birga yonadi.
To'xtatish: qizil ■. Kutubxonalar o'zi o'rnatiladi.
"""
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).parent


def main():
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "-r", str(ROOT / "backend" / "requirements.txt")])
    backend = subprocess.Popen([sys.executable, "-m", "uvicorn", "main:app", "--port", "8000"], cwd=ROOT / "backend")
    site = subprocess.Popen([sys.executable, "-m", "http.server", "5500"], cwd=ROOT / "frontend")
    time.sleep(3)
    webbrowser.open("http://localhost:5500")
    print("Silk Road Grand Hotel: http://localhost:5500   (to'xtatish: Ctrl+C yoki qizil ■)")
    try:
        backend.wait()
    except KeyboardInterrupt:
        pass
    finally:
        backend.terminate()
        site.terminate()


if __name__ == "__main__":
    main()

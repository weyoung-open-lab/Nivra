"""Run with Python test dependencies, Chrome, Node.js and Playwright installed."""
import pathlib, subprocess, sys, threading
root=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'windows'))
from app import Desktop
app=Desktop()
t=threading.Thread(target=app.loop,daemon=True)
t.start()
try:
    subprocess.run(['node',root/'tests/browser.cjs'],input=(app.origin+'/#'+app.key).encode(),check=True)
finally:
    app.quitting=True
    t.join(timeout=3)

"""Start the Python API and React development server together."""
import os
import signal
import subprocess
import sys
from pathlib import Path

root=Path(__file__).parent
processes=[]
try:
    processes.append(subprocess.Popen([sys.executable,'-m','uvicorn','api:app','--host','127.0.0.1','--port','8000','--reload'],cwd=root,start_new_session=True))
    processes.append(subprocess.Popen(['npm','run','dev'],cwd=root,start_new_session=True))
    print('\nOpen http://127.0.0.1:5173 — Ctrl+C stops both servers.\n',flush=True)
    while all(p.poll() is None for p in processes):
        try:processes[0].wait(timeout=1)
        except subprocess.TimeoutExpired:pass
except KeyboardInterrupt:
    pass
finally:
    for process in processes:
        if process.poll() is None:
            os.killpg(process.pid,signal.SIGTERM)
    for process in processes:
        try:process.wait(timeout=5)
        except subprocess.TimeoutExpired:os.killpg(process.pid,signal.SIGKILL)

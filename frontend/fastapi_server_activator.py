import sys
import subprocess
from pathlib import Path

def start_backend():
    project_root = Path(__file__).parent.parent / "backend"
    
    return subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "src.main:app",
        ],
        cwd=project_root,
    )
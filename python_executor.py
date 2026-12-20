"""Run task code without LLM in an isolated, disposable Docker container."""
import os
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path


def execute_python(data):
    if not shutil.which("docker"):
        raise RuntimeError("Docker Desktop is required for safe Python execution.")
    image = os.getenv("PYTHON_SANDBOX_IMAGE", "python:3.12-slim")
    name = "gaia-" + uuid.uuid4().hex
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "task.py"
        path.write_bytes(data)
        path.chmod(0o644)
        cmd = ["docker", "run", "--rm", "--pull=never", "--name", name,
               "--network=none", "--read-only", "--cap-drop=ALL", "--security-opt=no-new-privileges",
               "--pids-limit=32", "--memory=256m", "--cpus=0.5", "--user=65534:65534",
               "--tmpfs", "/tmp:rw,noexec,nosuid,size=16m", "-v", f"{path}:/task.py:ro",
               image, "python", "-I", "-B", "/task.py"]
        try:
            with tempfile.TemporaryFile() as output:
                run = subprocess.run(cmd, stdout=output, stderr=subprocess.STDOUT, timeout=20)
                output.seek(0)
                text = output.read(16384).decode("utf-8", errors="replace").strip()
                if run.returncode:
                    raise RuntimeError("Sandbox execution failed: " + text[:2000])
                return text
        except subprocess.TimeoutExpired:
            raise RuntimeError("Python execution exceeded 20 seconds.")
        finally:
            try:
                subprocess.run(["docker", "rm", "-f", name],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
            except Exception:
                pass

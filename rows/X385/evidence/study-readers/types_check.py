"""Stop this type check before its interpreter reaches the memory budget."""

import subprocess
import sys
import time
import psutil

command = [sys.executable, "-m", "mypy", "--cache-dir", "../tmp/mypy-readers", *sys.argv[1:]]
with subprocess.Popen(command) as job:
    proc = psutil.Process(job.pid)
    while job.poll() is None:
        for worker in [proc, *proc.children(recursive=True)]:
            try:
                if worker.memory_info().rss > 650_000_000:
                    print("Stopped mypy at 650 MB", flush=True)
                    worker.terminate()
            except psutil.NoSuchProcess:
                pass
        time.sleep(0.1)
sys.exit(job.returncode)

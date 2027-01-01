"""Run from tmle. Stop a test process before it consumes the local memory budget."""
import os
import sys
import time
import threading
from pathlib import Path

import psutil
import pytest
import cleverly

print(Path(cleverly.__file__).resolve().relative_to(Path.cwd()).as_posix(),flush=True)
p = psutil.Process()
current = ""
trace = (Path.cwd().parent / "scratch" / (next(a for a in sys.argv if "--basetemp" in a).split("/")[-1] + ".log")).open("w", encoding="utf8", newline="\n")
def pytest_runtest_setup(item):
    global current
    current = item.nodeid
    print(current, round(time.process_time(), 1), p.memory_info().rss, file=trace, flush=True)
def guard():
    while True:
        if p.memory_info().rss >= 660 * 1024**2 or time.process_time() > 1050:
            print("stopped", current, p.memory_info().rss, round(time.process_time(), 2), file=trace,flush=True)
            os._exit(87)
        time.sleep(.05)
threading.Thread(target=guard, daemon=True).start()
code=pytest.main(sys.argv[1:],plugins=[sys.modules[__name__]])
print("CPU seconds",round(time.process_time(),2),"peak MiB",round(p.memory_info().peak_wset/1024**2),flush=True)
trace.close()
sys.exit(code)

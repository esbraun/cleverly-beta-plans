"""Approved second chunk: bounded, strictly sequential refuter probes."""
from pathlib import Path
import subprocess
import sys
import time

root = Path(__file__).resolve().parent
start = time.monotonic()
cases = [("controls",2000,60), ("bootstrap",2000,60), ("measurement",2000,60), ("continuous_generated_all",2000,60), ("future",2000,60), ("refute_small",100000,90), ("refute_default",100000,90), ("refute_small",300000,90), ("refute_small",1000000,90)]
for case, n, timeout in cases:
    remaining = int(285-(time.monotonic()-start))
    if remaining < 15:
        print("Chunk budget reached before", case, n, flush=True)
        break
    subprocess.run([sys.executable,str(root/"run_probe.py"),case,str(n),"--timeout",str(min(timeout,remaining))],check=True)

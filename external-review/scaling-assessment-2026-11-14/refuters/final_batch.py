"""Approved final chunk; all operations fresh, bounded, strictly sequential."""
from pathlib import Path
import subprocess
import sys
import time

root = Path(__file__).resolve().parent
start = time.monotonic()
for case, n, timeout in [("continuous_marginal",100000,90), ("facade",1000000,45), ("benchmark",1000000,45), ("simulated",1000000,45), ("bootstrap_default",2000,45), ("continuous_generated_default",2000,60)]:
    remaining = int(235-(time.monotonic()-start))
    if remaining < 15:
        print("Chunk budget reached before",case,n,flush=True)
        break
    subprocess.run([sys.executable,str(root/"run_probe.py"),case,str(n),"--timeout",str(min(timeout,remaining))],check=True)

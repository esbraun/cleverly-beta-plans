"""Approved continuation: safe mask witness, quantile default, missingness."""
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
for case, n, timeout in [("targeting_masks",10000,20), ("continuous_marginal",10000,45), ("missingness",100000,60)]:
    subprocess.run([sys.executable,str(root/"run_probe.py"),case,str(n),"--timeout",str(timeout)],check=True)

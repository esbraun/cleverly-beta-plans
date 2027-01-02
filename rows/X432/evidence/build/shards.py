"""Run one of three deterministic shards from the library root."""
from pathlib import Path
import subprocess
import sys

shard = int(sys.argv[1])
assert shard in range(3)
cases = Path(__file__).with_name("pending.txt").read_text().splitlines()
selected = cases[shard::3]
print("shard", shard, "tests", len(selected), flush=True)
if selected:
    raise SystemExit(subprocess.call([sys.executable,"-m","pytest","-q","--tb=short",*selected]))

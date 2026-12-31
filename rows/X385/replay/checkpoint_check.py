"""One real known-draw pair through export and resume, no gate fit."""

import os, sys
from pathlib import Path
from types import SimpleNamespace
import replay

if os.name == "nt":
    # Check serialization here. Linux owns locking and CPU limits.
    sys.modules["fcntl"] = SimpleNamespace(flock=lambda *_: None, LOCK_EX=1, LOCK_NB=2)
    sys.modules["resource"] = SimpleNamespace(
        setrlimit=lambda *_: None, RLIMIT_CPU=0, RLIM_INFINITY=-1
    )
replay.OUT = Path(sys.argv[2])
replay.OUT.mkdir(exist_ok=True)
replay.cap = lambda: 3600
s = dict(study="default-simultaneous-bands", start="1082", end="1083", keys="2")
b = replay.Budget()
try:
    for _ in range(1 if sys.argv[1] == "on" else 2):
        replay.execute(s, sys.argv[1] == "on", b)
finally:
    b.tick(True)
print("reserved CPU seconds", b.db.execute("select sum(n) from cpu").fetchone()[0])

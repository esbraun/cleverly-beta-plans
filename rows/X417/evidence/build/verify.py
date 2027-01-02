"""Check saved pairs and confirm the competing single-precision failure."""

import os
from pathlib import Path
from unittest.mock import patch
from alt import make
from cleverly._model_scope import _row_support

lines = Path(__file__).with_name("prevalence.txt").read_text().splitlines()
assert len(lines) == 18
for a, b in zip(lines[::2], lines[1::2], strict=True):

    def key(x):
        l = x.split()
        return l[:2], float(l[9]).hex(), float(x.split(" [")[-2].split()[-1]).hex()

    assert key(a) == key(b)
print("9 pairs, matching psi and variance bits")
os.chdir("tmle")
from real import run

for cut, f in [(1e-9, _row_support), (1e-6, make(1e-6))]:
    with patch("cleverly._model_scope._row_support", f):
        es, _, cond = run("std32", seed=0)
    print(cut, cond, [k for k, e in es.items() if not e.supplies_inference])

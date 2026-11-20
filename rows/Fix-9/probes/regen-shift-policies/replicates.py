"""Refit shift-policies primary replicates under the tree on PYTHONPATH; write the cleverly rows.

Usage: PYTHONPATH=<tree>/src:<tree> python replicates.py <out.csv> [replicates]
"""
import sys
import cleverly
import pandas as pd
from tests.studies import canonical_shift_policies as s

k = int(sys.argv[2]) if len(sys.argv) > 2 else 3
n = s.STUDY.sizes(s.STUDY.n)[s.SCENARIO]
rows = []
for r in range(k):
    key = (s.SCENARIO, r, n)
    rows += s._replicate(key, s._draw(key))[2]
pd.DataFrame(rows).to_csv(sys.argv[1], index=False)
print(cleverly.__file__, len(rows))

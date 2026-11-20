"""Refit a few dose-response primary replicates under the tree on PYTHONPATH; write rows as CSV.

Usage: PYTHONPATH=<tree>/src:<tree> python replicates.py <out.csv> [replicates]
"""
import sys
import cleverly
import pandas as pd
from tests.studies import dose_response as s

out = sys.argv[1]
k = int(sys.argv[2]) if len(sys.argv) > 2 else 2
sizes = s.STUDY.sizes(s.STUDY.n)
rows = []
for scenario in s.SCENARIOS:
    for r in range(k):
        key = (scenario, r, sizes[scenario])
        rows += s._replicate(key, s._draw(key))
frame = pd.DataFrame(rows)
frame.to_csv(out, index=False)
print(cleverly.__file__, len(frame))

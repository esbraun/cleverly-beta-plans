"""The held plug-in and predictive pass of every gated reading at the chosen constants
(``results-v3.md``, "Held gated readings"). Reads the S and W held units only.

Usage, from this folder's parent (``v0212``), with the RUN library on ``PYTHONPATH``::

    python probes/diag5c/heldpred.py <out.json> <scratch dir> <shard root> ...
"""

import json
import os
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
import d2_select as d  # noqa: E402

out_path, scratch, roots = sys.argv[1], sys.argv[2], sys.argv[3:]
tmp = tempfile.mkdtemp(dir=scratch)
for i, r in enumerate(roots):
    os.makedirs(f"{tmp}/{i}/held")
    for p in pathlib.Path(r, "held").iterdir():
        if p.name.startswith(("S~", "W~")):
            os.symlink(p, f"{tmp}/{i}/held/{p.name}")
data = d.load([f"{tmp}/{i}" for i in range(len(roots))], ["held"])
key = d.ckey(("none", "weighted", 0.0))
s = d.d1._study()
out = []
for cell, est, gated, declared, n_max in d.gated_readings():
    rows = data.get(cell)
    if not rows:
        out.append((cell, est, "no rows"))
        continue
    truth = d._sas_truth(cell)
    cf = d._cross_fit(cell)
    recs = d._candidate_records(d._records_of(rows, "k20", est), key, {})
    z = d.arrays(recs, float(truth[est]), d.floor_of(cf, est, 20.0, 24.0, 160.0))
    rd = d.reading(z, s.boot_seed(cell, est))
    if rd.n < d.MIN_READ:
        out.append((cell, est, f"unread n={rd.n}"))
        continue
    pn = next((N for N in range(declared, n_max + 1, 400) if d._predictive(rd, N, gated) >= 0.95), None)
    out.append((
        cell, est, rd.n, round(rd.coverage, 4), round(rd.ratio, 3), round(rd.ratio_se, 3),
        round(d._plugin(rd, declared, gated), 3), round(d._predictive(rd, declared, gated), 3),
        d._sized_n(rd, declared, gated, n_max), pn, n_max,
    ))
json.dump(out, open(out_path, "w"), indent=0)

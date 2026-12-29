"""Check primary draws against the exact scored rows before looking at any results."""

import json
import sys
from importlib import import_module
from pathlib import Path
from time import process_time

import numpy as np

catalog = json.loads(Path("../tmp/catalog.json").read_text())
for k in sys.argv[1:]:
    r = catalog[k]
    run = import_module(r["runner"])
    for s, (n, reps) in r["sizes"].items():
        hits = []
        try:
            for rep in range(reps):
                f, _ = run.draw_scenario(s, n, rep)
                x = {c.lower(): f[c].to_numpy() for c in f}
                a, y = x["a"], x["y"]
                keep = np.isfinite(y) & np.isfinite(a)
                if "delta" in x:
                    keep &= x["delta"] == 1
                if k == "tmle_cde":
                    keep &= x["z"] == int("z1" in s)
                if k.startswith("adaptive_tmle"):
                    keep &= x["s"] == 1
                tol = 8 * np.finfo(float).eps * np.max(abs(y[keep]))
                for level in np.unique(a[keep]):
                    for v in (
                        np.unique(x["v"])
                        if k == "adaptive_iptw_pairing" and s.startswith("st_")
                        else [None]
                    ):
                        z = y[
                            keep & (a == level) & (True if v is None else x["v"] == v)
                        ]
                        if len(z) and np.ptp(z) <= tol:
                            hits.append((rep, level, len(z)))
            print(k, s, n, reps, len(hits), hits[:12], process_time())
        except TypeError as e:
            print(k, s, repr(e), list(f.columns)[:22])

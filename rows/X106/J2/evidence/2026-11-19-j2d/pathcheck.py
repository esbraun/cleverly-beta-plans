"""J2d stage 0: the deterministic multi-node hazard fits (hz_path) against H17's path_peak.

Usage: pathcheck.py GRID.jsonl ... ; path_peak(n, T, U = R slots, J, columns of the widest hazard
design = 2 baseline + T treatments) over the traced peak, per cell.
"""
import json, sys
from cleverly.longitudinal.hazard import path_peak

for f in sys.argv[1:]:
    for line in open(f):
        r = json.loads(line)
        if r["est"] != "hz_path" or r["status"] != "ok":
            continue
        pred = path_peak(r["n"], r["T"], r["R"], r.get("J", 1), 2 + r["T"])
        print(f"n={r['n']} T={r['T']} R={r['R']} folds={r['folds']} H={r['H']}: peak {r['peak']/2**20:7.1f} MiB  path_peak {pred/2**20:7.1f}  ratio {pred/r['peak']:.2f}")

"""Plan 2.2 sizing and verdicts.  Usage: size.py pilot|accept

Each claim: (cell, field, direction, threshold).  "lower": ratio baseline/candidate, accept when
the lower 95% bound of the mean log ratio >= log(threshold).  "notworse": ratio candidate/baseline,
accept when the upper 95% bound <= log(limit) (floors: wall 0.05 s, RSS 20 MiB, applied to the
mean absolute difference).  M4 pairs candidate dense (baseline role) against candidate sparse.
"""
import json, math, sys
import numpy as np
from scipy import stats

CLAIMS = [
    ("M1", "section_peak_bytes", "lower", 5.0),
    ("M2T2", "peak_rss_mib", "lower", 1.5),
    ("M2T2", "wall_s", "notworse", 1.05),
    ("M3", "section_peak_bytes", "lower", 1.5),
    ("M4", "peak_rss_mib", "lower", 2.0),
    ("M5", "section_peak_bytes", "notworse", 1.02),
    ("S1", "wall_s", "notworse", 1.10),
    ("S1", "incremental_rss", "notworse", 1.05),
    ("J1", "wall_s", "notworse", 1.10),
]
FLOOR = {"wall_s": 0.05, "incremental_rss": 20.0}


def value(r, field):
    if field == "incremental_rss":
        return r["peak_rss_mib"] - r["start_rss_mib"] if "start_rss_mib" in r else None
    return r.get(field)


def pairs_of(path, cell, field):
    rows = [json.loads(l) for l in open(path)]
    if cell == "M4":
        by = {}
        for k, r in enumerate(rows):
            by.setdefault(k // 2, {})["dense" if r.get("force_dense") or "--force-dense" in r["extra"] else "sparse"] = r
        return [(value(p["dense"], field), value(p["sparse"], field)) for p in by.values() if len(p) == 2]
    by = {}
    for r in rows:
        if r["status"] != "ok":
            continue
        by.setdefault(r["pair"], {})[r["label"]] = r
    return [(value(p["baseline"], field), value(p["candidate"], field)) for p in by.values() if len(p) == 2]


def n_for(ratio_log, thr_log, sd, n0):
    s80 = sd * math.sqrt((n0 - 1) / stats.chi2.ppf(0.2, n0 - 1))
    margin = (ratio_log - thr_log) / 2
    if margin <= 0:
        return None, s80
    for n in range(7, 31):
        if stats.t.ppf(0.975, n - 1) * s80 / math.sqrt(n) <= margin:
            return n, s80
    return "REVISE(>30)", s80


mode = sys.argv[1]
for cell, field, direction, thr in CLAIMS:
    try:
        ps = pairs_of(f"{mode}-{cell}.jsonl", cell, field)
    except FileNotFoundError:
        print(cell, field, "no file"); continue
    ps = [(b, c) for b, c in ps if b is not None and c is not None]
    if len(ps) < 2:
        print(cell, field, f"{len(ps)} usable pairs"); continue
    b, c = np.array(ps, float).T
    logs = np.log(b / c) if direction == "lower" else np.log(c / b)
    m, sd, k = logs.mean(), logs.std(ddof=1), len(logs)
    if direction == "lower":
        target, signed = math.log(thr), m
    else:
        target, signed = math.log(thr), m  # notworse: want upper bound <= log(limit)
    if mode == "pilot":
        if direction == "lower":
            n, s80 = n_for(m, target, sd, k)
        else:
            n, s80 = n_for(target, m, sd, k)
        print(f"{cell:5} {field:19} {direction:8} pilot ratio {math.exp(m):.4f} sd {sd:.4f} s80 {s80:.4f} -> n {n}")
    else:
        half = stats.t.ppf(0.975, k - 1) * sd / math.sqrt(k)
        if direction == "lower":
            bound = math.exp(m - half); ok = bound >= thr
        else:
            bound = math.exp(m + half); ok = bound <= thr
            if not ok and field in FLOOR and abs((c - b).mean()) <= FLOOR[field]:
                ok = True
        print(f"{cell:5} {field:19} {direction:8} n {k} mean ratio {math.exp(m):.4f} bound {bound:.4f} thr {thr} {'PASS' if ok else 'FAIL'}")

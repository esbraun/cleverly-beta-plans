"""Verdicts for the X106 part L acceptance cells from results.jsonl; writes verdicts.json."""

from __future__ import annotations

import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = [json.loads(line) for line in (HERE / "results.jsonl").open()]
MiB = 2**20
out: dict = {}


def runs(purpose: str, **match: object) -> list[dict]:
    return [r for r in rows if r.get("purpose") == purpose and all(r.get(k) == v for k, v in match.items())]


def paired(prefix: str) -> list[tuple[dict, dict]]:
    got = [r for r in rows if str(r.get("purpose", "")) == prefix and "wall_s" in r]
    base = {r["rep"]: r for r in got if r["arm"] == "base"}
    return [(base[r["rep"]], r) for r in got if r["arm"] == "cand" and r["rep"] in base]


def ratio_bound(pairs: list[tuple[dict, dict]], key: str = "wall_s") -> dict:
    logs = np.array([math.log(c[key] / b[key]) for b, c in pairs])
    diffs = np.array([c[key] - b[key] for b, c in pairs])
    k = len(logs)
    t = stats.t.ppf(0.975, k - 1)
    return {
        "pairs": k,
        "ratio": math.exp(logs.mean()),
        "ratio_upper95": math.exp(logs.mean() + t * logs.std(ddof=1) / math.sqrt(k)),
        "diff_s": diffs.mean(),
        "diff_upper95_s": diffs.mean() + t * diffs.std(ddof=1) / math.sqrt(k),
        "base_median_s": float(np.median([b[key] for b, _ in pairs])),
    }


# Sentinels and isolation.
sentinel = {r["arm"]: r for r in runs("sentinel")}
out["isolation"] = {
    arm: {"file": r["cleverly_file"], "head": r["head"], "sentinel": r["sentinel"]}
    for arm, r in sentinel.items()
}
out["isolation"]["sentinels_differ"] = sentinel["base"]["sentinel"] != sentinel["cand"]["sentinel"]
timed = [r for r in rows if "sentinel" in r]
out["isolation"]["every_record_matches_its_arm"] = all(
    r["sentinel"] == sentinel[r["arm"]]["sentinel"] and r["cleverly_file"].startswith(r["worktree"])
    for r in timed
)

# M1.
base = [r["retained_bytes"] for r in runs("M1", arm="base")]
cand = [r["retained_bytes"] for r in runs("M1", arm="cand")]
out["M1"] = {
    "base_MiB": [b / MiB for b in base],
    "cand_MiB": [c / MiB for c in cand],
    "cand_pinned": [r["pinned_nbytes"] for r in runs("M1", arm="cand")],
    "cand_counted_MiB": [r["nbytes"] / MiB for r in runs("M1", arm="cand")],
    "reduction_MiB": (min(base) - max(cand)) / MiB,
}
out["M1"]["pass"] = max(cand) <= 64 * MiB and out["M1"]["reduction_MiB"] >= 100 and not any(
    out["M1"]["cand_pinned"]
)

# M2.
(m2,) = runs("M2")
out["M2"] = {"before_MiB": m2["retained_bytes"] / MiB, "freed_MiB": m2["after_evict"] / MiB,
             "fraction": m2["after_evict"] / m2["retained_bytes"]}
out["M2"]["pass"] = out["M2"]["fraction"] >= 0.90


def overhead(name: str, limit: float, extra: tuple[str, ...]) -> dict:
    result: dict = {}
    for purpose in (f"{name} pilot", f"{name} acceptance", f"{name} acceptance floor", *extra):
        p = paired(purpose)
        if len(p) >= 2:
            result[purpose] = ratio_bound(p)
    sizing = [r for r in rows if str(r.get("purpose", "")).startswith(f"{name} sizing")]
    result["sizing"] = sizing
    verdicts = []
    if f"{name} acceptance" in result:
        verdicts.append(result[f"{name} acceptance"]["ratio_upper95"] <= limit)
    if f"{name} acceptance floor" in result:
        verdicts.append(result[f"{name} acceptance floor"]["diff_upper95_s"] <= 0.05)
    result["pass"] = any(verdicts) if verdicts else None
    return result


out["M3"] = overhead("M3", 1.05, ())
out["M4"] = overhead("M4", 1.05, ("M4 1m",))
if "M4 1m" in out["M4"]:
    sizing_1m = [c.get("sizing_s") for _, c in paired("M4 1m")]
    out["M4"]["1m_sizing_s"] = sizing_1m
out["M5"] = overhead("M5", 1.10, ())
m5 = [p for purpose in ("M5 acceptance", "M5 acceptance floor") for p in paired(purpose)]
if m5:
    rss = np.array([c["rss_inc_mib"] / b["rss_inc_mib"] for b, c in m5])
    diff = np.array([c["rss_inc_mib"] - b["rss_inc_mib"] for b, c in m5])
    out["M5"]["rss_ratio_median"] = float(np.median(rss))
    out["M5"]["rss_diff_max_mib"] = float(diff.max())
    out["M5"]["rss_pass"] = bool(np.median(rss) <= 1.05 or diff.max() <= 20)

# M6.
m6 = defaultdict(list)
for r in runs("M6"):
    m6[r["budget"]].append(r["phases"]["second"])
out["M6"] = {budget: {"second_pass_s": values, "median_s": float(np.median(values))}
             for budget, values in m6.items()}

# M7: every timed record's outputs against the baseline's at the same n.
timed_rows = [r for r in rows if "report_digests" in r]
reference = {}
for r in timed_rows:
    if r["arm"] == "base":
        reference.setdefault(r["n"], (r["report_digests"], r["assess_digest"], r["keys"]))
mismatch = []
for r in timed_rows:
    want = reference.get(r["n"])
    if want is None:
        continue
    same = r["report_digests"] == want[0] and r["assess_digest"] == want[1]
    if r["budget"] == "none":
        same = same and r["keys"] == want[2]
    if not same:
        mismatch.append((r["purpose"], r["arm"], r["n"], r["budget"], r["rep"]))
out["M7"] = {"records": len(timed_rows), "sizes": sorted(reference), "mismatches": mismatch,
             "pass": not mismatch}
out["failed_or_censored"] = [
    {k: r.get(k) for k in ("purpose", "arm", "n", "budget", "rep")}
    for r in rows if r.get("failed") or r.get("censored") or r.get("guard_killed")
]
(HERE / "verdicts.json").write_text(json.dumps(out, indent=2, default=float) + "\n")
print(json.dumps({k: v.get("pass") if isinstance(v, dict) else v for k, v in out.items()}, indent=1))

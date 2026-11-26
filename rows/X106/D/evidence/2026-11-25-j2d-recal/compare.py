"""Candidate against main peaks on the same grid cells.  Usage: compare.py MAIN.jsonl CAND.jsonl"""
import collections, json, sys

import fit_families

KEYS = ["B", "H", "J", "P", "R", "T", "boot", "censor", "default", "density", "est", "folds", "k", "levels",
        "n_jobs", "outcome", "repeats", "surv", "sim", "n"]
main = {tuple(str(r.get(k)) for k in KEYS): r for r in map(json.loads, open(sys.argv[1])) if r["status"] == "ok"}
by = collections.defaultdict(list)
same_counts = 0
for r in map(json.loads, open(sys.argv[2])):
    m = main.get(tuple(str(r.get(k)) for k in KEYS))
    if r["status"] != "ok" or m is None:
        continue
    same_counts += r["counts"] == m["counts"]
    by[fit_families.family(r)].append(r["peak"] / m["peak"])
print("cells with equal guard counts:", same_counts, "of", sum(map(len, by.values())))
for fam, v in sorted(by.items()):
    v.sort()
    print(f"{fam:28} {len(v):>4} cand/main peak min {v[0]:.3f} median {v[len(v)//2]:.3f} max {v[-1]:.3f}")

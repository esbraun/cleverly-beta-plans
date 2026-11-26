"""X106 D: refit the four continuous-density families on the part D candidate's peaks.

Usage (PYTHONPATH = the candidate's src): recal.py OUT.jsonl

Writes the fit input: every rev 9 J2d grid row the final J2d fit read (rev9 runs.sh, rev 11d), with
the rows of the families ltmle_continuous, sdr_continuous, ltmle_continuous_index and
sdr_continuous_index replaced by this directory's grid-*.jsonl (the same cases, on the candidate).
Two rev 9 cells have no candidate row (n 20,000: sdr_mtp T 8 R 4 F 10 B 320 index, OOM-killed on the
16 GB runner; sdr_mtp T 8 R 1 F 10 B 320 index, refused by the runner's free-memory check).  Their
rev 9 rows are dropped: main's counts and peaks on the index route have moved since rev 9 (20
declared bins now count 35; peaks 1.3 to 6x), so a rev 9 row no longer describes a current fit.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fit_families  # noqa: E402

REV9 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../J2/evidence/2026-11-19-j2d/rev9")
OLD = ["g5", "g20a", "g20b", "g20c", "g100", "gap", "refit-5000", "refit-20000", "refit-100000", "sep", "rev10",
       "rev11", "bins", "bins-5k", "bins-low", "bins-check", "dens", "dens-5k", "dens-20k", "dens-100k", "dens-check"]
TARGET = {"ltmle_continuous", "sdr_continuous", "ltmle_continuous_index", "sdr_continuous_index"}
KEYS = ["B", "H", "J", "P", "R", "T", "boot", "censor", "default", "density", "est", "folds", "k", "levels",
        "n_jobs", "outcome", "repeats", "surv", "n"]


DEFAULTS = dict(J=1, P=2, censor=False, repeats=1, boot=0, n_jobs=1, B=None, k=0, levels=2, surv=False,
                default=False, outcome="glm", density="binned")


def key(r):
    r = {**DEFAULTS, **{k: v for k, v in r.items() if v is not None}}
    return tuple(str(r.get(k)) for k in KEYS)


old = [json.loads(l) for f in OLD for l in open(os.path.join(REV9, f + ".jsonl"))]
new = [json.loads(l) for n in (2000, 5000, 20000, 100000)
       for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"grid-{n}.jsonl"))]
new_ok = {key(r) for r in new if r["status"] == "ok" and r.get("counts") and r["family"] != "band"}
# A fitted case the grid ran once under the band family (same cell, band off) takes that row,
# relabelled with the rev 9 row's family.
band_rows = {key(r): r for r in new if r["status"] == "ok" and r.get("counts") and r["family"] == "band"
             and not r.get("band")}
keep, kept_rev9, relabelled, dropped = [], [], [], 0
rerouted = []
new_family = {key(r): fit_families.family(r) for r in new if r["status"] == "ok" and r.get("counts")}
for r in old:
    if r.get("status") == "ok" and r.get("counts") and fit_families.family(r) in TARGET:
        if key(r) in new_ok:
            dropped += 1
            if new_family[key(r)] not in TARGET:
                rerouted.append((r, new_family[key(r)]))
            continue
        if key(r) in band_rows:
            dropped += 1
            relabelled.append(dict(band_rows.pop(key(r)), family=r["family"]))
            continue
        kept_rev9.append(r)
        continue
    keep.append(r)
# Band cells are checked by band_check.py, as in J2d.  Rev 9 cells with the default bin count now
# route to the classifier families on current code; their rev 9 rows are dropped (printed below)
# and their current rows are checked against the unchanged classifier constants (classifier.out).
added = [r for r in new if r["status"] == "ok" and r.get("counts") and r["family"] != "band"
         and fit_families.family(r) in TARGET] + relabelled
with open(sys.argv[1], "w") as fh:
    for r in keep + added:
        fh.write(json.dumps(r) + "\n")
print(f"rev 9 rows of the four families now on another route (dropped, not replaced): {len(rerouted)}")
for r, fam in rerouted:
    print("  ", fam, {k: r.get(k) for k in ("family", "est", "T", "R", "folds", "B", "n")})
print(f"rev 9 rows {len(old)}, replaced or dropped {dropped}, candidate rows {len(added)}, rev 9 target rows dropped (no candidate row) {len(kept_rev9)}:")
for r in kept_rev9:
    print("  ", {k: r.get(k) for k in ("family", "est", "T", "R", "folds", "B", "density", "n", "peak")})

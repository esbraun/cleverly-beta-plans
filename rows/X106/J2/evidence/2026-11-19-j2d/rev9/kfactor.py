"""Rev 10: over-prediction at j > 1. For each worker row, MARGIN (m + min(j, F) w) draw over (parent traced +
the sum of worker RSS peaks) with draw = the one-worker traced peak, then times the family's largest fitted
draw / peak. Bootstrap rows: MARGIN (1 + min(j, B) (1 + panel/draw)) with panel from the grid twin counts
(approximated by the panel of the same case at 100k when no twin: printed as such).  Usage: kfactor.py"""
import json, re
from pathlib import Path
HERE = Path(__file__).parent
MARGIN = 1.35
out = open(HERE / "packet10.out").read()
w = json.loads(re.search(r"worker share w by family \(max over F\): (\{.*\})", out).group(1).replace("'", '"'))
m = json.loads(re.search(r"parent multiple m by family \(max over F, at least 1\): (\{.*\})", out).group(1).replace("'", '"'))
fit = open(HERE / "fit.out").read().split("checked cells")[0]
slack = {}
for line in fit.splitlines()[1:]:
    p = line.split()
    if len(p) == 6:
        slack[p[0]] = max(slack.get(p[0], 0), float(p[5]) / MARGIN)
FAMILY = {"ltmle_eos": "ltmle", "ltmle_surv": "ltmle", "sdr": "sdr", "ipsi": "ipsi", "mtp": "ltmle_continuous",
          "sdr_mtp": "sdr_continuous", "hz_point": "hazard_one_node", "hz_back": "hazard_backward",
          "hz_path": "hazard_paths", "hz_separable": "hazard_separable"}
worst = 0
for f in ("workers-100k", "workers-f5-100k", "workers-f10-100k"):
    rows = [json.loads(l) for l in open(HERE / f"{f}.jsonl")]
    base = {(r["est"], r["T"], r["folds"], r.get("boot", 0)): r for r in rows if r["n_jobs"] == 1}
    for r in rows:
        if r["n_jobs"] == 1 or r.get("boot"):
            continue
        b = base[(r["est"], r["T"], r["folds"], 0)]["parent_traced"]
        fam = FAMILY[r["est"]]
        pred = MARGIN * (m.get(fam, 1) + min(r["n_jobs"], r["folds"]) * w[fam]) * b
        meas = r["parent_traced"] + r["worker_sum"]
        ratio = pred / meas
        k = ratio * slack[fam]; worst = max(worst, k)
        print(f"{r['est']:12} F{r['folds']:>2} j{r['n_jobs']}  predicted/measured {ratio:.2f}  x family slack {slack[fam]:.2f} = {k:.2f}")
print(f"largest over-prediction with workers (no bootstrap): {worst:.2f}")
print("one worker: largest fitted or checked margined / peak is in fit.out ('over every fitted and checked cell')")

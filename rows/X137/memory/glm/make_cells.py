"""Write cells-refit.json: every GLM density cell of cleverly-tmle's x106_j2d_memory/glm records
(X166-F8 and X142 part H), and the two cells X137 seals. Their two sealed `final` cells stay final."""
import json, sys
D = sys.argv[1] + "/tests/diagnostics/x106_j2d_memory/glm/"
CASE = ("B", "H", "J", "P", "R", "T", "boot", "censor", "default", "density", "est", "folds", "k", "levels", "outcome", "repeats", "sim", "surv")
cells = []
for name in ("allowance", "allowance-h"):
    for line in open(D + name + ".jsonl"):
        r = json.loads(line)
        case = {k: v for k, v in {**r, **r.get("case", {})}.items() if k in CASE}
        cells.append(dict(case, id=r["id"], set="check" if name == "allowance" and r["set"] == "final" else r["set"], file=name, n=r["n"],
                          jobs=r.get("jobs", r.get("n_jobs", 1)), mode=r["mode"], cost=r["seconds"],
                          bytes=r.get("peak") or r.get("rise")))
base = dict(H=1, default="glm", jobs=1, set="final", file="allowance-x137")
cells += [
    dict(base, id="x137-mtp-n10000-T3-R3-F2-P27-B50-traced", est="mtp", n=10000, T=3, R=3, folds=2, P=27, B=50, mode="traced", cost=400, bytes=4e9),
    dict(base, id="x137-sdr_mtp-n8000-T2-R4-F3-P37-B60-rss", est="sdr_mtp", n=8000, T=2, R=4, folds=3, P=37, B=60, mode="rss", cost=400, bytes=4e9),
]
assert len({c["id"] for c in cells}) == len(cells)
json.dump(cells, open("cells-refit.json", "w"), indent=0)
print(len(cells))

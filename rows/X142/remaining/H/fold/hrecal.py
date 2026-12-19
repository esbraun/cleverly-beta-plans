"""X142 part H: the fit input. Part D's recal-input.jsonl with the four continuous families' rows
replaced by this grid's rows of the same cells (same key), each keeping part D's family label, plus
the width and T-pair cells. Final (sealed) and default-library cells stay out.
Usage: hrecal.py RECAL_INPUT.jsonl OUT_DIR OUT.jsonl"""
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fit_families
TARGET = {"ltmle_continuous", "sdr_continuous", "ltmle_continuous_index", "sdr_continuous_index"}
KEYS = ["B", "H", "J", "P", "R", "T", "boot", "censor", "default", "density", "est", "folds", "k", "levels",
        "n_jobs", "outcome", "repeats", "surv", "n"]
DEFAULTS = dict(J=1, P=2, censor=False, repeats=1, boot=0, n_jobs=1, B=None, k=0, levels=2, surv=False,
                default=False, outcome="glm", density="binned")
FINAL = {"a-lib-mtp-w60-B93-n2000-rss", "a-lib-sdr_mtp-w100-B40-n500-traced", "a-glm-sdr_mtp-w60-B40-n5000-traced",
         "a-glm-mtp-w60-B40-n5000-rss", "x-sdr_mtp-binned-w100-B93-n5000", "x-mtp-index-w100-B40-R4"}
def key(r):
    r = {**DEFAULTS, **{k: v for k, v in r.items() if v is not None}}
    return tuple(str(r.get(k)) for k in KEYS)
old = [json.loads(l) for l in open(sys.argv[1])]
h = {}
for p in sorted(glob.glob(os.path.join(sys.argv[2], "*.jsonl"))):
    cid = os.path.basename(p)[:-6]
    rows = [json.loads(l) for l in open(p) if l.strip()]
    ok = [r for r in rows if r.get("status") == "ok" and r.get("counts")]
    if ok:
        h[cid] = dict(ok[-1], id=cid)
rerun = {key(r): r for cid, r in h.items() if cid.startswith("r-")}
keep, replaced, missing = [], 0, []
used = set()
for r in old:
    if r.get("status") == "ok" and r.get("counts") and fit_families.family(r) in TARGET:
        new = rerun.get(key(r))
        if new is None:
            missing.append(r); continue
        used.add(key(r)); replaced += 1
        keep.append(dict(new, family=r["family"], x106_peak=r["peak"]))
        continue
    keep.append(r)
added = [dict(r) for cid, r in sorted(h.items()) if cid[0] in "wtx" and cid not in FINAL]
unused = [r["id"] for k, r in rerun.items() if k not in used and fit_families.family(r) in TARGET
          and r["family"] not in ("band", "gap", "bins_check", "dens_check")]
with open(sys.argv[3], "w") as fh:
    for r in keep + added:
        fh.write(json.dumps(r) + "\n")
print(f"part D rows {len(old)}; four-family rows replaced {replaced}; without a part H row (kept out) {len(missing)}; "
      f"width/T-pair/off-shape rows added {len(added)}; part H rerun rows of the four families not in part D's input: {len(unused)}")
for r in missing:
    print("  no part H row:", {k: r.get(k) for k in ("family", "est", "T", "R", "folds", "B", "density", "n")})
for i in unused:
    print("  unused:", i, h[i]["family"])

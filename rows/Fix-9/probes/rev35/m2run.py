"""M2 measurement: oracle-hazard density fits, shipped grid against the candidate (outer stretch
thinner than TAIL_ROWS needs a gap of THIN x the local span), on the same draws. One JSON line per
draw and variant, appended (checkpointed: a rerun skips finished draws).
usage: m2run.py LAW N STREAM START STOP THIN"""
import json, os, sys
import numpy as np
import m2patch
import cleverly.learners.density as dm
from tests import mtp_density_tails_law as law
from tests.studies import mtp_density_tails_fits as fits
from tests.studies import canonical_mtp_density_tails as study
from tests.studies.evidence.seeds import stream_seed

L, n, stream, start, stop, thin = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), float(sys.argv[6])
m2patch.THIN = thin
shipped = dm._refine
out = f"m2_{L}_{n}_{stream}_{start}_{stop}.jsonl"
done = set()
if os.path.exists(out):
    for line in open(out):
        r = json.loads(line); done.add((r["draw"], r["variant"]))
for d in range(start, stop):
    seed = stream_seed(study.STUDY, "review_gappos", "G", 20000, d) if stream == "review_gappos" else stream_seed(study.STUDY, stream, L, n, d)
    f = law.draw(L, n, seed)
    w1, w2, a, y = law.columns(f)
    for variant, refine in (("shipped", shipped), (f"thin{thin:g}", m2patch._refine)):
        if (d, variant) in done:
            continue
        dm._refine = refine
        try:
            e = dm.bin_edges(a, dm.default_density_bins(a.size))
            top, bottom = int(np.sum(a >= e[-2])), int(np.sum(a < e[1]))
            fit = fits.fit_density(L, f)
            gap = fits.ic_gap(L, f, fit)
            i = int(np.argmax(a))
            rr = float(fit.ratio[i] / law.r0(L, a[i:i+1], w1[i:i+1], w2[i:i+1])[0])
            rec = {"draw": d, "variant": variant, "gap": round(gap, 6), "bins": int(e.size - 1),
                   "top_rows": top, "bottom_rows": bottom, "max_ratio_rel": round(rr, 4)}
        finally:
            dm._refine = shipped
        with open(out, "a") as fh:
            fh.write(json.dumps(rec) + "\n")

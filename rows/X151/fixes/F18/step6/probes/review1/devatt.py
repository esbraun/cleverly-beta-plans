"""Design review 1 of F18 step 6: ATT rule 1' bands and rule 3' (a) shares on dev and held,
at the shipped key, the held_inputs.py way."""
import json, math, pickle, sys
import numpy as np
SP = "/tmp/claude-0/-home-user/76f3f2f1-6110-5911-af2d-25adcda02568/scratchpad"
sys.path.insert(0, f"{SP}/wt-diag/rows/X151/fixes/F5/v0212")
import d2_select as d
KEY = d.ckey(("none", "weighted", 0.0))
F, F_ATT, F_IS = 20.0, 24.0, 160.0
s = d.d1._study()
out = {}
for sub in ("dev", "held"):
    data = pickle.load(open(f"{SP}/diag5c/sw_{sub}.pkl", "rb"))
    def z_of(name, est):
        recs = d._candidate_records(d._records_of(data[name], "k20", est), KEY, {})
        fl = d.floor_of(d._cross_fit(name), est, F, F_ATT, F_IS)
        return d.arrays(recs, float(d._sas_truth(name)[est]), fl), fl
    r1 = {}
    for cell in s.ATT_POOL:
        z, fl = z_of(f"S:{cell}", "att")
        sup, cov, c = s.supported(z), s.covers(z), z["c_lab"]
        b = {}
        for band, lo, hi in s.ATT_RULE1_BANDS:
            with np.errstate(invalid="ignore"):
                m = sup & (c >= lo * fl) & (c < hi * fl)
            b[band] = {"n": int(m.sum()), "x": int((m & cov).sum())}
        r1[cell] = {"N": int(len(c)), "bands": b}
    sh = {}
    for cell in s.RULE3_CELLS:
        sh[cell] = {}
        for est in s.ATT4:
            z, fl = z_of(f"S:{cell}", est)
            sh[cell][est] = {"N": int(len(z["psi"])), "x": int(np.sum(np.nan_to_num(z["c_lab"], nan=-1) >= fl))}
    out[sub] = {"att_rule1": r1, "shares": sh}
json.dump(out, open(f"{SP}/rev6/devatt.json", "w"), indent=1)
for sub in out:
    print(sub)
    for c, v in out[sub]["att_rule1"].items():
        print(" ", c, v["N"], {k: (b["x"], b["n"]) for k, b in v["bands"].items()})
    print(" ", {c: v["att"] for c, v in out[sub]["shares"].items()})

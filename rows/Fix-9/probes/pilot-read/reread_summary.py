"""Summarise reread/*.jsonl: per label, seeds and rule, the ratio error, IC gap and coverage;
and the scale-at-2 SE readings."""
import sys, glob, json, math
sys.path.insert(0, "/home/user/cleverly-tmle")
import numpy as np, pandas as pd
D = "/home/user/cleverly-beta-plans/rows/Fix-9/probes/pilot-read/reread"
rows = [json.loads(l) for f in glob.glob(f"{D}/c*.jsonl") for l in open(f)]
r = pd.DataFrame(rows)
pil = pd.read_csv("/home/user/cleverly-tmle/tests/canonical/mtp_density_tails/pilot.csv.gz")
if len(r):
    g = r.groupby(["label", "seeds", "rule"])
    out = g.agg(n=("r", "size"), ratio_err_med=("ratio_error", "median"), ratio_err_mean=("ratio_error", "mean"),
                ic_gap_med=("ic_gap", "median"), ic_gap_max=("ic_gap", "max"), coverage=("covered", "mean"))
    print(out.round(4).to_string())
    # paired per-draw: how often support beats current
    for (label, seeds), s in r.groupby(["label", "seeds"]):
        p = s.pivot_table(index="r", columns="rule", values="ratio_error").dropna()
        if {"support", "current"} <= set(p.columns) and len(p):
            q = s.pivot_table(index="r", columns="rule", values="ic_gap").dropna()
            print(f"{label} {seeds}: paired n={len(p)}; ratio error support/current median ratio {np.median(p.support/p.current):.3f}; "
                  f"support worse by >10% on {int((p.support > 1.1*p.current).sum())}, better by >10% on {int((p.support < p.current/1.1).sum())}; "
                  f"IC gap median {q.support.median():.4f} vs {q.current.median():.4f}")
print("\n== pilot recorded (current rule) readings")
for lab in ("classifier_G_n2000", "classifier_C_n2000", "classifier_S_n2000", "classifier_T_n2000", "classifier_Gcap_n2000", "classifier_Bp2_n2000"):
    s = pil[pil.label == lab].groupby("reading").ratio_error.median()
    print(lab, s.round(4).to_dict())
for lab in ("calibration_classifier_G", "calibration_classifier_T"):
    s = pil[pil.label == lab]
    print(lab, "all 400: cov", round(s.covered.mean(), 4), "ratio err med", round(s.ratio_error.median(), 4),
          "| first 100: cov", round(s[s.replicate < 100].covered.mean(), 4), "ratio err med", round(s[s.replicate < 100].ratio_error.median(), 4))
sc = [json.loads(l) for f in glob.glob(f"{D}/scale_*.jsonl") for l in open(f)]
if sc:
    s = pd.DataFrame(sc)
    print("\n== longitudinal arms, fresh seeds")
    def summ(x):
        e, se, t = x.estimate.to_numpy(), x.se.to_numpy(), x.truth.iloc[0]
        return pd.Series({"R": len(x), "bias/SD": (e.mean() - t) / e.std(ddof=1), "SEratio": se.mean() / e.std(ddof=1),
                          "SEratio_se": 1 / math.sqrt(2 * (len(x) - 1)), "cov": x.covered.mean(), "zsd": ((e - t) / se).std(ddof=1)})
    print(s.groupby(["arm", "estimand"]).apply(summ).round(3).to_string())
    common = set.intersection(*[set(s[s.arm == a].r) for a in s.arm.unique()])
    if len(s.arm.unique()) > 1 and common:
        print(f"\n== on the {len(common)} draws every arm has")
        print(s[s.r.isin(common)].groupby(["arm", "estimand"]).apply(summ).round(3).to_string())

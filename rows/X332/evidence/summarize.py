"""Every pilot's draws to one table: python summarize.py DIR > summary.csv. DIR holds the pilots' outputs.
need     (mean squared error of the estimate less the mean reported variance) over the latter
added    the mean of the added term over the mean reported variance
covers_true_sd  coverage with the true root mean squared error as SE, over draws with SE above 0
`added_clipped` is after the clip. `se_ratio_study` is the harness's form: the mean corrected SE over the SD of the error, SEs of 0 kept.
Draws with SE 0 count as covered when the true contrast is 0 to 1e-9. `exact` is their share that is."""
import glob, os, sys
import numpy as np, pandas as pd
rows = []
def line(src, d, nm, e, v, c, how):
    z = v < 1e-14; k = ~z; w = v + c.clip(lower=0); cov = lambda x: np.where(z, e.abs() < 1e-9, e**2 < 3.8415 * x).mean()
    m = v[k].mean() if k.any() else np.nan; a = d.iloc[0]
    rows.append(dict(source=src, law=a.law, learner=a.learner, folds=a.folds, n=a.n, p=a.p, target=nm, method=how, draws=len(d), se0=z.mean(), exact=np.mean(e[z].abs() < 1e-9) if z.any() else np.nan,
        need=(e[k]**2).mean() / m - 1, added=c[k].mean() / m, added_clipped=c[k].clip(lower=0).mean() / m, added_sd=c[k].std() / m, se_ratio_study=np.where(z, 0, np.sqrt(w)).mean() / e.std(), covers_today=cov(v), covers=cov(w), covers_true_sd=np.mean(e[k]**2 < 3.8415 * (e[k]**2).mean()), length=np.sqrt(w[k] / v[k]).mean(),
        se_ratio_today=np.sqrt(m / (e[k]**2).mean()), se_ratio=np.sqrt(w[k].mean() / (e[k]**2).mean())))
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.csv"))):
    d = pd.read_csv(f); s = os.path.basename(f)[:-4]
    if "value_two_raw" in d:
        for nm in ("value", "none", "all"):
            line(s, d, nm, d[nm + "_err"], d[nm + "_var"], d[nm + "_two_raw"], "two folds out"); line(s, d, nm, d[nm + "_err"], d[nm + "_var"], d.one_raw, "linear")
    elif "raw" in d:
        for nm in ("value", "none", "all"):
            line(s, d, nm, d[nm + "_err"], d[nm + "_var"], d.raw, "two folds out" if d.learner[0] == "blip" or "exact" in d else "linear")
            if "exact" in d:
                line(s, d, nm, d[nm + "_err"], d[nm + "_var"], d.exact, "two folds out, outcome model too")
                if nm != "value": rows[-2] |= dict(contrast_call=d[nm + "_mover"].mean(), contrast_call_curve_correlation=d[nm + "_mover_curve"].mean())
    elif "two" in d:
        for c, h in (("two", "two folds out"), ("one", "linear")): line(s, d, "value", d.err, d["var"], d[c], h)
    elif "vavg" in d:
        d["law"] = {"r1": "exceptional", "r2": "weak_blip"}[s]; d["learner"], d["folds"], d["n"], d["p"] = "main, 5 splits", 10, 2000, 2
        line(s, d, "value", d.err, d.vavg, d.C, "linear, mean over splits")
pd.DataFrame(rows).round(4).to_csv(sys.stdout, index=False)

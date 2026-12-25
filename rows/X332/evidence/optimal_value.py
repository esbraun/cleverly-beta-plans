"""The optimal value's interval with X331's allowance, without and with X332's added variance.
python optimal_value.py DIR > optimal_value.csv, DIR with the outputs of shipped_pilot.py, named s_*. `labelled`: X331 rev 4's screen."""
import glob, os, sys
import numpy as np, pandas as pd
rows = []
for f in sorted(glob.glob(os.path.join(sys.argv[1], "s_*.csv"))):
    d = pd.read_csv(f); a = d.iloc[0]; e = d.value_err - d.regret; v = d.value_var; w = v + d.raw.clip(lower=0); r = d.reg
    if a.learner != "main": continue
    lab = (d.U <= .35) & (r / np.sqrt(v) <= .8)
    out = dict(source=os.path.basename(f)[:-4], law=a.law, folds=a.folds, n=a.n, p=a.p, draws=len(d), labelled=lab.mean())
    for tag, m in (("", lab | True), ("_labelled", lab)):
        c = lambda s, x: (((e < 1.96 * np.sqrt(s)) & (e > -1.96 * np.sqrt(s) - x))[m]).mean() if m.sum() > 200 else np.nan
        out |= {"today" + tag: c(v, 0), "x331" + tag: c(v, r), "x331_x332" + tag: c(w, r)}
    rows.append(out)
pd.DataFrame(rows).round(4).to_csv(sys.stdout, index=False)

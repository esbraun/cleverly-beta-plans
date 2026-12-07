"""C5: labels of continuous-dose MSM fits (unstratified and stratified, identity and logit) and their support records."""
import warnings, sys, os, json, glob, tempfile, numpy as np, pandas as pd
warnings.simplefilter("ignore")
rec = tempfile.mkdtemp(); os.environ["CLEVERLY_SUPPORT_RECORD"] = rec
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies.stratified_alternating_law import l2_sample, GRID
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly
from cleverly.msm import MSM
f = l2_sample(2000, 3)
f["V"] = f["V"].astype(str)
for link, y, ql in (("identity", "Yc", LinearRegression()), ("logit", "Yd", LogisticRegression(C=1e6, max_iter=5000))):
    for strata in (True, False):
        for cross in (False, True):
            d = cleverly.PointTreatment(outcome=y, treatment="D", adjustment=["W", "V"], strata=["V"] if strata else [], treatment_kind="continuous")
            kw = dict(outcome_learner=ql, treatment_learner=LogisticRegression(C=1e6, max_iter=5000), density_bins=5, cross_fit=cross, random_state=0)
            if cross and y == "Yc": kw["q_bounds"] = (f.Yc.min() - 1, f.Yc.max() + 1)
            try:
                r = cleverly.CausalStudy(f, design=d).estimate(cleverly.MSMProjection(MSM.linear(doses=GRID, link=link)), **kw)
                labs = {k: r[k].support.label for k in r}
                ex = next(iter(r)); print(f"{link:8s} strata={strata!s:5s} cross_fit={cross!s:5s}: ", sorted(set(labs.values())), "|", r[ex].support.reason[:160], "| evidence", r[ex].support.evidence)
            except Exception as x:
                print(link, strata, cross, type(x).__name__, str(x)[:200])
rows = [json.loads(l) for p in glob.glob(rec + "/*.jsonl") for l in open(p)]
print({(x.get("record"), x.get("row")) for x in rows if x.get("record") in ("classification", "fit_outcome")})

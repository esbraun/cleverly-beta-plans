"""X168 probe 11: Monte Carlo smoke (C2 alarm rule): 200 replicates at n = 1000 and 2000,
logistic/linear nuisances, default cross-fitting, iterated-mean and hazard one-step, one and two causes.
Alarm: coverage < 0.90 at nominal 0.95, or |bias| > 4 MC SE and > 0.1 outcome SD. Usage: p11_smoke.py CONFIG N REPS OUT"""
import sys, json, warnings, time
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, RegimeContrast, TimeToEvent
from cleverly.datasets import make_point_survival
warnings.simplefilter("ignore")
config, n, reps, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
LR = LogisticRegression(max_iter=1000)
causes = 2 if "competing" in config else 1
with open(out, "a") as fh:
    for rep in range(reps):
        frame, truth = make_point_survival(n=n, seed=10_000 + rep, n_times=4, causes=causes)
        labels = {1: "relapse", 2: "death"} if causes == 2 else None
        design = TimeToEvent(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4), causes=labels)
        kw = dict(treatment_learner=LR, censoring_learner=LR, random_state=rep)
        if config.startswith("drtmle"):
            from cleverly.methods import DRTMLEMethod
            kw.update(outcome_learner=LR, method=DRTMLEMethod())
        elif config.startswith("hazard"):
            kw.update(outcome_learner=LR, survival_model="hazard", targeting="one_step")
        else:
            kw.update(outcome_learner=LinearRegression(), pseudo_learner=LinearRegression())
        t0 = time.time()
        r = CausalStudy(frame, design=design).estimate(RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0", horizons=(2, 4)), **kw)
        row = {"rep": rep, "sec": time.time() - t0}
        for k, e in r.estimates.items():
            row[k] = [e.psi, e.ci[0], e.ci[1], truth[k], e.support.label]
        fh.write(json.dumps(row) + "\n"); fh.flush()

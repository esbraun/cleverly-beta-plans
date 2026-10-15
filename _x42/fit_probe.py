"""Fit the four estimators on the packaged generator (X42a)."""
import sys, time, warnings
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, LongPanel, RegimeContrast
from cleverly.longitudinal import DynamicRegimen, each_node
from cleverly.learners import GLM
from cleverly.datasets import make_sequential_offers, offers_truth, win_back, win_back_then_ship

n = int(sys.argv[1]); seeds = [int(s) for s in sys.argv[2].split(",")]; methods = sys.argv[3].split(",")
tr = offers_truth()
design = LongPanel(unit="customer", time="week", treatment="offer", baseline=["tenure"], time_varying=["engaged"],
                   censoring="consent", outcome="full_price",
                   treatment_probabilities={"none": "p_none", "discount": "p_discount", "shipping": "p_shipping"})
def rule(f): return DynamicRegimen(f.__name__, each_node(lambda h, t: f(h[f"engaged@{t}"]), 3), rule_kind="known")
plans = {"none": ("none",)*3, "discount": ("discount",)*3, "shipping": ("shipping",)*3,
         "win_back": rule(win_back), "win_back_ship": rule(win_back_then_ship)}
target = RegimeContrast(plans, reference="none")
for seed in seeds:
    panel, _ = make_sequential_offers(n, seed=seed)
    study = CausalStudy(panel, design=design)
    for m in methods:
        t0 = time.time()
        kw = {}
        if m in ("tmle", "sdr"):
            kw.update(outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(),
                      censoring_learner=LogisticRegression(max_iter=1000), n_folds=2, random_state=0)
        elif m == "gcomp":
            kw.update(outcome_learner=GLM(), pseudo_learner=GLM())
        else:
            kw.update(censoring_learner=GLM())
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = study.estimate(target, method=m, **kw)
        dt = time.time() - t0
        line = []
        for k in ("discount", "shipping", "win_back", "win_back_ship"):
            e = r.estimates[f"ate_regimen[{k} vs none]"]
            line.append(f"{k}: {e.psi:+.3f} ({e.std_error:.3f}) [{tr[f'ate_regimen[{k} vs none]']:+.3f}]")
        pc = r.contrast(lambda x: x[0] - x[1], ["ate_regimen[win_back vs none]", "ate_regimen[discount vs none]"])
        print(f"seed {seed} {m:5s} {dt:4.1f}s | " + " | ".join(line) + f" | wb-disc {pc.psi:+.3f} ({pc.std_error:.3f}) [{tr['ey_regimen[win_back]']-tr['ey_regimen[discount]']:+.3f}]", flush=True)

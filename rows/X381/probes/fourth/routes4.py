"""Routes that routes3.py leaves out, all rows of both scores: units 1e-12 to 1e12 on the
difference scale for a pair, and on both scales for one binary score."""
import warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, ConditionalContrast, PointTreatment, effect_curves as ec
from cleverly.bases import Modifiers
from tests.unit.test_score_silent_cells import frame, pattern
shipped = ec.score_assessment
def capture(d, scale, treatment, reference, design, **kw):
    held = []
    ec.score_assessment = lambda *a, **k: held.append((a, k)) or shipped(*a, **k)
    lin = d.Y.nunique() > 2
    try:
        c = CausalStudy(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W", "S"), **design)).identify(
            ConditionalContrast(Modifiers(["S"]), treatment=treatment, reference=reference))
        c.assess_score("S", computed_from=["S"], score_kind="external", scale=scale, random_state=0, cross_fit=False,
            **({"compare": "Z", "compare_computed_from": ["W"]} if "Z" in d else {}),
            outcome_learner=LinearRegression() if lin else LogisticRegression(),
            **({} if "treatment_probabilities" in design else {"treatment_learner": LogisticRegression()}), **kw)
    finally: ec.score_assessment = shipped
    return held[0]
n = 1500; b = pattern(n, 0., 1.); rng = np.random.default_rng(3)
d = frame(b, seed=3); w = d.W.to_numpy(); pair = dict(S=.15 + .25 * w, Z=.08 + .22 * w**2)
three = d.assign(A=rng.integers(0, 3, n)); steep = d.copy()
p1 = 1 / (1 + np.exp(-3 * w)); steep["A"] = rng.binomial(1, p1)
known = steep.assign(p0=1 - p1, p1=p1)
cost = frame(b, seed=3, binary=False); lo, hi = cost.Y.min() - 1, cost.Y.max() + 1
rare = (np.arange(n) % 75 == 0).astype(float)
C = {"arms 2 and 1 of three": (three, 2, 1, {}, {}), "known mechanism": (known, 1, 0, dict(treatment_probabilities={0: "p0", 1: "p1"}), {}),
     "clipped mechanism": (steep, 1, 0, {}, dict(g_bounds=(.2, .8))), "continuous": (cost, 1, 0, {}, {}), "continuous, bounds": (cost, 1, 0, {}, dict(q_bounds=(min(lo, 0), hi)))}
for name, (data, t, r, design, kw) in {**C, "few rows in compare only": (d, 1, 0, {}, {})}.items():
    for scale, form in (("difference", "pair"), ("log_ratio", "binary")):
        x = data if form == "binary" else data.assign(**(pair if "few" not in name else dict(S=pair["S"], Z=rare)))
        try: (f, D, sc), k = capture(x, scale, t, r, design, **kw)
        except Exception as e: print(f"{name:26s}{scale:11s} stops at unit 1: {str(e)[:90]}"); continue
        def rows(u, base=False):
            a = shipped(f, D, {c: np.asarray(v, float) * (u if c == "S" else 1 / u) for c, v in sc.items()}, **k)
            out, tag = [], []
            for c, l, e in a.rows():
                m = u if c == "S" else 1 / u
                if l.startswith("risk"): tag.append((l,) if u != 1 else (l,)); continue
                m = 1. if "intercept" in l else m
                out.append((e.psi * m, e.plugin_std_error * m)); tag.append((c, l, e.inference, e.support.label, None if e.deciding_df is None else round(e.deciding_df, 5)))
            return np.array(out), tag, (a.status, a.compared.status if a.compared is not None else None), a.span["rank"]
        b0 = rows(1.); worst = 0; diff = []
        for u in (1e-12, 1e-8, 1e-4, 1e4, 1e8, 1e12):
            b1 = rows(u); worst = max(worst, np.max(abs(b1[0] - b0[0]) / b0[0][:, 1:]))
            if b1[1:] != b0[1:]: diff.append((u, [q for q in zip(b0[1], b1[1]) if q[0] != q[1]], b0[2:], b1[2:]))
        print(f"{name:26s}{scale:11s}{form:7s} statuses at unit 1 {b0[2]} rank {b0[3]:.0f} | calibration rows: largest move {worst:.0e} SE | labels or ranks that differ {diff}")

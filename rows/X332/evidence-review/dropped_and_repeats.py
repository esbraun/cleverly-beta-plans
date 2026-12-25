"""B4: a dropped difference plus its comparator, from real fits. M1: repeats of the stacked report."""
from small_fits import *
def pr(tag, e):
    f = getattr(e, "folds", None)
    print("  ", tag, f"{e.psi:.5f} SE {e.std_error:.5f} [{e.ci[0]:.5f}, {e.ci[1]:.5f}] p={e.pvalue:.4g}", "" if f is None else f"C={f.covariance:.3e} dropped={f.dropped}")
def law(n, s, eff=.45):
    r = np.random.default_rng(s); w1 = r.uniform(-1, 1, n); w2 = r.binomial(1, .5, n).astype(float); a = r.binomial(1, .5, n).astype(float)
    return pd.DataFrame(dict(W1=w1, W2=w2, A=a, Y=r.binomial(1, expit(-.2 + .5*w1 + eff*a)).astype(float)))
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
L = lambda: make_pipeline(PolynomialFeatures(2, interaction_only=True, include_bias=False), LogisticRegression())
KN = [Static(1., name="all"), Static(0., name="none")]; V, D, K = "ey_learned_rule[learned rule]", "ate_learned_rule[learned rule vs all]", "ey_known_regime[all]"
def b4():
    seen = pos = 0
    for lrn, nm in ((L, "interactions"), (LogisticRegression, "main terms")):
        for eff in (.45, .3):
            hit = c = 0
            for s in range(60):
                r = run(law(400, s, eff), "plug", 5, outcome_learner=lrn(), interventions=KN)
                f = getattr(r[D], "folds", None)
                if f is None: continue
                if f.dropped:
                    hit += 1
                    if f.covariance > 1e-9:
                        c += 1
                        if c == 1:
                            t = r.contrast(lambda p: p[0] + p[1], [D, K]); pr("D", r[D]); pr("K", r[K]); pr("L", r[V]); pr("D+K", t)
                            S = __import__("cleverly.inference.results", fromlist=["x"]).estimate_covariance(r.estimates, [D, K])
                            if S is not None: print("   matrix SE of D+K", float(np.sqrt(np.asarray(S).sum())))
            print(nm, eff, "copied in", hit, "of 60, with a positive covariance", c, flush=True)
def m1():
    from collections import defaultdict
    out = []
    for s in range(40):
        r = run(law(200, s, .3), "plug", 5, outcome_learner=L(), interventions=KN, cv_evaluation=False, repeats=3)
        for cmp in ("all", "none"):
            d = r[f"ate_learned_rule[learned rule vs {cmp}]"]; t = r.contrast(lambda p: p[0] - p[1], [V, f"ey_known_regime[{cmp}]"])
            comp = d.components
            if s < 2: pr("direct " + cmp, d); pr("contrast", t); print("    stored means", None if comp is None else [round(x.psi, 5) for x in comp], "reported", round(r[V].psi, 5), round(r[f"ey_known_regime[{cmp}]"].psi, 5), d.interval_method if hasattr(d, "interval_method") else "")
            w = lambda e: e.ci[1] - e.ci[0]
            out.append((abs(d.std_error - t.std_error), w(d) / w(t), abs(d.ci[0] - t.ci[0]) / w(t), abs(d.pvalue - t.pvalue), (d.ci[0] > 0 or d.ci[1] < 0) != (t.ci[0] > 0 or t.ci[1] < 0)))
    a = np.array(out, float); print("SE diff max", a[:, 0].max(), "length ratio", a[:, 1].min(), np.median(a[:, 1]), a[:, 1].max(), "end shift/length max", a[:, 2].max(), "p diff max", a[:, 3].max(), "sign verdict differs", a[:, 4].sum(), "of", len(a))
if __name__ == "__main__":
    if "b4" in sys.argv: b4()
    if "m1" in sys.argv: m1()

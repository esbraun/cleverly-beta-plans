"""Which verdict rows license a fit their cells did not run: weights, and other targets under a measured name.

Run from a cleverly-tmle checkout: python borrow.py <case>. It asks the registry directly, through
fit_configuration and resolve, except for the cases marked refit, which run the shipped call.
"""
import sys, warnings
sys.path.insert(0, "/home/user/cleverly-tmle"); warnings.simplefilter("ignore")
from dataclasses import replace
import numpy as np
from cleverly.validation import refute
from cleverly.validation._interpretation import fit_configuration, resolve
case = sys.argv[1]
def wt(n): return np.random.default_rng(1).uniform(.2, 3, n)
def say(tag, r): print(f"{tag:34s} licensed={r.licensed} rung={r.rung}", "" if r.licensed else r.sentence.split("This fit differs on")[-1])
if case == "point":
    import tests.studies.refuter_calibration_point as P
    import inspect
    for name in ("T1", "T2", "C1", "D1", "D2"):
        cell = P.CELLS[name]
        from tests.studies import refuter_calibration_point_properties as Q
        f = Q._draw(name, 0); f["w"] = wt(len(f))
        for w in (False, True):
            est = P.estimator(cell, seed=3)
            old = type(est).fit
            def fit(self, frame, _o=old, **k): return _o(self, frame, **{**k, **({"weights": "w"} if w else {})})
            type(est).fit = fit
            try: r = P.fit_cell(name, f, 3)
            except Exception as x: print(name, w, type(x).__name__, str(x)[:200]); continue
            finally: type(est).fit = old
            c = fit_configuration(r, "ate")
            say(f"{name} placebo weighted={c.weighted}", resolve("placebo", "t", replace(c, replicates=20, placebo_draw="permute")))
            if name in ("T1", "T2", "D1"):
                say(f"{name} negative control weighted={c.weighted}", resolve("negative_control_outcome", "z", replace(c, replicates=1)))
if case == "band":
    import tests.studies.refuter_calibration_band as B
    from cleverly.interventions import ModifiedPolicy, Support
    from cleverly.longitudinal import DynamicRegimen
    def go(tag, cell, f, est, **k):
        base = dict(outcome="Y", treatment="A", covariates=["W1", "W2"], treatment_support=Support(B.point_lower, B.point_upper)) if cell == "PJ1" else dict(continuous_treatment=B.PANEL_SUPPORTS, **B.PANEL_COLUMNS)
        r = est.fit(f, **base, **k); r = r.single() if hasattr(r, "single") else r
        c = replace(fit_configuration(r, B.CELLS[cell].estimand), replicates=20, placebo_draw=B.CELLS[cell].placebo_draw)
        print("   regimens", c.regimens, "kind", c.estimand_kind); say(f"{cell} {tag}", resolve("placebo", "t", c)); return r
    def refit(tag, r, cell):
        t = refute(r, estimand=B.CELLS[cell].estimand, tests=("placebo",), n_replicates=20, random_state=11)["placebo"]
        print("   refute():", tag, t.rung, t.passed)
    p = B.draw_point(2400, 5); p["w"] = wt(len(p)); l = B.draw_panel(2500, 5); l["w"] = wt(len(l))
    go("measured", "PJ1", p, B.estimator(B.CELLS["PJ1"], 3))
    refit("PJ1 weighted", go("weighted", "PJ1", p, B.estimator(B.CELLS["PJ1"], 3), weights="w"), "PJ1")
    e = B.estimator(B.CELLS["PJ1"], 3); e.policies = (B.NATURAL, ModifiedPolicy("up", pieces=B._shift_pieces(1.5, B.point_upper), policy_kind="known"))
    refit("PJ1 other shift named up", go("+1.5 named up", "PJ1", p, e), "PJ1")
    go("measured", "LJ1", l, B.estimator(B.CELLS["LJ1"], 3))
    refit("LJ1 weighted", go("weighted", "LJ1", l, B.estimator(B.CELLS["LJ1"], 3), weights="w"), "LJ1")
    from cleverly.longitudinal import LTMLE
    from cleverly.learners import GLM
    def lt(plans): return LTMLE(plans, reference="natural", ratio="classifier", outcome_learner=GLM(), pseudo_learner=GLM(), treatment_learner=B.QuadraticLogistic("panel"), n_folds=5, simultaneous=False, random_state=3)
    big = tuple(ModifiedPolicy(f"u{t}", pieces=B._shift_pieces(1.0, lambda h, t=t: B.panel_upper(h, t)), policy_kind="known") for t in (1, 2, 3))
    refit("LJ1 +1.0", go("+1.0 at each node", "LJ1", l, lt({"natural": B.REGIMENS["natural"], "up": DynamicRegimen("up", big)})), "LJ1")
    go("+0.25 at node 1 only", "LJ1", l, lt({"natural": B.REGIMENS["natural"], "up": DynamicRegimen("up", (B.REGIMENS["up"].plan[0], B.NATURAL, B.NATURAL))}))
if case == "ovb":
    import tests.studies.ovb_limit_coverage as O, tests.studies.evalue_limit_coverage as E
    from cleverly.interventions import Shift, Static, Stochastic
    from cleverly.msm import MSM
    for cell, spec in O.CELLS.items():
        f, _ = O.draw_from_seed(cell, 2600, 5); f["w"] = wt(len(f))
        for tag, k in (("measured", {}), ("weighted", {"weights": "w"})):
            r = O.fit(cell, f, **k)
            for label in spec.parameters:
                x, name = O.parameter_result(cell, r, label)
                say(f"{cell} {name} {tag}", resolve("ovb_limit", spec.rule, replace(fit_configuration(x, name), strength=spec.strength)))
    f, _ = O.draw_from_seed("O3", 2600, 5); com = dict(outcome="Y", treatment="A", covariates=["W1", "W2"])
    r = O._estimator(interventions=[Static(0, name="always"), Stochastic(lambda w: np.tile([.9, .1], (len(w), 1)), name="coin", density_kind="known")]).fit(f, **com).single()
    for name in ("ey_regime[coin]", "ate_regime[coin vs always]"): say(f"O3 {name} other coin", resolve("ovb_limit", "regime", fit_configuration(r, name)))
    r = O._estimator(msm=MSM.linear(modifiers=("W1", "W2"))).fit(f, **com).single()
    say("O4 msm[W2] with W1 in the model", resolve("ovb_limit", "msm", fit_configuration(r, "msm[W2]")))
    f, _ = O.draw_from_seed("O5", 2600, 5); L = O.shift_law
    r = O._estimator(policies=[Shift(0., cap=L.CAP, name="natural course"), Shift(2 * L.DELTA, cap=L.CAP, name="+1")], density_bins=len(L.DOSES)).fit(f, dose_atoms=L.DOSES, **com).single()
    say("O5 +2 named +1", resolve("ovb_limit", "shift", fit_configuration(r, "ey_policy[+1]")))
    print(E.SCENARIOS)
    src = E.fit
    import inspect; print(inspect.getsource(src))

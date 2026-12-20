"""B6. Both modified-policy routes and a two-bandwidth curve on the same data."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.interventions import Shift
from cleverly.dose_response import DoseResponse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from journey_common import attempt, check, cl, compare, emit, loaded, run

SEED, N = 48006, 1800
rng = np.random.default_rng(SEED)
x, a = rng.uniform(-1., 1., N), rng.uniform(0., 5., N)
frame = pd.DataFrame(dict(x=x, a=a, y=rng.binomial(1, .15+.12*a+.08*x)),
                     index=rng.permutation(N)+15)
opts = dict(outcome_learner=LogisticRegression(max_iter=500),
            treatment_learner=LogisticRegression(max_iter=500),
            n_folds=3, n_jobs=1, random_state=SEED)


def identify(target):
    design = cl.PointTreatment(outcome="y", treatment="a", adjustment=("x",),
                               treatment_kind="continuous")
    return cl.CausalStudy(frame.copy(), design=design).identify(target)


def shift(density):
    q = identify(cl.ModifiedTreatmentPolicyEffect((Shift(0., cap=None, name="unchanged"),
                                                   Shift(.5, cap=4., name="increase"))))
    r = q.estimate(**opts, **({"ratio":"density", "density_bins":10} if density else {}))
    b = loaded(r)
    before, after = r.nuisance.policies, b.nuisance.policies
    check("route", (b.nuisance.density is not None) == density, expect_density=density,
          policy_names=after.names, groups=list(b.fluctuations), rows=b.to_frame().to_dict("records"))
    check("policy labels", r.to_frame().equals(b.to_frame()) and
          after.names == before.names == ("unchanged", "increase") and after.reference == 0.)
    for attr in ("shifted", "moved", "capped", "ratio", "ratio_at"):
        compare(attr, getattr(after, attr), getattr(before, attr), exact=True)
    moved = a <= 3.5
    shifted = np.where(moved, a+.5, a)
    compare("assigned", after.shifted, np.column_stack([a, shifted]))
    compare("cap", after.capped[:, 1], ~moved, exact=True)
    compare("clamp control", after.shifted[:, 1], np.minimum(a+.5, 4.), different=True)
    compare("wrong policy ratio", after.ratio[:, 1], before.ratio[:, 0], different=True)
    compare("wrong assigned dose", after.ratio_at[:, 1, 1], before.ratio_at[:, 0, 1],
            different=True)
    def probabilities():
        def read(parent):
            fl, = parent.fluctuations.values()
            q0 = parent.nuisance.outcome
            return [np.column_stack([stage.arms[k] for k in (0., 1.)])
                    for stage in (q0, fl.targeted)]
        for stage, live, cold in zip(("initial", "targeted"), read(r), read(b), strict=True):
            compare(stage, cold, live, exact=True)
            compare(stage+" wrong policy", cold, live[:, ::-1], different=True)
            check(stage+" probabilities", cold.min() >= 0 and cold.max() <= 1)
            compare(stage+" held rows", cold[~moved, 1], cold[~moved, 0])
            if stage == "targeted":
                e, = b.estimates.values()
                compare("shift difference", e.psi, np.mean(live[:, 1]-live[:, 0]))
    attempt("binary predictions", probabilities)
    if not density:
        return

    orig, d = r.nuisance.density, b.nuisance.density
    for attr in ("edges", "occupied", "bin_probabilities"):
        compare(attr, getattr(d, attr), getattr(orig, attr), exact=True)
    compare("per-row mass", d.bin_probabilities.sum(axis=1), np.ones(N))
    compare("new density query", d.density_at(5.-a), orig.density_at(5.-a))
    compare("wrong density query", d.density_at(5.-a), orig.density_at(a), different=True)
    for j, value in enumerate([a, shifted]):
        denom = orig.density_at(value)
        check("positive density", np.all(denom > 0.), minimum=denom.min())
        # At values just below the cap, both moved and held doses contribute.
        first = np.where(value <= 4., orig.density_at(value-.5)/denom, 0.)
        ratio = first + (value > 3.5)
        compare(f"assigned ratio {j}", after.ratio_at[:, j, 1], ratio)
        compare(f"omit held branch {j}", after.ratio_at[:, j, 1], first, different=True)
        if not j:
            compare("observed ratio", after.ratio[:, 1], ratio)


def curve():
    doses, widths = [1., 2.5, 4.], [.8, 1.2]
    q = identify(cl.DoseResponseCurve(DoseResponse(doses=doses, bandwidths=widths,
                                                    support=(.5, 4.5))))
    r = q.estimate(density_bins=10, **opts)
    b = loaded(r)
    t = b.to_frame()
    check("dose table", r.to_frame().equals(t) and len(t) == 6 and
          b.parameter_keys == r.parameter_keys and b.pair_support == r.pair_support,
          labels=t[["estimand","dose","bandwidth","psi","support","band_lower","band_upper"]]
          .to_dict("records"))
    for h in widths:
        for dose in doses:
            key = f"dose_response[h={h:.10g},a={dose:.10g}]"
            e = b.estimate(h, dose)
            row, = t.loc[(t.bandwidth == h) & (t.dose == dose)].to_dict("records")
            check(key, row["estimand"] == e.name == key and
                  row["support"] == e.support.label and e.to_frame().equals(r[key].to_frame()))
            compare(key+" pair selection", e.psi, row["psi"], exact=True)
            compare(key+" band", [row["band_lower"], row["band_upper"]], r.band.bands[key],
                    exact=True)
            compare(key+" curve", e.influence_curve, r[key].influence_curve, exact=True)
            compare(key+" wrong bandwidth", e.influence_curve,
                    r.estimate(widths[1-widths.index(h)], dose).influence_curve, different=True)
    attempt("undeclared pair", lambda: b.estimate(.81, 2.5), refusal=KeyError, hint="no declared pair")


if __name__ == "__main__":
    run(SEED, N, {"default": lambda: shift(False), "density": lambda: shift(True), "curve": curve})

"""X183 p05: the public symbols no other probe names: standalone truth functions against the
make_* truth, the *_dgp factories against their make_*, constants against the frames and truths,
available() against GENERATORS, and the shipped rule helpers.

Run: OMP_NUM_THREADS=1 python -I p05_surface.py > out/p05_surface.txt  (cleverly-tmle 828bb2c7)
"""
from __future__ import annotations

import numpy as np

import cleverly.datasets as d


def same(a, b):
    if hasattr(a, "equals"):  # heart_failure returns its truth as a DataFrame
        return a.equals(b)
    ka = {k for k in a if not k.startswith("sample_")}
    kb = {k for k in b if not k.startswith("sample_")}
    return ka == kb and all(np.isclose(a[k], b[k], rtol=0, atol=1e-12) for k in ka)


print("== standalone truth functions equal the make_* truth ==")
for t, g in [("discharge_practices_truth", "make_discharge_practices"),
             ("home_support_truth", "make_home_support"),
             ("population_impact_truth", "make_population_impact"),
             ("randomized_pilot_truth", "make_randomized_pilot")]:
    print(t, same(getattr(d, t)(), getattr(d, g)(n=200, seed=1)[1]))

print("\n== *_dgp factories reproduce their make_* (frame and truth) ==")
pairs = [("linear_dgp", "make_linear_ate"), ("nonlinear_dgp", "make_nonlinear_ate"),
         ("nonlinear_bounded_dgp", "make_nonlinear_bounded"), ("weak_overlap_dgp", "make_weak_overlap"),
         ("instrument_dgp", "make_instrument"), ("missing_outcome_dgp", "make_missing_outcome"),
         ("missing_outcome_bounded_dgp", "make_missing_outcome_bounded"),
         ("binary_outcome_dgp", "make_binary_outcome"), ("missing_outcome_binary_dgp", "make_missing_outcome_binary"),
         ("cde_dgp", "make_cde"), ("heterogeneous_dgp", "make_heterogeneous"), ("clustered_dgp", "make_clustered"),
         ("multi_arm_dgp", "make_multi_arm"), ("biased_sampling_dgp", "make_biased_sample"), ("shift_dgp", "make_shift_dose")]
for f, g in pairs:
    try:
        dgp = getattr(d, f)()
        if g == "make_biased_sample":
            a = d.make_biased_sample(n_population=500, seed=3)
            print(f, type(dgp).__name__, "truth_same=", same(dgp.truth(), a[1]))
            continue
        a = getattr(d, g)(n=300, seed=3)
        b = dgp.sample(300, seed=3)
        print(f, type(dgp).__name__, "frame_same=", a[0].equals(b[0]), "truth_same=", same(a[1], b[1]))
    except Exception as e:  # noqa: BLE001
        print(f, "ERROR", type(e).__name__, str(e)[:120])

print("\n== available() and GENERATORS ==")
print("available == GENERATORS keys:", list(d.available()) == list(d.GENERATORS))
for name, gen in d.GENERATORS.items():
    fr, tr = gen(n=100, seed=1)
    print(name, "A binary:", set(np.unique(fr["A"])) <= {0.0, 1.0}, "has ate:", "ate" in tr)

print("\n== constants against frames and truths ==")
fr, tr = d.make_exact_readmission(n=2000, seed=1)
print("EXACT_ARMS", d.EXACT_ARMS, "A levels", sorted(set(fr["A"])) if "A" in fr else list(fr.columns))
print("EXACT_CAUSES", d.EXACT_CAUSES, "event codes", sorted(set(fr["event"])) if "event" in fr else "n/a")
fr, tr = d.make_home_support(n=2000, seed=1)
print("HOME_SUPPORT_LEVELS", d.HOME_SUPPORT_LEVELS, "frame cols", list(fr.columns)[:8])
fr, tr = d.make_sequential_offers(n=500, seed=1)
print("OFFER_LEVELS/WEEKS", d.OFFER_LEVELS, d.OFFER_WEEKS, "cols", list(fr.columns)[:10], "keys", [k for k in tr][:6])
fr, tr = d.make_weekly_orders(n=500, seed=1)
print("ORDER_PLANS", list(d.ORDER_PLANS), "ORDER_TILTS", d.ORDER_TILTS, "ORDER_WEEKS", d.ORDER_WEEKS)
print("   truth keys", sorted(tr)[:12])
print("   every plan in truth:", all(any(p in k for k in tr) for p in d.ORDER_PLANS))
fr, tr = d.make_randomized_pilot(n=4000, seed=1)
print("PILOT_OFFER_CHANCES", d.PILOT_OFFER_CHANCES, "cols", list(fr.columns))
fr, tr = d.make_sequential_pricing(n=500, seed=1)
print("PRICE_BANDS", list(d.PRICE_BANDS), "PRICE_NODES", d.PRICE_NODES, "cols", list(fr.columns))
fr, tr = d.make_recovery_score(n=2000, seed=1)
ycol = [c for c in fr.columns if c.upper().startswith("Y") or "score" in c.lower()]
print("RECOVERY_BOUNDS", d.RECOVERY_BOUNDS, "outcome cols", ycol,
      {c: (float(fr[c].min()), float(fr[c].max())) for c in ycol})
print("RECOVERY_PLANS", d.RECOVERY_PLANS, "truth keys", sorted(tr)[:8])
fr, tr = d.make_contact_schedules(n=500, seed=1)
print("SCHEDULE_LEVELS", d.SCHEDULE_LEVELS, "truth keys", sorted(tr))
fr, tr = d.make_longitudinal_weighted(n=4000, seed=1)
print("WEIGHTED_SELECTION_PROBABILITIES", d.WEIGHTED_SELECTION_PROBABILITIES, "cols", list(fr.columns))
print("RULE_LABEL", repr(d.RULE_LABEL), "in longitudinal truth:", any(d.RULE_LABEL in k for k in d.make_longitudinal(n=50, seed=1)[1]))
print("REPEATED_RULE_LABEL", repr(d.REPEATED_RULE_LABEL), "in repeated truth:", any(d.REPEATED_RULE_LABEL in k for k in d.make_longitudinal_repeated(n=50, seed=1)[1]))

print("\n== helper functions ==")
w1 = np.linspace(-3, 3, 7)
print("sampling_probability", np.round(d.sampling_probability(w1), 4), "in (0,1]:", bool(np.all((d.sampling_probability(w1) > 0) & (d.sampling_probability(w1) <= 1))))
print("rule_arm_at_node_two", d.rule_arm_at_node_two(np.array([-1.0, 0.0, 1.0])))
print("offer_after_no_order", d.offer_after_no_order(np.array([0.0, 1.0])))
print("win_back_then_ship", d.win_back_then_ship(np.array([0.0, 1.0])))
print("home_support_effect", d.home_support_effect(np.array(list(d.HOME_SUPPORT_LEVELS)), np.array([70.0, 70.0, 70.0])))
print("nonlinear_logit at 0", d.nonlinear_logit(np.zeros((1, 4))))
print("MultiArmDGP/ShiftDGP/DGP classes:", d.MultiArmDGP.__name__, d.ShiftDGP.__name__, d.DGP.__name__)

print("\n== why biased_sampling_dgp / shift_dgp truths differ from make_* ==")
a = d.make_biased_sample(n_population=500, seed=3)[1]
t = d.biased_sampling_dgp().truth()
print("biased: make-only keys", sorted(set(a) - set(t)), "dgp-only", sorted(set(t) - set(a)),
      "shared equal:", all(np.isclose(a[k], t[k]) for k in set(a) & set(t) if not k.startswith("sample_")))
a = d.make_shift_dose(n=300, seed=3)[1]
b = d.shift_dgp().sample(300, seed=3)[1]
print("shift: make", a, "| dgp.sample default", b)

print("\n== pyarrow backend on every generator ==")
SIZE_ARG = {"make_team_readmission": "n_teams", "make_biased_sample": "n_population"}
bad = []
for g in sorted(k for k in dir(d) if k.startswith("make_")) + ["navigation_data"]:
    kw = {SIZE_ARG.get(g, "n"): 60}
    try:
        a = getattr(d, g)(seed=2, **kw)
        b = getattr(d, g)(seed=2, backend="pyarrow", **kw)
        pdf = b[0].to_pandas() if hasattr(b[0], "to_pandas") else b[0]
        ok = list(pdf.columns) == list(a[0].columns) and len(pdf) == len(a[0]) and same(a[1], b[1])
        if not ok:
            bad.append((g, type(b[0]).__name__))
    except Exception as e:  # noqa: BLE001
        bad.append((g, f"{type(e).__name__}: {str(e)[:80]}"))
print("pyarrow mismatches or errors:", bad or "none")

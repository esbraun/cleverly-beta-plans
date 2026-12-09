"""X183 p03: what accepted out-of-range options do to the frame and the truth (C3/C4 follow-up to p02).

Run: OMP_NUM_THREADS=1 python p03_option_validation.py > out/p03_option_validation.txt  (cleverly-tmle 828bb2c7)
"""
import warnings

import numpy as np

import cleverly.datasets as d


def show(label, fn):
    try:
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            r = fn()
        msg = f"ACCEPTED"
        if w:
            msg += f" warnings={[str(x.message)[:60] for x in w]}"
        print(f"{label}: {msg}")
        return r
    except Exception as e:  # noqa: BLE001
        print(f"{label}: {type(e).__name__}: {str(e)[:120]}")
        return None


# make_point_survival documented ranges: arms {2,3}, causes {1,2}; time_varying and end_of_study wide only;
# continuous_event_time one cause, long only; grid times of the long layout.
for label, kw in {
    "arms=1": dict(arms=1), "arms=4": dict(arms=4), "causes=0": dict(causes=0), "causes=3": dict(causes=3),
    "n_times=0": dict(n_times=0), "dose='bogus'": dict(dose="bogus"),
    "time_varying long": dict(time_varying=True, layout="long"),
    "end_of_study long": dict(end_of_study=True, layout="long"),
    "continuous causes=2": dict(continuous_event_time=True, causes=2),
    "continuous wide": dict(continuous_event_time=True, layout="wide"),
    "grid wide": dict(grid=(1, 2, 3, 4, 5), layout="wide"),
    "cluster_size=0": dict(cluster_size=0), "cluster_size=-3": dict(cluster_size=-3),
}.items():
    r = show(f"make_point_survival {label}", lambda kw=kw: d.make_point_survival(300, seed=1, **kw))
    if r is not None:
        f, t = r
        ids = f["id"].nunique() if "id" in f else None
        print(f"    columns={list(f.columns)[:10]} n_truth_keys={len(t)} distinct_id={ids}")

# Unsorted and short/long grids (continuous and discrete): is cumulative risk monotone in t?
for label, kw in {
    "continuous grid unsorted": dict(continuous_event_time=True, grid=(3, 1, 2, 4, 5)),
    "discrete grid unsorted": dict(grid=(3, 1, 2, 4, 5)),
    "discrete grid with repeat": dict(grid=(1, 1, 2, 3, 4)),
    "continuous grid negative": dict(continuous_event_time=True, grid=(-1, 1, 2, 3, 4)),
    "discrete grid longer than n_times": dict(grid=(1, 2, 3, 4, 5, 6, 7)),
}.items():
    r = show(label, lambda kw=kw: d.make_point_survival(300, seed=1, **kw))
    if r is not None:
        f, t = r
        risk0 = [t[k] for k in sorted(t) if k.startswith("risk_regimen[arm0 @")]
        mono = all(b >= a - 1e-12 for a, b in zip(risk0, risk0[1:]))
        print(f"    risk_regimen[arm0] by t = {np.round(risk0, 4).tolist()} monotone={mono}; time values={sorted(f['time'].unique())[:8]}")

# Truth functions given values outside their documented domain
print()
for label, fn in {
    "longitudinal_truth(2.0, 0.0) [a1 is a probability of treatment]": lambda: d.longitudinal_truth(2.0, 0.0),
    "longitudinal_truth(-1.0, 0.0)": lambda: d.longitudinal_truth(-1.0, 0.0),
    "survival_truth(1.5, 0.0, 1)": lambda: d.survival_truth(1.5, 0.0, 1),
    "team_readmission_truth(2.0, 0.0)": lambda: d.team_readmission_truth(2.0, 0.0),
    "team_readmission_truth(0.0, -1.0)": lambda: d.team_readmission_truth(0.0, -1.0),
    "pricing_truth((-1.0,))": lambda: d.pricing_truth((-1.0,)),
    "pricing_truth((0.5,))": lambda: d.pricing_truth((0.5,)),
    "contact_schedules_truth(reference='bogus')": lambda: d.contact_schedules_truth(reference="bogus"),
    "contact_schedules_truth(reference='low')": lambda: d.contact_schedules_truth(reference="low"),
    "longitudinal_truth(1, 1, nodes=1)": lambda: d.longitudinal_truth(1.0, 1.0, nodes=1),
    "offers_truth(nodes=1)": lambda: d.offers_truth(nodes=1),
}.items():
    r = show(label, fn)
    if r is not None:
        if isinstance(r, dict):
            print(f"    keys={len(r)} sample={dict(list(r.items())[:4])} ate_keys={[k for k in r if 'ate' in k][:4]}")
        else:
            print(f"    value={r}")

# Generators: duplicate policy labels, cap below shift, nan parameters
print()
r = show("make_shift_dose duplicate labels", lambda: d.make_shift_dose(200, seed=1, policies=((0.5, None, "a"), (1.0, None, "a"))))
if r:
    print(f"    truth={r[1]}  vs single +0.5: {d.make_shift_dose(200, seed=1, policies=((0.5, None, 'a'),))[1]}"
          f" single +1.0: {d.make_shift_dose(200, seed=1, policies=((1.0, None, 'a'),))[1]}")
r = show("make_shift_dose cap below natural range", lambda: d.make_shift_dose(200, seed=1, policies=((0.5, -10.0, "bad"),)))
if r:
    print(f"    truth={r[1]}")
for label, fn in {
    "make_biased_sample heterogeneity=nan": lambda: d.make_biased_sample(400, seed=1, heterogeneity=float("nan")),
    "make_linear_ate effect=nan": lambda: d.make_linear_ate(100, seed=1, effect=float("nan")),
    "make_weak_overlap strength=nan": lambda: d.make_weak_overlap(100, seed=1, strength=float("nan")),
    "make_heterogeneous slope=inf": lambda: d.make_heterogeneous(100, seed=1, slope=float("inf")),
    "make_longitudinal cluster_size=0": lambda: d.make_longitudinal(100, seed=1, cluster_size=0),
    "make_longitudinal_survival cluster_size=-1": lambda: d.make_longitudinal_survival(100, seed=1, cluster_size=-1),
    "make_clustered n=0": lambda: d.make_clustered(0, seed=1),
    "make_longitudinal_weighted n=1": lambda: d.make_longitudinal_weighted(1, seed=1),
    "make_contact_schedules tilts={}": lambda: d.make_contact_schedules(100, seed=1, tilts={}),
}.items():
    r = show(label, fn)
    if r is not None:
        f, t = r
        nan_keys = [k for k, v in t.items() if isinstance(v, float) and not np.isfinite(v)]
        print(f"    rows={len(f)} truth_keys={len(t)} nonfinite_truth_keys={nan_keys[:6]} distinct_id={f['id'].nunique() if 'id' in f else None}")

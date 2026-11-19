"""J2d rev 9: candidate fast-suite witness fixtures (finding 9, 10). Usage: witness.py CONSTANTS.json OUT.jsonl

For each fixture: warm-up fit of the same case, then the traced fit; records the guard's counts,
the peak, the margined draw prediction, and for its mutation the prediction with that term dropped
(share of the prediction and the post-mutation margined ratio).
"""
import dataclasses, gc, json, sys, tracemalloc, warnings
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from cases import DEFAULTS, build  # noqa: E402
from cleverly.longitudinal import _memory_guard as G  # noqa: E402
import os as _os
G.MARGIN = float(_os.environ.get("J2D_MARGIN", G.MARGIN))  # rev 10: 1.35

G.CONSTANTS.update(json.load(open(sys.argv[1])))
out = sys.argv[2]
FIXTURES = [
    ("ltmle_RSJ", dict(est="ltmle_surv", T=4, R=4, folds=1, H=4), 2000, ["RSJ"]),
    ("ltmle_RHJ", dict(est="ltmle_surv", T=4, R=4, folds=1, H=4), 2000, ["RHJ"]),
    ("sdr_RSJ", dict(est="sdr_surv", T=4, R=4, folds=1, H=4), 2000, ["RSJ"]),
    ("ipsi_RSJ", dict(est="ipsi_surv", T=4, R=4, folds=1, H=4), 2000, ["RSJ"]),
    ("mtp_B", dict(est="mtp", T=2, R=2, folds=1, H=1, B=40), 2000, ["BB", "TB"]),
    ("sdr_mtp_B", dict(est="sdr_mtp", T=2, R=2, folds=1, H=1, B=40), 2000, ["BB", "TB"]),
    ("paths_TU", dict(est="hz_policy", T=4, R=2, folds=1, H=4, k=4, J=1), 2000, ["TU", "TUJ"]),
    ("paths_RT", dict(est="hz_path", T=8, R=4, folds=1, H=8), 2000, ["RT", "RTJ"]),
    ("hz_point_TJ", dict(est="hz_point", T=8, R=2, folds=1, H=8, J=2), 2000, ["TJ", "T"]),
    ("hz_back_RTJ", dict(est="hz_back", T=4, R=4, folds=1, H=4), 2000, ["RTJ", "TJ"]),
    ("sep_RSJ", dict(est="hz_separable", T=8, R=4, folds=1, H=8, J=2), 2000, ["RSJ", "RT"]),
    # rev 10 (design review of rev 9, finding 8): stronger iterated-mean and backward controls, a width control
    ("ltmle_RSJ_RHJ", dict(est="ltmle_surv", T=4, R=4, folds=1, H=4), 2000, ["RSJ", "RHJ"]),
    ("ltmle_eos_RT", dict(est="ltmle_eos", T=8, R=4, folds=1, H=1, outcome="linear"), 2000, ["RT", "RSJ", "FRT"]),
    ("hz_back_more", dict(est="hz_back", T=4, R=4, folds=1, H=4), 2000, ["RTJ", "TJ", "RSJ", "FRT"]),
    ("width", dict(est="ltmle_eos", T=4, R=4, folds=1, H=1, P=64, outcome="linear"), 2000, ["p", "Rp", "Tp"]),
    ("sdr_width", dict(est="sdr", T=4, R=4, folds=1, H=1, P=64, outcome="linear"), 2000, ["p", "Rp", "Tp"]),
    ("sep2_RSJ", dict(est="hz_separable", T=8, R=2, folds=1, H=8, J=2), 2000, ["RSJ", "RT"]),
    ("ltmle_two_cause", dict(est="ltmle_surv", T=4, R=2, folds=1, H=4, J=2), 2000, ["RSJ"]),
]
captured = []
real = G.fit_counts
G.fit_counts = lambda *a, **k: captured.append(real(*a, **k)) or captured[-1]
ONLY = sys.argv[3:]
for name, case, n, drop in FIXTURES:
    if ONLY and name not in ONLY:
        continue
    case = {**DEFAULTS, **case}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            build(case, n)[1]()
        except Exception:
            pass
        engine, call = build(case, n)
        captured.clear(); gc.collect(); tracemalloc.start(); b = tracemalloc.get_traced_memory()[0]
        try:
            call(); status = "ok"
        except Exception as e:
            status = f"{type(e).__name__}: {str(e)[:150]}"
        peak = tracemalloc.get_traced_memory()[1] - b; tracemalloc.stop()
    rec = dict(name=name, case=case, n=n, status=status, peak=peak)
    if captured:
        c = captured[0]
        if case["est"] == "hz_separable":
            c = dataclasses.replace(c, family="hazard_separable")
        full = G.draw_bytes(c)
        consts = dict(G.CONSTANTS[c.family])
        G.CONSTANTS[c.family] = {k: v for k, v in consts.items() if k not in drop}
        import cleverly.longitudinal.hazard as _hz
        _saved = _hz.path_peak
        if "TU" in drop:
            _hz.path_peak = lambda *a, **k: 0.0  # the policy-path control also removes the path_peak floor
        cut = G.draw_bytes(c)
        _hz.path_peak = _saved
        G.CONSTANTS[c.family] = consts
        rec.update(family=c.family, margined_ratio=G.MARGIN * full / peak, dropped=drop,
                   dropped_share=(full - cut) / full, mutated_ratio=G.MARGIN * cut / peak)
    open(out, "a").write(json.dumps(rec) + "\n")
    print(name, status[:60], round(peak / 2**20, 2), {k: round(v, 2) for k, v in rec.items() if isinstance(v, float)}, flush=True)

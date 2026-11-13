"""Rev 5 exploratory probe on DIAGNOSIS laws only (H1-H3 became diagnosis laws after the run).

For each fit: estimate, plug-in SE, moment df, and the influence curve's acceleration
a_hat = (1/6) sum u^3 / (sum u^2)^{3/2} over the carrying rows (DiCiccio-Efron 1996 (6.6), u the
centred curve terms), for every arm mean and difference the group reads.  Fits are the study's
own (fit_group).  Seeds 2**41 + offset + r: above every 32-bit stream_seed of the declared run
and disjoint from the post-run probes (2**40 + ...).  Run from an export of cleverly-tmle at
550f4ae with PYTHONPATH=<export>/src:<export>:
    python probe.py <out.csv> <group label> <R>
"""
import sys, os, warnings
import numpy as np, pandas as pd

OFFSET = {"ho_sparse_treat": 1_000_000, "ho_hurdle": 2_000_000, "lognormal06": 3_000_000,
          "student": 4_000_000, "rare": 5_000_000, "lognormal": 6_000_000, "boundary_1000": 7_000_000,
          "boundary_500": 8_000_000}


def accel(curve):
    rows = curve != 0.0
    u = curve[rows] - curve[rows].mean()
    s2 = np.sum(u ** 2)
    return float(np.sum(u ** 3) / s2 ** 1.5 / 6.0) if s2 > 0 else float("nan")


def accel_var(curve):
    """Delta-method variance of a_hat from the curve's own terms (u^2 and u^3 over the carrying rows)."""
    rows = curve != 0.0
    u = curve[rows] - curve[rows].mean()
    s2, s3 = np.sum(u ** 2), np.sum(u ** 3)
    if s2 <= 0:
        return float("nan")
    x2, x3 = u ** 2 - np.mean(u ** 2), u ** 3 - np.mean(u ** 3)
    v22, v33, v23 = np.sum(x2 * x2), np.sum(x3 * x3), np.sum(x2 * x3)
    g3, g2 = 1.0 / (6 * s2 ** 1.5), -1.5 * s3 / (6 * s2 ** 2.5)   # d a / d s3, d a / d s2
    return float(g3 * g3 * v33 + g2 * g2 * v22 + 2 * g3 * g2 * v23)


def one(label, r):
    from tests.studies import small_sample_wald as S
    group = S.GROUP_BY_LABEL[label]
    seed = 2**41 + OFFSET[label] + r
    frame = S.sample(group.law, group.n, seed)
    truth = S.truths(group.law)
    try:
        fits = S.fit_group(group, frame)
    except Exception as exc:  # noqa: BLE001
        return [dict(label=label, r=r, err=repr(exc)[:100])]
    names = ("ey[1]", "ey[0]", "ate") if group.law == "h1" else ("ey[1][V=2]", "ey[0][V=2]", "ate[V=2]")
    rows = []
    for nm in names:
        try:
            est = fits["main"][nm]
        except Exception:  # noqa: BLE001
            continue
        curve = np.asarray(est.influence_curve, float)
        rows.append(dict(label=label, r=r, estimand=nm, truth=float(truth[nm]), psi=float(est.psi),
                         se=float(est.plugin_std_error),
                         nu=float(est.small_sample_df) if est.small_sample_df is not None else np.nan,
                         a_hat=accel(curve), a_var=accel_var(curve), m=int((curve != 0).sum()),
                         withheld=S.withheld_trigger(frame, nm, est)))
    return rows


if __name__ == "__main__":
    out, label, R = sys.argv[1], sys.argv[2], int(sys.argv[3])
    # rev 5 second pass (with a_var) uses the same seeds as the first, so the fits are identical
    warnings.simplefilter("ignore")
    from joblib import Parallel, delayed
    for lo in range(0, R, 250):
        res = Parallel(n_jobs=4)(delayed(one)(label, r) for r in range(lo, min(lo + 250, R)))
        pd.DataFrame([x for rows in res for x in rows]).to_csv(out, mode="a", header=not os.path.exists(out), index=False)
        print("done", label, min(lo + 250, R), flush=True)

"""Every route, over units and levels.  Compared: slope in unit 1, and the line at the score's centre."""
import sys, pickle, warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ConditionalContrast, ReplicateDesign
from cleverly import effect_curves as ec
from cleverly.bases import Modifiers
from cleverly.inference.results import smooth_contrast, estimate_covariance
from tests.unit.test_score_silent_cells import frame, pattern, assess, _jk1
SL, IN, RD = "calibration[S]", "calibration[(intercept)]", "risk_difference"
shipped = ec.score_assessment
def capture(d, scale, **kw):
    held = []
    ec.score_assessment = lambda *a, **k: held.append((a, k)) or shipped(*a, **k)
    try: assess(d, scale, **kw)
    finally: ec.score_assessment = shipped
    return held[0]
def row(e): return e.inference, e.support.label, None if e.deciding_df is None else round(e.deciding_df, 6), e.reference_df and round(e.reference_df, 6)
d = frame(pattern(1200, 0., 1.)); n = len(d)
w = d.assign(wt=np.where(d.index % 12 == 0, 0., 1. + d.index % 3))
m = d.assign(seen=(d.index % 11 != 0).astype(int)); m.loc[m.seen == 0, "Y"] = np.nan
cols = pd.DataFrame(_jk1(d.psu.to_numpy()), columns=[f"r{i}" for i in range(40)])
jk = dict(weights="wt", replicates=ReplicateDesign(tuple(cols), "JK1"))
const = d.copy(); const.loc[(d.A == 0) & (d.S == 0), "Y"] = 1
empty = d.copy(); empty.loc[d.S == 1, "A"] = 1
few = frame((np.arange(n) % 60 == 0).astype(float)); few.loc[(few.S == 1) & (few.A == 1), "Y"] = 0
pair = d.assign(S=.15 + .25 * d.W, Z=.08 + .22 * d.W**2 + .02 * d.S)
cf = dict(cross_fit=True, n_folds=3)
CASES = dict(iid=(d, {}), pair=(pair, cf), weights=(w, dict(weights="wt")), cluster=(pair, dict(cluster="psu", **cf)),
             jackknife=(pd.concat([d, cols], axis=1), jk), missing=(m, dict(missingness="seen", missingness_learner=LogisticRegression())),
             constant=(const, {}), empty=(empty, {}), few=(few, {}))
UNITS = [(u, 0.) for u in (1e-12, 1e-10, 1e-8, 1e-4, 1e4, 1e8, 1e10, 1e12)] + [(1., 1e3), (1., 1e6), (3.6e12, 1.7e18), (1e-12, 1.)]
for name, (data, kw) in CASES.items():
    for scale in ("difference", "log_ratio"):
        try: (f, D, sc), k = capture(data, scale, **kw)
        except Exception as err: print(f"{name:9} {scale:10} at unit 1: {type(err).__name__} {str(err)[:80]}"); continue
        s = np.asarray(sc["S"], float); wt = np.asarray(D.weights, float); mid = np.average(s, weights=wt)
        def read(u, shift):
            use = {"S": shift + u * s} | ({"Z": np.asarray(sc["Z"]) / u} if "Z" in sc else {})
            a = pickle.loads(pickle.dumps(shipped(f, D, use, **k)))
            e, i = a[SL], a[IN]; c = shift + u * mid
            line = i.influence_curve + c * e.influence_curve
            out = [e.psi * u, e.plugin_std_error * u, i.psi + c * e.psi, np.std(line) / np.sqrt(n), (e.score_offset or 0.) * u]
            if shift == 0.:
                g = np.array([1., .5 * u]); h = smooth_contrast(a.estimates, lambda x: float(x @ g), [IN, SL], n=n, cluster=D.cluster, gradient=lambda x: g)
                out += [h.psi, h.std_error if h.supplies_inference else 0.]
            if "Z" in sc: z = a.compared["calibration[Z]"]; out += [z.psi / u, z.plugin_std_error / u]
            return a, np.array(out)
        a0, r0 = read(1., 0.); worst = {}
        for u, shift in UNITS:
            tag = "level" if shift else "unit"
            try: a, r = read(u, shift)
            except Exception as err: print(f"{name:9} {scale:10} {u:g}+{shift:g}: {type(err).__name__} {str(err)[:90]}"); continue
            if shift: q0 = np.delete(r0, [5, 6])
            else: q0 = r0
            worst[tag] = max(worst.get(tag, 0), np.max(np.abs(r - q0)) / r0[1])
            for lab in (SL,) + (() if shift else (IN,)):
                if row(a[lab]) != row(a0[lab]): print("   LABEL", name, scale, u, shift, lab, row(a0[lab]), row(a[lab]))
            if a.span["reduced"] or a.span["rank"] != a0.span["rank"]: print("   SPAN", name, scale, u, shift, a.span)
        print(f"{name:9} {scale:10}", row(a0[SL]), row(a0[IN])[:2], "slope %.5f (%.5f)" % tuple(r0[:2]), "| largest move in slope SEs:", {k: f"{v:.1e}" for k, v in worst.items()})

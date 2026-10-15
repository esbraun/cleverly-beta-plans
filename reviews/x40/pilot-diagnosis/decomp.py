"""Per draw: the node-1 regression target of SDR, the RichPseudo error e = m1hat - m1, and Delta."""
import sys, numpy as np, warnings
warnings.filterwarnings("ignore")
sys.argv = [sys.argv[0]] + sys.argv[1:]
exec(open("/tmp/claude-0/x40-diag/probe.py").read().split("def main")[0])
from tests.studies import mtp_boundaries_common as common
rows = []
for r in range(int(sys.argv[1]), int(sys.argv[2])):
    frame = common.sample_b(2000, props._pilot_seed("interval_calibration", "p4_sdr", r))
    res = sdr_fit(frame); lt = study.fit(frame, "B", ("natural", LABEL), estimator="ltmle", outcome="correct")
    s0 = res.fits[LABEL].steps[0]; l0 = lt.fits[LABEL].steps[0]
    w1, w2, a1 = (frame[k].to_numpy(float) for k in ("W1", "W2", "A1")); u = common.upper(w2)
    da1 = common.MAPS[LABEL][0](a1, u)
    m1, m1d = common.first_regression(LABEL, "B", w1, w2, a1), common.first_regression(LABEL, "B", w1, w2, da1)
    r1 = common.node_ratio(LABEL, 1, a1, common.mean1(w1, w2), u)
    X = np.column_stack([w1, w2, a1]); Xd = np.column_stack([w1, w2, da1])
    y = np.asarray(res.fits[LABEL].steps[1].transform)
    fit = common.RichPseudo().fit(X, y)
    e, ed = fit.predict(X) - m1, fit.predict(Xd) - m1d
    delta = np.mean(ed - r1 * e)
    yl = np.asarray(l0.regression_target if l0.regression_target is not None else l0.pseudo_outcome)
    el = common.RichPseudo().fit(X, yl).predict(Xd) - m1d
    rows.append((np.std(y), np.max(np.abs(y)), np.std(yl), np.sqrt(np.mean(ed**2)), np.max(np.abs(ed)), np.sqrt(np.mean(el**2)), delta,
                 res[f"ey_regimen[{LABEL}]"].psi - common.truth(LABEL, "B")))
    print("draw %d: SDR target sd %.2f max|.| %.1f | LTMLE target sd %.2f | rms e(d(A1)) SDR %.3f max %.2f, LTMLE %.3f | Delta %+.4f | SDR ey err %+.4f" % ((r,) + rows[-1]), flush=True)
a = np.array(rows)
print("mean:", np.round(a.mean(0), 4), " SD(Delta)=%.4f corr(Delta, SDR err)=%.3f" % (a[:, 6].std(ddof=1), np.corrcoef(a[:, 6], a[:, 7])[0, 1]))

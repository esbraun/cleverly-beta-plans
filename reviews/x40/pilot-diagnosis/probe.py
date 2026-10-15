"""Paired probe of p4: LTMLE, SDR, SDR with the oracle first regression, and the oracle one-step."""
import sys, json, time, warnings
import numpy as np
from sklearn.base import BaseEstimator
warnings.filterwarnings("ignore")
from tests.studies import canonical_mtp_boundaries as study
from tests.studies import mtp_boundaries_common as common
from tests.studies import mtp_boundaries_properties as props

LABEL = "p4"

class OracleFirst(BaseEstimator):
    """Ignores y; predicts the exact m_1 of plan p4 (meaningful for the p4 arm only)."""
    def fit(self, X, y, sample_weight=None):
        return self
    def predict(self, X):
        X = np.asarray(X, dtype=float)
        return common.first_regression(LABEL, "B", X[:, 0], X[:, 1], X[:, -1])

class ClippedPseudo(BaseEstimator):
    """RichPseudo with its prediction projected onto [0, 1], the known range of m_1."""
    def fit(self, X, y, sample_weight=None):
        self.inner_ = common.RichPseudo().fit(X, y, sample_weight=sample_weight); return self
    def predict(self, X):
        return np.clip(self.inner_.predict(X), 0.0, 1.0)

def sdr_fit(frame, pseudo=None, n_folds=1):
    q, first, g = study.learners(frame, "correct")
    from sklearn.base import clone
    from cleverly.longitudinal import SDR
    model = SDR(common.regimens(("natural", LABEL)), reference="natural",
        outcome_learner=clone(q), pseudo_learner=pseudo if pseudo is not None else clone(first),
        treatment_learner=clone(g), n_folds=n_folds, g_bounds=study.G_BOUNDS,
        density_bins=study.oracle_bins(len(frame)), ratio="density", simultaneous=False, random_state=0)
    return model.fit(frame, outcome="Y", treatment=["A1","A2"], baseline=["W1","W2"],
        time_varying=[[], ["L2"]], continuous_treatment={"A1": common.SUPPORT, "A2": common.SUPPORT})

def row(res, tag):
    c = res[f"ate_regimen[{LABEL} vs natural]"]; e = res[f"ey_regimen[{LABEL}]"]
    f = res.fits[LABEL]
    ic = np.asarray(f.influence_curve_scaled)
    return {f"{tag}_ate": float(c.psi), f"{tag}_ate_se": float(c.std_error),
            f"{tag}_ey": float(e.psi), f"{tag}_ey_se": float(e.std_error),
            f"{tag}_icsd": float(ic.std()), f"{tag}_wmax": float(np.max(f.cumulative_unbounded[:, -1] ** -1 * f.cumulative_numerator[:, -1])) if f.cumulative_numerator is not None else None}

def main():
    start, stop, n, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    modes = sys.argv[5].split(",")
    with open(out, "a") as fh:
        for r in range(start, stop):
            seed = props._pilot_seed("interval_calibration", "p4_sdr", r) if n == 2000 else 900_000 + r + 10_000 * n
            frame = common.sample_b(n, seed)
            rec = {"r": r, "n": n, "seed": int(seed)}
            t = time.perf_counter()
            if "ltmle" in modes:
                rec |= row(study.fit(frame, "B", ("natural", LABEL), estimator="ltmle", outcome="correct"), "ltmle")
            if "sdr" in modes:
                rec |= row(sdr_fit(frame), "sdr")
            if "sdr_oracle1" in modes:
                rec |= row(sdr_fit(frame, OracleFirst()), "sdro")
            if "sdr_clip" in modes:
                rec |= row(sdr_fit(frame, ClippedPseudo()), "sdrclip")
            if "sdr_cf2" in modes:
                rec |= row(sdr_fit(frame, n_folds=2), "sdrcf")
            if "oracle" in modes:
                d = common.eif(LABEL, "B", frame); d0 = common.eif("natural", "B", frame)
                rec["or_ey"] = float(d.mean() + common.truth(LABEL, "B")); rec["or_ey_sd"] = float(d.std())
                rec["or_ate"] = float((d - d0).mean() + common.contrast(LABEL))
                w1, w2, a1, l2, a2 = (frame[k].to_numpy(float) for k in ("W1","W2","A1","L2","A2"))
                u = common.upper(w2)
                r1 = common.node_ratio(LABEL, 1, a1, common.mean1(w1, w2), u)
                r2 = common.node_ratio(LABEL, 2, a2, common.mean2(w1, w2, a1, l2), u)
                rec |= {"r1max": float(r1.max()), "r12max": float((r1*r2).max()), "r12sq": float(((r1*r2)**2).mean())}
            rec["sec"] = time.perf_counter() - t
            fh.write(json.dumps(rec) + "\n"); fh.flush()

main()

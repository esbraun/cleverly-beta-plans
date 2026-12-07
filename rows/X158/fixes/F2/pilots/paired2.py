"""usage: paired.py link n start R -> interval-normal hazard arm and true-density arm on the same draws (property_pilot stream)."""
import sys, time, json, warnings
from dataclasses import dataclass
import numpy as np
from scipy.stats import norm
warnings.simplefilter("ignore")
sys.path.insert(0, "/tmp/claude-0/-home-user/82527caa-359b-5aaf-b864-f549ed39ef20/scratchpad/f2n")
import ichazard
import cleverly.estimators._nuisance as nuisance_module
from cleverly.estimators import TMLE
from cleverly.learners.density import ConditionalDensity, bin_edges, bin_occupancy, default_density_bins
from tests.studies import stratified_alternating_law as law
from tests.studies import stratified_incremental_msm_properties as P
from tests.studies.canonical_stratified_incremental_msm import STUDY
from tests.studies.evidence.seeds import stream_seed

link, n, start, R = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
TRUE_ONLY = len(sys.argv) > 5 and sys.argv[5] == "trueonly"
truth = law.l2_truths(link)
LO, HI = law.GRID[0], law.GRID[-1]
CAP, STATE, LOG = {}, {"frame": None, "true": False}, []
_orig_fit = nuisance_module.fit_conditional_density
_orig_msm = TMLE._msm
_orig_hfit = ichazard.IntervalNormalHazard.fit


def logged_fit(self, X, y, sample_weight=None):
    t = time.time(); out = _orig_hfit(self, X, y, sample_weight)
    LOG.append({"conv": self.converged_, "nit": self.n_iter_, "grad": self.gradient_,
                "coef": self.coef_.tolist(), "sec": time.time() - t, "records": int(np.asarray(X).shape[0])})
    return out


ichazard.IntervalNormalHazard.fit = logged_fit


@dataclass(frozen=True)
class TrueDensity(ConditionalDensity):
    mean: np.ndarray | None = None

    def density_at(self, treatment):  # type: ignore[override]
        return norm.pdf(np.asarray(treatment, dtype=float) - self.mean)


def patched_fit(learner, covariates, treatment, weights, folds, **kw):
    fr = STATE["frame"]
    a = np.asarray(treatment, dtype=float)
    assert np.array_equal(a, fr["D"].to_numpy(float))
    cov = np.asarray(covariates, dtype=float)
    assert np.array_equal(cov, fr[["W", "V"]].to_numpy(float)), "covariate order"
    if not STATE["true"]:
        out = _orig_fit(learner, covariates, treatment, weights, folds, **kw)
        CAP["density"] = out[0]
        return out
    mean = law.dose_mean(cov[:, 0], cov[:, 1])
    nb = kw.get("n_bins") or default_density_bins(a.size)
    edges = np.asarray(bin_edges(a, nb), dtype=float)
    occ = bin_occupancy(a, edges)
    cdf = norm.cdf(edges[None, :] - mean[:, None])
    p = np.diff(cdf, axis=1); p = p / p.sum(1, keepdims=True)
    d = TrueDensity(p, edges, occ, kw.get("support"), mean=mean)
    CAP["density"] = d
    return d, {}


def patched_msm(self, data):
    state = _orig_msm(self, data)
    CAP["nodes"] = np.asarray(state.dose_values, dtype=float)
    return state


nuisance_module.fit_conditional_density = patched_fit
TMLE._msm = patched_msm


def lib_fit(frame, learner):
    t0 = time.time()
    res = TMLE(msm=P.l2_msm(link), outcome_learner=P.DoseInteraction(link), treatment_learner=learner,
               cross_fit=False, simultaneous=False, max_iter=100, tol=1e-10, random_state=0,
               ).fit(frame, outcome="Yc" if link == "identity" else "Yd", treatment="D",
                     treatment_kind="continuous", covariates=["W", "V"], strata=["V"]).single()
    out = {"sec": time.time() - t0, "shift": res.extra.get("msm_quadrature", {}).get("shift")}
    for name in truth:
        e = res[name]
        out[name] = (float(e.psi), float(e.std_error), str(e.support.label))
    return out


def density_error(frame, dens, nodes, edges):
    a, w, v = (frame[c].to_numpy(float) for c in ("D", "W", "V"))
    mu = law.dose_mean(w, v)
    out = {}
    # binned truth, open-ended outer bins (the hazard model's target)
    e = edges.copy(); e[0], e[-1] = -np.inf, np.inf
    nd = nodes[(nodes >= LO) & (nodes <= HI)]
    inner = (edges[:-1] >= LO - 0.3) & (edges[1:] <= HI + 0.3)  # bins over the dose range
    for wi in (0, 1, 2):
        for vi in (0, 1, 2):
            rows = np.flatnonzero((w == wi) & (v == vi))
            if rows.size == 0:
                continue
            ph = dens.bin_probabilities[rows[0]]
            pt = np.diff(norm.cdf(e - law.dose_mean(np.array([wi]), np.array([vi]))[0]))
            lr = np.log(ph[inner] / pt[inner])
            gn = dens._density_on(rows[:1], nd)[0] / norm.pdf(nd - law.dose_mean(np.array([wi]), np.array([vi]))[0])
            out[f"w{wi}v{vi}"] = {"m": int(rows.size), "tv": float(0.5 * np.abs(ph - pt).sum()),
                                  "bin_maxabslog": float(np.abs(lr).max()),
                                  "node_min": float(gn.min()), "node_max": float(gn.max()),
                                  "node_mean_abslog": float(np.mean(np.abs(np.log(gn))))}
    gh = dens.density_at(a); g0 = norm.pdf(a - mu); inr = (a >= LO) & (a <= HI)
    for s in (0, 1, 2):
        i = (v == s) & inr; r = gh[i] / g0[i]; wgt = 1.0 / gh[i]
        out[f"v{s}"] = {"obs_wmean_abslog": float(np.sum(wgt * np.abs(np.log(r))) / wgt.sum()),
                        "obs_min": float(r.min()), "obs_max": float(r.max())}
    return out


for r in range(start, start + R):
    seed = stream_seed(STUDY, "property_pilot", "interval_calibration", f"dose_{link}_n{n}", r)
    frame = law.l2_sample(n, seed)
    STATE["frame"] = frame
    edges = np.asarray(bin_edges(frame["D"].to_numpy(float), default_density_bins(n)), dtype=float)
    rec = {"r": r, "n": n, "link": link, "bins": int(edges.size - 1)}
    if not TRUE_ONLY:
        STATE["true"] = False; LOG.clear()
        rec["hazard"] = lib_fit(frame, ichazard.IntervalNormalHazard(edges=edges))
        dens = CAP["density"]
        assert np.array_equal(np.asarray(dens.edges, float), edges), "library edges differ"
        rec["hfits"] = list(LOG)
        rec["derr"] = density_error(frame, dens, CAP["nodes"], edges)
    STATE["true"] = True
    rec["trueg"] = lib_fit(frame, P.logistic())
    print(json.dumps(rec), flush=True)

"""Extended F2 pilot: hazard arm (declared fit) and paired true-density arm on the same draws.

usage: run.py link n start R trueg_upto
Per draw r in [start, start+R): the declared fit (sieve hazard); if r < trueg_upto, the same fit
with the true conditional density of D given (W, V). Numpy one-steps with the same initial Q,
with ghat and with g0, the one-step IC SE, and the IC corrected for the Q-estimation term.
"""
import sys, time, json, warnings
from dataclasses import dataclass
import numpy as np
from scipy.special import expit, logit
from scipy.stats import norm
warnings.simplefilter("ignore")
import cleverly.estimators._nuisance as nuisance_module
from cleverly.estimators import TMLE
from cleverly.learners.density import ConditionalDensity, bin_edges, bin_occupancy, default_density_bins
from tests.studies import stratified_alternating_law as law
from tests.studies import stratified_incremental_msm_properties as P
from tests.studies.canonical_stratified_incremental_msm import STUDY
from tests.studies.evidence.seeds import stream_seed
sys.path.insert(0, "/tmp/claude-0/-home-user/82527caa-359b-5aaf-b864-f549ed39ef20/scratchpad/f2d"); import cand

CAND = sys.argv[1]; link, n, start, R, TG = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
truth = law.l2_truths(link)
LO, HI = law.GRID[0], law.GRID[-1]
NODES, WTS = law.quadrature()
PHI = np.column_stack([np.ones_like(NODES), NODES])
inv = expit if link == "logit" else (lambda x: x)
dinv = (lambda m: m * (1 - m)) if link == "logit" else (lambda m: np.ones_like(m))
SCOPES = (None, 0, 1, 2)
SNAME = {None: "marginal", 0: "v0", 1: "v1", 2: "v2"}

_orig_fit = nuisance_module.fit_conditional_density
_orig_msm = TMLE._msm
CAP = {}
STATE = {"frame": None, "true": False}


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


def lib_fit(frame):
    q = P.DoseInteraction(link)
    t0 = time.time()
    res = TMLE(msm=P.l2_msm(link), outcome_learner=q, treatment_learner=cand.get(CAND),
               cross_fit=False, simultaneous=False, max_iter=100, tol=1e-10, random_state=0,
               ).fit(frame, outcome="Yc" if link == "identity" else "Yd", treatment="D",
                     treatment_kind="continuous", covariates=["W", "V"], strata=["V"]).single()
    out = {"sec": time.time() - t0, "shift": res.extra.get("msm_quadrature", {}).get("shift")}
    for name in truth:
        e = res[name]
        out[name] = (float(e.psi), float(e.std_error), str(e.support.label))
    return out


def proj(qbar):
    b = np.zeros(2)
    for _ in range(50):
        m = inv(PHI @ b); J = (PHI * (WTS * dinv(m))[:, None]).T @ PHI
        step = np.linalg.solve(J, PHI.T @ (WTS * (qbar - m))); b = b + step
        if np.abs(step).max() < 1e-13: break
    m = inv(PHI @ b); J = (PHI * (WTS * dinv(m))[:, None]).T @ PHI
    return b, np.linalg.inv(J), m


def numpy_arms(frame, ghat_obs):
    """One-steps with the initial Q (same model as the library), with ghat and with g0."""
    a, w, v = (frame[c].to_numpy(float) for c in ("D", "W", "V"))
    y = frame["Yc" if link == "identity" else "Yd"].to_numpy(float)
    q = P.DoseInteraction(link).fit(np.column_stack([a, w, v]), y)
    X = lambda aa, ww, vv: np.column_stack([np.ones_like(aa), aa, ww, vv, aa * vv])
    if link == "logit":
        coef = np.r_[q.model_.intercept_, q.model_.coef_.ravel()]
    else:
        coef = np.r_[q.model_.intercept_, q.model_.coef_.ravel()]
    Xo = X(a, w, v); qa = inv(Xo @ coef)
    # Q at nodes, (n, K), and its beta-derivative (n, K, 5)
    An = np.broadcast_to(NODES[None, :], (n, NODES.size))
    Wn = np.broadcast_to(w[:, None], An.shape); Vn = np.broadcast_to(v[:, None], An.shape)
    Xn = np.stack([np.ones_like(An), An, Wn, Vn, An * Vn], axis=2)
    Qn = inv(Xn @ coef)
    dQn = Xn * dinv(Qn)[:, :, None]
    dQo = Xo * dinv(qa)[:, None]
    # influence function of coef
    info = (Xo * dinv(qa)[:, None]).T @ Xo / n
    IFb = np.linalg.solve(info, (Xo * (y - qa)[:, None]).T).T  # (n, 5)
    g0_obs = norm.pdf(a - law.dose_mean(w, v))
    inr = ((a >= LO) & (a <= HI)).astype(float)
    out = {}
    for s in SCOPES:
        idx = np.ones(n, bool) if s is None else (v == s)
        ns = idx.sum()
        b0, Mi, m = proj(Qn[idx].mean(0))
        plug = ((Qn[idx] - m[None, :]) * WTS) @ PHI  # (ns, 2)
        dplug = np.einsum("ikp,k,kj->jp", dQn[idx], WTS, PHI) / ns  # (2, 5) mean of int phi dQ
        for tag, gobs in (("hat", ghat_obs), ("true", g0_obs)):
            H = np.column_stack([np.ones(ns), a[idx]]) * (inr[idx] / gobs[idx])[:, None]
            ic_s = (H * (y[idx] - qa[idx])[:, None] + plug) @ Mi.T
            est = b0 + ic_s.mean(0)
            dH = (H.T @ dQo[idx]) / ns  # (2, 5)
            Jc = Mi @ (dplug - dH)  # (2, 5): d one-step / d coef
            full = np.zeros((n, 2)); full[idx] = ic_s * (n / ns)
            corr = full + IFb @ Jc.T
            se = full.std(0) / np.sqrt(n); sec = corr.std(0) / np.sqrt(n)
            for k, term in enumerate(("(intercept)", "a")):
                nm = f"msm[{term}]" + ("" if s is None else f"[V={s}]")
                out[f"os_{tag}"] = out.get(f"os_{tag}", {})
                out[f"os_{tag}"][nm] = (float(est[k]), float(se[k]), float(sec[k]))
        if s is not None:
            pass
    # numpy TMLE with true g (logistic or linear fluctuation per scope), same Q
    out["tm_true"] = {}
    g0n = norm.pdf(NODES[None, :] - law.dose_mean(w, v)[:, None])
    for s in SCOPES:
        idx = np.ones(n, bool) if s is None else (v == s)
        H = np.column_stack([np.ones(idx.sum()), a[idx]]) * (inr[idx] / g0_obs[idx])[:, None]
        yi, qi = y[idx], qa[idx]
        eps = np.zeros(2)
        for _ in range(60):
            if link == "logit":
                p = expit(logit(qi) + H @ eps)
                step = np.linalg.solve((H * (p * (1 - p))[:, None]).T @ H, H.T @ (yi - p))
            else:
                p = qi + H @ eps
                step = np.linalg.solve(H.T @ H, H.T @ (yi - p))
            eps += step
            if np.abs(step).max() < 1e-12: break
        if link == "logit":
            Qs = expit(logit(Qn[idx]) + (PHI @ eps)[None, :] / g0n[idx])
        else:
            Qs = Qn[idx] + (PHI @ eps)[None, :] / g0n[idx]
        bt, _, _ = proj(Qs.mean(0))
        for k, term in enumerate(("(intercept)", "a")):
            nm = f"msm[{term}]" + ("" if s is None else f"[V={s}]")
            out["tm_true"][nm] = float(bt[k])
    return out


def density_error(frame, dens, nodes):
    """ghat/g0 at in-range observed doses and at the library's quadrature nodes, per stratum."""
    a, w, v = (frame[c].to_numpy(float) for c in ("D", "W", "V"))
    mu = law.dose_mean(w, v)
    gh = dens.density_at(a); g0 = norm.pdf(a - mu)
    inr = (a >= LO) & (a <= HI)
    rows = np.arange(n)
    nd = nodes[(nodes >= LO) & (nodes <= HI)]
    out = {}
    for s in (0, 1, 2):
        i = (v == s) & inr
        r = gh[i] / g0[i]
        wgt = 1.0 / gh[i]  # clever-covariate weight
        sel = rows[v == s]
        sub = sel[:: max(1, sel.size // 300)]
        ghn = dens._density_on(sub, nd)
        g0n = norm.pdf(nd[None, :] - mu[sub][:, None])
        rn = ghn / g0n
        out[f"v{s}"] = {
            "obs_med": float(np.median(r)), "obs_min": float(r.min()), "obs_max": float(r.max()),
            "obs_wmean_abslog": float(np.sum(wgt * np.abs(np.log(r))) / wgt.sum()),
            "obs_w_inv_ratio": float(np.sum(wgt * (g0[i] / gh[i])) / wgt.sum()),
            "node_med": float(np.median(rn)), "node_min": float(rn.min()), "node_max": float(rn.max()),
            "node_mean_abslog": float(np.mean(np.abs(np.log(rn)))),
        }
    return out


for r in range(start, start + R):
    seed = stream_seed(STUDY, "property_sample", "interval_calibration", f"dose_{link}_n{n}", r)
    frame = law.l2_sample(n, seed)
    STATE["frame"] = frame
    rec = {"r": r, "n": n, "link": link, "cand": CAND}
    STATE["true"] = False
    rec["hazard"] = lib_fit(frame)
    dens, nodes = CAP["density"], CAP["nodes"]
    rec["derr"] = density_error(frame, dens, nodes)
    ghat_obs = dens.density_at(frame["D"].to_numpy(float))
    rec.update(numpy_arms(frame, ghat_obs))
    if r < TG:
        STATE["true"] = True
        rec["trueg"] = lib_fit(frame)
    print(json.dumps(rec), flush=True)

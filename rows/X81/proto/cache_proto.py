"""Prototype of the unordered-pair cache for fit_fold_mechanisms; compares bit for bit."""
import sys, time, warnings
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
import numpy as np
from cleverly.estimators import _nuisance as nz
from cleverly.estimators import iptw as mod
from cleverly.estimators._nuisance import (FoldMechanisms, KnownPropensity, TiltedPropensity,
    cross_fit_companion, _design_rows, _mechanism_designs, _mechanism_columns)

COUNT = {"fits": 0}

def cached(data, nuisance, *, treatment_learner, missingness_learner, n_jobs=1):
    folds = nuisance.folds
    K = folds.n_folds
    arms = nuisance.arms
    assignment = np.asarray(folds.assignment)
    groups = data.cluster
    recorded = data.treatment_recorded if data.has_missing_treatment else None
    fill = data.arm_codes[0] if recorded is not None else None
    eligible = np.ones(data.n, bool) if recorded is None else np.asarray(recorded, bool)
    est_t = (treatment_learner is not None and nuisance.fits_treatment
             and not isinstance(nuisance.propensity, KnownPropensity))
    held = [folds.test_index(k) for k in range(K)]
    blocks = []  # (name, learner, design, target, mask, predict_designs, classes, columns)
    if est_t:
        blocks.append(("p", treatment_learner, data.mechanism_covariates, data.treatment, eligible,
                       {"g": data.mechanism_covariates}, arms, lambda d: d["g"]))
    if nuisance.treatment_observation is not None:
        blocks.append(("o", missingness_learner, data.covariates, np.asarray(recorded, float),
                       np.ones(data.n, bool), {"pi_a": data.covariates}, None, lambda d: d["pi_a"]))
    if nuisance.missingness is not None:
        design = data.missingness_design() if fill is None else data.treatment_design(missing_as=fill)
        md = _mechanism_designs(data, arms, None, design)
        blocks.append(("m", missingness_learner, design, data.observed.astype(float), eligible,
                       md, None, lambda d: _mechanism_columns(d, arms, None)))
    out = {}
    for name, learner, design, target, mask, pdes, classes, cols in blocks:
        slabs = [None] * K
        # diagonal: the entries _solve_key overwrites; filled with NaN to prove they are unread
        for k in range(K - 1):
            later = tuple(range(k + 1, K))
            own = held[k]
            pred, at_own, _ = cross_fit_companion(
                learner, design, target, data.weights, folds, task="classification",
                predict_designs=pdes,
                companion_designs={key: _design_rows(m, own) for key, m in pdes.items()},
                fit_mask=mask & (assignment != k), groups=groups, clip=(0.0, 1.0),
                classes=classes, n_jobs=n_jobs, only=later)
            COUNT["fits"] += len(later)
            full = cols(pred)
            if slabs[k] is None:
                slabs[k] = np.full_like(full, np.nan)
            for pos, m in enumerate(later):
                slabs[k][held[m]] = full[held[m]]
                comp = cols({key: v[pos] for key, v in at_own.items()})
                if slabs[m] is None:
                    slabs[m] = np.full_like(full, np.nan)
                slabs[m][own] = comp
        out[name] = slabs
    def fill_diag(slabs, prod):
        res = []
        for k, s in enumerate(slabs):
            s = s.copy(); s[held[k]] = DIAG(prod, held[k]); res.append(s)
        return np.stack(res)
    known = (np.stack([nuisance.propensity.values] * K)
             if isinstance(nuisance.propensity, KnownPropensity) else None)
    return FoldMechanisms(
        propensity=fill_diag(out["p"], np.asarray(nuisance.propensity.values)) if "p" in out else known,
        treatment_observation=fill_diag(out["o"], np.asarray(nuisance.treatment_observation)) if "o" in out else None,
        missingness=fill_diag(out["m"], np.asarray(nuisance.missingness)) if "m" in out else None,
    )

DIAG = lambda prod, rows: prod[rows]

def compare(label, build):
    orig = mod.fit_fold_mechanisms
    captured = {}
    def spy(*a, **k):
        r = orig(*a, **k); captured["old"] = r
        captured["new"] = cached(*a, **k); return r
    mod.fit_fold_mechanisms = spy
    r_old = build()
    mod.fit_fold_mechanisms = orig
    old, new = captured["old"], captured["new"]
    K = r_old.nuisance.folds.n_folds
    held = [r_old.nuisance.folds.test_index(k) for k in range(K)]
    for field in ("propensity", "treatment_observation", "missingness"):
        a, b = getattr(old, field), getattr(new, field)
        if a is None and b is None: continue
        off = np.ones(a.shape[:2], bool)
        for k in range(K): off[k, held[k]] = False
        same_off = np.array_equal(a[off], b[off])
        diag_same = np.array_equal(a[~off], b[~off])
        print(f"  {label} {field}: off-diagonal bit-identical={same_off}; diagonal(refit vs production) bit-identical={diag_same}; maxdiff diag={np.max(np.abs(a[~off]-b[~off])):.3g}")
    # end-to-end: run with cached slabs, NaN diagonal
    global DIAG
    for diag_label, diag in (("production", lambda p, r: p[r]), ("nan", lambda p, r: np.full_like(p[r], np.nan))):
        DIAG = diag
        mod.fit_fold_mechanisms = cached
        try:
            r_new = build()
            same = all(np.array_equal(r_old.estimates[k].psi, r_new.estimates[k].psi) and
                       np.array_equal(r_old.estimates[k].influence_curve, r_new.estimates[k].influence_curve)
                       for k in r_old.estimates)
            print(f"  {label} end-to-end with diagonal={diag_label}: estimates and curves bit-identical={same}")
        except Exception as e:
            print(f"  {label} end-to-end with diagonal={diag_label}: raised {type(e).__name__}: {str(e)[:120]}")
        finally:
            mod.fit_fold_mechanisms = orig
    DIAG = lambda p, r: p[r]

from tests.studies import canonical_adaptive_iptw as s
from sklearn.ensemble import RandomForestClassifier
fp = s.draw_frame("p", 1500, 5)
compare("P logistic(correct)", lambda: s.fit_p(fp, 1500, 5, kind="correct"))
compare("P random-forest seeded", lambda: s._estimator(1, treatment=RandomForestClassifier(n_estimators=30, max_depth=4, random_state=3), seed=5)
        .fit(fp, outcome="Y", treatment="A", covariates=list(s.laws.P_COLUMNS)).single())
fm = s.draw_frame("ma", 2000, 5)
compare("MA composite crossfit", lambda: s.fit_ma(fm, 2000, 5, mode="crossfit"))
fc = s.draw_frame("cn", 2000, 5)
compare("CN natural course", lambda: s.fit_cn(fc, 2000, 5))
fm3 = s.draw_frame("m", 2000, 5)
compare("M three-arm", lambda: s.fit_m(fm3, 2000, 5))

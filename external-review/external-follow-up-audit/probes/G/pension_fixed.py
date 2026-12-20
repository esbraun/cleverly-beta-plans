"""Fixed 401(k) examples. No study, no individual output and no declared outcome support."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor


REV = "3738a3a1fe4d75fff00f1ed57e4a8e8b104b621b"
BLOB = "560067b247eab8000b3e4f895cc575a047eecafa"
COLS = "age inc educ fsize marr twoearn pira hown".split()
SEED = 62019
REPEATS = range(62020, 62025)
FOREST = dict(n_jobs=1, min_samples_leaf=10, n_estimators=200, max_features=.5)
FIELDS = ["ate", "radius", "lower", "upper"]
TABLE = np.array([7949., 4516., 3452., 12460.])
NU = "doubly_robust"


def emit(event, **kw):
    print(json.dumps(dict(event=event, **kw), allow_nan=False), flush=True)


def read_data():
    with TemporaryDirectory() as tmp:
        src = Path(tmp) / "pension.rda"
        dst = Path(tmp) / "pension.csv"
        url = f"https://raw.githubusercontent.com/carloscinelli/dml.sensemakr/{REV}/data/pension.rda"
        subprocess.run(["curl", "-fsS", "--max-time", "50", url, "-o", str(src)], check=True)
        oid = subprocess.check_output(["git", "hash-object", str(src)], text=True).strip()
        assert oid == BLOB
        script = (
            "import pyreadr,pandas,sys; "
            "print(pyreadr.__version__, pandas.__version__); "
            "pyreadr.read_r(sys.argv[1])['pension'][sys.argv[3:]].to_csv(sys.argv[2],index=False)"
        )
        versions = subprocess.check_output(
            ["uv", "run", "--quiet", "--no-project", "--python", "3.13", "--with", "pyreadr",
             "--with", "pandas", "python", "-c", script, str(src), str(dst), "net_tfa", "e401", *COLS],
            cwd=tmp, timeout=180, text=True,
        )
        f = pd.read_csv(dst).rename(columns={"net_tfa": "y", "e401": "a"})
    assert f.shape == (9915, 10) and np.isfinite(f.to_numpy(float)).all()
    a, y = f.a.to_numpy(float), f.y.to_numpy(float)
    assert set(a) == {0, 1} and a.sum() == 3682
    raw = y[a == 1].mean() - y[a == 0].mean()
    emit("data", sha=oid, revision=REV, pyreadr_pandas=versions.strip(),
         eligibility_counts=[int(sum(a == k)) for k in (0, 1)], covariates=COLS,
         crude_dollars=raw, article_crude_dollars=19559, forest=FOREST)
    assert abs(raw - 19559) <= 1
    return f, a, y


def close(x, y):
    return bool(np.allclose(x, y, rtol=1e-10, atol=1e-8))


def tmle(f, a, y):
    from cleverly.estimators import TMLE
    from cleverly.sensitivity import omitted_variable_bounds, sensitivity_elements

    emit("start", seed=SEED, cross_fit=False, declared_q_bounds=None)
    fit = TMLE(outcome_learner=RandomForestRegressor(**FOREST, random_state=SEED),
               treatment_learner=RandomForestClassifier(**FOREST, random_state=SEED),
               cross_fit=False, estimands=["ate"], simultaneous=False, random_state=SEED)
    result = fit.fit(f, treatment="a", outcome="y", covariates=COLS).single()
    est = result["ate"]
    emit("fit", family=result.config.family, cross_fit=result.config.cross_fit,
         folds=result.config.n_folds, psi=est.psi, inference=est.inference,
         support=est.support.label, reason=est.support.reason, row=est.support.row)
    assert not result.config.cross_fit and result.config.family == "gaussian"
    assert np.array_equal(a, result.data.treatment) and np.array_equal(y, result.data.outcome)
    assert np.all(result.data.weights == 1)
    repeat, = result.repeats
    nu = repeat.nuisance
    target = repeat.fluctuations["mean"].targeted
    scale = nu.scaler
    # Work directly in dollars. The fit's internal affine map does not declare population support.
    q0, q1 = [scale.lower + (scale.upper - scale.lower)*target.arms[k] for k in (0., 1.)]
    psi = (q1-q0).mean()
    sigma = np.mean((y - np.where(a == 1, q1, q0))**2)
    raw = nu.propensity.values[:, list(nu.propensity.arms).index(1.)]
    gmin = 5/(np.sqrt(len(y))*np.log(len(y)))
    assert close(result.config.g_bounds, [gmin, 1-gmin])
    p = np.clip(raw, gmin, 1-gmin)
    alpha = np.where(a == 1, 1/p, -1/(1-p))
    plugin = np.mean(alpha**2)
    moment = np.mean(2/(p*(1-p)) - alpha**2)
    emit("independent", psi=psi, sigma2=sigma, nu2=moment, plugin_mutant=plugin,
         g_bounds=list(result.config.g_bounds), clipped=int((raw != p).sum()))
    el = sensitivity_elements(result, "ate", nu2_estimator=NU)
    assert sigma > 0 and moment > 0
    scale_product = np.sqrt(sigma*moment)
    checks = dict(ate=close(psi, est.psi), representer=close(alpha, el.riesz_representer),
                  sigma2=close(sigma, el.sigma2), nu2=close(moment, el.nu2),
                  max_bias=close(scale_product, el.max_bias), method=(el.nu2_estimator == NU),
                  plugin_distinct=not close(plugin, el.nu2))
    emit("elements", sigma2=el.sigma2, nu2=el.nu2, max_bias=el.max_bias, checks=checks)
    radii = []
    for cy, cd in [(0., .03), (.04, 0.), (.04, .03), (.08, .03)]:
        b = omitted_variable_bounds(result, "ate", cf_y=cy, cf_d=cd, rho=1., nu2_estimator=NU)
        radius = np.sqrt(sigma*cy) * np.sqrt(moment*cd/(1-cd))
        expected = np.array([psi, radius, psi-radius, psi+radius])
        observed = np.array([b.psi, b.bias, b.lower, b.upper])
        bad = np.sqrt(sigma*moment*cy*cd)
        match = close(observed, expected) and close(b.max_bias, scale_product) and (
            b.nu2_estimator == NU and b.inference == est.inference)
        control = (not close(bad, b.bias)) if cy*cd else None
        checks[f"{cy},{cd}"] = match and control is not False
        emit("bound", cf_y=cy, cf_d=cd, fields=FIELDS, observed=observed.tolist(),
             expected=expected.tolist(), match=match, dropped_denominator=bad, separated=control,
             dollars_minus_table=(observed-TABLE).tolist() if (cy, cd) == (.04, .03) else None)
        radii.append(b.bias)
    checks["zero_then_growth"] = bool(radii[0] == radii[1] == 0 < radii[2] < radii[3])
    emit("complete", mode="tmle", fits=1, checks=checks, table=TABLE.tolist())
    assert all(checks.values())


def predict(x, a, y, seed):
    # Permuted balanced labels, disjoint training and validation sets in each split.
    groups = np.random.default_rng(seed).permutation(np.arange(len(y)) % 5)
    pred = np.full((3, len(y)), np.nan)
    for k in range(5):
        train, test = groups != k, groups == k
        assert test.sum() == 1983 and np.isnan(pred[:, test]).all()
        for j, (use, response) in enumerate([(train, a), (train & (a == 0), y), (train & (a == 1), y)]):
            assert not (use & test).any()
            model = RandomForestRegressor(**FOREST, random_state=seed*100 + 3*k + j)
            model.fit(x[use], response[use])
            pred[j, test] = model.predict(x[test])
    assert np.isfinite(pred).all() and np.all((pred[0] >= 0) & (pred[0] <= 1))
    return pred


def reference(x, a, y, seed):
    raw, q0, q1 = predict(x, a, y, seed)
    p = np.clip(raw, .01, .99)
    alpha = a/p - (1-a)/(1-p)
    resid = y - np.where(a == 1, q1, q0)
    score = q1 - q0 + alpha*resid
    psi = score.mean()
    s = resid**2
    v = 2*(1/p + 1/(1-p)) - alpha**2
    sigma, unadjusted = s.mean(), v.mean()
    floor = 1/(a.mean()*(1-a.mean()))
    # Match the cited R code: floor the point moment after centering its score.
    moment = max(unadjusted, floor)
    radius = np.sqrt(sigma*moment*.04*.03/.97)
    center = np.array([psi, radius, psi-radius, psi+radius])
    dpsi = score - psi
    db = radius/2 * ((s-sigma)/sigma + (v-unadjusted)/moment)
    influence = np.array([dpsi, db, dpsi-db, dpsi+db])
    se = np.sqrt(np.mean(influence**2, axis=1)/len(a))
    # Separate arm arithmetic and a deliberate sign error.
    treated = np.mean(q1 + a*(y-q1)/p)
    control = np.mean(q0 + (1-a)*(y-q0)/(1-p))
    checks = [close(psi, treated-control), not close(psi, treated+control),
              not close(radius, np.sqrt(sigma*moment*.04*.03))]
    emit("repeat", seed=seed, clipped=int((p != raw).sum()), sigma2=sigma, nu2_raw=unadjusted,
         floor=floor, floor_used=bool(moment > unadjusted), nu2=moment,
         raw_radius=np.sqrt(sigma*unadjusted*.04*.03/.97) if unadjusted > 0 else None,
         fields=FIELDS, values=center.tolist(), se=se.tolist(), arm_difference=treated-control,
         arm_sum_mutant=treated+control, checks=checks)
    return center, se, all(checks)


def npm(f, a, y):
    x = f[COLS].to_numpy(float)
    rows = [reference(x, a, y, seed) for seed in REPEATS]
    points, errors = [np.array([r[j] for r in rows]) for j in (0, 1)]
    median = np.median(points, axis=0)
    se = np.sqrt(np.median(errors**2 + (points-median)**2, axis=0))
    limits = median[2:] + np.array([-1, 1])*1.6448536269514722*se[2:]
    checks = [r[2] for r in rows]
    emit("complete", mode="npm", seeds=list(REPEATS), folds=5, fields=FIELDS, median=median.tolist(),
         table=TABLE.tolist(), dollars_minus_table=(median-TABLE).tolist(), se=se.tolist(),
         table_ate_radius_se=[1245, 336], outer_limits=limits.tolist(), table_outer_limits=[1383, 14630],
         short_interval=(median[0] + np.array([-1, 1])*1.959963984540054*se[0]).tolist(),
         table_short_interval=[5509, 10388], controls=checks,
         no_between_split_se=np.sqrt(np.median(errors**2, axis=0)).tolist())
    assert all(checks)


if __name__ == "__main__":
    mode, = sys.argv[1:]
    {"tmle": tmle, "npm": npm}[mode](*read_data())

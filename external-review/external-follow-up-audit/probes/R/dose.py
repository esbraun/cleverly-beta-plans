"""X158-F2 and F6 excluded pilot only. Run per briefs/R-dose-pilot.md."""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from hashlib import sha1
import json
import multiprocessing
import os
from pathlib import Path
import resource
import subprocess
import sys
import time
import warnings

import numpy as np
from scipy.special import expit, roots_hermitenorm
from sklearn.linear_model import LogisticRegression

import cleverly
from cleverly.msm import MSM
import cleverly.estimators.dose_response as engine
from cleverly.dose_response import density_breaks, target_pair
from cleverly.learners.density import bin_edges, default_density_bins

PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
ARCHIVE = Path(__file__).resolve().parents[3] / "library-audit-2026-12-06/evidence/X158"
GRID = {
    "coarse": (1.5, 2.5, 3.5),
    "wrong": (1.5, 2.5, 3.5),
    "fine": tuple(map(float, np.linspace(1.5, 3.5, 41))),
    "uneven": (1.5, 1.55, 3.5),
}
A1 = ("alarm-a-2000", "alarm-a-4000", "contrast", "milder")
REPS = 7


def sources(root):
    global common, law, hazard_learner
    sys.path.insert(0, str(root))
    sys.path.insert(0, str(ARCHIVE / "probes"))
    sys.path.insert(0, str(ARCHIVE / "studies/a1"))
    import common
    import law
    from tests.studies.dose_response import hazard_learner
    assert Path(law.__file__).resolve() == ARCHIVE / "studies/a1/law.py"
    assert Path(common.__file__).resolve() == ARCHIVE / "probes/common.py"
    assert Path(law.L.__file__).resolve() == root / "tests/studies/dose_response_law.py"


def cell_for(name):
    if name == "milder":
        return replace(law.CELLS["alarm-a-2000"], name=name, b=0.5)
    return law.CELLS[name]


def theta(a, contrast, degree):
    x, w = roots_hermitenorm(degree)
    w = w / w.sum()
    a = a[:, None]
    if contrast:
        return expit(-.3 + .9*np.sin(1.1*(a-1.5)) + (.8+.1*a)*np.sqrt(.74)*x) @ w
    s = -.5 + .6*np.sin(a) + .5*x
    return (.6*expit(s) + .4*expit(s-.4)) @ w


def project(a, mass, values):
    design = np.column_stack([np.ones_like(a), a])
    return np.linalg.solve((design.T * mass) @ design, (design.T * mass) @ values)


def truth(name, degree):
    # No estimator, sampler, shipped kernel or registered truth functions.
    x, w = np.polynomial.legendre.leggauss(degree)
    if name in GRID:
        a = np.array(GRID[name])
        mass = np.diff(np.r_[a[0], (a[:-1]+a[1:])/2, a[-1]])
        return dict(integral=project(x+2.5, w, theta(x+2.5, False, degree)).tolist(),
                    legacy=project(a, mass, theta(a, False, degree)).tolist())
    cell = cell_for(name)
    rows = []
    for h, d in cell.curve().pairs:
        left, right = max(-1., (cell.support[0]-d)/h), min(1., (cell.support[1]-d)/h)
        z = left + (right-left)*(x+1)/2
        kernel = (1-z*z)*w*(right-left)*.375
        # Intercept of a local linear fit in z, including truncated windows.
        m0, m1, m2 = kernel.sum(), kernel @ z, kernel @ (z*z)
        mass = kernel*(m2-m1*z)/(m0*m2-m1*m1)
        assert abs(mass.sum()-1) < 1e-12 and abs(mass @ z) < 1e-12
        rows.append([h, d, float(mass @ theta(d+h*z, name == "contrast", degree))])
    return dict(smooth=rows)


def estimate(r):
    lo, hi = r.plugin_interval
    if r.supplies_inference:
        assert r.ci == (lo, hi) and r.std_error == r.plugin_std_error
    return dict(psi=float(r.psi), se=float(r.plugin_std_error), ci=[float(lo), float(hi)],
                label=r.support.label, inference=r.inference, issued=bool(r.supplies_inference))


def msm(name, seed, fitseed):
    frame = common.law(8000, seed)
    study = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(
        outcome="Y", treatment="A", adjustment=["W1", "W2"], treatment_kind="continuous"))
    q = LogisticRegression(max_iter=5000) if name == "wrong" else law.OracleQ()
    r = study.estimate(cleverly.MSMProjection(MSM.linear(doses=GRID[name])),
                       outcome_learner=q, treatment_learner=hazard_learner(2),
                       random_state=fitseed, n_folds=5)
    return dict(rows=[estimate(r[k]) for k in ("msm[(intercept)]", "msm[a]")])


def expected(frame, cell, at):
    x, z = frame.W1.to_numpy(), frame.W2.to_numpy()
    if at.ndim > 1:
        x, z = x[:, None], z[:, None]
    if cell.law == "contrast":
        u = frame.W3.to_numpy().reshape(x.shape)
        mu = 2.5 + .7*np.tanh(x) + .4*np.tanh(z-u)
        sd = 1.5
        eta = -.3 + .9*np.sin(1.1*(at-1.5)) + (.8+.1*at)*(.7*x-.5*u)
    else:
        mu = 2.5 + cell.b*x - .5*z
        sd = 1.
        eta = -.5 + .6*np.sin(at) + .5*x - .4*z
    return expit(eta), np.exp(-.5*((at-mu)/sd)**2)/(sd*np.sqrt(2*np.pi))


def curve(name, seed):
    cell = cell_for(name)
    f, spec, n = cell.sample(seed), cell.curve(), cell.n
    a, y = f.A.to_numpy(), f.Y.to_numpy()
    edges = bin_edges(a, default_density_bins(n))
    if name == "contrast":
        q, hazard = law.ContrastQ(), law.ContrastHazard(edges=edges)
    else:
        q, hazard = law.OracleQ(), law.OracleHazard(edges=edges, b=cell.b)
    model = engine.DoseResponseTMLE(spec, outcome_learner=q, treatment_learner=hazard,
                                    random_state=seed, fluctuation="logistic")
    original = engine.fit_nuisances
    captured = []

    def keep(*args, **kwargs):
        nuisance = original(*args, **kwargs)
        captured.append(nuisance)
        return nuisance

    engine.fit_nuisances = keep
    try:
        result = model.fit(f, treatment="A", outcome="Y", covariates=cell.covariates())
    finally:
        engine.fit_nuisances = original
    nuisance, = captured
    density = nuisance.density
    assert np.array_equal(density.edges, edges)
    rule = spec.quadrature(density_breaks(edges))
    keep_nodes = rule.used()
    nodes, weights = rule.nodes[keep_nodes], rule.weights[:, keep_nodes]
    qo, go = expected(f, cell, a)
    qn, gn = expected(f, cell, nodes[None, :])
    qdiff = max(np.max(abs(nuisance.outcome.observed-qo)),
                np.max(abs(nuisance.node_predictions.block(np.arange(n), 0, rule.n_nodes)[:, keep_nodes]-qn)))
    assert qdiff <= 1e-10, qdiff
    g = density.density_at(a)
    g_nodes = np.column_stack([density.density_at(np.full(n, t)) for t in nodes])
    support = {(p.bandwidth, p.dose): p for p in result.pair_support}
    obs_w2 = np.zeros(n)
    rows = []
    for (h, d), mass in zip(spec.pairs, weights, strict=True):
        r = result.estimate(h, d)
        p = support[h, d]
        w = spec.weight(h, d, a)
        n_window = int(np.count_nonzero(w))
        assert p.rows == n_window, (p.rows, n_window)
        obs_w2 += w*w
        u = mass != 0
        wn = spec.weight(h, d, nodes[u])
        assert np.all(g[w != 0] > 0) and np.all(g_nodes[:, u] > 0)
        H = np.divide(w, g, out=np.zeros(n), where=w != 0)
        args = (w, wn, mass[u], np.ones(n))
        t = target_pair(y, qo, qn[:, u], H, *args, fluctuation="logistic")
        diff = abs(t.psi-r.psi)
        assert diff <= 1e-10, diff
        bad = target_pair(y, qo, qn[:, u], w, *args, fluctuation="logistic")
        inverse = ((mass[u] * wn) / g_nodes[:, u]).sum()
        kish = n*n*abs(mass).sum()**2 / inverse
        kd = abs(kish/p.kish-1)
        assert kd <= 1e-9, kd
        plug, resid = qn[:, u] @ mass[u], H*(y-qo)
        step = plug + resid
        rows.append(dict(h=h, d=d, **estimate(r), kish=float(p.kish), window=int(p.rows),
                         window_check=n_window, reason=r.support.reason,
                         below=bool(p.below_floor), capped=int(p.capped_rows),
                         os=float(step.mean()), os_se=float(step.std(ddof=1)/np.sqrt(n)),
                         noR=float(plug.mean()), flip=float((plug-resid).mean()),
                         retarget=float(diff), no_density=float(abs(bad.psi-r.psi)),
                         kish_error=float(kd)))
    # Original A1 weighted median density check across observed doses and used nodes.
    err = np.r_[abs(g/go-1), abs(g_nodes/gn-1).ravel()]
    mass = np.r_[obs_w2/go**2, ((weights**2).sum(axis=0)/gn**2).ravel()]
    idx = np.argsort(err, kind="stable")
    cdf = np.cumsum(mass[idx])
    med = float(err[idx[np.searchsorted(cdf, cdf[-1]/2)]])
    # Displace the density by 50% without refitting. Compare against the same truth.
    bad_mass = float(mass[np.r_[abs(1.5*g/go-1), abs(1.5*g_nodes/gn-1).ravel()] < .1].sum()/cdf[-1])
    return dict(rows=rows, qdiff=float(qdiff), density_error=med, wrong_density_in_band=bad_mass)


def pilot(task):
    name, i = task
    first = 8158000 + (0 if name in GRID else 100*(1+A1.index(name)))
    seed = first + i
    fitseed = 8158900+i if name in GRID else seed
    t = time.monotonic()
    rec = dict(kind="pilot", cell=name, i=i, seed=seed, fitseed=fitseed)
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        try:
            result = msm(name, seed, fitseed) if name in GRID else curve(name, seed)
            rec.update(result)
        except Exception as ex:
            rec["error"] = f"{type(ex).__name__}: {ex}"[:600]
    rec.update(seconds=time.monotonic()-t,
               process_peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
               warnings=sorted(set(f"{v.category.__name__}: {v.message}"[:400] for v in seen)))
    return rec


def write(record):
    print(json.dumps(record, allow_nan=False), flush=True)


def main(root):
    assert subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip() == PIN
    assert Path(cleverly.__file__).resolve().is_relative_to(root / "src")
    for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        assert os.environ[key] == "1"
    for name, blob in (("probes/common.py", "a014e0ab861e63743b5021ffe91c0ed4ae4acec9"),
                       ("studies/a1/law.py", "9471724237e5e48d7e1893014b8ebd7723ccfa11")):
        data = (ARCHIVE / name).read_bytes()
        assert sha1(b"blob %d\0" % len(data) + data).hexdigest() == blob
    sources(root)
    failed = 0
    for name in (*GRID, *A1):
        low, high = truth(name, 80), truth(name, 160)
        delta = max(float(np.max(abs(np.asarray(low[k])-high[k]))) for k in high)
        assert delta < 1e-10, delta
        write(dict(kind="truth", cell=name, expected=high, max_change=delta))
    for name in (*GRID, *A1):
        # Fresh group for comparable process high-water readings and isolation by cell.
        t = time.monotonic()
        with ProcessPoolExecutor(max_workers=7, mp_context=multiprocessing.get_context("spawn"),
                                 initializer=sources, initargs=(root,)) as pool:
            for record in pool.map(pilot, [(name, i) for i in range(REPS)]):
                write(record)
                failed += int("error" in record)
        write(dict(kind="group", cell=name, seconds=time.monotonic()-t))
    write(dict(kind="end", attempts=REPS*(len(GRID)+len(A1)), failed=failed))
    return int(failed != 0)


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "pilot":
        raise SystemExit("only excluded pilot mode exists")
    raise SystemExit(main(Path(sys.argv[2]).resolve()))

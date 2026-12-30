"""Run with the source and repository root on the import path."""
from pathlib import Path
import sys
from types import SimpleNamespace as NS
import numpy as np

here = Path(__file__).resolve().parent
review = here.parents[1] / "evidence-review/rev4"
sys.path.insert(0, str(review))
import h
from scipy.linalg import qr


def parts(X, w=None, mass=None):
    n, p = X.shape
    m = NS(model=NS(design=X[:, None], link="identity",
                    weights=(np.ones(n) if mass is None else mass)[:, None]),
           projection=NS(beta=np.zeros(p)))
    return h.fparts(NS(weights=np.ones(n) if w is None else w), m)


def boundary():
    for case in ("read", "bridge", "declared", "condition", "extra"):
        for factor in (0, .99, 1, 1.01):
            delta = factor * 1e-9
            for _ in range(4):
                X = np.array([[1., 0], [0, 1], [.5, .5*delta]])
                if case == "read":
                    X = np.array([[1., delta], [1., 1.]])
                if case in ("declared", "condition", "extra"):
                    X = np.pad(X, ((0, 2), (0, 2)))
                    X[-2:, -2:] = {
                        "declared": [[1, 0], [1, .0001]],
                        "condition": [[1, 1], [1, 1.0001]],
                        "extra": [[1, 1], [1, 1.00001]],
                    }[case]
                A = X / abs(X).max(0)
                tau = max(1e-9, 100*np.finfo(float).eps*np.linalg.cond(A))
                delta = factor*tau
            g, _, on = parts(X)
            inv = np.linalg.inv(A[qr(A.T, mode="r", pivoting=True)[1][:A.shape[1]]])
            row = inv[0] if case == "read" else (A @ inv)[2]
            ratio = np.sort(abs(row))[-2]/abs(row).max()
            seen = on[1, 0, 0] if case == "read" else g[0, 0] == g[1, 0]
            print(case, factor, float(tau), float(ratio/tau), bool(seen))
            assert seen == (ratio > tau)


def flags(P, v, y, a):
    lab = P[0][:, 0]
    assert len(set(zip(lab, v))) == len(set(lab)) == 2
    return tuple(h.flagged(P, j, y, a) for j in (0, 1))


def twins():
    rng = np.random.default_rng(3857200)
    transforms = [np.vstack([np.eye(4)[:2], rng.normal(size=(2, 4))]) for _ in range(24)]
    stats = {}
    errors = []
    for i in range(6):
        r = np.random.default_rng(938500+i)
        a, v = r.integers(2, size=(2, 400))
        w = r.random(400)
        hot = (a == 1) & (v == 1) & (w > .5)
        y = np.where(hot, 1000*r.binomial(1, .01, 400), r.gamma(2, 2.5, 400))
        z = r.uniform(-1, 1, 400)
        for flat in (True, False):
            y[hot] = 0 if flat else np.arange(1, hot.sum()+1)
            df = h.pd.DataFrame(dict(A=a, V=v, W=w, Z=z, Y=y))
            def run(name, X):
                t = tuple("abcdefghij"[:X.shape[1]])
                fit = h.fit(df, lambda l, t, h: X, t)
                m = h.C["m"]
                assert np.array_equal(m.model.design[:, 0], X)
                ans = flags(h.fparts(h.C["d"], m), v, y, a)
                assert ans == (False, flat), (i, name, flat, ans)
                stats.setdefault(name, []).append([
                    flat, *ans, np.linalg.cond(X/abs(X).max(0)),
                    *(fit.estimates[f"msm_regimen[{j}]"].supplies_inference for j in t[:2])])
                return m.projection.beta.copy()
            D = np.c_[np.ones(400), v]
            X = np.c_[D, D*z[:, None]]
            beta = run("lines", X)
            poly = np.c_[X, D*z[:, None]**2]
            run("quadratic", poly)
            run("spline", np.c_[poly, D*z[:, None]**3, D*np.maximum(z[:, None], 0)**3])
            for step in (.001, .0001):
                run(str(step), np.c_[D, D*(1+step*z[:, None])])
            run("scaled", X*[1, .01, 100, 1])
            # Restore the same fitted step before varying only the helper inputs.
            run("restore", X)
            wt = np.geomspace(1e-4, 1e4, len(v))
            for mass in (wt, wt[::-1]):
                P = parts(X*np.geomspace(1e-6, 1e6, 4), wt, mass)
                assert flags(P, v, y, a) == (False, flat)
            if not i:
                for T in transforms:
                    assert np.linalg.matrix_rank(T) == 4
                    gamma = run("random", X @ T)
                    errors.append(abs(beta-T @ gamma))
    print("case fits flat low difference max_scaled_cond shown_low shown_difference")
    for name, rows in stats.items():
        s = np.sum(rows, axis=0)
        print(name, len(rows), *s[:3].astype(int), max(r[3] for r in rows), *s[4:].astype(int))
    print("max absolute mapped coefficient discrepancies", np.max(errors, axis=0))
    print("24 weighted support checks passed")


def frozen():
    import fresh
    import attack_models
    import csv
    fresh.projection = attack_models.projection = h.fparts
    path = here / "checks.csv"
    rows = {}
    if path.exists():
        with path.open() as f:
            for case, i, *data in csv.reader(f):
                rows[case, int(i)] = list(map(int, data))
    with path.open("a", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        for case in fresh.cost + fresh.events + fresh.smooth + ["opposite", "opposite-smooth"]:
            for i in range(60):
                if (case, i) not in rows:
                    if case.startswith("opposite"):
                        data = attack_models.challenge(i, case.endswith("smooth"))
                    else:
                        data = fresh.trial(case, i)[:-1]
                    rows[case, i] = list(map(int, data))
                    writer.writerow([case, i, *rows[case, i]])
                    out.flush()
                data = rows[case, i]
                if case.startswith("opposite"):
                    assert data[0] and data[2:] == [1, 0, 1]
                else:
                    exp, old, actual, shown, hit, base, bexp, empty = data
                    assert actual == (exp and case != "small") and base == bexp, (case, i, data)
                    if case in fresh.smooth:
                        assert shown and not actual
            total = np.sum([rows[case, i] for i in range(60)], axis=0)
            print(case, *total, flush=True)
            if case not in fresh.smooth:
                assert total[0]


if __name__ == "__main__":
    if "boundary" in sys.argv:
        boundary()
    elif "review" in sys.argv:
        from contextlib import redirect_stdout
        from io import StringIO
        import runpy
        sys.argv = sys.argv[:1]
        for name in ("centred", "rest"):
            with redirect_stdout(StringIO()) as out:
                runpy.run_path(str(review / (name + ".py")))
            print(out.getvalue(), flush=True)
            assert out.getvalue().splitlines() == (review / (name + ".out")).read_text().splitlines()
        boundary()
    elif "frozen" in sys.argv:
        frozen()
    else:
        boundary()
        twins()

import numpy as np


def zero(g, w, rows):
    use = rows[w[rows] > 0]
    return bool(use.size and not np.any(g[use] > 0))


if __name__ == "__main__":
    from check import fit, DummyClassifier, LogisticRegression

    class Truth(LogisticRegression):
        def predict_proba(self, X):
            x = np.asarray(X)[:, 0]
            p = 1/(1+4*np.exp(-.5*x))
            if t == "atc":
                p = 1-p
            return np.column_stack([1-p, p])

    x, b = np.polynomial.hermite.hermgauss(64)
    x *= np.sqrt(2)
    p = 1/(1+4*np.exp(-.5*x))
    for t in ("att", "atc"):
        d = 1/(1+np.exp(.3-.8*x))-1/(1+np.exp(.8-.8*x))
        print(t, "truth", np.average(d, weights=b*p))
        for g in (DummyClassifier(strategy="most_frequent"), Truth()):
            f, m, _ = fit(0, t, g, cross_fit=False, calibrate_propensity=False)
            a = f.nuisance.propensity.values[:, int(t == "att")]
            assert np.allclose(a, 0 if not m else 1/(1+4*np.exp(
                -.5*np.random.default_rng([419170936, 0, 59, 3]).normal(size=500))))
            print(m, zero(a, np.ones(500), np.arange(500)), f[t].psi, f[t].ci)

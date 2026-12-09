"""Group A: independent re-statement of the synthetic.py structural laws (typed from the
docstrings/code, no import of the module's DGP objects).  Imported by p21+ probes."""
import numpy as np

def expit(x):
    return 1.0 / (1.0 + np.exp(-x))

class Spec:
    def __init__(self, name, nlat, ncov, g, q, family="gaussian", noise=1.0, phi=None,
                 miss=None, inter=None, cluster=None):
        self.__dict__.update(locals()); del self.__dict__["self"]

    def latent(self, n, rng):
        w = rng.normal(size=(n, self.nlat))
        if self.cluster:
            k = self.cluster
            cl = np.arange(n) // k
            w[:, -1] = rng.normal(size=cl.max() + 1)[cl]
        return w

    def simulate(self, n, rng):
        """Observed-data draw from the restated law."""
        w = self.latent(n, rng)
        g = self.g(w)
        a = (rng.random(n) < g).astype(float)
        z = None
        if self.inter is not None:
            pz = np.where(a == 1, self.inter(w, 1.0), self.inter(w, 0.0))
            z = (rng.random(n) < pz).astype(float)
            m = np.empty(n)
            for av in (0.0, 1.0):
                for zv in (0.0, 1.0):
                    k = (a == av) & (z == zv)
                    m[k] = self.q(w, av, zv)[k]
        else:
            m = np.where(a == 1, self.q(w, 1.0, None), self.q(w, 0.0, None))
        if self.family == "binomial":
            y = (rng.random(n) < m).astype(float)
        elif self.family == "beta":
            y = rng.beta(self.phi * m, self.phi * (1 - m))
        else:
            y = m + self.noise * rng.normal(size=n)
        d = None
        if self.miss is not None:
            pi = np.where(a == 1, self.miss(w, 1.0), self.miss(w, 0.0))
            d = (rng.random(n) < pi).astype(float)
        return w, a, z, y, d

def lin_q(effect=1.5):
    return lambda w, a, z: 2.0 + effect * a + w[:, 0] + 0.5 * w[:, 1] - 0.8 * w[:, 2] + 0.4 * w[:, 3]

def nl_u(w):
    return 0.6 * w[:, 0] - 0.4 * w[:, 1] ** 2 + 0.5 * w[:, 1] * w[:, 2] + 0.3 * (w[:, 3] > 0)

def nl_g(w):
    return 0.05 + 0.9 * expit(nl_u(w))

def nl_q(w, a, z):
    b = 1 + 0.8 * np.sin(1.5 * w[:, 0]) + 0.6 * w[:, 1] ** 2 - 0.5 * w[:, 2] * w[:, 3] + 0.4 * np.abs(w[:, 3])
    return b + a * (2.0 + 0.7 * w[:, 0] - 0.5 * (w[:, 1] > 0))

def nlb_q(w, a, z):
    b = (-0.5 + 0.8 * np.sin(1.5 * w[:, 0]) + 0.5 * np.tanh(w[:, 1] ** 2 - 1) - 0.4 * np.tanh(w[:, 2] * w[:, 3])
         + 0.3 * np.tanh(np.abs(w[:, 3])))
    return expit(b + a * (0.9 + 0.4 * np.tanh(w[:, 0]) - 0.3 * (w[:, 1] > 0)))

def mo_parts(strength=1.0):
    e = strength - 1.0
    g = lambda w: expit(0.4 * w[:, 0] - 0.3 * w[:, 1])
    def q(w, a, z):
        lin = 1 + 1.2 * a + 0.9 * w[:, 0] + 0.6 * w[:, 1] - 0.4 * w[:, 2]
        return lin + e * (1.1 * np.tanh(1.5 * w[:, 0]) + 0.8 * w[:, 1] ** 2 - 0.9 * a * w[:, 0])
    miss = lambda w, a: expit(1.2 + 0.6 * a - (0.8 + 0.6 * e) * w[:, 0] + 0.3 * w[:, 2])
    return g, q, miss

def specs():
    S = {}
    S["linear_ate"] = Spec("linear_ate", 4, 4, lambda w: expit(0.3 * w[:, 0] - 0.2 * w[:, 1] + 0.1 * w[:, 2]), lin_q())
    S["linear_ate_e2"] = Spec("linear_ate_e2", 4, 4, lambda w: expit(0.3 * w[:, 0] - 0.2 * w[:, 1] + 0.1 * w[:, 2]), lin_q(2.0))
    S["nonlinear_ate"] = Spec("nonlinear_ate", 4, 4, nl_g, nl_q)
    S["nonlinear_bounded"] = Spec("nonlinear_bounded", 4, 4, nl_g, nlb_q, family="beta", phi=12.0)
    for s in (3.0, 1.5):
        S[f"weak_overlap_s{s:g}"] = Spec("wo", 3, 3, (lambda s: lambda w: expit(s * w[:, 0] + 0.7 * s * w[:, 1]))(s),
                                     lambda w, a, z: 1 + a + 1.5 * w[:, 0] + w[:, 1] + 0.5 * w[:, 2])
    S["instrument"] = Spec("instrument", 3, 3, lambda w: expit(0.8 * w[:, 0] + 1.5 * w[:, 1]),
                           lambda w, a, z: 1 + a + 1.5 * w[:, 0] + 0.8 * w[:, 2])
    for st in (1.0, 2.0):
        g, q, m = mo_parts(st)
        S[f"missing_outcome_s{st:g}"] = Spec("mo", 3, 3, g, q, miss=m)
        S[f"missing_outcome_bounded_s{st:g}"] = Spec("mob", 3, 3, g,
            (lambda q: lambda w, a, z: 0.06 + 0.88 * expit(0.7 * (q(w, a, z) - 1.8)))(q), family="beta", phi=12.0, miss=m)
    bo_g = lambda w: expit(0.4 * w[:, 0] - 0.3 * w[:, 1] + 0.2 * w[:, 2])
    bo_q = lambda w, a, z: expit(-0.6 + 0.9 * a + 0.7 * w[:, 0] - 0.5 * w[:, 1] + 0.4 * w[:, 2])
    S["binary_outcome"] = Spec("bo", 3, 3, bo_g, bo_q, family="binomial")
    S["missing_outcome_binary"] = Spec("mob", 3, 3, bo_g, bo_q, family="binomial",
                                       miss=lambda w, a: expit(1.0 + 0.5 * a - 0.9 * w[:, 0] + 0.4 * w[:, 1]))
    def cde_q(w, a, z):
        return 0.5 + 0.9 * a + 1.4 * z + 0.6 * a * z + 0.8 * w[:, 0] - 0.5 * w[:, 1] + 0.3 * w[:, 2]
    S["cde"] = Spec("cde", 3, 3, lambda w: expit(0.3 * w[:, 0] + 0.2 * w[:, 1]), cde_q,
                    inter=lambda w, a: expit(-0.3 + 1.1 * a + 0.5 * w[:, 0] - 0.4 * w[:, 2]))
    for sl in (1.5, 0.5):
        S[f"heterogeneous_s{sl:g}"] = Spec("het", 2, 2, lambda w: expit(1.2 * w[:, 0] - 0.3 * w[:, 1]),
            (lambda sl: lambda w, a, z: 0.5 + 0.7 * w[:, 0] + 0.4 * w[:, 1] + a * (1 + sl * w[:, 0]))(sl))
    cg = lambda w: expit(0.3 * w[:, 0] + 0.6 * w[:, 1])
    for k in (10, 4):
        S[f"clustered_gaussian_k{k}"] = Spec("clg", 3, 2, cg,
            lambda w, a, z: 1 + a + 0.8 * w[:, 0] + 0.5 * w[:, 1] + 1.5 * w[:, 2] + 2 * a * w[:, 2], cluster=k)
        S[f"clustered_binomial_k{k}"] = Spec("clb", 3, 2, cg,
            lambda w, a, z: expit(-0.4 + 0.8 * a + 0.5 * w[:, 0] + 0.3 * w[:, 1] + 0.6 * w[:, 2] + 8 * a * w[:, 2]),
            family="binomial", cluster=k)
    S["biased_population"] = Spec("bs", 2, 2, lambda w: expit(0.4 * w[:, 0] - 0.3 * w[:, 1]),
                                  lambda w, a, z: 1 + w[:, 0] + 0.5 * w[:, 1] + a * (1 + 1.2 * w[:, 0]))
    return S

def call_generator(key, n, seed):
    """Map a spec key to the library generator call (data only is used for law checks)."""
    import cleverly.datasets.synthetic as s
    table = {
        "linear_ate": lambda: s.make_linear_ate(n, seed=seed),
        "linear_ate_e2": lambda: s.make_linear_ate(n, seed=seed, effect=2.0),
        "nonlinear_ate": lambda: s.make_nonlinear_ate(n, seed=seed),
        "nonlinear_bounded": lambda: s.make_nonlinear_bounded(n, seed=seed),
        "weak_overlap_s3": lambda: s.make_weak_overlap(n, seed=seed),
        "weak_overlap_s1.5": lambda: s.make_weak_overlap(n, seed=seed, strength=1.5),
        "instrument": lambda: s.make_instrument(n, seed=seed),
        "missing_outcome_s1": lambda: s.make_missing_outcome(n, seed=seed),
        "missing_outcome_s2": lambda: s.make_missing_outcome(n, seed=seed, strength=2.0),
        "missing_outcome_bounded_s1": lambda: s.make_missing_outcome_bounded(n, seed=seed, strength=1.0),
        "missing_outcome_bounded_s2": lambda: s.make_missing_outcome_bounded(n, seed=seed),
        "binary_outcome": lambda: s.make_binary_outcome(n, seed=seed),
        "missing_outcome_binary": lambda: s.make_missing_outcome_binary(n, seed=seed),
        "cde": lambda: s.make_cde(n, seed=seed),
        "heterogeneous_s1.5": lambda: s.make_heterogeneous(n, seed=seed),
        "heterogeneous_s0.5": lambda: s.make_heterogeneous(n, seed=seed, slope=0.5),
        "clustered_gaussian_k10": lambda: s.make_clustered(n, seed=seed),
        "clustered_gaussian_k4": lambda: s.make_clustered(n, seed=seed, cluster_size=4),
        "clustered_binomial_k10": lambda: s.make_clustered(n, seed=seed, family="binomial"),
        "clustered_binomial_k4": lambda: s.make_clustered(n, seed=seed, cluster_size=4, family="binomial"),
    }
    return table[key]()

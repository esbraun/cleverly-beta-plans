"""Development discrete-time competing-risks laws for tuning HazardNetwork; none is the S-b law.

Each law returns a generator of (design, at_risk, events, w) and a truth function
truth(a, w) -> (m, T, J) cause-specific hazards.  Two causes; baseline A binary; censoring
before the event at each node.
"""
import numpy as np
from scipy.special import expit


def _softmax_hazards(etas):
    e = np.exp(np.stack(etas, -1))
    return e / (1.0 + e.sum(-1, keepdims=True))


class Law:
    T = 4

    def covariates(self, rng, n):
        raise NotImplementedError

    def propensity(self, w):
        raise NotImplementedError

    def censoring(self, k, a, w):
        raise NotImplementedError

    def etas(self, k, a, w):
        raise NotImplementedError

    def truth(self, a, w):
        a = np.broadcast_to(np.asarray(a, float), (len(w),))
        return np.stack([_softmax_hazards(self.etas(k, a, w)) for k in range(1, self.T + 1)], 1)

    def draw(self, rng, n):
        w = self.covariates(rng, n)
        a = rng.binomial(1, self.propensity(w)).astype(float)
        risk = np.zeros((n, self.T), bool)
        events = np.zeros((n, self.T, 2))
        alive = np.ones(n, bool)
        lam = self.truth(a, w)
        for k in range(1, self.T + 1):
            stays = alive & (rng.uniform(size=n) >= self.censoring(k, a, w))
            risk[:, k - 1] = stays
            u = rng.uniform(size=n)
            one = stays & (u < lam[:, k - 1, 0])
            two = stays & ~one & (u < lam[:, k - 1, 0] + lam[:, k - 1, 1])
            events[one, k - 1, 0] = 1.0
            events[two, k - 1, 1] = 1.0
            alive = stays & ~one & ~two
        return np.column_stack([w, a]), risk, events, w


class Modifier(Law):
    """Strong arm-by-covariate modification in W2, where treated units are scarce (W2 > 0.4)."""
    T = 5

    def covariates(self, rng, n):
        return rng.uniform(-1, 1, size=(n, 6))

    def propensity(self, w):
        return expit(-0.3 + 0.8 * w[:, 0] - 3.5 * expit(8 * (w[:, 1] - 0.4)))

    def censoring(self, k, a, w):
        return expit(-3.0 + 0.4 * w[:, 0] + 0.0 * a)

    def etas(self, k, a, w):
        e1 = -2.6 + 0.2 * k + 0.8 * w[:, 2] + a * (-0.5 + 2.0 * np.tanh(2 * w[:, 1]) + 1.0 * w[:, 0] * w[:, 2])
        e2 = -3.0 + 0.5 * np.cos(np.pi * w[:, 3]) + a * 0.8 * w[:, 4]
        return e1, e2


class Smooth(Law):
    """Normal covariates and a binary one, node-varying covariate effects, mild modification."""
    T = 4

    def covariates(self, rng, n):
        z = np.clip(rng.normal(size=(n, 5)), -3, 3)
        return np.column_stack([z, rng.binomial(1, 0.4, n)])

    def propensity(self, w):
        return expit(0.2 + 0.6 * np.sin(w[:, 0]) - 0.5 * w[:, 5] + 0.3 * w[:, 1] * w[:, 2])

    def censoring(self, k, a, w):
        return expit(-3.2 + 0.3 * w[:, 1] + 0.3 * a)

    def etas(self, k, a, w):
        e1 = (-2.2 + 0.25 * k * np.sin(1.5 * w[:, 0]) + 0.2 * w[:, 1] ** 2 - 0.5 * w[:, 5]
              + a * (-0.4 + 0.6 * w[:, 2] - 0.5 * w[:, 5]))
        e2 = -2.8 + 0.5 * w[:, 3] + 0.1 * k * w[:, 4] + 0.3 * a
        return e1, e2


class ManyNodes(Law):
    """Eight nodes, rare events, three noise covariates, an arm effect that grows with time."""
    T = 8

    def covariates(self, rng, n):
        return rng.uniform(0, 1, size=(n, 7))

    def propensity(self, w):
        return expit(-0.5 + 1.5 * (w[:, 0] - 0.5) + 1.0 * np.tanh(6 * (w[:, 1] - 0.5)))

    def censoring(self, k, a, w):
        return expit(-3.5 + 0.8 * w[:, 2] - 0.3 * a)

    def etas(self, k, a, w):
        e1 = (-3.4 + 0.08 * k + 4.0 * (w[:, 0] - 0.5) ** 2 + 0.8 * w[:, 3]
              + a * (-0.3 + 1.6 * (w[:, 1] - 0.5) * k / 8))
        e2 = -3.6 + 1.2 * w[:, 2] * w[:, 3] + a * 0.4 * np.sin(2 * np.pi * w[:, 0])
        return e1, e2


LAWS = {"modifier": Modifier(), "smooth": Smooth(), "many_nodes": ManyNodes()}

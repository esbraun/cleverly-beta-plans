r"""Prototype of the block-structured, row-streamed plug-in nu^2 bias (X143 part 4).

It takes the same inputs as main's ``PluginStack`` and returns the same three outputs
(``point``, ``curve``, ``root``) plus the diagonal fold blocks of the root variance, without any
``(n, P)`` or ``(P, P)`` array.  The derivation is in plan-part4.md section 2.

Structure used (rows i, fold k, r = (K-1) d):

* ``A = sum_i m_i grad u_i + grad pen`` is block lower-triangular in (theta_1..theta_F, p, nu):
  ``A_{theta_k theta_k} = -J_k``, ``A_pp = A_nunu = -W``, the nu row ``(rho_1..rho_F, a_nup, -W)``,
  and every other block zero.  So ``Q = -(A - Pi)^{-1} - Pi`` has ``Q_kk = M_k - Pi_k`` with
  ``M_k = (J_k + Pi_k)^{-1}``, ``Q_pp = Q_nunu = 1/W``, ``Q_{nu,k} = rho_k' M_k / W``,
  ``Q_{nu,p} = a_nup / W^2``, and zeros elsewhere (``Q_{theta, nu} = 0``).
* ``V = Q S Q'`` is needed only on ``V_kk = Q_kk S_kk Q_kk``, ``V_kp = Q_kk S_kp / W`` and
  ``V_pp = S_pp / W^2``.
* The curvature ``sum_i m_i tr(grad^2 u_i V)`` is a per-row quadratic form of ``V_kk``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np

from cleverly.sensitivity._second_order import representer_derivatives


def _softmax(x: np.ndarray, theta: np.ndarray) -> np.ndarray:
    eta = np.concatenate([np.zeros((x.shape[0], 1)), x @ theta.T], axis=1)
    eta = eta - eta.max(axis=1, keepdims=True)
    e = np.exp(eta)
    return e / e.sum(axis=1, keepdims=True)


def _kron_rows(coef: np.ndarray, x: np.ndarray) -> np.ndarray:
    """``(B, K-1, d) -> (B, r)``: row-wise ``coef_i (x) x_i``."""
    return (coef[:, :, None] * x[:, None, :]).reshape(x.shape[0], -1)


def _contract(coef: np.ndarray, x: np.ndarray) -> np.ndarray:
    """``sum_i coef_i (x) x_i`` as an ``(r,)`` vector, by one GEMM: ``coef' x``."""
    return (coef.T @ x).reshape(-1)


def _second_g(g: np.ndarray, omega: np.ndarray) -> np.ndarray:
    r"""``E d^2 g[t, t]`` for ``E t t' = omega`` (``(B, K, K)``, reference row and column zero).

    ``d^2 g_c[t,t] = g_c (t_c - g.t)^2 - g_c sum_m g_m (t_m - g.t) t_m``, so its expectation is
    ``g_c (O_cc - 2 (O g)_c + 2 g'O g - diag(O).g)``.
    """
    og = np.einsum("bcm,bm->bc", omega, g)
    gog = np.einsum("bc,bc->b", g, og)
    diag = np.einsum("bcc->bc", omega)
    dg = np.einsum("bc,bc->b", diag, g)
    return g * (diag - 2.0 * og + 2.0 * gog[:, None] - dg[:, None])


def _jac(g: np.ndarray) -> np.ndarray:
    """``(B, K, K)`` ``dg_c/dt_m = g_c (delta_cm - g_m)``; column 0 unused (t_0 = 0)."""
    k = g.shape[1]
    out = g[:, :, None] * (np.eye(k)[None] - g[:, None, :])
    out[:, :, 0] = 0.0
    return out


@dataclass
class Pass1:
    J: list = field(default_factory=list)
    S_kk: list = field(default_factory=list)
    S_kp: list = field(default_factory=list)
    rho: list = field(default_factory=list)
    S_pp: float = 0.0
    a_nup: float = 0.0


class BlockStack:
    #: A deliberate mutation for proto/mutations.py; None in normal use.
    MUTATION: str | None = None

    """Same constructor as ``PluginStack``; ``block`` rows per streamed block."""

    def __init__(self, folds, treatment_index, n_arms, weights, group, arm, versus,
                 conditioning, *, known=None, mass=None, cluster=None, strata=None,
                 block: int = 4096, eigen_cutoff: float | None = None) -> None:
        self.folds = tuple(folds)
        self.index = np.asarray(treatment_index, dtype=int)
        self.k = int(n_arms)
        self.w = np.asarray(weights, dtype=float)
        self.n = self.index.shape[0]
        self.group, self.arm = group, int(arm)
        self.versus = None if versus is None else int(versus)
        self.conditioning = None if conditioning is None else int(conditioning)
        self.known = None if known is None else np.asarray(known, dtype=float)
        if cluster is not None and mass is not None:
            raise ValueError("a clustered stack has unit masses")
        if cluster is not None and strata is not None:
            raise ValueError("strata are row-level and need unclustered rows")
        self.mass = np.ones(self.n) if mass is None else np.asarray(mass, dtype=float)
        self.strata = None if strata is None else np.unique(np.asarray(strata), return_inverse=True)[1]
        self.block = int(block)
        self.onehot = np.eye(self.k)[self.index]
        self.d = self.folds[0].design.shape[1] if self.folds else 0
        self.r = (self.k - 1) * self.d
        self.F = len(self.folds)
        self.W = float(self.mass @ self.w)
        self.stacked_share = self.conditioning is not None
        self.share = (None if self.conditioning is None
                      else float(self.mass @ (self.w * self.onehot[:, self.conditioning])) / self.W)
        # Unit layout: rows sorted by cluster, blocks cut on cluster boundaries.
        if cluster is None:
            self.order = np.arange(self.n)
            self.unit_starts = None
        else:
            codes = np.unique(np.asarray(cluster), return_inverse=True)[1].reshape(-1)
            self.order = np.argsort(codes, kind="stable")
            sorted_codes = codes[self.order]
            self.unit_starts = np.flatnonzero(np.r_[True, sorted_codes[1:] != sorted_codes[:-1]])
        self.clustered = cluster is not None
        if self.clustered:
            self.unit_of_row = codes_sorted_ids = np.empty(self.n, dtype=int)
            ids_sorted = np.cumsum(np.r_[0, (sorted_codes[1:] != sorted_codes[:-1]).astype(int)])
            self.unit_of_row[self.order] = ids_sorted
        self.unit_mass_rows = self.mass  # row-level when unclustered
        self._own()
        self._pass1 = None

    # ------------------------------------------------------------------ per-row pieces
    def _blocks(self):
        """Yield ``(rows, starts)``: row indices of a block in cluster order, and unit starts."""
        if self.unit_starts is None:
            for lo in range(0, self.n, self.block):
                yield np.arange(lo, min(lo + self.block, self.n)), None
            return
        starts = self.unit_starts
        ends = np.r_[starts[1:], self.n]
        u = 0
        while u < len(starts):
            v = u
            while v + 1 < len(starts) and ends[v + 1] - starts[u] <= self.block:
                v += 1
            rows = self.order[starts[u]:ends[v]]
            yield rows, starts[u:v + 1] - starts[u]
            u = v + 1

    def _g(self, k: int, rows: np.ndarray) -> np.ndarray:
        fold = self.folds[k]
        return _softmax(fold.design[rows], np.asarray(fold.theta, dtype=float))

    def _own(self) -> None:
        """Each row's own (test-fold) mechanism and the representer's derivatives: O(n K^2)."""
        if self.known is not None:
            own = self.known.copy()
        else:
            own = np.zeros((self.n, self.k))
            for k, fold in enumerate(self.folds):
                test = np.flatnonzero(fold.test)
                for lo in range(0, test.size, self.block):
                    rows = test[lo:lo + self.block]
                    own[rows] = self._g(k, rows)
        self.g_own = own
        alpha, b, e = representer_derivatives(self.group, self.arm, self.versus, self.onehot,
                                              own, self.share)
        self.alpha, self.b, self.e = alpha, b, e
        self.nu = float(self.mass @ (self.w * alpha ** 2)) / self.W
        p = self.share
        if self.stacked_share:
            self.alpha_p, self.alpha_pp, self.b_p = -alpha / p, 2.0 * alpha / p ** 2, -b / p
        else:
            self.alpha_p = np.zeros(self.n)
            self.alpha_pp = np.zeros(self.n)
            self.b_p = np.zeros_like(b)
        self.u_p = (self.w * (self.onehot[:, self.conditioning] - p)) if self.stacked_share else np.zeros(self.n)
        self.u_nu = self.w * (alpha ** 2 - self.nu)
        # beta_g = J_g' b: d alpha / d t_m = g_m (b_m - b.g); column 0 is zero.
        bg = (b * own).sum(axis=1)
        self.beta_g = own * (b - bg[:, None])
        self.beta_g[:, 0] = 0.0
        self.own_fold = np.full(self.n, -1)
        for k, fold in enumerate(self.folds):
            self.own_fold[np.asarray(fold.test, bool)] = k

    def _train(self, k: int) -> np.ndarray:
        import cleverly.sensitivity._second_order as so  # the hook M18 patches
        return np.asarray(so._training_mask(self.folds[k]), dtype=float)

    def _unit_sum(self, rows_values: np.ndarray, starts) -> np.ndarray:
        if starts is None:
            return rows_values
        return np.add.reduceat(rows_values, starts, axis=0)

    def _to_rows(self, unit_values: np.ndarray, starts, size: int) -> np.ndarray:
        if starts is None:
            return unit_values
        counts = np.diff(np.r_[starts, size])
        return np.repeat(unit_values, counts, axis=0)

    def _strata_means(self, values_fn) -> np.ndarray | None:
        """Mass-weighted stratum means of a row quantity (strata only, a test-only path)."""
        if self.strata is None:
            return None
        labels = self.strata.max() + 1
        sums = None
        for rows, _ in self._blocks():
            v = values_fn(rows)
            if sums is None:
                sums = np.zeros((labels,) + v.shape[1:])
            np.add.at(sums, self.strata[rows], self.mass[rows].reshape((-1,) + (1,) * (v.ndim - 1)) * v)
        tot = np.bincount(self.strata, weights=self.mass, minlength=labels)
        return sums / tot.reshape((-1,) + (1,) * (sums.ndim - 1))

    def _score(self, k: int, rows: np.ndarray, train: np.ndarray) -> np.ndarray:
        x = self.folds[k].design[rows]
        g = self._g(k, rows)
        res = (self.onehot[rows] - g)[:, 1:]
        return _kron_rows((self.w[rows] * train[rows])[:, None] * res, x)

    # ------------------------------------------------------------------ pass 1
    def pass1(self) -> Pass1:
        if self._pass1 is not None:
            return self._pass1
        out = Pass1()
        k_1 = self.k - 1
        # p and nu units (O(n)).
        up_units = self._row_units(self.u_p)
        unu_units = self._row_units(self.u_nu)
        self.up_c, self.unu_c = up_units, unu_units  # centred unit values, row-indexed
        umass = self.mass  # row-indexed unit mass (unclustered) or first-row mass
        out.S_pp = float(self._unit_dot(self.up_c, self.up_c))
        out.a_nup = float(self.mass @ (self.w * 2.0 * self.alpha * self.alpha_p))
        self.mean_theta = []
        for k, fold in enumerate(self.folds):
            train = self._train(k)
            means = self._strata_means(lambda rows: self._score(k, rows, train))
            self.mean_theta.append(means)
            J = np.zeros((self.r, self.r))
            S = np.zeros((self.r, self.r))
            Sp = np.zeros(self.r)
            rho = np.zeros(self.r)
            test = np.asarray(fold.test, bool)
            for rows, starts in self._blocks():
                x = fold.design[rows]
                g = self._g(k, rows)
                gm = g[:, 1:]
                weight = self.mass[rows] * self.w[rows] * train[rows]
                # J_k: (Gamma (x) x x'), block (m, l) = x' diag(weight g_m (d_ml - g_l)) x.
                for m in range(k_1):
                    for l in range(m, k_1):
                        f = weight * gm[:, m] * ((1.0 if m == l else 0.0) - gm[:, l])
                        blk = (x * f[:, None]).T @ x
                        J[m * self.d:(m + 1) * self.d, l * self.d:(l + 1) * self.d] += blk
                        if l != m:
                            J[l * self.d:(l + 1) * self.d, m * self.d:(m + 1) * self.d] += blk.T
                # rho_k = A_{nu, theta_k}: test rows of fold k.
                on = test[rows]
                if on.any():
                    coef = (self.mass[rows] * self.w[rows] * 2.0 * self.alpha[rows] * on)[:, None] * self.beta_g[rows][:, 1:]
                    rho += _contract(coef, x)
                # Units of the theta_k score, centred.
                res = (self.onehot[rows] - g)[:, 1:]
                z = _kron_rows((self.w[rows] * train[rows])[:, None] * res, x)
                zu = self._unit_sum(z, starts) if self.MUTATION != "rows-not-units" else z
                if means is not None and self.MUTATION != "no-strata-centring":
                    zu = zu - means[self.strata[rows]]
                um = self._umass(rows, starts) if self.MUTATION != "rows-not-units" else self.mass[rows]
                S += (zu * um[:, None]).T @ zu
                Sp += (zu * um[:, None]).T @ (self._pick(self.up_c, rows, starts) if self.MUTATION != "rows-not-units" else self.u_p[rows])
            J = J + np.asarray(fold.penalty, dtype=float)
            out.J.append(J)
            out.S_kk.append(S)
            out.S_kp.append(Sp)
            out.rho.append(rho)
        self._pass1 = out
        self._dense(out)
        return out

    def _row_units(self, values: np.ndarray) -> np.ndarray:
        """Centred unit values of a row quantity, stored per unit at its first sorted row."""
        if self.clustered:
            sums = np.add.reduceat(values[self.order], self.unit_starts)
            return sums  # unit-indexed
        if self.strata is not None and self.MUTATION != "no-strata-centring-nu":
            labels = self.strata.max() + 1
            tot = np.bincount(self.strata, weights=self.mass, minlength=labels)
            mean = np.bincount(self.strata, weights=self.mass * values, minlength=labels) / tot
            return values - mean[self.strata]
        return values

    def _unit_dot(self, a: np.ndarray, b: np.ndarray) -> float:
        if self.clustered:
            return float(a @ b)
        return float((self.mass * a) @ b)

    def _umass(self, rows, starts) -> np.ndarray:
        if starts is None:
            return self.mass[rows]
        return np.ones(len(starts))

    def _ids(self, rows, starts) -> np.ndarray:
        return rows if starts is None else self.unit_of_row[rows[starts]]

    def _pick(self, unit_values: np.ndarray, rows, starts) -> np.ndarray:
        return unit_values[self._ids(rows, starts)]

    # ------------------------------------------------------------------ dense algebra
    def _dense(self, p1: Pass1) -> None:
        W = self.W
        self.Qkk, self.Vkk, self.Vkp, self.qnu = [], [], [], []
        for k, fold in enumerate(self.folds):
            null = fold.null
            Pi = np.zeros((self.r, self.r)) if null is None or null.size == 0 else null @ null.T
            M = np.linalg.inv(p1.J[k] + Pi)
            Q = M - Pi
            self.Qkk.append(Q)
            self.Vkk.append(Q @ p1.S_kk[k] @ Q.T)
            self.Vkp.append(Q @ p1.S_kp[k] / W if self.MUTATION != "drop-Vkp" else 0 * p1.S_kp[k])
            self.qnu.append(M.T @ p1.rho[k] / W if self.MUTATION != "drop-rho" else 0 * p1.rho[k])
        if self.MUTATION == "wrong-fold-V" and len(self.Vkk) > 1:
            self.Vkk = self.Vkk[1:] + self.Vkk[:1]  # Q_{nu, theta_k}' as a column
        self.Vpp = p1.S_pp / W ** 2
        self.q_nup = p1.a_nup / W ** 2
        # Keep two (r, r) matrices per fold (Q_kk, V_kk); J_k and S_kk are not read again.
        p1.J = [None] * len(p1.J)
        p1.S_kk = [None] * len(p1.S_kk)

    def theta_variance(self) -> list[np.ndarray]:
        self.pass1()
        return list(self.Vkk)

    # ------------------------------------------------------------------ pass 2 and the bias
    def bias(self):
        p1 = self.pass1()
        W, k_1, d = self.W, self.k - 1, self.d
        first_th = [np.zeros(self.r) for _ in self.folds]
        curv_th = [np.zeros(self.r) for _ in self.folds]
        # Per-row (or per-unit) accumulators: d_nu of each unit, own-fold t, Omega, omega_p.
        n_units = len(self.unit_starts) if self.clustered else self.n
        d_nu = (self.unnu_units() / W) + self.q_nup * self.up_units()
        t_own = np.zeros((self.n, self.k))
        om_own = np.zeros((self.n, self.k, self.k))
        op_own = np.zeros((self.n, self.k))
        curve = self.u_nu + (p1.a_nup / W) * self.u_p
        for k, fold in enumerate(self.folds):
            train = self._train(k)
            means = self.mean_theta[k]
            Q, V, Vp, qn = self.Qkk[k], self.Vkk[k], self.Vkp[k], self.qnu[k]
            gamma = W * qn  # = M_k rho_k
            test = np.asarray(fold.test, bool)
            for rows, starts in self._blocks():
                x = fold.design[rows]
                g = self._g(k, rows)
                res = (self.onehot[rows] - g)[:, 1:]
                z = _kron_rows((self.w[rows] * train[rows])[:, None] * res, x)
                curve[rows] += z @ gamma
                zu = self._unit_sum(z, starts)
                if means is not None:
                    zu = zu - means[self.strata[rows]]
                # d_nu += Q_{nu,k} Z~_{c,theta_k}
                contrib = zu @ qn
                d_nu[self._ids(rows, starts)] += contrib
                # first-order direction of fold k: t_i = (Q_kk Z~_c)(m, .) . x_i
                D = self._to_rows(zu @ Q.T, starts, len(rows)).reshape(len(rows), k_1, d)
                t = np.zeros((len(rows), self.k))
                t[:, 1:] = np.einsum("bmj,bj->bm", D, x)
                dg = g * (t - (g * t).sum(axis=1, keepdims=True))
                wt = self.mass[rows] * self.w[rows] * train[rows]
                first_th[k] -= _contract(wt[:, None] * dg[:, 1:], x)
                # Omega_i[m,l] = x' V^{ml} x.
                XV = (x @ V.reshape(k_1, d, k_1, d).transpose(1, 0, 2, 3).reshape(d, -1)).reshape(len(rows), k_1, k_1, d)
                om = np.zeros((len(rows), self.k, self.k))
                om[:, 1:, 1:] = np.einsum("bmlj,bj->bml", XV, x)
                d2g = _second_g(g, om) if self.MUTATION != "drop-theta-curvature" else 0 * g
                curv_th[k] -= _contract(wt[:, None] * d2g[:, 1:], x)
                on = test[rows]
                if on.any():
                    sel = rows[on]
                    t_own[sel] = t[on] if self.MUTATION != "drop-own-t" else 0.0
                    om_own[sel] = om[on]
                    op = np.zeros((on.sum(), self.k))
                    op[:, 1:] = x[on] @ Vp.reshape(k_1, d).T
                    op_own[sel] = op
            # penalty allocation's share of the curve
        pen = [-np.asarray(f.penalty) @ np.asarray(f.theta, float).reshape(-1) for f in self.folds]
        pen_gamma = sum(float(pk @ (W * qn)) for pk, qn in zip(pen, self.qnu))
        curve = curve + (self.w / W) * pen_gamma
        # p and nu rows (O(n K^2)).
        d_p_units = self.up_units() / W
        d_p = self._unit_to_rows(d_p_units)
        d_nu_rows = self._unit_to_rows(d_nu)
        g = self.g_own
        dg_own = g * (t_own - (g * t_own).sum(axis=1, keepdims=True))
        d_alpha = (self.b * dg_own).sum(axis=1) + self.alpha_p * d_p
        mw = self.mass * self.w
        first_p = -float(mw @ d_p)
        first_nu = float(mw @ (2.0 * self.alpha * d_alpha - d_nu_rows))
        Jg = _jac(g)
        bg = self.beta_g
        e_dalpha2 = (np.einsum("bm,bml,bl->b", bg, om_own, bg)
                     + 2.0 * self.alpha_p * np.einsum("bm,bm->b", bg, op_own)
                     + self.alpha_p ** 2 * self.Vpp)
        jo = np.einsum("bcm,bml,bdl->bcd", Jg, om_own, Jg)
        e_d2alpha = ((self.b * _second_g(g, om_own)).sum(axis=1)
                     + np.einsum("bcd,bcd->b", self.e, jo)
                     + 2.0 * np.einsum("bc,bcm,bm->b", self.b_p, Jg, op_own)
                     + self.alpha_pp * self.Vpp)
        curv_nu = float(mw @ (2.0 * e_dalpha2 + 2.0 * self.alpha * e_d2alpha))
        bracket_th = [first_th[k] + 0.5 * curv_th[k] + pen[k] for k in range(self.F)]
        bracket_p = first_p
        bracket_nu = first_nu + 0.5 * curv_nu
        beta_th = [self.Qkk[k] @ bracket_th[k] for k in range(self.F)]
        beta_p = bracket_p / W
        beta_nu = (sum(float(self.qnu[k] @ bracket_th[k]) for k in range(self.F))
                   + self.q_nup * bracket_p + bracket_nu / W)
        root = np.concatenate(beta_th + ([np.array([beta_p])] if self.stacked_share else [])
                              + [np.array([beta_nu])])
        self.parts = dict(first_th=first_th, curv_th=curv_th, first_p=first_p, first_nu=first_nu,
                          curv_nu=curv_nu)
        return beta_nu, curve, root

    # unit helpers for p and nu values
    def up_units(self):
        return self.up_c.copy()

    def unnu_units(self):
        return self.unu_c.copy()

    def _unit_to_rows(self, unit_values):
        return unit_values[self.unit_of_row] if self.clustered else unit_values

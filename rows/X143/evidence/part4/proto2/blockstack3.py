r"""Prototype rev 2b (blockstack3) of the block-structured, row-streamed plug-in nu^2 bias (X143 part 4).

Same algebra as ``proto/blockstack.py`` (plan section 2), reorganised to cut the work at one BLAS
thread (plan rev 2, section 2.10):

* pass 1 of fold k (S_kk, S_kp, rho_k, the own-fold mechanism of the test rows) is an
  ``accumulate`` call per row block, so the streamed ``_stacks`` drives it in its own pass and
  hands over its information matrix J_k (shared J, decision D3);
* symmetric Grams as ``a.T @ a`` (numpy's syrk; diagonal blocks of J, the meat S_kk);
* the dense step runs per fold as soon as that fold's pass 1 is done (J_k and S_kk freed);
* a test-row pass forms Omega_i = x_i' V_kk x_i and omega_i = x_i' V_kp once per test row: it
  serves the truncation check and the nu row's curvature;
* pass 2 visits only rows with a nonzero theta_k score (the training rows) when the units are
  rows and there are no strata, and forms t_i from the per-row quadratic forms x_i' Q^(ml) x_i
  (``Zt_i = c_i (x) x_i`` with ``c_i = w_i tau_ik (e - g)_{-0}``); clusters and strata keep the
  unit-sum route of rev 1;
* the mechanism term's training-row part rides on pass 2 (``extra`` directions).

Rev 2b (this file) adds the joint factor of each fold: with J_k + Pi_k = C C' (Cholesky),
M_k = C^-T C^-1, G_k = C^-1 S_kk C^-T = U diag(lam) U' and W_k = C^-T U, both M_k = W_k W_k'
and V_k = W_k diag(lam) W_k'.  So one GEMM per block, Y = X_B W_k, gives every quadratic form
x' M^(ml) x and x' V^(ml) x.  M_k replaces M_k - Pi_k (they agree on every vector the bias
touches: plan section 2.1).
"""

from __future__ import annotations

import numpy as np

from cleverly.sensitivity._second_order import representer_derivatives


def _softmax(x, theta):
    eta = np.concatenate([np.zeros((x.shape[0], 1)), x @ theta.T], axis=1)
    eta = eta - eta.max(axis=1, keepdims=True)
    e = np.exp(eta)
    return e / e.sum(axis=1, keepdims=True)


def _kron_rows(coef, x):
    return (coef[:, :, None] * x[:, None, :]).reshape(x.shape[0], -1)


def _contract(coef, x):
    return (coef.T @ x).reshape(-1)


class SymAcc:
    """A symmetric sum ``sum a'a``.  ``a.T @ a`` is numpy's syrk (numpy calls BLAS syrk when
    the operands are one array and its transpose).  Only numpy's BLAS is used: scipy's
    ``scipy.linalg.blas`` and ``solve_triangular`` link a second OpenBLAS, and interleaving the
    two at default threads oversubscribes the cores (rev 2b measured 2x slower than one thread)."""

    def __init__(self, m):
        self.c = np.zeros((m, m))

    def add(self, a):
        if a.shape[0] == 0:
            return
        a = np.ascontiguousarray(a)
        self.c += a.T @ a

    def full(self):
        return self.c


class GramAcc:
    """``sum_i weight_i (diag(g) - g g')_{-0} (x) x_i x_i'``: syrk on the diagonal blocks."""

    def __init__(self, k_1, d):
        self.k_1, self.d = k_1, d
        self.diag = [SymAcc(d) for _ in range(k_1)]
        self.off = {(m, l): np.zeros((d, d)) for m in range(k_1) for l in range(m + 1, k_1)}

    def add(self, x, g, weight):
        for m in range(self.k_1):
            f = weight * g[:, m] * (1.0 - g[:, m])
            self.diag[m].add(x * np.sqrt(np.clip(f, 0.0, None))[:, None])
            for l in range(m + 1, self.k_1):
                self.off[(m, l)] += (x * (-weight * g[:, m] * g[:, l])[:, None]).T @ x

    def full(self):
        k_1, d = self.k_1, self.d
        out = np.zeros((k_1 * d, k_1 * d))
        for m in range(k_1):
            out[m * d:(m + 1) * d, m * d:(m + 1) * d] = self.diag[m].full()
            for l in range(m + 1, k_1):
                out[m * d:(m + 1) * d, l * d:(l + 1) * d] = self.off[(m, l)]
                out[l * d:(l + 1) * d, m * d:(m + 1) * d] = self.off[(m, l)].T
        return out


GOG = 2.0  # the factor on g' Omega g (a mutation sets 1.0)


def _second_g(g, omega):
    og = np.einsum("bcm,bm->bc", omega, g)
    gog = np.einsum("bc,bc->b", g, og) * (GOG / 2.0)
    diag = np.einsum("bcc->bc", omega)
    dg = np.einsum("bc,bc->b", diag, g)
    return g * (diag - 2.0 * og + 2.0 * gog[:, None] - dg[:, None])


def _jac(g):
    k = g.shape[1]
    out = g[:, :, None] * (np.eye(k)[None] - g[:, None, :])
    out[:, :, 0] = 0.0
    return out


def _pairs(k_1):
    return [(m, l) for m in range(k_1) for l in range(m, k_1)]


def _forms(xm, cat, x, k_1, d, npair):
    """From ``xm = x @ cat`` (pairs of (d, d) blocks side by side) the (B, K, K) forms."""
    om = np.zeros((x.shape[0], k_1 + 1, k_1 + 1))
    for j, (m, l) in enumerate(_pairs(k_1)):
        v = np.einsum("bj,bj->b", xm[:, j * d:(j + 1) * d], x)
        om[:, m + 1, l + 1] = v
        om[:, l + 1, m + 1] = v
    return om


def _yforms(Y, lam, k_1, want_q=True):
    """From ``Y`` (B, K-1, r) = rows of X_B W_m: the (B, K, K) forms of M (``lam`` None: ones)
    and of V (weights ``lam``)."""
    B = Y.shape[0]
    omq = np.zeros((B, k_1 + 1, k_1 + 1)) if want_q else None
    omv = np.zeros((B, k_1 + 1, k_1 + 1))
    wts = np.column_stack([np.ones(lam.size), lam]) if want_q else lam[:, None]
    for m, l in _pairs(k_1):
        v = (Y[:, m] * Y[:, l]) @ wts
        if want_q:
            omq[:, m + 1, l + 1] = omq[:, l + 1, m + 1] = v[:, 0]
        omv[:, m + 1, l + 1] = omv[:, l + 1, m + 1] = v[:, -1]
    return omq, omv


def _wcat(Wk, k_1, d):
    """(d, (K-1) r): the row blocks W^(m) side by side, so X_B @ it is Y."""
    return np.concatenate([Wk[m * d:(m + 1) * d, :] for m in range(k_1)], axis=1)


def _cat(mat, k_1, d):
    """The (d, npair d) side-by-side blocks ``mat^(ml)``, m <= l."""
    return np.concatenate([mat[m * d:(m + 1) * d, l * d:(l + 1) * d] for m, l in _pairs(k_1)], axis=1)


class FoldAcc:
    def __init__(self, r):
        self.S = SymAcc(r)
        self.Sp = np.zeros(r)
        self.rho = np.zeros(r)
        self.J = None


class BlockStack3:
    MUTATION: str | None = None

    def __init__(self, folds, treatment_index, n_arms, weights, group, arm, versus, conditioning,
                 *, known=None, mass=None, cluster=None, strata=None, block=4096,
                 probabilities=None):
        self.folds = list(folds)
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
        self.unit_mass = mass is None
        self.onehot = np.eye(self.k)[self.index]
        self.d = self.folds[0].design.shape[1] if self.folds else 0
        self.r = (self.k - 1) * self.d
        self.F = len(self.folds)
        self.W = float(self.mass @ self.w)
        self.stacked_share = self.conditioning is not None
        self.share = (None if self.conditioning is None
                      else float(self.mass @ (self.w * self.onehot[:, self.conditioning])) / self.W)
        self.clustered = cluster is not None
        if cluster is None:
            self.order = None
            self.unit_starts = None
        else:
            codes = np.unique(np.asarray(cluster), return_inverse=True)[1].reshape(-1)
            self.order = np.argsort(codes, kind="stable")
            sc = codes[self.order]
            self.unit_starts = np.flatnonzero(np.r_[True, sc[1:] != sc[:-1]])
            self.unit_of_row = np.empty(self.n, dtype=int)
            self.unit_of_row[self.order] = np.cumsum(np.r_[0, (sc[1:] != sc[:-1]).astype(int)])
        self.row_local = not self.clustered and self.strata is None
        self.probabilities = probabilities  # optional per-fold (n, K) from the streamed _stacks
        self.train = [None] * self.F
        self.test = [np.asarray(f.test, bool) for f in self.folds]
        self.g_own = self.known.copy() if self.known is not None else np.zeros((self.n, self.k))
        # p units (the share is known up front).
        self.u_p = (self.w * (self.onehot[:, self.conditioning] - self.share)) if self.stacked_share else np.zeros(self.n)
        self.up_c = self._row_units(self.u_p, "no-strata-centring-nu")
        self.acc = [FoldAcc(self.r) for _ in self.folds]
        self.mean_theta = [None] * self.F
        self.Qkk, self.Vkp, self.qnu, self.Wf, self.lam, self.Pi = ([None] * self.F for _ in range(6))
        self._finished = False
        self._tested = False

    # ------------------------------------------------------------------ helpers
    def blocks(self, rows=None):
        """Row blocks ``(rows, starts)``; cluster-aligned when clustered (``rows`` ignored)."""
        if not self.clustered:
            idx = np.arange(self.n) if rows is None else rows
            for lo in range(0, idx.size, self.block):
                if self.MUTATION == "drop-last-block" and rows is not None and lo + self.block >= idx.size and lo > 0:
                    return  # pass 2 only (rows given): the last block is skipped
                yield idx[lo:lo + self.block], None
            return
        starts = self.unit_starts
        ends = np.r_[starts[1:], self.n]
        u = 0
        while u < len(starts):
            v = u
            while v + 1 < len(starts) and ends[v + 1] - starts[u] <= self.block:
                v += 1
            yield self.order[starts[u]:ends[v]], starts[u:v + 1] - starts[u]
            u = v + 1

    def tau(self, k):
        if self.train[k] is None:
            import cleverly.sensitivity._second_order as so  # the hook M18 patches
            self.train[k] = np.asarray(so._training_mask(self.folds[k]), dtype=float)
        return self.train[k]

    def g(self, k, rows, x=None):
        if self.probabilities is not None:
            return self.probabilities[k][rows]
        fold = self.folds[k]
        return _softmax(fold.design[rows] if x is None else x, np.asarray(fold.theta, dtype=float))

    def _row_units(self, values, mutation):
        if self.clustered:
            return np.add.reduceat(values[self.order], self.unit_starts)
        if self.strata is not None and self.MUTATION != mutation:
            labels = self.strata.max() + 1
            tot = np.bincount(self.strata, weights=self.mass, minlength=labels)
            mean = np.bincount(self.strata, weights=self.mass * values, minlength=labels) / tot
            return values - mean[self.strata]
        return values

    def _unit_sum(self, v, starts):
        return v if starts is None else np.add.reduceat(v, starts, axis=0)

    def _to_rows(self, v, starts, size):
        if starts is None:
            return v
        return np.repeat(v, np.diff(np.r_[starts, size]), axis=0)

    def _ids(self, rows, starts):
        return rows if starts is None else self.unit_of_row[rows[starts]]

    def _umass(self, rows, starts):
        return self.mass[rows] if starts is None else np.ones(len(starts))

    def _unit_dot(self, a, b):
        return float(a @ b) if self.clustered else float((self.mass * a) @ b)

    def _unit_to_rows(self, v):
        return v[self.unit_of_row] if self.clustered else v

    def _strata_means(self, k):
        if self.strata is None:
            return None
        labels = self.strata.max() + 1
        sums = np.zeros((labels, self.r))
        tau = self.tau(k)
        for rows, _ in self.blocks():
            x = self.folds[k].design[rows]
            res = (self.onehot[rows] - self.g(k, rows, x))[:, 1:]
            z = _kron_rows((self.w[rows] * tau[rows])[:, None] * res, x)
            np.add.at(sums, self.strata[rows], self.mass[rows][:, None] * z)
        tot = np.bincount(self.strata, weights=self.mass, minlength=labels)
        return sums / tot[:, None]

    # ------------------------------------------------------------------ pass 1
    def accumulate(self, k, rows, starts, x, g, *, information=True, x_on=None):
        """Fold k's pass-1 sums over one row block; ``information=False`` when J_k is shared."""
        a, k_1, d = self.acc[k], self.k - 1, self.d
        tau = self.tau(k)[rows]
        mw = self.mass[rows] * self.w[rows]
        if information:
            if a.J is None:
                a.J = GramAcc(k_1, d)
            on = tau != 0.0
            a.J.add(x[on], g[on, 1:], (mw * tau)[on])
        test = self.test[k][rows]
        if test.any() and self.known is None:
            sel = rows[test]
            gt = g[test]
            self.g_own[sel] = gt
            alpha, b, _ = representer_derivatives(self.group, self.arm, self.versus,
                                                  self.onehot[sel], gt, self.share)
            bg = gt * (b - (b * gt).sum(axis=1, keepdims=True))
            a.rho += _contract((mw[test] * 2.0 * alpha)[:, None] * bg[:, 1:], x[test])
        c = (self.w[rows] * tau)[:, None] * (self.onehot[rows] - g)[:, 1:]
        if self.row_local:
            on = tau != 0.0
            if not on.any():
                return
            z = _kron_rows(c[on], x[on] if x_on is None else x_on)
            m = self.mass[rows][on]
            a.S.add(z if self.unit_mass else z * np.sqrt(m)[:, None])
            a.Sp += (z * m[:, None]).T @ self.up_c[rows][on]
            return
        z = _kron_rows(c, x)
        mut = self.MUTATION == "rows-not-units"
        zu = z if mut else self._unit_sum(z, starts)
        means = self.mean_theta[k]
        if means is not None and self.MUTATION != "no-strata-centring":
            zu = zu - means[self.strata[rows]]
        um = self.mass[rows] if mut else self._umass(rows, starts)
        a.S.add(zu * np.sqrt(um)[:, None])
        upc = self.u_p[rows] if mut else self.up_c[self._ids(rows, starts)]
        a.Sp += (zu * um[:, None]).T @ upc

    def pass1_fold(self, k):
        """The engine's own pass 1 of fold k (fixed-design tests): J_k computed here."""
        self.mean_theta[k] = self._strata_means(k)
        if self.clustered:
            for rows, starts in self.blocks():
                x = self.folds[k].design[rows]
                self.accumulate(k, rows, starts, x, self.g(k, rows, x))
        else:
            for lo in range(0, self.n, self.block):
                hi = min(lo + self.block, self.n)
                x = self.folds[k].design[lo:hi]
                rows = np.arange(lo, hi)
                self.accumulate(k, rows, None, x, self.g(k, rows, x))
        a = self.acc[k]
        pen = np.asarray(self.folds[k].penalty, dtype=float)
        self.dense(k, a.J.full() + (0 * pen if self.MUTATION == "penalty-out-of-J" else pen), self.folds[k].null)

    def dense(self, k, information, null, Ci=None):
        """The joint factor W_k, lam_k of M_k and V_k; V_kp and Q_{nu theta_k}; free J_k, S_kk."""
        a, Wt = self.acc[k], self.W
        r = self.r
        Pi = None if null is None or np.size(null) == 0 else null @ null.T
        A = information if Pi is None else information + Pi
        if Ci is None or Pi is not None:
            C = np.linalg.cholesky((A + A.T) / 2.0)
            Ci = np.linalg.solve(C, np.eye(r))  # C^-1 (C triangular)
        G = (Ci @ a.S.full()) @ Ci.T
        lam, U = np.linalg.eigh((G + G.T) / 2.0)
        Wk = Ci.T @ U
        self.Wf[k], self.lam[k] = Wk, lam
        M = self.Mv(k)
        sub = (lambda v: M(v) - (0 if Pi is None else Pi @ v)) if self.MUTATION == "with-minus-Pi" else M
        self.Pi[k] = Pi
        self.Vkp[k] = sub(a.Sp) / Wt if self.MUTATION != "drop-Vkp" else 0 * a.Sp
        self.qnu[k] = sub(a.rho) / Wt if self.MUTATION != "drop-rho" else 0 * a.rho
        self.Qkk[k] = True  # marks the fold done
        a.J = None
        a.S = None

    def Mv(self, k):
        Wk = self.Wf[k]
        return lambda v: Wk @ (Wk.T @ v)

    @property
    def Vkk(self):
        return [(Wk * lam) @ Wk.T for Wk, lam in zip(self.Wvf, self.lamv)]

    @property
    def Wvf(self):
        if self.MUTATION == "wrong-fold-V" and self.F > 1:
            return self.Wf[1:] + self.Wf[:1]
        return self.Wf

    @property
    def lamv(self):
        if self.MUTATION == "wrong-fold-V" and self.F > 1:
            return self.lam[1:] + self.lam[:1]
        return self.lam

    def finish(self):
        """After every fold's pass 1: the representer at the own-fold mechanism, nu, the nu units."""
        if self._finished:
            return
        for k in range(self.F):
            if self.Qkk[k] is None:
                self.pass1_fold(k)
        own = self.g_own
        alpha, b, e = representer_derivatives(self.group, self.arm, self.versus, self.onehot, own, self.share)
        self.alpha, self.b, self.e = alpha, b, e
        self.nu = float(self.mass @ (self.w * alpha ** 2)) / self.W
        p = self.share
        if self.stacked_share:
            self.alpha_p, self.alpha_pp, self.b_p = -alpha / p, 2.0 * alpha / p ** 2, -b / p
        else:
            self.alpha_p = np.zeros(self.n)
            self.alpha_pp = np.zeros(self.n)
            self.b_p = np.zeros_like(b)
        self.u_nu = self.w * (alpha ** 2 - self.nu)
        self.unu_c = self._row_units(self.u_nu, "no-strata-centring-nu")
        bg = (b * own).sum(axis=1)
        self.beta_g = own * (b - bg[:, None])
        self.beta_g[:, 0] = 0.0
        self.S_pp = self._unit_dot(self.up_c, self.up_c)
        self.a_nup = float(self.mass @ (self.w * 2.0 * alpha * self.alpha_p))
        self.Vpp = self.S_pp / self.W ** 2
        self.q_nup = self.a_nup / self.W ** 2 * (-1.0 if self.MUTATION == "q-nup-sign" else 1.0)
        self._finished = True

    # ------------------------------------------------------------------ test-row pass
    def test_pass(self):
        """Omega and omega of each test row under its own fold's V: truncation check and curv_nu."""
        if self._tested:
            return
        self.finish()
        k_1, d = self.k - 1, self.d
        npair = len(_pairs(k_1))
        self.om_own = np.zeros((self.n, self.k, self.k))
        self.op_own = np.zeros((self.n, self.k))
        r = self.r
        Wv, lv = self.Wvf, self.lamv
        for k, fold in enumerate(self.folds):
            cat = np.concatenate([_wcat(Wv[k], k_1, d), self.Vkp[k].reshape(k_1, d).T], axis=1)
            test = np.flatnonzero(self.test[k])
            for lo in range(0, test.size, self.block):
                rows = test[lo:lo + self.block]
                x = fold.design[rows]
                xm = x @ cat
                Y = xm[:, :k_1 * r].reshape(len(rows), k_1, r)
                self.om_own[rows] = _yforms(Y, lv[k], k_1, want_q=False)[1]
                self.op_own[rows, 1:] = xm[:, k_1 * r:]
        self._tested = True

    # ------------------------------------------------------------------ pass 2 and the bias
    def bias(self, extra=None):
        """``(beta_nu, curve, root)``; ``extra`` is an optional list of per-fold r-vectors whose
        ``sum over training rows of (c_i (x) x_i) . extra_k`` is returned per row (the term)."""
        self.test_pass()
        W, k_1, d, n = self.W, self.k - 1, self.d, self.n
        npair = len(_pairs(k_1))
        first_th = [np.zeros(self.r) for _ in self.folds]
        curv_th = [np.zeros(self.r) for _ in self.folds]
        d_nu = self.unu_c / W + self.q_nup * self.up_c
        d_nu = d_nu.copy()
        t_own = np.zeros((n, self.k))
        curve = self.u_nu + (self.a_nup / W) * self.u_p
        extra_rows = None if extra is None else np.zeros(n)
        for k, fold in enumerate(self.folds):
            tau = self.tau(k)
            qn = self.qnu[k]
            gamma = W * qn
            test = self.test[k]
            vecs = [gamma, qn] + ([] if extra is None else [extra[k]])
            vcat = np.concatenate([v.reshape(k_1, d).T for v in vecs], axis=1)  # (d, nv (K-1))
            if self.row_local:
                r = self.r
                wrong = self.MUTATION == "wrong-fold-V" and self.F > 1
                cat = np.concatenate([_wcat(self.Wf[k], k_1, d), vcat], axis=1)
                catv = _wcat(self.Wvf[k], k_1, d) if wrong else None
                nz = tau != 0.0
                for lo in range(0, n, self.block):
                    hi = min(lo + self.block, n)
                    on = nz[lo:hi]
                    if not on.any():
                        continue
                    if self.MUTATION == "drop-last-block" and hi == n and lo > 0:
                        continue
                    rows = np.arange(lo, hi)[on]
                    x = fold.design[lo:hi][on]
                    g = self.g(k, rows, x)
                    c = (self.w[rows] * tau[rows])[:, None] * (self.onehot[rows] - g)[:, 1:]
                    xm = x @ cat
                    Y = xm[:, :k_1 * r].reshape(len(rows), k_1, r)
                    omq, omv = _yforms(Y, self.lam[k], k_1)
                    if wrong:
                        omv = _yforms((x @ catv).reshape(len(rows), k_1, r), self.lamv[k], k_1, want_q=False)[1]
                    xv = xm[:, k_1 * r:].reshape(len(rows), len(vecs), k_1)
                    curve[rows] += np.einsum("bm,bm->b", c, xv[:, 0])
                    d_nu[rows] += np.einsum("bm,bm->b", c, xv[:, 1])
                    if extra is not None:
                        extra_rows[rows] += np.einsum("bm,bm->b", c, xv[:, 2])
                    t = np.zeros((len(rows), self.k))
                    t[:, 1:] = np.einsum("bml,bl->bm", omq[:, 1:, 1:], c)
                    self._theta_rows(k, rows, x, g, t, omv, first_th, curv_th, t_own, test)
            else:
                r = self.r
                Wk = self.Wf[k]
                Q = Wk @ Wk.T
                if self.MUTATION == "with-minus-Pi" and self.Pi[k] is not None:
                    Q = Q - self.Pi[k]
                catv = _wcat(self.Wvf[k], k_1, d)
                means = self.mean_theta[k]
                for rows, starts in self.blocks():
                    x = fold.design[rows]
                    g = self.g(k, rows, x)
                    c = (self.w[rows] * tau[rows])[:, None] * (self.onehot[rows] - g)[:, 1:]
                    z = _kron_rows(c, x)
                    xvv = (x @ vcat).reshape(len(rows), len(vecs), k_1)
                    curve[rows] += np.einsum("bm,bm->b", c, xvv[:, 0])
                    if extra is not None:
                        extra_rows[rows] += np.einsum("bm,bm->b", c, xvv[:, 2])
                    zu = self._unit_sum(z, starts)
                    if means is not None:
                        zu = zu - means[self.strata[rows]]
                    d_nu[self._ids(rows, starts)] += zu @ qn
                    D = self._to_rows(zu @ Q.T, starts, len(rows)).reshape(len(rows), k_1, d)
                    t = np.zeros((len(rows), self.k))
                    t[:, 1:] = np.einsum("bmj,bj->bm", D, x)
                    omv = _yforms((x @ catv).reshape(len(rows), k_1, r), self.lamv[k], k_1, want_q=False)[1]
                    self._theta_rows(k, rows, x, g, t, omv, first_th, curv_th, t_own, test)
        pen = [-np.asarray(f.penalty) @ np.asarray(f.theta, float).reshape(-1) for f in self.folds]
        pen_gamma = sum(float(pk @ (W * qn)) for pk, qn in zip(pen, self.qnu))
        curve = curve + (self.w / W) * pen_gamma
        d_p = self._unit_to_rows(self.up_c / W)
        d_nu_rows = self._unit_to_rows(d_nu)
        g = self.g_own
        om_own, op_own = self.om_own, self.op_own
        dg_own = g * (t_own - (g * t_own).sum(axis=1, keepdims=True))
        d_alpha = (self.b * dg_own).sum(axis=1) + self.alpha_p * d_p
        mw = self.mass * self.w
        first_p = -float(mw @ d_p)
        first_nu = float(mw @ (2.0 * self.alpha * d_alpha - d_nu_rows))
        Jg = _jac(g)
        bg = self.beta_g
        mu = self.MUTATION
        e_dalpha2 = (np.einsum("bm,bml,bl->b", bg, om_own, bg)
                     + 2.0 * self.alpha_p * np.einsum("bm,bm->b", bg, op_own)
                     + (mu != "alpha-p-sq") * self.alpha_p ** 2 * self.Vpp)
        jo = np.einsum("bcm,bml,bdl->bcd", Jg, om_own, Jg)
        e_d2alpha = ((self.b * _second_g(g, om_own)).sum(axis=1)
                     + (mu != "e-term") * np.einsum("bcd,bcd->b", self.e, jo)
                     + (mu != "b-p-cross") * 2.0 * np.einsum("bc,bcm,bm->b", self.b_p, Jg, op_own)
                     + (mu != "alpha-pp") * self.alpha_pp * self.Vpp)
        curv_nu = float(mw @ (2.0 * e_dalpha2 + 2.0 * self.alpha * e_d2alpha))
        bracket_th = [first_th[k] + 0.5 * curv_th[k] + (mu != "pen-bracket") * pen[k] for k in range(self.F)]
        beta_th = [self.Mv(k)(bracket_th[k]) - (self.Pi[k] @ bracket_th[k] if mu == "with-minus-Pi" and self.Pi[k] is not None else 0)
                   for k in range(self.F)]
        beta_p = first_p / W
        beta_nu = (sum(float(self.qnu[k] @ bracket_th[k]) for k in range(self.F))
                   + self.q_nup * first_p + (first_nu + 0.5 * curv_nu) / W)
        root = np.concatenate(beta_th + ([np.array([beta_p])] if self.stacked_share else [])
                              + [np.array([beta_nu])])
        self.extra_rows = extra_rows
        return beta_nu, curve, root

    def _theta_rows(self, k, rows, x, g, t, omv, first_th, curv_th, t_own, test):
        tau = self.tau(k)
        dg = g * (t - (g * t).sum(axis=1, keepdims=True))
        wt = self.mass[rows] * self.w[rows] * tau[rows]
        first_th[k] -= _contract(wt[:, None] * dg[:, 1:], x)
        d2g = _second_g(g, omv) if self.MUTATION != "drop-theta-curvature" else 0 * g
        curv_th[k] -= _contract(wt[:, None] * d2g[:, 1:], x)
        on = test[rows]
        if on.any():
            t_own[rows[on]] = t[on] if self.MUTATION != "drop-own-t" else 0.0

    def theta_variance(self):
        self.finish()
        return list(self.Vkk)

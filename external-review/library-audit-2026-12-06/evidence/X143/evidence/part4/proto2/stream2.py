"""Prototype rev 2 of the whole streamed plug-in path (X143 part 4): ``plugin_mechanism_term``.

Differences from ``proto/stream.py`` (rev 1), each to cut work at one BLAS thread:

* one row pass per fold in ``_stacks`` builds the probabilities, the information J_k (syrk on
  its diagonal blocks), the score, the term's test-row gradient, and the engine's pass 1
  (S_kk, S_kp, rho_k, the own-fold mechanism) -- the engine takes J_k from it (shared J);
* that fold's dense step runs as soon as it passes its checks; its pseudo-inverse is used for
  the term's direction and then dropped;
* the truncation check reads the test-row forms the engine needs anyway (``test_pass``);
* the term's training-row part rides on the engine's pass 2; when the engine refuses or does not
  run (clipped rows), a term-only pass computes it.

Refusal order is main's: ``_stacks``' checks, then clipped rows, then the margin, then the
correction. When rows are clipped the engine's sums are not accumulated at all.
"""
from __future__ import annotations

import os
import sys
import time
from dataclasses import dataclass
from typing import Any

import numpy as np

import cleverly.sensitivity._mechanism_stack as ms
from cleverly.sensitivity._second_order import StackFold
if os.environ.get("ENGINE", "3") == "3":  # rev 2b: the joint factor (default)
    from blockstack3 import BlockStack3 as BlockStack2, GramAcc, _kron_rows
else:
    from blockstack2 import BlockStack2, gram_blocks, _kron_rows

BLOCK_BYTES = int(os.environ.get("P4_BLOCK_MB", "8")) * 2**20
SECTIONS: dict = {}


def _mark(name, t0):
    SECTIONS[name] = SECTIONS.get(name, 0.0) + time.perf_counter() - t0
    if os.environ.get("P4_SECTIONS"):
        print(f"section {name} {time.perf_counter() - t0:.2f}s", file=sys.stderr, flush=True)
    return time.perf_counter()


class LazyDesign:
    def __init__(self, fit, covariates):
        self.fit = fit
        self.covariates = covariates
        self.shape = (covariates.shape[0], covariates.shape[1] + (1 if fit.fit_intercept else 0))

    def __getitem__(self, rows):
        return ms._design(self.fit, self.covariates[rows])


def _rows_per_block(width):
    return max(256, BLOCK_BYTES // (8 * max(width, 1)))


@dataclass(frozen=True)
class LazyStack:
    design: LazyDesign
    theta: np.ndarray
    penalty: np.ndarray
    probabilities: np.ndarray

    @property
    def dimension(self):
        return int(self.theta.size)


@dataclass
class Fold:
    stack: LazyStack
    train: np.ndarray
    test: np.ndarray
    null: np.ndarray
    direction: np.ndarray


def _tsqr_rank(design, train, weights):
    d = design.shape[1]
    r = np.zeros((0, d))
    block = max(_rows_per_block(d), 2 * d)
    for lo in range(0, train.size, block):
        rows = train[lo:lo + block]
        a = design[rows] * np.sqrt(weights[rows])[:, None]
        r = np.linalg.qr(np.vstack([r, a]), mode="r")
    s = np.linalg.svd(r, compute_uv=False)
    if s.size == 0:
        return 0
    tol = s.max() * max(train.size, d) * np.finfo(float).eps
    return int((s > tol).sum())


def _pseudo_inverse_eigh(matrix, rank):
    values, vectors = np.linalg.eigh((matrix + matrix.T) / 2.0)
    null = vectors[:, : matrix.shape[0] - rank]
    order = np.argsort(values)[::-1]
    values, vectors = values[order], vectors[:, order]
    top = float(values[0]) if values.size else 0.0
    above = int(np.sum(values > ms._RANK_CUTOFF * max(top, 0.0)))
    kept = values[:rank]
    if rank == 0 or kept[-1] <= 0.0:
        return np.zeros_like(matrix), float("inf"), above, null
    inverse = (vectors[:, :rank] / kept) @ vectors[:, :rank].T
    return inverse, float(kept[0] / kept[-1]), above, null


def stacks(fits, nuisance, data, coefficient, engine_args):
    """Streamed ``_stacks`` with the term's gradient and, when ``engine_args``, the engine's pass 1.

    ``coefficient``: the (n, K-1) row coefficient of the term's gradient, ``w 2 alpha t``.
    Returns a refusal, or ``(folds, engine)``.
    """
    arms = tuple(float(a) for a in nuisance.arms)
    k = len(arms)
    n = data.n
    weights = np.asarray(data.weights, dtype=float)
    covariates = np.asarray(data.covariates, dtype=float)
    treatment_index = np.searchsorted(np.asarray(arms), np.asarray(data.treatment, dtype=float))
    stored = np.asarray(nuisance.propensity.values, dtype=float)
    rows = ms._fold_rows(nuisance.folds, n)
    if len(rows) != len(fits):
        return ms._refusal("mismatch", f"the fit records {len(fits)} treatment models for {len(rows)} folds")
    # Fold metadata first (main checks the arms fold by fold; a refusal is returned in order below).
    metas = []
    # One (r, r) penalty per distinct (penalty, C, intercept): folds share it, instead of F dense copies.
    penalties = {}
    for fold, (fit, (train, test)) in enumerate(zip(fits, rows, strict=True)):
        classes = None if fit.classes is None else tuple(float(c) for c in fit.classes)
        if fit.kind == "constant" or classes != arms:
            metas.append(None)
            continue
        design = LazyDesign(fit, covariates)
        theta = ms._reference_form(fit, k)
        pkey = (ms._resolved_penalty(fit), float(fit.C), bool(fit.fit_intercept))
        if pkey not in penalties:
            penalties[pkey] = ms._penalty_matrix(fit, k, design.shape[1])
            penalties[pkey].setflags(write=False)
        metas.append((fit, design, theta, penalties[pkey],
                      np.asarray(train), np.asarray(test)))
    engine = None
    if engine_args is not None and all(m is not None for m in metas):
        def mask(r):
            out = np.zeros(n, dtype=bool)
            out[r] = True
            return out
        probs = [np.empty((n, k)) for _ in metas]
        engine = BlockStack2([StackFold(design=m[1], theta=m[2], penalty=m[3], train=mask(m[4]),
                                        test=mask(m[5]), null=None) for m in metas],
                             treatment_index, k, weights, *engine_args, cluster=data.cluster,
                             block=_rows_per_block(metas[0][2].size), probabilities=probs)
    out = []
    for fold, meta in enumerate(metas):
        if meta is None:
            fit = fits[fold]
            classes = None if fit.classes is None else tuple(float(c) for c in fit.classes)
            seen = set() if classes is None else set(classes)
            missing = next((a for a in arms if a not in seen), arms[0])
            return ms._refusal("missing_arm", f"the training rows of fold {fold} hold no unit of arm {missing:g}, so the LogisticRegression of that fold is not the {k}-arm model")
        fit, design, theta, penalty, train, test = meta
        d = design.shape[1]
        r = theta.size
        block = _rows_per_block(r)
        probabilities = engine.probabilities[fold] if engine is not None else np.empty((n, k))
        information = GramAcc(k - 1, d)
        score = np.zeros(r)
        tmask = np.zeros(n, bool)
        tmask[train] = True
        if engine is not None and engine.clustered:
            blocks = ((idx, starts, idx) for idx, starts in engine.blocks())
        else:
            blocks = ((np.arange(lo, min(lo + block, n)), None, slice(lo, min(lo + block, n)))
                      for lo in range(0, n, block))
        for idx, starts, sl in blocks:
            x = design[sl]
            g = ms._softmax_reference(x, theta)
            probabilities[idx] = g
            on = tmask[idx]
            xt, gt, wt = x[on], g[on], weights[idx][on]
            information.add(xt, gt[:, 1:], wt)
            indicator = np.zeros((xt.shape[0], k))
            indicator[np.arange(xt.shape[0]), treatment_index[idx][on]] = 1.0
            score += ((wt[:, None] * (indicator - gt)[:, 1:]).T @ xt).reshape(-1)
            if engine is not None:
                engine.accumulate(fold, idx, starts, x, g, information=False, x_on=xt)
        # The term's gradient over the test rows in main's order (a carried axis-0 sum, bit for bit).
        carry = None
        coefficient.g = probabilities
        for lo in range(0, test.size, block):
            ti = test[lo:lo + block]
            prod = coefficient[ti][:, :, None] * design[ti][:, None, :]
            if carry is not None:
                prod = np.concatenate([carry[None], prod])
            carry = prod.sum(axis=0)
        information = information.full() + penalty
        l2 = ms._resolved_penalty(fit) == "l2"
        expected = r if l2 else (k - 1) * _tsqr_rank(design, train, weights)
        Ci = None
        if expected == r:
            # Full rank: main's pseudo-inverse is the inverse.  Eigenvalues for main's rule
            # (condition, count above the cutoff); the inverse from one Cholesky, shared with the
            # engine's factor.  A matrix Cholesky rejects falls back to main's eigh route.
            information = (information + information.T) / 2.0
            values = np.sort(np.linalg.eigvalsh(information))[::-1]
            top = float(values[0]) if values.size else 0.0
            above = int(np.sum(values > ms._RANK_CUTOFF * max(top, 0.0)))
            condition = float(values[0] / values[-1]) if values[-1] > 0.0 else float("inf")
            null = np.zeros((r, 0))
            try:
                C = np.linalg.cholesky(information)
                Ci = np.linalg.solve(C, np.eye(r))
            except np.linalg.LinAlgError:
                Ci = None
        if Ci is None:
            inverse, condition, above, null = _pseudo_inverse_eigh(information, expected)
            apply = lambda v: inverse @ v
            diag = np.diag(inverse)
        else:
            apply = lambda v: Ci.T @ (Ci @ v)
            diag = (Ci * Ci).sum(axis=0)
        residual = score - penalty @ theta.reshape(-1)
        step = apply(residual)
        scale = np.sqrt(np.clip(diag, 0.0, None))
        visible = scale > 0.0
        largest = float(np.max(np.abs(step[visible]) / scale[visible])) if visible.any() else 0.0
        if not np.isfinite(largest) or largest > ms.ROOT_TOLERANCE:
            remedy = ", and the solver stopped at max_iter" if fit.max_iter and fit.n_iter >= fit.max_iter else ""
            return ms._refusal("score_not_zero", f"the score of the LogisticRegression of fold {fold} is not zero at its coefficients: the largest Newton step is {largest:.3g} standard errors{remedy}", "Lower tol, raise max_iter, or use solver='newton-cholesky'.")
        if above < expected or condition > ms.CONDITION_LIMIT:
            return ms._refusal("singular", f"the information matrix of the mechanism in fold {fold} is singular (condition number {condition:.3g}): the fitted probabilities reach 0 or 1, so the coefficients are not identified", "Remove the covariates that separate the arms, or use a fixed C.")
        if float(np.max(np.abs(probabilities[test] - stored[test]))) > ms.MISMATCH_TOLERANCE:
            return ms._refusal("mismatch", "the stored treatment mechanism does not equal the LogisticRegression's own predictions")
        gradient = (carry if carry is not None else np.zeros((k - 1, d))) / n
        direction = apply(gradient.reshape(-1))
        if engine is not None:
            engine.dense(fold, information, null, Ci=Ci)
        out.append(Fold(LazyStack(design, theta, penalty, probabilities), train, test, null, direction))
    return out, engine


def _term_rows(folds, weights, treatment_index, n):
    """The term's training-row part without the engine (refusal paths)."""
    term = np.zeros(n)
    for fold in folds:
        stack = fold.stack
        g = stack.probabilities
        block = _rows_per_block(stack.dimension)
        for lo in range(0, fold.train.size, block):
            idx = fold.train[lo:lo + block]
            gi = g[idx]
            indicator = np.zeros_like(gi)
            indicator[np.arange(idx.size), treatment_index[idx]] = 1.0
            c = weights[idx][:, None] * (indicator - gi)[:, 1:]
            x = stack.design[idx]
            term[idx] += n * np.einsum("bm,bm->b", c, x @ fold.direction.reshape(c.shape[1], -1).T)
    return term


def plugin_mechanism_term(result, repeat, parameter, representer, bounds, share):
    nuisance = repeat.nuisance
    data = result.data
    truncation = nuisance.propensity.truncate(bounds)
    arms = tuple(float(a) for a in nuisance.arms)
    if nuisance.treatment_mechanism == "known":
        return ms.plugin_mechanism_term(result, repeat, parameter, representer, bounds, share)
    fits = nuisance.treatment_fits
    if not fits:
        return ms._refusal("unrecorded", "the fit records no fitted treatment learner, so the mechanism score is not available")
    if tuple(nuisance.treatment_covariates) != tuple(data.covariate_names):
        return ms._refusal("treatment_design", "design")
    refusal = ms._learner_refusal(fits[0])
    if refusal is not None:
        return refusal
    t0 = time.perf_counter()
    alpha, d_alpha, _ = ms.representer_g_derivative(parameter.group, parameter.arm, parameter.versus, arms, np.asarray(data.treatment, dtype=float), truncation.values, share)
    moved = np.asarray(truncation.clipped, dtype=bool)
    b = np.where(moved, 0.0, d_alpha)
    n = data.n
    weights = np.asarray(data.weights, dtype=float)
    columns = tuple(arms.index(level) for level in (parameter.arm, parameter.versus) if level is not None)
    clipped_rows = int(np.sum(np.asarray(truncation.clipped)[:, list(columns)].any(axis=1)))
    column = {level: j for j, level in enumerate(arms)}
    cond = parameter.conditions_on
    engine_args = None if clipped_rows else (
        parameter.group, column[parameter.arm],
        None if parameter.versus is None else column[parameter.versus],
        None if cond is None else column[cond])
    # The gradient's coefficient needs the fold's probabilities, which the pass builds; main's t
    # is g_m (b_m - b.g) at the fold's softmax.  Test rows of fold k have their g only after
    # fold k's pass, so the coefficient is formed lazily per fold below.
    coefficient = _LazyCoefficient(weights, alpha, b)
    got = stacks(fits, nuisance, data, coefficient, engine_args)
    t0 = _mark("stacks_pass1", t0)
    if isinstance(got, ms.MechanismRefusal):
        return got
    folds, engine = got
    if not np.allclose(alpha, representer, rtol=1e-10, atol=1e-12):
        raise RuntimeError("the closed-form representer departs from the fitted one")
    treatment_index = np.searchsorted(np.asarray(arms), np.asarray(data.treatment, dtype=float))
    shift = sum(float(f.direction @ (f.stack.penalty @ f.stack.theta.reshape(-1))) for f in folds)
    if engine is None:
        term = _term_rows(folds, weights, treatment_index, n) - weights * shift
        return ms.MechanismTerm(term, refusal=ms._truncation_record(f"the truncation bounds {bounds} move the mechanism of {clipped_rows} rows"))
    engine.finish()
    engine.test_pass()
    t0 = _mark("test_pass", t0)
    refusal = margin_refusal(columns, bounds, engine, folds)
    if refusal is not None:
        term = _term_rows(folds, weights, treatment_index, n) - weights * shift
        return ms.MechanismTerm(term, refusal=refusal)
    correction, _, _ = engine.bias(extra=[f.direction for f in folds])
    term = n * engine.extra_rows - weights * shift
    _mark("pass2", t0)
    return ms.MechanismTerm(term, correction=correction)


class _LazyCoefficient:
    """``coefficient[rows]``: main's ``w 2 alpha g_m (b_m - b.g)`` at the probabilities that the
    current fold's pass wrote (set ``.g`` to the fold's array before indexing)."""

    def __init__(self, weights, alpha, b):
        self.weights, self.alpha, self.b = weights, alpha, b
        self.g = None

    def __getitem__(self, rows):
        g = self.g[rows]
        b = self.b[rows]
        inner = (b * g).sum(axis=1)
        t = g[:, 1:] * (b[:, 1:] - inner[:, None])
        return (self.weights[rows] * 2.0 * self.alpha[rows])[:, None] * t


def margin_refusal(columns, bounds, engine, folds):
    lower, upper = (float(bounds[0]), float(bounds[1]))
    edges = [np.log(b / (1.0 - b)) for b in (lower, upper) if 0.0 < b < 1.0]
    if not edges:
        return None
    k = engine.k
    checked = [1] if k == 2 else list(columns)
    closest = np.inf
    for fold in folds:
        test = fold.test
        g = fold.stack.probabilities[test]
        om = engine.om_own[test][:, 1:, 1:]
        for c in checked:
            coefficient = (np.eye(k)[c][None, 1:] - g[:, 1:]) / (1.0 - g[:, [c]])
            se = np.sqrt(np.clip(np.einsum("bm,bml,bl->b", coefficient, om, coefficient), 0.0, None))
            logit = np.log(g[:, c] / (1.0 - g[:, c]))
            for edge in edges:
                with np.errstate(divide="ignore", invalid="ignore"):
                    distance = np.abs(logit - edge) / se
                closest = min(closest, float(np.nanmin(distance)))
    if closest <= ms.TRUNCATION_MARGIN:
        return ms._truncation_record(f"a fitted logit lies {closest:.3g} standard errors from a truncation bound {bounds}, within {ms.TRUNCATION_MARGIN}")
    return None


def install(patch):
    import cleverly.sensitivity.omitted_variable as ov
    patch.setattr(ov, "plugin_mechanism_term", plugin_mechanism_term)

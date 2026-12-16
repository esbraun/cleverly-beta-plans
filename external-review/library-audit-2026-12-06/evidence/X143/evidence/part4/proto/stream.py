"""Prototype of the whole streamed plug-in path (X143 part 4): ``plugin_mechanism_term``.

Mirrors main's ``_mechanism_stack.plugin_mechanism_term`` check for check, with:

* one shared covariate matrix: each fold's design is a ``LazyDesign`` that builds the rows of a
  block on demand through main's own ``_design(fit, covariates[rows])``;
* ``_stacks``' information, score residual, probabilities and mismatch check in row blocks;
  the rank of ``sqrt(w) X_train`` from a row-blocked Householder QR (skipped under an L2
  penalty, where main computes it and never reads it); one ``eigh`` per fold, not two;
* the mechanism term in row blocks;
* the truncation check from the engine's diagonal fold blocks of the root variance;
* the block engine of ``blockstack.py``.

``install()`` puts it in place of main's function for a probe or a comparison.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any

import numpy as np

import cleverly.sensitivity._mechanism_stack as ms
from cleverly.sensitivity._second_order import StackFold
from blockstack import BlockStack

BLOCK_BYTES = int(__import__("os").environ.get("P4_BLOCK_MB", "8")) * 2**20  # per streamed block
import os, sys, time
SECTIONS: dict = {}


def _mark(name, t0):
    SECTIONS[name] = SECTIONS.get(name, 0.0) + time.perf_counter() - t0
    if os.environ.get("P4_SECTIONS"):
        print(f"section {name} {time.perf_counter() - t0:.2f}s", file=sys.stderr, flush=True)
    return time.perf_counter()


class LazyDesign:
    """``(n, d)`` design of one fold, built block by block from the shared covariates."""

    def __init__(self, fit: Any, covariates: np.ndarray) -> None:
        self.fit = fit
        self.covariates = covariates
        d = covariates.shape[1] + (1 if fit.fit_intercept else 0)
        self.shape = (covariates.shape[0], d)

    def __getitem__(self, rows: Any) -> np.ndarray:
        return ms._design(self.fit, self.covariates[rows])


def _rows_per_block(width: int) -> int:
    return max(256, BLOCK_BYTES // (8 * max(width, 1)))


def _slices(n: int, block: int):
    for lo in range(0, n, block):
        yield slice(lo, min(lo + block, n))


@dataclass(frozen=True)
class LazyStack:
    design: LazyDesign
    theta: np.ndarray
    penalty: np.ndarray
    probabilities: np.ndarray

    @property
    def dimension(self) -> int:
        return int(self.theta.size)


def _tsqr_rank(design: LazyDesign, train: np.ndarray, weights: np.ndarray) -> int:
    """main's ``matrix_rank(sqrt(w) X_train)``: same tolerance, from a row-blocked QR."""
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
    """main's ``_pseudo_inverse`` plus its null vectors, from one ``eigh``."""
    values, vectors = np.linalg.eigh((matrix + matrix.T) / 2.0)
    null = vectors[:, : matrix.shape[0] - rank]  # main's second eigh: ascending order
    order = np.argsort(values)[::-1]
    values, vectors = values[order], vectors[:, order]
    top = float(values[0]) if values.size else 0.0
    above = int(np.sum(values > ms._RANK_CUTOFF * max(top, 0.0)))
    kept = values[:rank]
    if rank == 0 or kept[-1] <= 0.0:
        return np.zeros_like(matrix), float("inf"), above, null
    inverse = (vectors[:, :rank] / kept) @ vectors[:, :rank].T
    return inverse, float(kept[0] / kept[-1]), above, null


def stacks(fits, nuisance, data):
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
    out = []
    for fold, (fit, (train, test)) in enumerate(zip(fits, rows, strict=True)):
        classes = None if fit.classes is None else tuple(float(c) for c in fit.classes)
        if fit.kind == "constant" or classes != arms:
            seen = set() if classes is None else set(classes)
            missing = next((a for a in arms if a not in seen), arms[0])
            return ms._refusal("missing_arm", f"the training rows of fold {fold} hold no unit of arm {missing:g}, so the LogisticRegression of that fold is not the {k}-arm model")
        design = LazyDesign(fit, covariates)
        d = design.shape[1]
        theta = ms._reference_form(fit, k)
        r = theta.size
        block = _rows_per_block(r)
        probabilities = np.empty((n, k))
        for sl in _slices(n, block):
            probabilities[sl] = ms._softmax_reference(design[sl], theta)
        penalty = ms._penalty_matrix(fit, k, d)
        stack = LazyStack(design, theta, penalty, probabilities)
        train = np.asarray(train)
        information = np.zeros((k - 1, d, k - 1, d))
        score = np.zeros(r)
        for lo in range(0, train.size, block):
            idx = train[lo:lo + block]
            x = design[idx]
            g = probabilities[idx][:, 1:]
            w = weights[idx]
            for m in range(k - 1):
                for q in range(m, k - 1):
                    factor = g[:, m] * ((1.0 if m == q else 0.0) - g[:, q])
                    blk = (x * (w * factor)[:, None]).T @ x
                    information[m, :, q, :] += blk
                    if q != m:
                        information[q, :, m, :] += blk.T
            indicator = np.zeros((idx.size, k))
            indicator[np.arange(idx.size), treatment_index[idx]] = 1.0
            residual = (indicator - probabilities[idx])[:, 1:]
            score += (w[:, None] * residual).T.__matmul__(x).reshape(-1)
        information = information.reshape(r, r) + penalty
        l2 = ms._resolved_penalty(fit) == "l2"
        expected = r if l2 else (k - 1) * _tsqr_rank(design, train, weights)
        inverse, condition, above, null = _pseudo_inverse_eigh(information, expected)
        residual = score - penalty @ theta.reshape(-1)
        step = inverse @ residual
        scale = np.sqrt(np.clip(np.diag(inverse), 0.0, None))
        visible = scale > 0.0
        largest = float(np.max(np.abs(step[visible]) / scale[visible])) if visible.any() else 0.0
        if not np.isfinite(largest) or largest > ms.ROOT_TOLERANCE:
            remedy = ", and the solver stopped at max_iter" if fit.max_iter and fit.n_iter >= fit.max_iter else ""
            return ms._refusal("score_not_zero", f"the score of the LogisticRegression of fold {fold} is not zero at its coefficients: the largest Newton step is {largest:.3g} standard errors{remedy}", "Lower tol, raise max_iter, or use solver='newton-cholesky'.")
        if above < expected or condition > ms.CONDITION_LIMIT:
            return ms._refusal("singular", f"the information matrix of the mechanism in fold {fold} is singular (condition number {condition:.3g}): the fitted probabilities reach 0 or 1, so the coefficients are not identified", "Remove the covariates that separate the arms, or use a fixed C.")
        if float(np.max(np.abs(probabilities[test] - stored[test]))) > ms.MISMATCH_TOLERANCE:
            return ms._refusal("mismatch", "the stored treatment mechanism does not equal the LogisticRegression's own predictions")
        out.append(ms._FoldStack(stack=stack, train=train, test=test, inverse=inverse, null=null))
    return out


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
    folds = stacks(fits, nuisance, data)
    t0 = _mark("stacks", t0)
    if isinstance(folds, ms.MechanismRefusal):
        return folds
    alpha, d_alpha, _ = ms.representer_g_derivative(parameter.group, parameter.arm, parameter.versus, arms, np.asarray(data.treatment, dtype=float), truncation.values, share)
    moved = np.asarray(truncation.clipped, dtype=bool)
    b = np.where(moved, 0.0, d_alpha)
    n = data.n
    weights = np.asarray(data.weights, dtype=float)
    treatment_index = np.searchsorted(np.asarray(arms), np.asarray(data.treatment, dtype=float))
    term = np.zeros(n)
    k = len(arms)
    for fold in folds:
        stack = fold.stack
        g = stack.probabilities
        inner = (b * g).sum(axis=1)
        t = g[:, 1:] * (b[:, 1:] - inner[:, None])
        test = np.asarray(fold.test)
        block = _rows_per_block(stack.dimension)
        carry = None
        for lo in range(0, test.size, block):
            idx = test[lo:lo + block]
            coefficient = (weights[idx] * 2.0 * alpha[idx])[:, None] * t[idx]
            prod = coefficient[:, :, None] * stack.design[idx][:, None, :]
            if carry is not None:
                prod = np.concatenate([carry[None], prod])
            carry = prod.sum(axis=0)
        gradient = carry / n
        direction = fold.inverse @ gradient.reshape(-1)
        train = np.asarray(fold.train)
        for lo in range(0, train.size, block):
            idx = train[lo:lo + block]
            gi = g[idx]
            indicator = np.zeros_like(gi)
            indicator[np.arange(idx.size), treatment_index[idx]] = 1.0
            residual = (indicator - gi)[:, 1:]
            x = stack.design[idx]
            rows = weights[idx][:, None] * (residual[:, :, None] * x[:, None, :]).reshape(idx.size, -1)
            term[idx] += n * rows @ direction
        fold_shift = float(direction @ (stack.penalty @ stack.theta.reshape(-1)))
        term -= weights * fold_shift
    t0 = _mark("term", t0)
    column = {level: j for j, level in enumerate(arms)}
    cond = parameter.conditions_on

    def mask(r):
        out = np.zeros(n, dtype=bool)
        out[np.asarray(r)] = True
        return out

    engine = BlockStack(
        [StackFold(design=f.stack.design, theta=f.stack.theta, penalty=f.stack.penalty, train=mask(f.train), test=mask(f.test), null=f.null) for f in folds],
        treatment_index, len(arms), weights, parameter.group, column[parameter.arm],
        None if parameter.versus is None else column[parameter.versus],
        None if cond is None else column[cond], cluster=data.cluster,
        block=_rows_per_block(folds[0].stack.dimension))
    columns = tuple(arms.index(level) for level in (parameter.arm, parameter.versus) if level is not None)
    t0 = _mark("engine_init", t0)
    engine.pass1()
    t0 = _mark("engine_pass1", t0)
    refusal = truncation_refusal(truncation.clipped, columns, bounds, engine, folds)
    t0 = _mark("truncation", t0)
    if refusal is not None:
        return ms.MechanismTerm(term, refusal=refusal)
    correction = engine.bias()[0]
    _mark("engine_pass2", t0)
    return ms.MechanismTerm(term, correction=correction)


def truncation_refusal(clipped, columns, bounds, engine, folds):
    moved = int(np.sum(np.asarray(clipped)[:, list(columns)].any(axis=1)))
    if moved:
        return ms._truncation_record(f"the truncation bounds {bounds} move the mechanism of {moved} rows")
    lower, upper = (float(bounds[0]), float(bounds[1]))
    edges = [np.log(b / (1.0 - b)) for b in (lower, upper) if 0.0 < b < 1.0]
    if not edges:
        return None
    variances = engine.theta_variance()
    k, d = engine.k, engine.d
    checked = [1] if k == 2 else list(columns)
    closest = np.inf
    for f, fold in enumerate(folds):
        block_v = variances[f]
        test = np.asarray(fold.test)
        step = _rows_per_block(fold.stack.dimension)
        for lo in range(0, test.size, step):
            idx = test[lo:lo + step]
            g = fold.stack.probabilities[idx]
            x = fold.stack.design[idx]
            for c in checked:
                coefficient = (np.eye(k)[c][None, 1:] - g[:, 1:]) / (1.0 - g[:, [c]])
                gradient = (coefficient[:, :, None] * x[:, None, :]).reshape(idx.size, -1)
                se = np.sqrt(np.clip(((gradient @ block_v) * gradient).sum(axis=1), 0.0, None))
                logit = np.log(g[:, c] / (1.0 - g[:, c]))
                for edge in edges:
                    with np.errstate(divide="ignore", invalid="ignore"):
                        distance = np.abs(logit - edge) / se
                    closest = min(closest, float(np.nanmin(distance)))
    if closest <= ms.TRUNCATION_MARGIN:
        return ms._truncation_record(f"a fitted logit lies {closest:.3g} standard errors from a truncation bound {bounds}, within {ms.TRUNCATION_MARGIN}")
    return None


def install(patch) -> None:
    import cleverly.sensitivity.omitted_variable as ov
    patch.setattr(ov, "plugin_mechanism_term", plugin_mechanism_term)

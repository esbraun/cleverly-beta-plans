r"""Prototype rev 3 of the streamed plug-in nu^2 path (X143 part 4, plan rev 3, section 2.12).

Rev 2 (``proto2/stream2.py``) fused ``_stacks`` with the engine's pass 1 and bypassed main's
seams. Rev 3 keeps every seam that main's mutation tests patch, with main's signatures:

* ``LogisticStack.information(rows, weights)`` is the only code that forms J_k. It is streamed
  over row blocks. ``_stacks`` calls it once per fold, and the engine reuses that J_k (D3) only
  when the fold it receives is the one ``_stacks`` built: same ``train`` object, same
  ``penalty`` object. Otherwise the engine calls ``fold.stack.information`` again, so a
  ``_stacks`` wrapper that edits the returned folds (M3, M10) reaches the engine as on main.
* ``_stacks(fits, nuisance, data)`` returns main's ``_FoldStack`` list. Its ``inverse`` is a
  Cholesky operator with ``@``. The fold also carries the information and the factor it used.
* The condition comes first, from ``eigvalsh``. Above ``ROUTE_LIMIT`` = 1e8, or at deficient
  rank, the fold takes main's own ``_pseudo_inverse`` (eigh), so every decision near
  ``CONDITION_LIMIT`` = 1e10 and ``_RANK_CUTOFF`` is main's, to the bit.
* ``_engine(result, parameter, arms, folds, *, known=None)`` returns a ``PluginStack``, so a
  patch of ``PluginStack.bias`` acts on it. This prototype gets that by subclassing main's
  class and dispatching ``bias`` (``install``); the shipped code rewrites ``PluginStack``
  itself.
* ``truncation_refusal(clipped, columns, bounds, engine)`` stays the function that
  ``plugin_mechanism_term`` calls, through the module.
* Refusal texts are main's, verbatim.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

import numpy as np

import cleverly.sensitivity._mechanism_stack as ms
import cleverly.sensitivity._second_order as so
from blockstack3 import BlockStack3, GramAcc
from stream2 import SECTIONS, _mark, _rows_per_block, _tsqr_rank  # noqa: F401


class FoldDesign:
    """One fold's design, built per row block: ``design[rows]`` is ``_design`` of those rows.

    ``np.asarray(design)`` (and any tuple index, such as ``design[:, [j]]``) materializes the
    whole ``(n, d)`` design. Production never does; test helpers that read a column do.
    """

    def __init__(self, fit, covariates):
        self.fit = fit
        self.covariates = covariates
        self.shape = (covariates.shape[0], covariates.shape[1] + (1 if fit.fit_intercept else 0))
        self.ndim = 2

    def __getitem__(self, rows):
        if isinstance(rows, tuple):
            return np.asarray(self)[rows]
        return ms._design(self.fit, self.covariates[rows])

    def __array__(self, dtype=None, copy=None):
        out = ms._design(self.fit, self.covariates)
        return out if dtype is None else out.astype(dtype)

    def __len__(self):
        return self.shape[0]

ROUTE_LIMIT = 1e8
_MAIN_TRUNCATION = ms.truncation_refusal
_MAIN_BIAS = so.PluginStack.bias


def _index(rows: Any) -> np.ndarray:
    rows = np.asarray(rows)
    return np.flatnonzero(rows) if rows.dtype == bool else rows


# ---------------------------------------------------------------- the information seam
def information(self: Any, rows: Any, weights: Any) -> np.ndarray:
    """``H + P / C`` over ``rows``: main's ``LogisticStack.information``, streamed in blocks."""
    rows = _index(rows)
    k_1 = self.probabilities.shape[1] - 1
    d = self.design.shape[1]
    acc = GramAcc(k_1, d)
    block = _rows_per_block(k_1 * d)
    weights = np.asarray(weights, dtype=float)
    for x, idx in _row_blocks(self.design, rows, block):
        acc.add(x, self.probabilities[idx][:, 1:], weights[idx])
    return np.asarray(acc.full() + self.penalty, dtype=float)


def _row_blocks(design, rows, block):
    """``(design rows, their indices)`` over ``rows`` in blocks.

    Increasing indices (every fold's training and test rows) are read as contiguous slices of the
    design and then selected, which is cheaper than gathering rows of the column-major covariates.
    Any other index (repeats, any order) is gathered as given, so the sum is main's.
    """
    rows = np.asarray(rows)
    if rows.size and np.all(np.diff(rows) > 0):
        n = int(rows[-1]) + 1
        mask = np.zeros(n, dtype=bool)
        mask[rows] = True
        for lo in range(0, n, block):
            hi = min(lo + block, n)
            on = mask[lo:hi]
            if on.any():
                x = np.asarray(design[lo:hi], dtype=float)
                yield (x if on.all() else x[on]), lo + np.flatnonzero(on)
        return
    for lo in range(0, rows.size, block):
        idx = rows[lo:lo + block]
        yield np.asarray(design[idx], dtype=float), idx


class CholeskyInverse:
    """``M = C^-T C^-1`` as an operator: ``inverse @ v`` and ``diagonal()``."""

    def __init__(self, ci: np.ndarray) -> None:
        self.ci = ci

    def __matmul__(self, v: np.ndarray) -> np.ndarray:
        return self.ci.T @ (self.ci @ v)

    def diagonal(self) -> np.ndarray:
        return (self.ci * self.ci).sum(axis=0)


@dataclass(frozen=True)
class StreamFold(ms._FoldStack):
    information: Any = None
    factor: Any = None
    checked_stack: Any = None  # the LogisticStack J_k was formed at
    checked_train: Any = None


# ---------------------------------------------------------------- _stacks
def _probabilities_and_score(design, theta, treatment_index, train, weights, n, k):
    """One pass over every row: the fold's (n, K) probabilities and the training-row score sum."""
    probabilities = np.empty((n, k))
    tmask = np.zeros(n, dtype=bool)
    tmask[train] = True
    score = np.zeros((k - 1) * design.shape[1])
    block = _rows_per_block(score.size)
    for lo in range(0, n, block):
        sl = slice(lo, min(lo + block, n))
        x = design[sl]
        g = ms._softmax_reference(x, theta)
        probabilities[sl] = g
        on = tmask[sl]
        if on.any():
            gt, wt = g[on], weights[sl][on]
            indicator = np.zeros_like(gt)
            indicator[np.arange(gt.shape[0]), treatment_index[sl][on]] = 1.0
            score += ((wt[:, None] * (indicator - gt))[:, 1:].T @ x[on]).reshape(-1)
    return probabilities, score


def _stacks(fits, nuisance, data):
    """Main's checks 8 to 11 per fold, in fold order, with main's texts; streamed."""
    arms = tuple(float(a) for a in nuisance.arms)
    k = len(arms)
    n = data.n
    weights = np.asarray(data.weights, dtype=float)
    treatment_index = np.searchsorted(np.asarray(arms), np.asarray(data.treatment, dtype=float))
    stored = np.asarray(nuisance.propensity.values, dtype=float)
    rows = ms._fold_rows(nuisance.folds, n)
    if len(rows) != len(fits):
        return ms._refusal(
            "mismatch",
            f"the fit records {len(fits)} treatment models for {len(rows)} folds",
        )
    covariates = np.asarray(data.covariates, dtype=float)
    penalties: dict = {}
    out = []
    for fold, (fit, (train, test)) in enumerate(zip(fits, rows, strict=True)):
        classes = None if fit.classes is None else tuple(float(c) for c in fit.classes)
        if fit.kind == "constant" or classes != arms:
            seen = set() if classes is None else set(classes)
            missing = next((a for a in arms if a not in seen), arms[0])
            return ms._refusal(
                "missing_arm",
                f"the training rows of fold {fold} hold no unit of arm {missing:g}, so the "
                f"LogisticRegression of that fold is not the {k}-arm model",
            )
        design = FoldDesign(fit, covariates)
        theta = ms._reference_form(fit, k)
        d = design.shape[1]
        key = (ms._resolved_penalty(fit), float(fit.C), bool(fit.fit_intercept), d)
        if key not in penalties:
            penalties[key] = np.asarray(ms._penalty_matrix(fit, k, d), dtype=float)
            penalties[key].setflags(write=False)
        penalty = penalties[key]
        probabilities, score = _probabilities_and_score(design, theta, treatment_index,
                                                        np.asarray(train), weights, n, k)
        stack = ms.LogisticStack(design=design, theta=theta, penalty=penalty,
                                 probabilities=probabilities)
        information_k = stack.information(train, weights)  # the seam M2, M7, M9 patch
        r = stack.dimension
        l2 = ms._resolved_penalty(fit) == "l2"
        expected = r if l2 else (k - 1) * _tsqr_rank(design, np.asarray(train), weights)
        symmetric = (information_k + information_k.T) / 2.0
        values = np.linalg.eigvalsh(symmetric)
        kappa = float(values[-1] / values[0]) if values.size and values[0] > 0.0 else float("inf")
        factor = None
        if expected == r and kappa <= ROUTE_LIMIT:
            try:
                factor = np.linalg.solve(np.linalg.cholesky(symmetric), np.eye(r))
            except np.linalg.LinAlgError:
                factor = None
        if factor is not None:
            top = float(values[-1])
            above = int(np.sum(values > ms._RANK_CUTOFF * max(top, 0.0)))
            condition = kappa
            inverse: Any = CholeskyInverse(factor)
            diagonal = inverse.diagonal()
        else:
            # Main's route, main's function: the decisions near the limits are main's.
            inverse, condition, above = ms._pseudo_inverse(information_k, expected)
            diagonal = np.diag(inverse)
        residual = score - penalty @ theta.reshape(-1)
        step = inverse @ residual
        scale = np.sqrt(np.clip(diagonal, 0.0, None))
        visible = scale > 0.0
        largest = float(np.max(np.abs(step[visible]) / scale[visible])) if visible.any() else 0.0
        if not np.isfinite(largest) or largest > ms.ROOT_TOLERANCE:
            remedy = (
                ", and the solver stopped at max_iter"
                if fit.max_iter and fit.n_iter >= fit.max_iter
                else ""
            )
            return ms._refusal(
                "score_not_zero",
                f"the score of the LogisticRegression of fold {fold} is not zero at its "
                f"coefficients: the largest Newton step is {largest:.3g} standard errors"
                f"{remedy}",
                "Lower tol, raise max_iter, or use solver='newton-cholesky'.",
            )
        if above < expected or condition > ms.CONDITION_LIMIT:
            return ms._refusal(
                "singular",
                f"the information matrix of the mechanism in fold {fold} is singular "
                f"(condition number {condition:.3g}): the fitted probabilities reach 0 or 1, "
                "so the coefficients are not identified",
                "Remove the covariates that separate the arms, or use a fixed C.",
            )
        recomputed = stack.probabilities[test]
        if float(np.max(np.abs(recomputed - stored[test]))) > ms.MISMATCH_TOLERANCE:
            return ms._refusal(
                "mismatch",
                "the stored treatment mechanism does not equal the LogisticRegression's own "
                "predictions",
            )
        if expected < r:
            null = np.linalg.eigh(symmetric)[1][:, : r - expected]
        else:
            null = np.zeros((r, 0))
        out.append(StreamFold(stack=stack, train=train, test=test, inverse=inverse, null=null,
                              information=information_k, factor=factor, checked_stack=stack,
                              checked_train=train))
    return out


# ---------------------------------------------------------------- the engine
class SharedBlockStack(BlockStack3):
    """``BlockStack3`` whose pass 1 takes J_k (and its factor) from ``_engine``."""

    shared: list = []

    def pass1_fold(self, k):
        self.mean_theta[k] = self._strata_means(k)
        if self.clustered:
            for rows, starts in self.blocks():
                x = self.folds[k].design[rows]
                self.accumulate(k, rows, starts, x, self.g(k, rows, x), information=False)
        else:
            for lo in range(0, self.n, self.block):
                hi = min(lo + self.block, self.n)
                x = self.folds[k].design[lo:hi]
                rows = np.arange(lo, hi)
                self.accumulate(k, rows, None, x, self.g(k, rows, x), information=False)
        information_k, factor = self.shared[k]
        self.shared[k] = None  # J_k and its factor die with the dense step: one W_k per fold stays
        self.dense(k, information_k, self.folds[k].null, Ci=factor)


class StreamStack(so.PluginStack):
    """The engine as a ``PluginStack``: ``bias()``, ``root``, ``layout``, ``folds``, ``k``, ``d``."""

    def __init__(self, core: SharedBlockStack, folds: tuple, layout: Any) -> None:  # noqa: D107
        self.core = core
        self.folds = folds
        self.k = core.k
        self.d = core.d
        self.layout = layout
        self.rider: Any = None
        self._bias: Any = None

    def _stream_bias(self) -> so.SecondOrderBias:
        if self._bias is None:
            extra = None if self.rider is None else self.rider.directions
            point, curve, root = self.core.bias(extra=extra)
            if self.rider is not None:
                self.rider.fill(self.core.extra_rows)
            self._bias = so.SecondOrderBias(float(point), np.asarray(curve), np.asarray(root))
        return self._bias

    @property
    def root(self) -> np.ndarray:  # type: ignore[override]
        self.core.finish()
        parts = [np.asarray(f.theta, dtype=float).reshape(-1) for f in self.folds]
        if self.layout.share is not None:
            parts.append(np.array([self.core.share]))
        parts.append(np.array([self.core.nu]))
        return np.concatenate(parts)


def _engine(result, parameter, arms, folds, *, known=None):
    data = result.data
    n = data.n
    column = {level: j for j, level in enumerate(arms)}
    weights = np.asarray(data.weights, dtype=float)

    def mask(rows):
        out = np.zeros(n, dtype=bool)
        out[np.asarray(rows)] = True
        return out

    stack_folds = tuple(
        so.StackFold(design=f.stack.design, theta=f.stack.theta, penalty=f.stack.penalty,
                     train=mask(f.train), test=mask(f.test), null=f.null)
        for f in folds
    )
    shared = []
    for f in folds:
        # Reuse only the fold _stacks built: the same LogisticStack (theta, probabilities,
        # design, penalty) and the same train.  Any replace() forms J_k again.
        reusable = (isinstance(f, StreamFold) and f.stack is f.checked_stack
                    and f.train is f.checked_train)
        if reusable:
            shared.append((f.information, f.factor))
        else:  # a fold edited after _stacks: J again, through the same seam
            shared.append((f.stack.information(f.train, weights), None))
    conditioning = parameter.conditions_on
    r = stack_folds[0].theta.size if stack_folds else 1
    core = SharedBlockStack(
        stack_folds,
        np.searchsorted(np.asarray(arms), np.asarray(data.treatment, dtype=float)),
        len(arms), weights, parameter.group, column[parameter.arm],
        None if parameter.versus is None else column[parameter.versus],
        None if conditioning is None else column[conditioning],
        known=known, cluster=data.cluster, block=_rows_per_block(r),
        probabilities=[f.stack.probabilities for f in folds] if folds else None,
    )
    core.shared = shared
    d = stack_folds[0].design.shape[1] if stack_folds else 0
    width = (len(arms) - 1) * d
    base = len(stack_folds) * width
    share = so._stacks_share(conditioning is not None)
    layout = so._Layout(folds=len(stack_folds), width=width, share=base if share else None,
                        nu=base + (1 if share else 0), size=base + (2 if share else 1))
    return StreamStack(core, stack_folds, layout)


# ---------------------------------------------------------------- truncation
def truncation_refusal(clipped, columns, bounds, engine):
    """Main's ``truncation_refusal``, with the SE from the engine's test-row forms."""
    if not isinstance(engine, StreamStack):
        return _MAIN_TRUNCATION(clipped, columns, bounds, engine)
    moved = int(np.sum(np.asarray(clipped)[:, list(columns)].any(axis=1)))
    if moved:
        return ms._truncation_record(
            f"the truncation bounds {bounds} move the mechanism of {moved} rows"
        )
    if not engine.folds:
        return None
    lower, upper = (float(bounds[0]), float(bounds[1]))
    edges = [np.log(b / (1.0 - b)) for b in (lower, upper) if 0.0 < b < 1.0]
    if not edges:
        return None
    core = engine.core
    core.test_pass()
    k = engine.k
    checked = [1] if k == 2 else list(columns)
    closest = np.inf
    for f, fold in enumerate(engine.folds):
        test = np.asarray(fold.test, dtype=bool)
        g = core.probabilities[f][test]
        om = core.om_own[test][:, 1:, 1:]
        for c in checked:
            coefficient = (np.eye(k)[c][None, 1:] - g[:, 1:]) / (1.0 - g[:, [c]])
            se = np.sqrt(np.clip(np.einsum("bm,bml,bl->b", coefficient, om, coefficient), 0.0, None))
            logit = np.log(g[:, c] / (1.0 - g[:, c]))
            for edge in edges:
                with np.errstate(divide="ignore", invalid="ignore"):
                    distance = np.abs(logit - edge) / se
                closest = min(closest, float(np.nanmin(distance)))
    if closest <= ms.TRUNCATION_MARGIN:
        return ms._truncation_record(
            f"a fitted logit lies {closest:.3g} standard errors from a truncation bound "
            f"{bounds}, within {ms.TRUNCATION_MARGIN}"
        )
    return None


# ---------------------------------------------------------------- the term
@dataclass(frozen=True)
class _Slim:
    stack: Any
    train: Any


class TermRider:
    """The term's training-row part: filled by the engine's pass 2, or by its own pass."""

    def __init__(self, folds, directions, weights, treatment_index, n, shift):
        self.folds, self.directions = folds, directions
        self.weights, self.treatment_index, self.n, self.shift = weights, treatment_index, n, shift
        self.rows = None

    def fill(self, extra_rows):
        self.rows = self.n * extra_rows

    def values(self):
        if self.rows is None:
            self.rows = self._own_pass()
        return self.rows - self.weights * self.shift

    def _own_pass(self):
        term = np.zeros(self.n)
        for fold, direction in zip(self.folds, self.directions):
            stack = fold.stack
            train = _index(fold.train)
            block = _rows_per_block(stack.dimension)
            for x, idx in _row_blocks(stack.design, train, block):
                gi = stack.probabilities[idx]
                indicator = np.zeros_like(gi)
                indicator[np.arange(idx.size), self.treatment_index[idx]] = 1.0
                c = self.weights[idx][:, None] * (indicator - gi)[:, 1:]
                term[idx] += self.n * np.einsum("bm,bm->b", c, x @ direction.reshape(c.shape[1], -1).T)
        return term


def plugin_mechanism_term(result, repeat, parameter, representer, bounds, share):
    nuisance = repeat.nuisance
    data = result.data
    truncation = nuisance.propensity.truncate(bounds)
    arms = tuple(float(a) for a in nuisance.arms)
    if nuisance.treatment_mechanism == "known":
        if bool(np.any(truncation.clipped)):
            return ms._refusal(
                "known_truncated",
                "the truncation bounds move a declared known mechanism, so the representer "
                "is not alpha(g_0)",
                "Pass g_bounds=(lower, upper) that contains every known probability.",
                reason=ms.RefusalReason.INVALID_DECLARATION,
            )
        engine = ms._engine(result, parameter, arms, (), known=truncation.values)
        return ms.MechanismTerm(np.zeros(data.n), correction=engine.bias().point)
    fits = nuisance.treatment_fits
    if not fits:
        return ms._refusal(
            "unrecorded",
            "the fit records no fitted treatment learner, so the mechanism score is not available",
        )
    if tuple(nuisance.treatment_covariates) != tuple(data.covariate_names):
        return ms._refusal(
            "treatment_design",
            "the treatment model read the covariates "
            f"{list(nuisance.treatment_covariates)}, and the stack rebuilds its design from "
            f"{list(data.covariate_names)}",
        )
    refusal = ms._learner_refusal(fits[0])
    if refusal is not None:
        return refusal
    t0 = time.perf_counter()
    folds = ms._stacks(fits, nuisance, data)
    t0 = _mark("stacks", t0)
    if isinstance(folds, ms.MechanismRefusal):
        return folds
    alpha, d_alpha, _ = ms.representer_g_derivative(
        parameter.group, parameter.arm, parameter.versus, arms,
        np.asarray(data.treatment, dtype=float), truncation.values, share,
    )
    if not np.allclose(alpha, representer, rtol=1e-10, atol=1e-12):
        raise RuntimeError(
            f"the closed-form representer of {parameter.name!r} departs from the fitted one"
        )
    moved = np.asarray(truncation.clipped, dtype=bool)
    b = np.where(moved, 0.0, d_alpha)
    n = data.n
    weights = np.asarray(data.weights, dtype=float)
    treatment_index = np.searchsorted(np.asarray(arms), np.asarray(data.treatment, dtype=float))
    directions, shift = [], 0.0
    for fold in folds:
        stack = fold.stack
        test = _index(fold.test)
        block = _rows_per_block(stack.dimension)
        carry = None
        for lo in range(0, test.size, block):  # main's axis-0 sum, carried (bit for bit)
            ti = test[lo:lo + block]
            g = stack.probabilities[ti]
            inner = (b[ti] * g).sum(axis=1)
            t = g[:, 1:] * (b[ti][:, 1:] - inner[:, None])
            coefficient = (weights[ti] * 2.0 * alpha[ti])[:, None] * t
            prod = coefficient[:, :, None] * stack.design[ti][:, None, :]
            if carry is not None:
                prod = np.concatenate([carry[None], prod])
            carry = prod.sum(axis=0)
        gradient = (carry if carry is not None else np.zeros_like(stack.theta)) / n
        direction = fold.inverse @ gradient.reshape(-1)
        directions.append(direction)
        shift += float(direction @ (stack.penalty @ stack.theta.reshape(-1)))
    t0 = _mark("gradient", t0)
    engine = ms._engine(result, parameter, arms, folds)
    # The rider keeps what its own pass reads (stack, train); the folds' J_k and factors are
    # released, so each lives only until the engine's dense step for its fold.
    rider = TermRider([_Slim(f.stack, f.train) for f in folds], directions, weights,
                      treatment_index, n, shift)
    del folds
    if isinstance(engine, StreamStack):
        engine.rider = rider
    columns = tuple(
        arms.index(level) for level in (parameter.arm, parameter.versus) if level is not None
    )
    refusal = ms.truncation_refusal(truncation.clipped, columns, bounds, engine)
    t0 = _mark("engine_pass1_test", t0)
    if refusal is not None:
        return ms.MechanismTerm(rider.values(), refusal=refusal)
    point = engine.bias().point
    _mark("pass2", t0)
    return ms.MechanismTerm(rider.values(), correction=point)


def install(patch):
    import cleverly.sensitivity.omitted_variable as ov

    def bias(self):
        return self._stream_bias() if isinstance(self, StreamStack) else _MAIN_BIAS(self)

    patch.setattr(ms.LogisticStack, "information", information)
    patch.setattr(ms, "_stacks", _stacks)
    patch.setattr(ms, "_engine", _engine)
    patch.setattr(ms, "truncation_refusal", truncation_refusal)
    patch.setattr(ms, "plugin_mechanism_term", plugin_mechanism_term)
    patch.setattr(ov, "plugin_mechanism_term", plugin_mechanism_term)
    patch.setattr(so.PluginStack, "bias", bias)

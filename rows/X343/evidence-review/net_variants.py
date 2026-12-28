"""The netting of the rule under other readings of what chance explains.

Every reading comes from the record of one fit at cleverly-tmle 6ad822cd, so one fit serves all of them.

old  the outcomes about their mean (440a2eeb)
C    the smaller of old and the same reading of the residuals (6ad822cd)
A    old, without the part of each loading that lies along a silent direction
AC   the smaller of A and the residuals
N    no netting
"""

import numpy as np

import cleverly.inference._silent_outcomes as rule

MODES = ("old", "C", "A", "AC", "N")


def _sums(block, combination, floor):
    """For each side: S, then E and D squared of old, of the residuals and of A."""
    out = np.zeros((2, 7))
    if block.codes.size == 0:
        return out
    out[:, :5] = rule._block_sums(block, combination, floor)
    if not block.silent.size:
        out[:, 5:] = out[:, 1:3]
        return out
    eta = block.loadings @ combination
    counts = np.bincount(block.codes, minlength=block.values.size)
    mean = counts @ block.values / block.codes.size
    spread = counts @ (block.values - mean) ** 2 / block.codes.size
    alone = np.zeros(block.codes.size)
    alone[block.silent] = block.parts @ combination
    for side, sign in enumerate((1.0, -1.0)):
        rows = np.flatnonzero(sign * eta > floor)
        if not rows.size:
            continue
        size = np.abs(eta[rows]) / block.scale[rows]
        at = rows[rule._leading(size, block.codes[rows], counts)[1]]
        left = eta[at] - alone[at]
        at, left = at[np.abs(left) > floor], left[np.abs(left) > floor]
        own = block.values[block.codes[at]]
        if own.size and np.any(own != own[0]):
            far = (own - own.mean()) ** 2
            out[side, 5] = np.sum(left**2 * (far - spread))
            out[side, 6] = np.sum((left**2 * far) ** 2)
    return out


def _explained(excess, noise):
    bound = np.sqrt(noise)
    return max(0.0, min(excess, bound) + bound)


def _shares(design, combination):
    found = dict.fromkeys(MODES, 0.0)
    blocks = design.outcomes
    if not blocks or design.variance is None:
        return found
    sizes = [np.abs(b.loadings) @ np.abs(combination) for b in blocks]
    floor = rule._NO_LOADING * max(np.max(size, initial=0.0) for size in sizes)
    if floor == 0.0 or not any(rule._may_be_silent(b, combination, floor) for b in blocks):
        return found
    causes = {}
    for block in blocks:
        causes[block.cause] = causes.get(block.cause, 0.0) + _sums(block, combination, floor)
    for sides in causes.values():
        for missing, *read in sides:
            old, residual, apart = (_explained(*read[k : k + 2]) for k in (0, 2, 4))
            net = (old, min(old, residual), apart, min(apart, residual), 0.0)
            for mode, value in zip(MODES, net, strict=True):
                found[mode] += max(0.0, missing - value)
    reported = max(combination @ design.variance @ combination, 0.0)
    for mode in MODES:
        missing = found[mode] / design.rows.count**2
        found[mode] = missing / (missing + reported) if missing + reported > 0.0 else 0.0
    return found


def read(estimate):
    """The silent share of an estimate under each reading, the largest over its splits."""
    parts = [_shares(part.design, part.coefficients) for part in estimate.deciding]
    out = {mode: max(part[mode] for part in parts) for mode in MODES}
    own = max(part.silent_share for part in estimate.deciding)
    assert abs(out["C"] - own) < 1e-12, "C is not the rule of the library"
    return out

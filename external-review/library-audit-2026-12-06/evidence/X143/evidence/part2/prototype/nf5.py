"""Row-chunked null_form with per-chunk buffers. Same elementwise operations, in the same order, as
_influence_at and null_form on c2677cb7 (unclustered path)."""
import numpy as np
from cleverly.sensitivity._balance_bands import _moments, _centre, _blocks, _arm_weight, NullForm

def _plan(lay, moments, contrast, arm, block):
    p = {"group": arm == contrast.group, "rest": arm in contrast.rest, "spread": arm in contrast.spread}
    p["spread_c"] = moments.spread[block]
    if p["group"]:
        p["gmean"] = moments.group_mean[block]
    if p["rest"]:
        p["rmean"] = moments.rest_mean[block]
    if p["spread"]:
        total = moments.arm_total[arm]; square = moments.arm_square[arm]
        p["total"], p["square"] = total, square
        p["effective"] = total - square / total
        p["amean"] = moments.arm_mean[arm][block]; p["avar"] = moments.arm_variance[arm][block]
        p["denom"] = 2.0 * p["spread_c"] * len(contrast.spread)
        p["smd"] = moments.smd[block]
    return p

def _at(lay, moments, contrast, arm, rows, x, p, value, tmp):
    n = lay.n
    omega = _arm_weight(lay, arm, contrast.focal, rows)
    value[...] = 0.0
    if p["group"]:
        np.subtract(x, p["gmean"], out=tmp); tmp *= (n * omega / moments.group_total)[:, None]; value += tmp
    if p["rest"]:
        np.subtract(x, p["rmean"], out=tmp); tmp *= (n * omega / moments.rest_total)[:, None]; value -= tmp
    value /= p["spread_c"]
    if p["spread"]:
        w = lay.base[rows]
        factor = 1.0 - 2.0 * w / p["total"] + p["square"] / p["total"] ** 2
        np.subtract(x, p["amean"], out=tmp); np.square(tmp, out=tmp)
        tmp -= p["avar"] * factor[:, None]
        # psi = (n w / effective)[:, None] * tmp
        np.multiply((n * w / p["effective"])[:, None], tmp, out=tmp)
        tmp /= p["denom"]                       # influence_spread
        np.multiply(p["smd"], tmp, out=tmp)     # smd * influence_spread
        tmp /= p["spread_c"]
        value -= tmp
    return value

def _accumulate(acc, chunk):
    if acc is None:
        return np.add.reduce(chunk, axis=0)
    return np.add.reduce(np.concatenate([acc[None, :], chunk]), axis=0)

def null_form5(lay, treatment, cluster=None, chunk=256, elements=None):
    n, columns = lay.n, lay.matrix.shape[1]
    centre = np.full(lay.rows, np.nan); se = np.full(lay.rows, np.nan); not_psd = np.zeros(lay.rows, dtype=bool)
    positive = [bool(np.all(lay.score[:, a] > 0)) for a in range(lay.arms)]
    with np.errstate(divide="ignore", invalid="ignore"):
        for index, contrast in enumerate(lay.contrasts):
            moments = _moments(lay, treatment, contrast)
            part = slice(index * columns, (index + 1) * columns)
            centre[part] = _centre(lay, contrast, moments)
            values = np.full(columns, np.nan)
            for block in _blocks(columns, n):
                width = block.stop - block.start
                if width == 1:
                    from cleverly.sensitivity._balance_bands import null_form as _nf
                    raise NotImplementedError
                if elements:
                    chunk = max(64, elements // width)
                plans = [_plan(lay, moments, contrast, a, block) for a in range(lay.arms)]
                ats = [np.empty((chunk, width)) for _ in range(lay.arms)]
                tmp = np.empty((chunk, width)); mean = np.empty((chunk, width))
                accs = [None] * lay.arms
                for start in range(0, n, chunk):
                    rows = slice(start, min(n, start + chunk)); r = rows.stop - rows.start
                    x = lay.matrix[rows, block]
                    m = mean[:r]; m[...] = 0.0; t = tmp[:r]
                    for arm in range(lay.arms):
                        at = _at(lay, moments, contrast, arm, rows, x, plans[arm], ats[arm][:r], t)
                        weight = lay.score[rows, arm][:, None]
                        if positive[arm]:
                            np.multiply(weight, at, out=t); m += t
                        else:
                            m += np.where(weight > 0, weight * at, 0.0)
                    for arm in range(lay.arms):
                        weight = lay.score[rows, arm][:, None]
                        if positive[arm]:
                            np.subtract(ats[arm][:r], m, out=t); np.square(t, out=t); np.multiply(weight, t, out=t)
                            sq = t
                        else:
                            sq = np.where(weight > 0, weight * (ats[arm][:r] - m) ** 2, 0.0)
                        accs[arm] = _accumulate(accs[arm], sq)
                total = np.zeros(width)
                for arm in range(lay.arms):
                    total += accs[arm]
                values[block] = np.where(total > 0, np.sqrt(np.maximum(total, 0.0)) / n, np.nan)
            se[part] = values
    return NullForm(centre=centre, se=se, not_psd=not_psd)

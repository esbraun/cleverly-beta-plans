import numpy as np
from cleverly.sensitivity._balance_bands import _moments, _centre, _blocks, _arm_weight, NullForm

def _influence_rows(lay, moments, contrast, arm, columns, rows, x):
    """_influence_at on a row slice, same elementwise operations in the same order."""
    n = lay.n
    omega = _arm_weight(lay, arm, contrast.focal, rows)
    spread = moments.spread[columns]
    value = np.zeros_like(x)
    if arm == contrast.group:
        value += (n * omega / moments.group_total)[:, None] * (x - moments.group_mean[columns])
    if arm in contrast.rest:
        value -= (n * omega / moments.rest_total)[:, None] * (x - moments.rest_mean[columns])
    value /= spread
    if arm in contrast.spread:
        w = lay.base[rows]
        total = moments.arm_total[arm]
        square = moments.arm_square[arm]
        effective = total - square / total
        factor = 1.0 - 2.0 * w / total + square / total**2
        psi = (n * w / effective)[:, None] * (
            (x - moments.arm_mean[arm][columns]) ** 2
            - moments.arm_variance[arm][columns] * factor[:, None]
        )
        influence_spread = psi / (2.0 * spread * len(contrast.spread))
        value -= moments.smd[columns] * influence_spread / spread
    return value

def _accumulate(acc, chunk):
    """Continue a sequential axis-0 sum: the same order as one np.sum over all rows (width >= 2)."""
    if acc is None:
        return np.add.reduce(chunk, axis=0)
    return np.add.reduce(np.concatenate([acc[None, :], chunk]), axis=0)

def null_form3(lay, treatment, cluster=None, chunk=2048, fast=False):
    assert cluster is None
    n, columns = lay.n, lay.matrix.shape[1]
    centre = np.full(lay.rows, np.nan); se = np.full(lay.rows, np.nan); not_psd = np.zeros(lay.rows, dtype=bool)
    with np.errstate(divide="ignore", invalid="ignore"):
        for index, contrast in enumerate(lay.contrasts):
            moments = _moments(lay, treatment, contrast)
            part = slice(index * columns, (index + 1) * columns)
            centre[part] = _centre(lay, contrast, moments)
            values = np.full(columns, np.nan)
            positive = [fast and bool(np.all(lay.score[:, a] > 0)) for a in range(lay.arms)]
            for block in _blocks(columns, n):
                width = block.stop - block.start
                step = n if width == 1 else chunk
                accs = [None] * lay.arms
                for start in range(0, n, step):
                    rows = slice(start, min(n, start + step))
                    x = lay.matrix[rows, block]
                    mean = np.zeros_like(x)
                    ats = []
                    for arm in range(lay.arms):
                        at = _influence_rows(lay, moments, contrast, arm, block, rows, x)
                        ats.append(at)
                        weight = lay.score[rows, arm][:, None]
                        if positive[arm]:
                            mean += weight * at
                        else:
                            mean += np.where(weight > 0, weight * at, 0.0)
                    for arm in range(lay.arms):
                        weight = lay.score[rows, arm][:, None]
                        if positive[arm]:
                            sq = ats[arm] - mean; np.square(sq, out=sq); sq = weight * sq
                        else:
                            sq = np.where(weight > 0, weight * (ats[arm] - mean) ** 2, 0.0)
                        accs[arm] = _accumulate(accs[arm], sq)
                total = np.zeros(width)
                for arm in range(lay.arms):
                    total += accs[arm]
                values[block] = np.where(total > 0, np.sqrt(np.maximum(total, 0.0)) / n, np.nan)
            se[part] = values
    return NullForm(centre=centre, se=se, not_psd=not_psd)

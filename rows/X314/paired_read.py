"""X314 frozen-acceptance rev 4, one ordered pair, target and mask.

No fits, schedule, key joins, or random draws. The caller verifies these,
the complete panel size and the shared index matrix (including draw count).
Offsets in diagnostics are zero-based positions in that complete panel.
"""

from dataclasses import dataclass
from numbers import Integral

import numpy as np
from scipy.stats import binomtest


@dataclass(frozen=True)
class Report:
    """Delivered original-scale vectors. Endpoints include any MOVER adjustment."""

    point: object
    se: object
    lower: object
    upper: object


_NAMES = ("mean", "median", "rms")


def _array(value, name, ndim, kinds="iuf"):
    a = np.asarray(value)
    if np.ma.isMaskedArray(value) or a.ndim != ndim or a.dtype.kind not in kinds:
        raise ValueError(f"invalid {name}")
    return a


def _check(bad, name):
    if np.any(bad):
        raise ValueError(f"{name} at offsets {np.flatnonzero(bad).tolist()}")


def _prepare(report, n, truth, arm, name):
    vectors = []
    for field in ("point", "se", "lower", "upper"):
        a = _array(getattr(report, field), field, 1).astype(float)
        if len(a) != n:
            raise ValueError(f"{name} {field} panel length")
        _check(~np.isfinite(a), f"{name} nonfinite {field}")
        vectors.append(a)
    p, se, lo, hi = vectors
    _check(se <= 0, f"{name} invalid SE")
    _check(lo >= hi, f"{name} invalid interval")
    if arm:
        _check((p <= 0) | (p >= 1), f"{name} undefined logit")
    else:
        _check((p < -1) | (p > 1), f"{name} invalid ATE point")
    _check((p < lo) | (p > hi), f"{name} point outside interval")
    cover = (lo <= truth) & (truth <= hi)
    raw = (p, se, truth)
    if arm:
        transformed = (_logit(p), se / (p * (1 - p)), _logit(truth))
    else:
        transformed = raw
    return cover, hi - lo, raw, transformed


def _logit(p):
    return np.log(p) - np.log1p(-p)


def _rate(events, keys):
    offsets = keys[events[keys]].tolist()
    count, n = len(offsets), len(keys)
    ci = binomtest(count, n).proportion_ci(confidence_level=.99, method="exact")
    return dict(count=count, denominator=n, fraction=count / n,
                ci=[float(ci.low), float(ci.high)], offsets=offsets)


def _summary(values):
    q = np.quantile(values, [0, .005, .05, .25, .5, .75, .95, .995, 1],
                    method="linear")
    return dict(mean=float(np.mean(values)), **dict(zip(
        ("min", "p005", "p05", "p25", "median", "p75", "p95", "p995", "max"),
        q.tolist())))


def _named(values):
    return dict(zip(_NAMES, values.tolist(), strict=True))


def _stats(series, keys, label):
    p, se, _ = series
    points, errors = p[keys], se[keys]
    # Identical floats can still have nonzero computed std after centering.
    if len(keys) < 2 or points.min() == points.max():
        raise ValueError(f"{label} undefined SD")
    sd = points.std(ddof=1)
    summaries = np.array([errors.mean(), np.median(errors),
                          np.sqrt(np.mean(errors ** 2))])
    if sd <= 0 or np.any(summaries <= 0):
        raise ValueError(f"{label} undefined scale")
    return sd, summaries, summaries / sd


def _details(series, stats, keys):
    p, se, truth = series
    sd, summaries, b = stats
    bias = p[keys].mean() - truth
    median = np.median(se)
    return dict(sd=float(sd), bias=float(bias), bias_over_sd=float(bias / sd),
                B=_named(b), se_summary=_named(summaries), se=_summary(se[keys]),
                full_se_median=float(median), tail=_rate(se > 2 * median, keys))


def _scale(x, y, keys, xs, ys):
    xp, xe, _ = x
    yp, ye, _ = y
    return dict(x=_details(x, xs, keys), y=_details(y, ys, keys),
                B_ratio=_named(xs[2] / ys[2]),
                correlation=float(np.corrcoef(xp[keys], yp[keys])[0, 1]),
                point_shift=_summary(xp[keys] - yp[keys]),
                se_change=_summary(xe[keys] - ye[keys]),
                se_ratio=_summary(xe[keys] / ye[keys]),
                new_tail=_rate((xe > 2 * np.median(xe)) &
                               (ye <= 2 * np.median(ye)), keys))


def _gate(value, samples, observed, outer):
    lo, hi = np.quantile(samples, [.005, .995], method="linear").tolist()
    return dict(value=float(value), ci=[lo, hi],
                observed_ok=bool(observed[0] <= value <= observed[1]),
                interval_ok=outer[0] <= lo <= hi <= outer[1])


def _gross(h, b):
    return dict(H=h >= .85, mean=.75 <= b["mean"] <= 1.25,
                median=.75 <= b["median"] <= 1.25)


def read_pair(x, y, *, truth, target, mask, indices, min_keys):
    """Read X against Y. Raise ValueError on an unresolved required reading.

    Supply the protocol minimum for this observed mask. Bootstrap samples
    reselect the mask with multiplicities and need defined statistics, not
    the observed minimum. Apply gross_ok only on designated pairs and masks.
    No result here decides panel acceptance.
    """
    mask = _array(mask, "mask", 1, "b")
    keys = np.flatnonzero(mask)
    if not isinstance(min_keys, Integral) or min_keys < 2 or len(keys) < min_keys:
        raise ValueError(f"insufficient mask size {len(keys)} for {min_keys}")
    indices = _array(indices, "indices", 2, "iu")
    if len(indices) < 2 or indices.shape[1] != len(mask):
        raise ValueError("need multiple full-panel resamples")
    if indices.min() < 0 or indices.max() >= len(mask):
        raise ValueError("resample index outside panel")
    truth = float(_array(truth, "truth", 0))
    arm = target in ("EY0", "EY1")
    if not arm and target != "ATE":
        raise ValueError("unknown target")
    if not ((0 < truth < 1) if arm else (-1 <= truth <= 1)):
        raise ValueError("invalid truth")
    try:
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            return _read(_prepare(x, len(mask), truth, arm, "x"),
                         _prepare(y, len(mask), truth, arm, "y"),
                         mask, keys, indices, arm)
    except FloatingPointError as exc:
        raise ValueError("undefined paired reading") from exc


def _read(left, right, mask, keys, indices, arm):
    hx, wx, raw_x, x = left
    hy, wy, raw_y, y = right
    difference = hx.astype(int) - hy
    xs, ys = _stats(x, keys, "x"), _stats(y, keys, "y")
    scale = _scale(x, y, keys, xs, ys)
    original = (_scale(raw_x, raw_y, keys, _stats(raw_x, keys, "original x"),
                       _stats(raw_y, keys, "original y")) if arm else scale)
    for name, h, width in (("x", hx, wx), ("y", hy, wy)):
        details = scale[name]
        details["H"] = _rate(h, keys)
        details["gross"] = _gross(details["H"]["fraction"], details["B"])
        original[name]["width"] = _summary(width[keys])

    # O(resamples + panel size) extra space, including for noncontiguous indices.
    draws = np.empty((len(indices), 8))
    for i, row in enumerate(indices):
        selected = row[mask[row]]
        sx, ex, bx = _stats(x, selected, f"resample {i} x")
        sy, ey, by = _stats(y, selected, f"resample {i} y")
        draws[i, 0] = difference[selected].mean()
        draws[i, 1:4] = bx / by
        draws[i, 4] = np.log(sx) - np.log(sy)
        draws[i, 5:] = np.log(ex) - np.log(ey)
    contrasts = {"H": _gate(difference[keys].mean(), draws[:, 0],
                            (-.03, .03), (-.06, .06))}
    for j, name in enumerate(_NAMES):
        contrasts[name] = _gate(scale["B_ratio"][name], draws[:, j + 1],
                                (.93, 1.07), (.86, 1.14))
    return dict(
        target_scale="logit" if arm else "identity", offsets=keys.tolist(),
        inference=scale, original=original, contrasts=contrasts,
        discordance=dict(x_only=_rate(hx & ~hy, keys), y_only=_rate(hy & ~hx, keys),
                         either=_rate(hx != hy, keys)),
        bootstrap_sd=dict(H=float(draws[:, 0].std(ddof=1)),
                          log_sd_ratio=float(draws[:, 4].std(ddof=1)),
                          log_se_ratio=_named(draws[:, 5:].std(axis=0, ddof=1))),
        paired_ok=all(c["observed_ok"] and c["interval_ok"] for c in contrasts.values()),
        gross_ok=all(all(scale[k]["gross"].values()) for k in ("x", "y")),
    )

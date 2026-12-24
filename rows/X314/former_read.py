"""Independent X314 local diagnostics. No fit, file access or candidate imports.

Freeze one path per required population, after excluding unused rows. Supply
full local H epsilon, never the scaled step. The caller owns chronology,
decision identity, trial exclusion, wall contacts and first-hit accounting.
"""

import math

import numpy as np
from scipy.special import expit


def _units(values):
    """Return integers in one dyadic unit for exact sums of binary64 data."""
    parts = [float(x).as_integer_ratio() for x in values]
    scale = max((d for _, d in parts), default=1)
    return [n * (scale // d) for n, d in parts], scale


def _cuts(order, p, w, reference):
    total = sum(w[i] for i in order)
    yield "all", None, order
    limit = None if reference is None else reference[0]
    yield "reference_lower", limit, [] if limit is None else [i for i in order if p[i] <= limit]
    end = cumulative = 0
    for percent in (5, 10, 25, 50, 75, 90):
        while 100 * cumulative < percent * total:
            cumulative += w[order[end]]
            end += 1
        cutoff = float(p[order[end - 1]]) if end else None
        while end and end < len(order) and p[order[end]] == cutoff:
            cumulative += w[order[end]]
            end += 1
        yield f"q{percent:02}", cutoff, order[:end]


def _any_hit(values):
    """Positive evidence survives missing data. A negative needs complete data."""
    if any(values):
        return True
    return False if values and None not in values else None


class FormerPath:
    """Like the historical path, binary vectors store the upper arm only.

    reference defines a fixed entry tail. Only bounds clips the proposal
    (None for automatic). Inputs are already restricted to required rows.
    """

    def __init__(self, entry, weights, arms, reference, *, bounds,
                 treatment=None, strata=None, n_strata=None):
        entry = np.array(entry, dtype=float, copy=True)
        weights = np.asarray(weights, dtype=float)
        n = len(weights)
        if weights.shape != (n,) or not np.all(np.isfinite(weights) & (weights >= 0)):
            raise ValueError("invalid population weights")
        if entry.shape != (n, len(arms)) and not (entry.shape == (n,) and len(arms) == 2):
            raise ValueError("invalid entry shape")
        if not arms or len(set(arms)) != len(arms):
            raise ValueError("invalid arms")
        if bounds is not None and not 0 < bounds[0] < bounds[1] < 1:
            raise ValueError("invalid explicit bounds")
        self.bounds = bounds
        self.shape = entry.shape
        self.w, self.dw = _units(weights)
        if treatment is not None:
            treatment = np.asarray(treatment)
            if treatment.shape != (n,) or not np.isin(treatment, arms).all():
                raise ValueError("invalid treatment")
        populations = {None: list(range(n))}
        if strata is not None:
            strata = np.asarray(strata)
            if strata.shape != (n,) or not np.issubdtype(strata.dtype, np.integer):
                raise ValueError("invalid strata")
            codes = np.unique(strata) if n_strata is None else range(n_strata)
            if not np.isin(strata, codes).all():
                raise ValueError("unknown stratum")
            for code in codes:
                populations[int(code)] = np.flatnonzero(strata == code).tolist()
        self.frozen = []
        for j, p in enumerate(self._columns(entry)):
            if not np.all((p > 0) & (p < 1)):
                raise ValueError("invalid effective entry")
            units, dp = _units(p)
            groups = []
            for code, rows in populations.items():
                order = sorted(rows, key=p.__getitem__)
                for name, cutoff, idx in _cuts(order, p, self.w, reference):
                    mass = sum(self.w[i] for i in idx)
                    before = sum(self.w[i] * units[i] for i in idx)
                    observed = None if treatment is None else [i for i in idx if treatment[i] == arms[j]]
                    info = dict(
                        arm=float(arms[j]), stratum=code, group=name, cutoff=cutoff,
                        n=len(idx), mass=mass / self.dw,
                        entry_expected_mass=before / (self.dw * dp),
                        arm_count=None if observed is None else len(observed),
                        observed_mass=None if observed is None else sum(self.w[i] for i in observed) / self.dw,
                    )
                    groups.append((idx, info, before, dp))
            self.frozen.append(groups)

    def _columns(self, values):
        if values.shape != self.shape:
            raise ValueError("shape changed since entry")
        return (1.0 - values, values) if values.ndim == 1 else values.T

    def groups(self, endpoint, *, unavailable=None):
        """Read h or a separately supplied actual state. Never compare rounded R."""
        records = []
        for column, groups in zip(self._columns(np.asarray(endpoint, dtype=float)), self.frozen, strict=True):
            valid = (column > 0) & (column < 1)
            units, dq = _units(np.where(valid, column, 0))
            for idx, info, before, dp in groups:
                record = dict(info, R=None, expected_mass=None, failure=None,
                              equality=None, evaluable=False, unavailable=None)
                records.append(record)
                if not before:
                    record["unavailable"] = "zero_mass"
                elif unavailable:
                    record["unavailable"] = unavailable
                elif not valid[idx].all():
                    record["unavailable"] = ("saturated_proposal" if np.isfinite(column[idx]).all()
                                             else "unformed_proposal")
                else:
                    after = sum(self.w[i] * units[i] for i in idx)
                    a, b = after * dp, before * dq
                    try:
                        ratio = a / b
                    except OverflowError:
                        record["unavailable"] = "nonfinite_ratio"
                        continue
                    record.update(evaluable=True, R=ratio, expected_mass=after / (self.dw * dq))
                    if a > 3 * b:
                        record["failure"] = "treatment_ratio_high"
                    elif b > 3 * a:
                        record["failure"] = "treatment_ratio_low"
                    elif a == 3 * b or b == 3 * a:
                        record["equality"] = "high" if a > b else "low"
        return records

    def read(self, incoming=None, increment=None, *, reached=True, unavailable=None):
        """Read one decision before rejection. Unknown test results are None.

        Use unavailable='zero_fraction' for skipped carries. An automatic
        saturated r can still identify no clipping, but cannot supply all
        ratios. A numeric clamp can yield an interior h even then.
        """
        reason = unavailable if reached else "unreached"
        if not reason and (incoming is None or increment is None):
            reason = "unformed_proposal"
        if not reason:
            p = np.asarray(incoming, dtype=float)
            delta = np.asarray(increment, dtype=float)
            if p.shape != self.shape or delta.shape != self.shape:
                raise ValueError("proposal shape changed since entry")
            if not p.size or not any(self.w):
                reason = "zero_mass"
            elif not np.all((p > 0) & (p < 1)):
                reason = "invalid_incoming"
            elif not np.isfinite(delta).all():
                reason = "nonfinite_increment"
        if reason:
            return dict(reached=reached, unavailable=reason, increment_hit=None, ratio_hit=None,
                        both=None, clipped=None, increment_equal=None, increment_exceeded=None,
                        max_clipped_increment=None,
                        groups=self.groups(np.full(self.shape, np.nan), unavailable=reason))

        with np.errstate(under="ignore"):
            raw = expit(np.log(p) - np.log1p(-p) + delta)
        # Preserve identity and the historical signed round-trip guard.
        r = np.where(delta > 0, np.maximum(raw, p), np.where(delta < 0, np.minimum(raw, p), p))
        h = r if self.bounds is None else np.clip(r, *self.bounds)
        changed = np.abs(delta[h != r])
        limit = math.log(3.0)
        exceeded = int(np.count_nonzero(changed > limit))
        groups = self.groups(h)
        active = [g for g in groups if g["unavailable"] != "zero_mass"]
        ratio_hit = _any_hit([bool(g["failure"]) if g["evaluable"] else None for g in active])
        reason = next((g["unavailable"] for g in active if not g["evaluable"]), None)
        return dict(reached=True, unavailable=reason, increment_hit=bool(exceeded),
                    ratio_hit=ratio_hit, both=None if ratio_hit is None else ratio_hit and bool(exceeded),
                    clipped=int(changed.size), increment_equal=int(np.count_nonzero(changed == limit)),
                    increment_exceeded=exceeded, max_clipped_increment=float(changed.max(initial=0)),
                    groups=groups)

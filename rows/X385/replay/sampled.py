"""Read the registered clauses, preserving committed row order and bootstrap seeds."""

import dataclasses
import math
import sys
from functools import cached_property
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t
from tests.studies.evidence import performance
from tests.studies.evidence import property_failures as pf
from tests.studies.evidence.seeds import stream_seed

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "evidence-review/sampled-gates")
)
import worst


def bias_sets(e, k, level):
    c = t.ppf((1 + level) / 2, len(e) - k - 1)
    return [worst.blocks(e, k, c, sign) for sign in (1, -1)]


def sd_set(e, k, big):
    # Zero weight on the mean maximizes SD exactly, including near ties.
    return worst.blocks(e, k, 1, 0) if big else worst.var_window(e, k)


def ratios(e, se, k, rms=False):
    if (
        not np.isfinite(e).all()
        or not np.isfinite(se).all()
        or not se.mean()
        or not np.delete(e, sd_set(e, k, False)).std()
    ):
        return None
    low, fixed = worst.ratio(e, se, k, -1, rms)
    if not fixed:
        return None
    high, _ = worst.ratio(e, se, k, 1, rms)
    return [low, high]


def remaining(x, cut):
    keep = np.ones(len(x), bool)
    keep[cut] = False
    return x.loc[keep]


def binary_sets(z, k):
    return [np.argsort(sign * z, kind="stable")[:k] for sign in (-1, 1)]


def judge(c, ctx, row):
    values = c.candidates(ctx, row)
    assert values
    return all(j.passed for _, j in values)


def flagged(x, ids):
    # reported_rows ranks survivors. The screen is keyed by the original id.
    return x.get("registered_id", x.replicate).isin(ids)


def proportion(c, ctx, row, x, k, ids):
    field, rate = (
        ("covered", "coverage")
        if c.statistic == "S2"
        else ("rejected", "rejection_rate")
    )
    z = x[field].to_numpy(float)
    assert np.isin(z, [0, 1]).all()

    def read(h, n):
        if n <= 0:
            return None
        v = row.copy()
        v["replicates"] = n
        v[rate] = h / n
        return judge(c, ctx, v)

    if ids is not None:
        kept = z[~flagged(x, ids).to_numpy()]
        return read(kept.sum(), len(z)), read(kept.sum(), len(kept))
    hit, miss = binary_sets(z, k)
    return read(z.sum() - z[hit].sum(), len(z)), combine(
        [read(z.sum() - z[r].sum(), len(z) - k) for r in (hit, miss)]
    )


def binary(record, module, summary, row, k):
    """The standalone S2/S3 summary reader, including committed failures."""
    rule = pf.rule_for(row["property"], module)
    if not rule:
        return None
    ctx = pf.Context(record, pd.DataFrame(), summary, groups=pf.module_groups(module))
    clauses = [c for c in rule.clauses if c.applies(ctx, row)]
    if not clauses or any(
        c.statistic not in ("S2", "S3")
        or c.reads
        or c.name == "refusal rate below bound"
        for c in clauses
    ):
        return None
    row = row.copy()
    row["failed_replicates"] = 0
    n = int(row.replicates)
    pairs = []
    for c in clauses:
        field, rate = (
            ("covered", "coverage")
            if c.statistic == "S2"
            else ("rejected", "rejection_rate")
        )
        # Only the count matters for both endpoints of these clauses.
        x = pd.DataFrame({field: np.arange(n) < round(float(row[rate]) * n)})
        pairs.append(proportion(c, ctx, row, x, k, None))
    return list(readings(pairs))


def combine(values):
    if False in values:
        return False
    return None if not values or None in values else True


def readings(pairs):
    return tuple(combine([p[i] for p in pairs]) for i in range(2))


def displacement(a, b, k):
    d = np.sort(b - a)
    lo, hi = d[: len(d) - k].mean(), d[k:].mean()
    sd = np.delete(a, sd_set(a, k, True)).std(ddof=1)
    return 0.0 if lo <= 0 <= hi else min(abs(lo), abs(hi)) / sd


def ladder_sets(ctx, frames, counts, spread):
    sizes = {q: math.log(x.n.iloc[0]) for q, x in frames.items()}
    mid = np.mean(list(sizes.values()))
    for sign in (1, -1):
        parts = []
        for q, x in frames.items():
            big = sign * (sizes[q] - mid) > 0
            k = counts[q]
            if spread:
                cut = sd_set(pf._errors(ctx, x), k, big)
            else:
                se = x.std_error.to_numpy(float)
                cut = np.argsort(se if big else -se, kind="stable")[:k]
            parts.append(remaining(x, cut))
        yield pd.concat(parts, ignore_index=True)


def linked(c, ctx, row, loss, exact):
    cells = list(dict.fromkeys(c.reads(ctx, row)))
    frames = {q: ctx.cell(*q) for q in cells}
    if not cells or any(
        len(x) - (flagged(x, loss[q]).sum() if exact else loss[q]) < 2
        for q, x in frames.items()
    ):
        return None
    if exact:
        parts = []
        for q, x in frames.items():
            kept = x.loc[~flagged(x, loss[q])]
            if c.statistic == "S12" and len(kept) < 2:
                return None
            rank = kept.replicate.rank(method="first").astype(int) - 1
            parts.append(
                kept.assign(
                    requested_replicates=len(kept), failed_replicates=0, replicate=rank
                )
            )
        return judge(
            c, dataclasses.replace(ctx, rows=pd.concat(parts, ignore_index=True)), row
        )
    if c.statistic == "S6":
        spread = str(row.cell).endswith("empirical_sd")
        return all(
            judge(c, dataclasses.replace(ctx, rows=x), row)
            for x in ladder_sets(ctx, frames, loss, spread)
        )
    if c.statistic in ("S7", "S9"):
        # Paired gain and spread need exact flags, just like other non-bias pairs.
        return None
    assert c.statistic == "S12"
    threshold = worst.row_value(row, c, ctx) - c.read(ctx, row).slack
    for a, b in zip(cells[::2], cells[1::2], strict=True):
        p, q = (frames[z].sort_values("replicate") for z in (a, b))
        if list(p.replicate) != list(q.replicate) or loss[a] != loss[b]:
            return None
        if (
            not displacement(pf._errors(ctx, p), pf._errors(ctx, q), loss[a])
            >= threshold
        ):
            return False
    return True


def properties(ctx, module, row, loss, exact, raw=None):
    row = row.copy()
    row["failed_replicates"] = 0
    key = row["property"], row.cell
    x = ctx.cell(*key)
    rule = pf.rule_for(key[0], module)
    pairs = []
    for c in rule.clauses:
        if not c.applies(ctx, row):
            continue
        base = bool(c.read(ctx, row).passed)
        if c.reads:
            miss = base
            if c.statistic == "S7":
                miss = None
                if exact:
                    parts = []
                    for q in c.reads(ctx, row):
                        arm = ctx.cell(*q)
                        parts.append(
                            arm.assign(
                                covered=arm.covered.mask(flagged(arm, loss[q]), 0)
                            )
                        )
                    miss = judge(
                        c, dataclasses.replace(ctx, rows=pd.concat(parts)), row
                    )
            pairs.append((miss, linked(c, ctx, row, loss, exact)))
            continue
        ids = loss[key] if exact else None
        k = 0 if exact else loss[key]
        if c.name == "refusal rate below bound":
            all_rows = pf.cell_frame(raw, *key)
            flags = module.withheld(all_rows)

            def refused(n, h, clause=c):
                if n <= 0:
                    return None
                v = row.copy()
                v[module.REFUSAL_DRAWS] = n
                v[module.REFUSAL_RATE] = h / n
                return judge(clause, ctx, v)

            n = len(flags)
            k = 0 if exact else loss.get(("refusals", key[1]), k)
            if exact:
                mark = all_rows.replicate.isin(ids)
                pairs.append(
                    (
                        refused(n, (flags | mark).sum()),
                        refused((~mark).sum(), flags[~mark].sum()),
                    )
                )
            else:
                h = int(flags.sum())
                pairs.append(
                    (
                        refused(n, min(n, h + k)),
                        combine(
                            [
                                refused(n - k, max(0, h - k)),
                                refused(n - k, min(h, n - k)),
                            ]
                        ),
                    )
                )
            continue
        if c.statistic in ("S2", "S3"):
            pairs.append(proportion(c, ctx, row, x, k, ids))
            continue
        if len(x) - k < 2:
            pairs.append((base, None))
            continue
        if exact:
            cuts = [np.flatnonzero(flagged(x, ids))]
        else:
            e = pf._errors(ctx, x)
            if c.statistic == "S1":
                cuts = bias_sets(e, k, ctx.margins.confidence_level)
            elif c.name in (
                "efficiency empirical in efficiency band",
                "efficiency above band",
            ):
                cuts = [sd_set(e, k, big) for big in (True, False)]
            elif c.name == "efficiency reported in efficiency band":
                cuts = binary_sets(x.std_error.to_numpy(float), k)
            else:
                assert c.statistic in ("S4", "S5")
                cuts = ratios(e, x.std_error.to_numpy(float), k)
        variants = []
        for cut in cuts or []:
            kept = remaining(x, cut)
            if len(kept) < 2:
                variants.append(None)
            else:
                variants.append(judge(c, dataclasses.replace(ctx, rows=kept), row))
        pairs.append((base, combine(variants)))
    return readings(pairs)


def primary(record, x, key, loss, exact):
    seed = stream_seed(record, "performance", *key)

    def read(frame):
        return performance._cell((record, frame, key, seed))

    if exact:
        mask = x.replicate.isin(loss)
        kept = x.loc[~mask]
        miss = read(x.assign(covered=x.covered.mask(mask, 0)))["passed"]
        return miss, read(kept)["passed"] if len(kept) > 1 else None
    k = loss
    z = x.covered.to_numpy(float)
    hits, misses = binary_sets(z, k)
    z = z.copy()
    z[hits] = 0
    miss = read(x.assign(covered=z))["passed"]
    if len(x) - k < 2:
        return miss, None
    truth = (
        x.truth.to_numpy(float)
        if record.truth_varies_by_replicate
        else performance.truth_on_inference_scale(
            key[2], float(x.truth.iloc[0]), str(x.inference_scale.iloc[0])
        )
    )
    e = x.inference_estimate.to_numpy(float) - truth
    ok = all(
        read(remaining(x, r))["bias_equivalent"]
        for r in bias_sets(e, k, record.margins.confidence_level)
    )
    if key[1] not in record.point_only_scenarios:
        sets = ratios(e, x.std_error.to_numpy(float), k)
        if sets is None:
            return miss, None
        ok &= all(read(remaining(x, r))["se_calibrated"] for r in sets)
        ok &= all(read(remaining(x, r))["coverage_valid"] for r in (hits, misses))
    return miss, bool(ok)


class Study:
    def __init__(self, m, p):
        self.m, self.p = m, p
        self.record = m.STUDY
        self.path = m.STUDY.artifacts

    @cached_property
    def raw(self):
        return pd.read_parquet(self.path / "property-replicates.parquet")

    @cached_property
    def ctx(self):
        rows = self.raw
        if hasattr(self.p, "SUMMARY_ROWS"):
            rows = rows.assign(registered_id=rows.replicate)
        summary = pd.read_csv(self.path / "properties.csv")
        return pf.Context(
            self.record,
            pf.summary_rows(self.p, rows),
            summary,
            {},
            pf.module_groups(self.p),
        )

    @cached_property
    def primary_rows(self):
        return pd.read_parquet(self.path / "replicates.parquet")

    def dependencies(self, r):
        q = r["family"], r["cell"]
        if r["gate"] != "property" or self.record.slug in SPECIAL:
            return [q]
        ctx = self.ctx
        s = ctx.summary
        row = s.loc[(s.property == q[0]) & (s.cell == q[1])].squeeze(axis=0)
        cells = [] if r["stream"] == "linked ladder" else [q]
        for c in pf.rule_for(q[0], self.p).clauses:
            if c.reads and c.applies(ctx, row):
                cells.extend(c.reads(ctx, row))
        return list(dict.fromkeys(cells))

    def read(self, r, loss, exact=False):
        q = r["family"], r["cell"]
        from other_readers import paired, special

        self.details = {}
        if r["gate"] == "parity":
            # G1 reads the largest absolute paired difference. Misses change
            # neither quantity. Removing the smallest differences keeps the worst.
            from tests.studies.evidence import parity

            gate, field = r["role"].split()
            assert gate == "G1"
            wide = parity._paired(self.primary_rows, self.record, *q)
            delta = (
                wide[field][self.record.implementation]
                - wide[field][self.record.reference]
            )
            kept = (
                delta.loc[~delta.index.isin(loss[q])]
                if exact
                else delta.loc[delta.abs().sort_values().index[loss[q] :]]
            )
            before = r["before"] == "True"
            return (
                before,
                before,
                parity._row(gate, *q, field, kept, parity.G1_TOLERANCE)["passed"]
                if len(kept)
                else None,
            )
        if r["gate"] == "paired":
            return paired(self, r, loss[q], exact)
        if self.record.slug in SPECIAL and r["gate"] != "performance":
            assert not exact
            return special(self, r, loss[q])
        before = r["before"] == "True"
        if r["gate"] == "performance":
            x = self.primary_rows
            x = x.loc[
                (x.scenario == q[0])
                & (x.estimand == q[1])
                & (x.implementation == self.record.implementation)
            ]
            return before, *primary(
                self.record, x, (self.record.implementation, *q), loss[q], exact
            )
        s = self.ctx.summary
        row = s.loc[(s.property == q[0]) & (s.cell == q[1])].squeeze(axis=0)
        assert bool(row.passed) == before
        if not exact and q in loss:
            counts = binary(self.record, self.p, s, row, loss[q])
            if counts is not None:
                return before, *counts
        return before, *properties(self.ctx, self.p, row, loss, exact, self.raw)


SPECIAL = {
    "learned-regimen-fold-covariance",
    "projection-thin-cells",
    "replicate-thin-projections",
    "working-model-few-events",
}

"""The registered paired comparison and the studies with private summary tables."""

import dataclasses
import json
from functools import lru_cache
from unittest.mock import patch

import numpy as np
import pandas as pd
from tests.studies.evidence import comparison, performance
from tests.studies.evidence.pairing import paired_wide
from tests.studies.evidence.seeds import stream_seed

from sampled import bias_sets, binary_sets, combine, ratios, remaining


def pair_read(record, frame):
    summary = performance.summarize(
        frame, truth_varies=record.truth_varies_by_replicate
    )
    tests = performance.independent_performance_tests(frame, record=record, n_jobs=1)
    return comparison.equivalence(frame, summary, tests, record=record, n_jobs=1).iloc[
        0
    ]


def paired(study, r, loss, exact):
    record = study.record
    subject, ref = record.implementation, record.reference
    rows = study.primary_rows
    frame = rows.loc[
        (rows.scenario == r["family"])
        & (rows.estimand == r["cell"])
        & rows.implementation.isin([subject, ref])
    ]
    before = r["before"] == "True"
    if exact:
        mask = frame.replicate.isin(loss)
        # A withheld cleverly interval cannot change a reference fit's coverage.
        miss = frame.assign(
            covered=frame.covered.mask(mask & (frame.implementation == subject), 0)
        )
        kept = frame.loc[~mask]
        ok = pair_read(record, miss).passed
        if kept.replicate.nunique() < 2:
            return before, ok, None
        return before, ok, pair_read(record, kept).passed
    shared = paired_wide(
        frame.loc[frame.replicate < record.replicates_of(ref, r["family"])],
        ("estimate",),
        implementations=(subject, ref),
    )
    d = shared.column("estimate", subject) - shared.column("estimate", ref)
    # All registered pairs also require non-inferiority legs. Bias alone cannot close one.
    detail = []
    if len(d) - loss >= 2:
        for cut in bias_sets(d, loss, record.margins.confidence_level):
            ids = shared.frame.index[cut]
            detail.append(
                bool(
                    pair_read(
                        record, frame.loc[~frame.replicate.isin(ids)]
                    ).paired_similarity
                )
            )
    study.details["paired_bias"] = detail
    study.details["reason"] = (
        "paired RMSE, coverage and calibration require exact flags"
    )
    return before, None, None


def primary_regimen(study, gate, k):
    """The primary performance stream and its same-seed count of shown attempts."""
    m = study.m
    record = study.record
    x = study.primary_rows
    if gate == "insufficient intervals":
        raw = study.raw
        attempts = raw.loc[(raw.property == "primary") & (raw.cell == "primary")]
        assert sorted(x.replicate) == sorted(attempts.replicate)
        return regimen(m, attempts, "primary", gate, k)
    key = (record.implementation, m.PRIMARY_SCENARIO, x.estimand.iloc[0])
    assert (
        x.estimand.nunique() == 1
        and x.scenario.eq(key[1]).all()
        and x.implementation.eq(key[0]).all()
    )
    seed = stream_seed(record, "performance", *key)
    field = {"coverage": "coverage_valid", "se ratio": "se_calibrated"}[gate]

    def read(frame):
        return bool(performance._cell((record, frame, key, seed))[field])

    before = read(x)
    miss = before
    if gate == "coverage":
        cuts = binary_sets(x.covered.to_numpy(float), k)
        bad = x.copy()
        bad.loc[x.index[cuts[0]], "covered"] = 0
        miss = read(bad)
    elif len(x) - k >= 2:
        cuts = ratios(
            (x.inference_estimate - x.truth).to_numpy(float),
            x.std_error.to_numpy(float),
            k,
        )
    else:
        cuts = None
    omit = (
        combine([read(remaining(x, cut)) for cut in cuts or []])
        if len(x) - k >= 2
        else None
    )
    return before, miss, omit


def regimen(m, frame, name, gate, k):
    x = frame if "se" in frame else frame.rename(columns={"std_error": "se"})
    shown = x.loc[x.shown]

    def read(rows):
        if not len(rows):
            return None
        red = m.summarize(name, rows)["red"]
        if "insufficient intervals" in red or "zero spread" in red:
            return (
                False
                if gate == "insufficient intervals"
                or gate in ("coverage", "bias", "se ratio")
                else None
            )
        label = {
            "missing": "without interval",
            "fallback": "pair fallback",
            "se ratio": "SE sanity" if name == "primary" else "SE ratio",
        }.get(gate, gate)
        if name.startswith("N") and gate in ("se ratio", "coverage"):
            label = "control"
        return label not in red

    before = read(x)
    miss = before
    if gate == "missing":
        # Charge the additional withheld attempts, even when the omitted set is unknown.
        bad = x.copy()
        bad.loc[shown.index[:k], "shown"] = False
        miss = read(bad)
        cuts = [np.argsort(~x.shown.to_numpy(), kind="stable")[:k]]
    elif gate == "fallback":
        cuts = [
            np.argsort(
                (~x.shown).to_numpy(int) + x.fallback.fillna(False).to_numpy(int) * 2,
                kind="stable",
            )[:k]
        ]
    else:
        if len(shown) - k < 2:
            return before, False if gate == "coverage" else miss, False
        e = (shown.estimate - shown.truth).to_numpy(float)
        if gate == "coverage":
            subset = binary_sets(shown.covered.to_numpy(float), k)
            bad = x.copy()
            bad.loc[shown.index[subset[0]], "covered"] = 0
            miss = read(bad)
        elif gate == "bias":
            subset = bias_sets(e, k, m.STUDY.margins.confidence_level)
        elif gate == "se ratio":
            subset = ratios(e, shown.se.to_numpy(float), k)
        else:
            assert gate == "insufficient intervals"
            subset = [np.arange(k)]
        cuts = [np.flatnonzero(x.index.isin(shown.index[r])) for r in subset or []]
    return before, miss, combine([read(remaining(x, r)) for r in cuts])


def max_fraction(a, b, k):
    """Maximize the kept ratio of sums. At its value v, max sum(a-v*b) is zero."""
    assert np.all(b > 0)
    value = a.sum() / b.sum()
    previous = None
    while True:
        cut = np.sort(np.argsort(a - value * b, kind="stable")[:k])
        if np.array_equal(previous, cut):
            return cut
        updated = np.delete(a, cut).sum() / np.delete(b, cut).sum()
        if updated <= value:
            return cut
        previous, value = cut, updated


def paired_drop(rows, x, cut):
    return rows.loc[~rows.replicate.isin(x.replicate.iloc[cut])]


def thin(m, rows, name, k, working=False):
    if working:
        cell, _, _ = m.cell_of(name)
        rows = (
            rows.sort_values("replicate", kind="stable").groupby("cell").head(cell.kept)
        )
        if (rows.groupby("cell").size() < cell.kept).any():
            return False, False, False
    x = rows.loc[rows.cell == name]

    def read(frame, removed=0):
        if working:
            expected = dataclasses.replace(cell, kept=cell.kept - removed)
            with (
                patch.object(m, "CELLS", {}),
                patch.object(m, "THIN_CELLS", {cell.name: expected}),
            ):
                table = m.gate_table(frame)
        else:
            table = m.gate_table(frame)
        return table.loc[table.cell == name].set_index("gate").passed.to_dict()

    base = read(rows)
    assert base
    if len(x) - k < 2:
        return all(base.values()), None, None
    miss = rows.copy()
    cuts = {}
    for gate in base:
        if gate in ("coverage", "control", "joint", "joint_control"):
            field = "rejected" if gate.startswith("joint") else "covered"
            cuts[gate] = binary_sets(x[field].to_numpy(float), k)
            miss.loc[x.index[cuts[gate][0]], field] = 0
        elif gate in ("se_ratio", "se_control"):
            cuts[gate] = ratios(
                x.estimate.to_numpy(float), x.std_error.to_numpy(float), k, rms=True
            )
        elif gate == "width":
            plain = rows.loc[rows.cell.str.endswith("__first_order")].set_index(
                "replicate"
            )
            b = plain.loc[x.replicate, "width"].to_numpy(float)
            cuts[gate] = [max_fraction(x.width.to_numpy(float), b, k)]
        else:
            assert gate == "withheld"
            miss.loc[x.index[:k], "lost_withheld"] += 1
            cuts[gate] = [
                max_fraction(
                    (x.lost_withheld + x.lost_unclassified).to_numpy(float),
                    x.fit_attempts.to_numpy(float),
                    k,
                )
            ]
    omitted = []
    for gate, sets in cuts.items():
        if sets is None:
            omitted.append(None)
            continue
        for cut in sets:
            omitted.append(read(paired_drop(rows, x, cut), len(cut))[gate])
    return all(base.values()), all(read(miss).values()), combine(omitted)


def window(m, gate, name, hits, owners, size, band, loss, *, withhold=False):
    """Use only the committed prefix. Owners are draw IDs, including repeats."""
    z = np.asarray(hits, dtype=int)[:size]
    owners = np.asarray(owners)[:size]
    assert len(owners) == len(z)

    def passed(values, count):
        return bool(m._share_gate(gate, name, values, count, band)[-1])

    if len(z) < size:
        return False, False, False
    before = passed(z, size)
    ids, group = np.unique(owners, return_inverse=True)
    if isinstance(loss, set):
        drop = np.isin(owners, list(loss))
        miss = np.where(drop, int(withhold), z)
        return before, passed(miss, size), passed(z[~drop], size - int(drop.sum()))

    # Each replicate ends in at most one shown fit. At a decision gate
    # these are zeros. Partition by whether that fit is in the prefix.
    k = min(loss, len(ids))
    miss = z.copy()
    miss[np.flatnonzero(z != int(withhold))[:k]] = int(withhold)
    if len(ids) == size:
        cuts = binary_sets(z, k)
        omit = all(passed(np.delete(z, cut), size - k) for cut in cuts)
    else:
        ones = np.bincount(group, weights=z).astype(int)
        zeros = np.bincount(group) - ones
        assert zeros.max() <= 1
        # For each possible number of removed zeros, the lower limit
        # is worst after losing the most ones, the upper after the least.
        # Evaluate those counts with the study's exact limits.
        omit = True
        for largest in (True, False):
            sums = []
            for j in (0, 1):
                a = np.sort(ones[zeros == j])
                sums.append(np.r_[0, np.cumsum(a[::-1] if largest else a)])
            for b in range(max(0, k - len(sums[0]) + 1), min(k + 1, len(sums[1]))):
                a = sums[0][k - b] + sums[1][b]
                n = size - a - b
                if not passed(np.arange(n) < z.sum() - a, n):
                    omit = False
                    break
    return before, passed(miss, size), omit


def working(m, rows, name, k):
    cell, _, arm = m.cell_of(name)
    rows = rows.sort_values("replicate", kind="stable")
    x = rows.loc[rows.cell == name]
    today = rows.loc[rows.cell.str.endswith("__" + m.TODAY)]
    readings = []

    def share(gate, frame, field, size, band):
        readings.append(
            window(
                m,
                gate,
                name,
                frame[field],
                frame.replicate,
                size,
                band,
                k,
                withhold=field != "covered",
            )
        )

    if cell.coverage:
        if arm == m.KEPT:
            share("coverage", x, "covered", m.SAMPLE, (m.COVERAGE_FLOOR, 1.0))
        else:
            share("control", x, "covered", m.SAMPLE, (0.0, m.NOMINAL))
    if arm == m.KEPT and cell.loss_limit is not None:
        share("loss", today, "withheld", m.LOSS_SAMPLE, (0.0, cell.loss_limit))
    if arm == m.KEPT and cell.silent_limit is not None:
        if cell.bystander is not None:
            share(
                "bystander",
                x,
                "bystander_today",
                cell.replicates,
                (0.0, m.VARIES_LIMIT),
            )
        counts = {}
        for gate in m.CLASSES:
            counts[gate] = x["withheld_" + gate].to_numpy(int).clip(min=0) + (
                x["case"] == m.CLASSES.index(gate)
            ).to_numpy(int)
        for gate, size, band in (
            (m.SILENT, cell.silent_sample, (cell.silent_limit, 1.0)),
            (m.VARIES, cell.varies_sample, (0.0, m.VARIES_LIMIT)),
        ):
            owners = np.repeat(x.replicate.to_numpy(), counts[gate])
            readings.append(
                window(
                    m,
                    gate,
                    name,
                    m.decisions(x, gate),
                    owners,
                    size,
                    band,
                    k,
                    withhold=True,
                )
            )
        # The class balance uses all decisions, without a fixed prefix.
        total = sum(counts.values())
        for gate in (m.SILENT, m.VARIES):
            a = counts[gate]
            before = bool(a.sum() >= m.CLASS_FLOOR * total.sum())
            # Minimize the remaining slack against the registered floor.
            cut = np.argsort(a - m.CLASS_FLOOR * total)[::-1][:k]
            n = np.delete(total, cut).sum()
            omit = bool(n and np.delete(a, cut).sum() >= m.CLASS_FLOOR * n)
            readings.append((before, before, omit))
    assert readings
    return tuple(map(all, zip(*readings, strict=True)))


@lru_cache(maxsize=4)
def cell_parts(directory):
    """Index compact files by cell without keeping the row tables in memory."""
    import pyarrow.parquet as pq
    from tests.studies.evidence.manifest import row_parts

    paths = row_parts(directory / "property-replicates.parquet")
    hashes = json.loads((directory / "manifest.json").read_text(encoding="utf8"))[
        "sha256"
    ]
    expected = sorted(
        name
        for name in hashes
        if name.startswith("property-replicates.") and name.endswith(".parquet")
    )
    if [p.name for p in paths] != expected:
        raise ValueError("missing or unexpected property parts in " + directory.name)
    return {
        path: set(
            pq.read_table(path, columns=["cell"], use_threads=False)
            .column(0)
            .unique()
            .to_pylist()
        )
        for path in paths
    }


def target_rows(directory, cells):
    import pyarrow as pa
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    from tests.studies.evidence.manifest import read_rows_table

    pieces = []
    for path, names in cell_parts(directory).items():
        if names.isdisjoint(cells):
            continue
        with pq.ParquetFile(path) as f:
            for batch in f.iter_batches(batch_size=8192, use_threads=False):
                column = batch.column("cell")
                mask = pc.is_in(column, value_set=pa.array(cells, type=column.type))
                if pc.any(mask).as_py():
                    pieces.append(batch.filter(mask))
    if not pieces:
        raise ValueError("no committed target rows")
    x = read_rows_table(pa.Table.from_batches(pieces))
    assert set(x.cell) == set(cells) and not x.duplicated(["cell", "replicate"]).any()
    return x


def special(study, r, k):
    m = study.m
    name = r["cell"]
    if study.record.slug == "learned-regimen-fold-covariance":
        if r["stream"] == "study":
            return primary_regimen(study, r["gate"], k)
        else:
            frame = study.raw.loc[
                (study.raw.property == r["family"]) & (study.raw.cell == name)
            ]
        return regimen(m, frame, name, r["gate"], k)
    # Do not materialize the multi-million-row table for a single target.
    family = r["family"]
    cells = [cell for f, cell in study.p._reads(None, pd.Series(r)) if f == family]
    frame = target_rows(study.path, tuple(cells))
    if study.record.slug == "working-model-few-events":
        if family == m.FAMILY:
            return working(m, frame, name, k)
        return thin(m, frame, name, k, working=True)
    assert int((frame.cell == name).sum()) == int(r["draws"])
    return thin(m, frame, name, k)

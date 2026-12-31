"""Reduce masks on committed rows only. Never promote an unresolved gate."""

from collections import defaultdict
import csv, gzip, json, math
from importlib import import_module
import pandas as pd
from scipy.stats import beta
import bands, streams
from tests.studies.evidence import property_failures as pf
from tests.studies.evidence.inference import clopper_pearson


def upper(x, n):
    return 1.0 if x == n else float(beta.ppf(0.99, x + 1, n - x))


def extremes(h, n, k):
    # For an unknown subset, remove successes or failures first. Exact endpoints
    # are monotone in hits at fixed n, including at either calibration boundary.
    return [(max(0, h - k), n), (h, n)], [
        (max(0, h - k), n - k),
        (min(h, n - k), n - k),
    ]


def binary(record, p, summary, row, k):
    family = row["property"]
    rule = pf.rule_for(family, p)
    if not rule:
        return None
    ctx = pf.Context(record, pd.DataFrame(), summary, groups=pf.module_groups(p))
    clauses = [c for c in rule.clauses if c.applies(ctx, row)]
    if not clauses or any(
        c.statistic not in ("S2", "S3") or c.reads or c.target != "passed"
        for c in clauses
    ):
        return None
    n = int(row.replicates)
    if n <= k or row.failed_replicates:
        return None
    if not row.passed:
        return None
    results = [True, True]
    for c in clauses:
        if not c.read(ctx, row).passed:
            return None
        prefix, rate = (
            ("coverage", "coverage")
            if c.statistic == "S2"
            else ("rejection", "rejection_rate")
        )
        for j, ends in enumerate(extremes(round(row[rate] * n), n, k)):
            for hits, count in ends:
                ci = clopper_pearson(
                    hits, count, confidence_level=record.margins.confidence_level
                )
                variant = row.copy()
                variant[prefix + "_ci_lower"] = ci.low
                variant[prefix + "_ci_upper"] = ci.high
                variant[rate] = hits / count
                variant["replicates"] = count
                results[j] &= bool(c.read(ctx, variant).passed)
    return results


def known_band(record, cell, data):
    from replay_gates import band_rows

    raw = band_rows(record, {cell})[cell]
    incomplete = {
        o["replicate"]: o["covers"]
        for d in data
        for o in d["on"]["bands"]
        if o["cell"] == cell
    }
    if len(raw) != len(data) or set(raw) != {d["index"] for d in data}:
        raise ValueError("missing band draws")
    return bands.readings(
        len(raw),
        sum(v for j, v in raw.items() if j not in incomplete),
        list(incomplete.values()),
    )


def thin_gate(p, source, row, data):
    cell, h, arm = p._parts(row["cell"])
    x = source.loc[source.cell == cell.name]
    ids = {d["index"] for d in data if d["flag"]}
    keep = ~x.replicate.isin(ids)
    lost = cell.replicates - x.replicate.nunique()

    def gate(frame, n):
        return bool(p.design.read_gate(cell, row["gate"], arm, frame, n).passed)

    base = gate(x, lost)
    left = x.loc[keep]
    # The status gate counts disagreements, including earlier visits.
    if row["gate"] == "status":
        bad = x.copy()
        bad.loc[(~keep) & (bad.arm == "rule"), "status_moved"] = 1
        miss = gate(bad, lost)
    else:
        miss = gate(left, lost + x.loc[~keep, "replicate"].nunique())
    return base, miss, gate(left, lost)


def reduce(jobs, out):
    pending = []
    changed = set()
    with (out / "assessment.jsonl").open("w") as report:
        for slug in streams.modules:
            m, p = [import_module("tests.studies." + s) for s in streams.modules[slug]]
            record = m.STUDY
            source = record.artifacts / "properties.csv"
            summary = pd.read_csv(source) if source.exists() else pd.DataFrame()
            thin = (
                p.fit_records(
                    pd.read_parquet(record.artifacts / "property-replicates.parquet")
                )
                if slug == "thin-node-supplement"
                else None
            )
            groups = defaultdict(list)
            for shard in jobs:
                if shard["study"] != slug:
                    continue
                with gzip.open(
                    out / (slug + "-" + shard["start"] + ".jsonl.gz"), "rt"
                ) as f:
                    for line in f:
                        d = json.loads(line)
                        if d.get("changed"):
                            changed.add(slug)
                        for family, cell in d["cells"]:
                            groups[d["primary"], family, cell].append(d)
            for r in streams.gates():
                if r["study"] != slug:
                    continue
                primary = r["stream"] == "study" or (
                    r["family"] in record.scenarios and r["stream"] == r["family"]
                )
                family, cell = r["family"], r["cell"]
                group = groups[primary, family, cell]
                ladder = r["stream"] == "linked ladder"
                if ladder:
                    group = [
                        d
                        for (_, f, c), ds in groups.items()
                        if f == "root_n_and_efficiency"
                        for d in ds
                    ]
                assert group, (slug, family, cell)
                x = sum(d["flag"] for d in group)
                n = len(group)
                known = group[0]["known"]
                bound = x / n if known else upper(x, n)
                k = x if known else math.ceil(bound * int(r["draws"] or n))
                result = dict(
                    row=r, screen=n, flags=x, upper=bound, loss=k, baseline=r["before"]
                )
                if family == bands.S.FAMILY and r["role"] == "positive" and not known:
                    partial = [
                        o["covers"]
                        for d in group
                        for o in d["on"]["bands"]
                        if o["cell"] == cell
                    ]
                    complete = [
                        v["covered"]
                        for d in group
                        if not any(o["cell"] == cell for o in d["on"]["bands"])
                        for v in d["on"]["rows"]
                        if v.get("cell") == cell
                    ]
                    result["sample_diagnostics"] = dict(
                        incomplete=len(partial),
                        complete_coverage=sum(complete) / len(complete)
                        if complete
                        else None,
                        remaining_coverage=sum(partial) / len(partial)
                        if partial
                        else None,
                    )
                state = "unresolved"
                if r["gate"] == "report":
                    state = "report only"
                elif r["class"] == "A":
                    state = "fixed rows"
                elif known and family == bands.S.FAMILY and r["role"] == "positive":
                    result["band"] = known_band(record, cell, group)
                    state = "closed"
                elif family == bands.S.FAMILY and r["role"] == "control":
                    state = "paired control"
                elif thin is not None:
                    before, miss, omit = thin_gate(p, thin, r, group)
                    result.update(baseline=before, miss=miss, omit=omit)
                    state = "closed" if before == miss == omit else "could turn"
                elif not primary and not ladder and not summary.empty:
                    rows = summary.loc[
                        (summary.property == family) & (summary.cell == cell)
                    ]
                    if len(rows) == 1:
                        row = rows.iloc[0]
                        result["baseline"] = bool(row.passed)
                        readings = binary(record, p, summary, row, k)
                        if readings:
                            miss, omit = readings
                            result.update(miss=miss, omit=omit)
                            state = "closed" if miss and omit else "could turn"
                            if family == bands.S.FAMILY and miss != omit:
                                state = "STOP one reading only"
                if state in ("unresolved", "could turn", "STOP one reading only"):
                    result["price_two_sides_cpu_hours"] = (
                        2
                        * int(r["draws"] or n)
                        * max(1.1, sum(d["on"]["cpu"] for d in group) / n)
                        / 3600
                    )
                    pending.append((slug, family, cell, state))
                result["state"] = state
                report.write(json.dumps(result) + "\n")
                report.flush()
    (out / "changed.txt").write_text("".join(s + "\n" for s in sorted(changed)))
    if pending:
        raise SystemExit(
            f"STOP {len(pending)} gated readings need review. No full fit authorized. See assessment.jsonl"
        )

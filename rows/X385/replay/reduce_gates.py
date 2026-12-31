"""Reduce masks on committed rows only. Never promote an unresolved gate."""

import gzip
import json
import math
from collections import defaultdict
from importlib import import_module

import pandas as pd
from scipy.stats import beta

import bands
import holds
import streams
from sampled import SPECIAL, Study, binary
from worker import convert

__all__ = ["binary", "decide", "reduce", "upper"]


def upper(x, n):
    return 1.0 if x == n else float(beta.ppf(0.99, x + 1, n - x))


def primary(record, r):
    return r["stream"] == "study" or (
        r["family"] in record.scenarios and r["stream"] == r["family"]
    )


def decide(result, values, exact=False):
    before, miss, omit = values
    if before is None:
        raise ValueError("missing committed verdict")
    result.update(baseline=before, miss=miss, omit=omit)
    if not before:
        result["green_readings"] = [name for name in ("miss", "omit") if result[name]]
        return "red"
    if miss and omit:
        return "closed"
    if exact:
        return "could turn" if None not in (miss, omit) else "unresolved"
    if result["row"]["study"] in SPECIAL and result["row"]["gate"] != "performance":
        return "unresolved"
    return "step 2"


def samples(study, r, groups, declarations):
    sources = []
    loss = {}
    phase = primary(study.record, r)
    for q in study.dependencies(r):
        data = groups[phase, *q]
        assert data and not any(d["known"] for d in data), q
        n = len(data)
        x = sum(d["flag"] for d in data)
        draws = (
            int(r["draws"])
            if q == (r["family"], r["cell"])
            else max(
                (
                    int(g["draws"])
                    for g in declarations
                    if primary(study.record, g) == phase
                    and (g["family"], g["cell"]) == q
                ),
                default=None,
            )
        )
        if draws is None:
            # Linked arms without a separate gate are written by this same key.
            draws = int(study.ctx.cell(*q).requested_replicates.iloc[0])
        share = upper(x, n)
        loss[q] = math.ceil(share * draws)
        if (
            study.record.slug == "learned-rule-ovb-limits"
            and q[0] == "interval_calibration"
        ):
            attempts = len(
                study.raw.loc[(study.raw.property == q[0]) & (study.raw.cell == q[1])]
            )
            loss["refusals", q[1]] = math.ceil(share * attempts)
        sources.append(
            {
                "primary": phase,
                "cell": q,
                "screen": n,
                "flags": x,
                "upper": share,
                "draws": draws,
                "loss": loss[q],
                "seconds": max(1.1, sum(d["on"]["cpu"] for d in data) / n),
            }
        )
    return sources, loss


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
    cell, _h, arm = p._parts(row["cell"])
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


def study_rows(slug, jobs, out, changed):
    pending = []
    m, p = [import_module("tests.studies." + s) for s in streams.modules[slug]]
    record = m.STUDY
    study = Study(m, p)
    declarations = [r for r in streams.gates() if r["study"] == slug]
    thin = (
        p.fit_records(pd.read_parquet(record.artifacts / "property-replicates.parquet"))
        if slug == "thin-node-supplement"
        else None
    )
    groups = defaultdict(list)
    charged = defaultdict(list)
    outputs = defaultdict(list)
    for shard in jobs:
        if shard["study"] != slug:
            continue
        with gzip.open(out / (slug + "-" + shard["start"] + ".jsonl.gz"), "rt") as f:
            for line in f:
                d = json.loads(line)
                if d.get("changed") or "withheld" in d["on"]:
                    changed.add(slug)
                if d["known"] and "A" in d.get("classes", []):
                    for stream in d.get("streams", []):
                        charged[d["primary"], stream].append(d)
                for family, cell in d.get("outputs", []):
                    outputs[d["primary"], family, cell].append(d)
                for family, cell in d["cells"]:
                    groups[d["primary"], family, cell].append(d)
    for q, draws in outputs.items():
        groups.setdefault(q, draws)
    # Only the representative of a closed stream carries pair_fits. Recover
    # the other declarations if that shared fit actually refused a reader.
    affected = {
        q for q, draws in charged.items() if any("withheld" in d["on"] for d in draws)
    }
    if affected:
        for r in streams.gates(inventory=True):
            if r["study"] != slug or r["class"] != "A" or r in declarations:
                continue
            phase = primary(record, r)
            key = phase, r["stream"]
            if key in affected:
                groups.setdefault((phase, r["family"], r["cell"]), charged[key])
                declarations.append(r)
    held_cells = {
        q for q, draws in groups.items() if any("withheld" in d["on"] for d in draws)
    }
    for r in declarations:
        phase = primary(record, r)
        family, cell = r["family"], r["cell"]
        group = groups[phase, family, cell]
        result = {"row": r, "baseline": r["before"]}
        if r["stream"] != "linked ladder":
            assert group, (slug, family, cell)
            x = sum(d["flag"] for d in group)
            n = len(group)
            known = group[0]["known"]
            bound = x / n if known else upper(x, n)
            k = x if known else math.ceil(bound * int(r["draws"] or n))
            result.update(screen=n, flags=x, upper=bound, loss=k)
        else:
            known = False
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
            result["sample_diagnostics"] = {
                "incomplete": len(partial),
                "complete_coverage": sum(complete) / len(complete)
                if complete
                else None,
                "remaining_coverage": sum(partial) / len(partial) if partial else None,
            }
        held = (phase, family, cell) in held_cells
        if held_cells and r["class"] == "A" and r["gate"] == "property":
            held |= any((phase, *q) in held_cells for q in study.dependencies(r))
        if held:
            result["withheld"] = True
        state = "unresolved"
        if r["gate"] == "report":
            state = "report only"
        elif r["class"] == "A" and not held:
            state = "fixed rows"
            if r["before"] == "False":
                state = decide(result, (False, False, False))
        elif known and family == bands.S.FAMILY and r["role"] == "positive":
            result["band"] = known_band(record, cell, group)
            state = "closed"
        elif family == bands.S.FAMILY and r["role"] == "control":
            state = "paired control"
        elif thin is not None:
            before, miss, omit = thin_gate(p, thin, r, group)
            state = decide(result, (before, miss, omit), exact=True)
        elif known and held:
            loss = {}
            for q in study.dependencies(r):
                draws = groups[phase, *q]
                assert draws and all(d["known"] for d in draws)
                loss[q] = {d["index"] for d in draws if d["flag"]}
            state = decide(result, study.read(r, loss, True), exact=True)
        elif not known:
            sources, loss = samples(study, r, groups, declarations)
            result["sources"] = sources
            if ("refusals", cell) in loss:
                result["refusal_loss"] = loss["refusals", cell]
            state = decide(result, study.read(r, loss))
            result.update(study.details)
            if state == "unresolved":
                # Some width targets end before the other targets of the same fit.
                names = {tuple(q) for q in group[0]["cells"]}
                count = max(
                    int(g["draws"] or 0)
                    for g in declarations
                    if primary(record, g) == phase and (g["family"], g["cell"]) in names
                )
                result["price_cpu_hours"] = (
                    max(0, count - n) * sources[0]["seconds"] / 3600
                )
                result["price_stream"] = [slug, phase, min(names)]
        if state == "could turn" or (known and state == "unresolved"):
            pending.append((slug, family, cell))
        result["state"] = state
        yield result
    if pending:
        raise RuntimeError(f"known gates need review {pending}")


def reduce(jobs, out, planner=None):
    changed = set()
    queue = {}
    temp = out / "assessment.partial"
    with temp.open("w", encoding="utf8", newline="\n") as report:
        for slug in dict.fromkeys(s["study"] for s in jobs):
            if slug in holds.stopped(out):
                continue
            try:
                # Publish only after the last gate of the study succeeds.
                items = list(study_rows(slug, jobs, out, changed))
                if planner:
                    queue.update(planner(items, jobs, out))
            except Exception as exc:  # noqa: BLE001 - record the study error
                holds.record(out, slug, "reduce", repr(exc))
                changed.discard(slug)
                continue
            for result in items:
                report.write(json.dumps(result, default=convert) + "\n")
            report.flush()
    (out / "changed.txt").write_text(
        "".join(s + "\n" for s in sorted(changed)), newline="\n"
    )
    temp.replace(out / "assessment.jsonl")
    return queue

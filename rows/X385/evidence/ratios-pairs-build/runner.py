"""Offline final readings. Only execute on the review runner with full artifacts."""

import csv
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import cleverly
import numpy as np
import pandas as pd
from tests.studies import policy_ratio_interval as s, x334_fits as f
from tests.studies import thin_node_supplement_properties as thin

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = Path(os.environ["RESULTS"])
LIB = Path(cleverly.__file__).resolve().parents[2]
assert LIB == Path.cwd().resolve()
REV = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
assert not subprocess.check_output(
    ["git", "status", "--porcelain", "--", "src", "tests"]
)
SIZE = 50
SCANNED = (
    "empty_shared",
    "natural",
    "two_ways",
    "early_event",
    "two_parts",
    "shared_event",
)
TAIL = ("shared_rare", "empty_side", "hidden_side", "regimens")
EVENTS = set("light rare rare_mid rare_high rare_low rare_zero unequal swapped".split())
SPECS = {v.label: v for v in f.cells(f.c.STUDY.slug)}
LEDGER = {
    k: (h, int(c))
    for k, h, c in (
        line.split()
        for line in (ROOT / "contrasts-build/now.tsv").read_text().splitlines()
    )
}


def keys(job):
    if job == "ratio":
        for cell in SCANNED:
            with (ROOT / "ratios" / (cell + ".csv")).open() as fd:
                hits = {int(r[0]): int(r[1]) for r in csv.reader(fd)}
            assert set(hits) == set(range(2696 if cell == "shared_event" else 4000))
            for i in range(4000):
                if hits.get(i, 1):
                    yield cell, i
        for cell in TAIL:
            assert cell + " ratio no 5 " in (ROOT / "ratios/repro-a.txt").read_text()
            for i in range(5, 4000):
                yield cell, i
    elif job in ("before", "after"):
        for key in LEDGER:
            cell, idx = key.split("/")
            yield cell, int(idx)
        yield "hazard", 772
    elif job == "events":
        for cell, i, _, _ in thin.payloads():
            if cell in EVENTS:
                yield cell, i
    else:
        raise ValueError(job)


def ratio(cell, i):
    # Re-read the public interval. Frozen comparison columns are retained by key.
    seed = np.random.SeedSequence([s.SEED, tuple(s.READS).index(cell), i])
    rng = np.random.default_rng(seed.spawn(2)[0])
    if cell in s.POINT:
        result, names, truth, kind = s._point(cell, rng)
    else:
        result, labels, target = s._nodes(cell, rng)
        names = [
            next(
                n
                for n in reversed(list(result.estimates))
                if n.startswith(("ey", "risk_")) and label in n
            )
            for label in labels
        ]
        truth, kind = np.exp(target), "rr"
    e = result.ratio(*names, kind=kind)
    assert kind == "rr"
    hit = sum(
        (1 << j) for j, name in enumerate(names) if result.estimates[name]._level_hits
    )
    ok = bool(e.supplies_inference and np.isfinite(e.ci).all() and e.ci[0] > 0)
    lo, hi = e.ci if ok else (np.nan, np.nan)
    return dict(
        hit=hit,
        lost=int(not ok),
        withheld=0,
        flag=int(bool(e._flag)),
        truth=np.log(truth),
        estimate=e.inference_value,
        se=e.plugin_std_error,
        added=e._added,
        label=e.support.label,
        covered=int(lo <= truth <= hi),
        below=int(truth < lo),
        above=int(truth > hi),
        length=np.log(hi) - np.log(lo),
        limits=[lo, hi],
    )


def difference(cell, i):
    if cell == "hazard":
        spec = next(
            v
            for v in f.cells(f.h.STUDY.slug)
            if v.key == "root_n_and_efficiency-n_1000"
        )
        frame = f.h.law.LAW.draw(spec.n, spec.seed(i))
        r = f.h._estimator(spec.fit, spec.config, True).fit(
            frame, **f.h.law.LAW.columns()
        )
        e = r[f.h.contrast_name("rule", 3)]
        assert e.name not in r.simultaneous.bands
        return {
            "interval": list(e.ci) if e.supplies_inference else None,
            "bands": sorted(r.simultaneous.bands),
            "members": sorted(r.estimates),
        }
    spec = SPECS[cell]
    seed = spec.seed(i)
    d = f.sample(cell, seed) if cell in f.LAWS else f.c._sample(cell, spec.n, seed)
    calc = (
        f.fitted
        if cell in f.LAWS
        else f.c._fit_longitudinal
        if cell in f.MULTI
        else f.c._fit_point
    )
    e, t = calc(*d)
    row = f.c.measure(cell, i, d, e, t)
    sig = "lost"
    if e.supplies_inference:
        vals = [
            e.psi,
            e.variance,
            e.std_error,
            *e.ci,
            e.pvalue,
            e._hidden,
            e._added,
            e.effective_df,
            e.acceleration,
            t,
            *[
                row.get(k, 0)
                for k in ("mover_length", "mover_covered", "mover_below", "mover_above")
            ],
        ]
        sig = hashlib.sha256(np.asarray(vals, dtype="<f8").tobytes()).hexdigest()
    return {
        "interval": list(e.ci) if e.supplies_inference else None,
        "digest": sig,
        "row": row,
        "flag": bool(e._flag),
        "added": e._added,
    }


def event(cell, i):
    n = thin.design.CELLS[cell].replicates
    key = (cell, i, n, thin.study.STREAM)
    try:
        return thin._fit_key(key, thin._draw(key))
    except Exception as exc:
        if type(exc).__name__ != "LongitudinalError":
            raise
        return []


def path(job, start):
    return OUT / f"{job}-{start:05d}.jsonl"


def parts(job, start=None):
    expected = list(keys(job))
    assert len(expected) == len(set(expected))
    for a in range(0, len(expected), SIZE):
        if start is None or start == a:
            yield a, expected[a : a + SIZE]


def run(job, start):
    ((_, batch),) = parts(job, start)
    p = path(job, start)
    if p.exists():
        raise FileExistsError(p)
    tmp = p.with_suffix(".tmp")
    calc = {"ratio": ratio, "events": event, "before": difference, "after": difference}[
        job
    ]
    with tmp.open("w") as out:
        for c, i in batch:
            print(c, i, flush=True)
            data = calc(c, i)
            print(json.dumps([REV, c, i, data], default=lambda x: x.item()), file=out)
    tmp.replace(p)


def load(job):
    versions = set()
    data = {}
    for a, batch in parts(job):
        records = [json.loads(line) for line in path(job, a).read_text().splitlines()]
        assert [(c, i) for _, c, i, _ in records] == batch
        for rev, c, i, value in records:
            versions.add(rev)
            data[c, i] = value
    assert versions == {os.environ["EVENTS"] if job == "before" else REV}
    return data


def ratio_gates():
    data = load("ratio")
    base = pd.read_parquet("tests/canonical/policy_ratio_interval/rows.parquet")
    for cell in SCANNED + TAIL:
        a = base.loc[base.cell.eq(cell)].sort_values("index").reset_index(drop=True)
        print(cell, "prior", s.gates(cell, "ratio", a))
        for i in range(len(a)):
            if (cell, i) not in data:
                continue
            v = data[cell, i]
            if not a.at[i, "lost"]:
                assert np.allclose(
                    [a.at[i, k] for k in ("truth", "estimate")],
                    [v["truth"], v["estimate"]],
                    atol=1e-10,
                    rtol=1e-9,
                )
            if not v["hit"]:
                assert v["lost"] == a.at[i, "lost"]
                if not v["lost"]:
                    assert np.allclose(
                        [v[k] for k in ("covered", "se", "length")],
                        a.loc[i, ["covered", "se", "length"]].astype(float),
                    )
            for k in v.keys() & set(a.columns):
                a.at[i, k] = v[k]
        print(cell, "finished", s.gates(cell, "ratio", a))


def december():
    from tests.studies import x334_driver as driver, x334_gates as gates
    from tests.studies.evidence.manifest import read_rows

    prior = load("before")
    new = load("after")
    for key, old in prior.items():
        c, i = key
        now = new[key]
        if c != "hazard":
            assert (old["digest"], old["row"]["covered"]) == LEDGER[f"{c}/{i}"], key
        else:
            print(c, i, "bands", old["bands"], now["bands"])
        if old["interval"] != now["interval"]:
            print("moved", c, i, old["interval"], now["interval"])
        elif old.get("digest") != now.get("digest"):
            print("other change", c, i)
    record = f.c.STUDY
    primary, props, detail = [
        read_rows(record.artifact(k + ".parquet"))
        for k in ("replicates", "property-replicates", "details")
    ]
    for label, overlay in (("frozen", {}), ("December", prior), ("pairs", new)):
        q, x = props.copy(), detail.copy()
        for (c, i), v in overlay.items():
            if c == "hazard":
                continue
            m = q.cell.eq(c) & q.replicate.eq(i)
            d = x.cell.eq(c) & x.rep.eq(i)
            assert m.sum() == d.sum() == 1
            r = v["row"]
            assert np.allclose(
                q.loc[m, ["estimate", "truth"]].to_numpy(float),
                [r["estimate"], r["truth"]],
                rtol=1e-9,
                atol=1e-10,
            )
            for k in r.keys() & set(q.columns):
                q.loc[m, k] = r[k]
            q.loc[m, "rejected"] = 1 - r["covered"]
            x.loc[d, "flag"] = v["flag"]
            if c in f.MULTI:
                x.loc[d, "reported"] = np.nan if r["withheld"] else r["std_error"]
                for k in ("below", "above", "shown"):
                    x.loc[d, k] = bool(r["covered" if k == "shown" else k])
        result = gates.replay(
            record, list(SPECS.values()), driver.scenarios, primary, q, x
        )
        result.to_csv(OUT / (label + ".csv"), index=False)
        print(label, len(result), result.loc[result.passed.eq(False), "cell"].tolist())


def events():
    data = load("events")
    original = pd.read_parquet(
        thin.study.STUDY.artifacts / "property-replicates.parquet"
    )
    frames = thin.fit_records(original)
    for cell in sorted(EVENTS):
        spec = thin.design.CELLS[cell]
        old = frames.loc[frames.cell.eq(cell)]
        ok = {i for (name, i), r in data.items() if name == cell and r}
        assert ok == set(old.replicate), cell
        rows = pd.DataFrame([r for i in sorted(ok) for r in data[cell, i]])
        fresh = thin.fit_records(rows)
        index = ["replicate", "horizon", "arm"]
        a, b = [
            tab.set_index(index, verify_integrity=True).sort_index()
            for tab in (old, fresh)
        ]
        assert a.index.equals(b.index)
        for key in ("flagged", "status_moved", "withheld", "covered"):
            print(cell, key, int(a[key].ne(b[key]).sum()))
        missing = spec.replicates - len(ok)
        for name in sorted(set(rows.cell)):
            _, _, arm = thin._parts(name)
            for gate in thin.gates_of(name):
                for lost, fill in ((0, "worst"), (missing, "worst"), (missing, "low")):
                    print(
                        name,
                        gate,
                        lost,
                        fill,
                        thin.design.read_gate(spec, gate, arm, fresh, lost, fill),
                    )


if __name__ == "__main__":
    if sys.argv[1] == "list":
        for job in sys.argv[2:]:
            for start, _ in parts(job):
                print(job, start)
    elif sys.argv[1] == "reduce":
        for job in sys.argv[2:]:
            {"events": events, "ratio": ratio_gates, "pairs": december}[job]()
    else:
        run(sys.argv[1], int(sys.argv[2]))

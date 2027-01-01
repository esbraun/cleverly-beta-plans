"""Replay shipped rows only. No fitting, bootstrapping or sampling."""

import ast
import io
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from reading import read
from shards import BASE, Plan, Task, digest, merge, need, run
from tests.studies import static_arm_rr_interval as rr
from tests.studies import thin_node_supplement as thin
from tests.studies import thin_node_supplement_properties as props
from tests.studies.evidence import manifest, property_failures

CAN = Path("tmle/tests/canonical")


def csv(d):
    return manifest.csv_text(d)


def compare(name, old, new):
    need(old == new, name)
    print(name, len(old), digest(old), flush=True)


def replay(folder, large):
    name = "thin_node_supplement" if large else "static_arm_rr_interval"
    source = "property-replicates" if large else "rows"
    blob = subprocess.check_output(
        [
            "git",
            "-C",
            "tmle",
            "cat-file",
            "blob",
            f"{BASE}:tests/canonical/{name}/{source}.parquet",
        ]
    )
    data = pd.read_parquet(io.BytesIO(blob))
    tasks, lost = [], {}
    if large:
        failures = pd.read_csv(CAN / name / "property-failures.csv")
        for f in failures.itertuples():
            cell = f.group_id.split("/")[2].split("__")[0]
            key = cell, int(f.replicates)
            need(
                key not in lost
                and f.group_id
                == f"properties/{props._cell_of((*key, 0, ''))}/r{key[1]:09d}",
                "failure id",
            )
            expected = props._cells_of((*key, 0, ""))
            need(
                sorted(f.scenarios.split(";")) == sorted(expected), "failure expansion"
            )
            lost[key] = [s.split("/")[1] for s in expected]
        for cell, spec in thin.CELLS.items():
            outputs = tuple(s.split("/")[1] for s in props._cells_of((cell, 0, 0, "")))
            for j in range(3):
                a, b = ((k * spec.replicates + 2) // 3 for k in (j, j + 1))
                tasks.append(Task(cell, j, j + 1, outputs, a, b))
        for i in (1, 2, 3):
            actual = [
                (t.cell, r)
                for t in tasks
                if t.index == i
                for r in range(t.start, t.stop)
            ]
            need(
                actual == [(k[0], k[1]) for k in props.shard_payloads((i, 3))],
                "selector",
            )
        masks = data.cell.str.split("__", n=1).str[0]
        ids = data.replicate
        need(data.property.eq(props.study.FAMILY).all(), "family")
        judge = lambda d: thin.gate_table(props.fit_records(d))
        columns = ["cell", "horizon", "arm", "gate", "verdict"]
        table = "gates"
    else:
        data = data.astype(dict.fromkeys(("law", "label", "status"), str))
        for law in rr.LAWS:
            for role in (1, 2):
                cell = f"{law}/{role}"
                tasks.append(Task(cell, role, 1, (cell,), 1, rr.R + 1))
        masks = data.law + "/" + data.role.astype(str)
        ids = data.i
        judge, columns, table = rr.score, ["law", "role", "passed"], "verdicts"
    baseline = judge(data)
    plan = Plan(
        name,
        BASE,
        digest(blob) + (digest(csv(failures)) if large else ""),
        ("local",) * (3 if large else 1),
        tuple(tasks),
        "shown_only" if large else "delivered_floor",
    )

    def audit(t, _):
        return data.loc[(masks == t.cell) & ids.between(t.start, t.stop - 1)].copy()

    roots = []
    for i in plan.indices():
        root = folder / f"{name}-{i}"
        run(plan, i, root, audit, machine="local")
        roots.append(root)
    frames = []
    for t, (d, error) in merge(plan, roots[::-1]):
        need(error is None, "audit failure")
        missing = []
        if large:
            for key in list(lost):
                cell, r = key
                if cell == t.cell and t.start <= r < t.stop:
                    missing.extend((label, r) for label in lost.pop(key))
            norm = d
            need(
                d.requested_replicates.eq(thin.CELLS[t.cell].replicates).all(), "count"
            )
            need(
                np.isfinite(d.estimate).all()
                and np.isfinite(d.loc[d.withheld == 0, "std_error"]).all(),
                "nonfinite",
            )
        else:
            norm = d.assign(
                cell=d.law + "/" + d.role.astype(str),
                replicate=d.i,
                withheld=1 - d.shown,
                truth=d.law.map({l: x[3] / x[2] for l, x in rr.LAWS.items()}),
            )
        read(t, norm, missing, plan.rule)
        frames.append(d)
    need(not lost, "unmatched losses")
    result = pd.concat(frames)
    need(result.index.equals(data.index), "order")
    if large:
        property_failures.reconcile(result, failures)
    pd.testing.assert_frame_equal(data, result, check_exact=True)
    print(name, len(data), len(baseline), flush=True)
    compare("rows", csv(data), csv(result))
    verdict = judge(result)
    compare("full verdict table", csv(baseline), csv(verdict))
    ref = pd.read_csv(CAN / name / f"{table}.csv")
    compare("committed decisions", csv(ref[columns]), csv(verdict[columns]))
    raw = subprocess.check_output(
        [
            "git",
            "-C",
            "tmle",
            "cat-file",
            "blob",
            f"{BASE}:tests/canonical/{name}/{table}.csv",
        ]
    )
    original = pd.read_csv(
        io.BytesIO(raw), keep_default_na=False, float_precision="round_trip"
    )
    print("full committed CSV equal", raw == csv(verdict))
    for c in original:
        if c in ("labels", "statuses", "coverage_by_label"):
            for x, y in zip(original[c], verdict[c], strict=True):
                z = ast.literal_eval(x)
                need(z.keys() == y.keys(), "categories")
                np.testing.assert_allclose(
                    list(z.values()), [y[k] for k in z], rtol=1e-9, atol=0
                )
        elif pd.api.types.is_numeric_dtype(original[c]):
            dist = (original[c].astype(float) - verdict[c].astype(float)).abs()
            if dist.max():
                print(c, int((dist > 0).sum()), dist.max())
            np.testing.assert_allclose(original[c], verdict[c], rtol=1e-9, atol=1e-14)
        else:
            need(original[c].eq(verdict[c]).all(), c)


if __name__ == "__main__":
    with TemporaryDirectory(dir=Path(__file__).parent) as tmp:
        replay(Path(tmp), False)
        replay(Path(tmp), True)

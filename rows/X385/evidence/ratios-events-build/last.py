"""Final paired reading. See runner.md. Run only on the designated runner."""

from pathlib import Path
import sys
import json

import numpy as np
import pandas as pd
import cleverly
from cleverly.exceptions import LongitudinalError
from tests.studies import policy_ratio_interval as R
from tests.studies import thin_node_supplement as E
from tests.studies import canonical_thin_node_supplement as C
from tests.studies import thin_node_supplement_properties as P

lib = Path(R.__file__).resolve().parents[2]
assert Path(cleverly.__file__).resolve() == lib / "src/cleverly/__init__.py"
prior = Path(__file__).resolve().parent.parent / "ratios"
ratios = dict.fromkeys(["shared_rare", "empty_side", "hidden_side", "regimens"], 5)
ratios["shared_event"] = 2696
events = "light rare rare_mid rare_high rare_low rare_zero unequal swapped".split()
assert C.STREAM == "x353-run" and R.REPLICATES == 4000
jobs = {c: (start, 4000) for c, start in ratios.items()}
jobs.update({c: (0, E.CELLS[c].replicates) for c in events})
parts = {
    (c, i): min(i + 100, b) for c, (a, b) in jobs.items() for i in range(a, b, 100)
}


def differences():
    """Two December witnesses, run separately under each library."""
    from tests.studies import x334_fits as f
    from cleverly.longitudinal import LTMLE
    from unittest.mock import patch

    def record(name, i, e):
        limits = list(map(float, e.ci)) if e.supplies_inference else None
        return dict(
            cell=name,
            index=i,
            status=e.inference,
            point=float(e.psi),
            hidden=float(e._hidden),
            paid=float(e._added),
            limits=limits,
        )

    policy = next(x for x in f.cells(f.c.STUDY.slug) if x.label == "policy_pair")
    key = 1955
    seed = policy.seed(key)
    assert seed == 8404816690885

    def fit():
        return f.c._fit_longitudinal(*f.c._sample(policy.label, policy.n, seed))[0]

    current = fit()
    with patch.object(LTMLE, "_check_levels", False):
        original = fit()
    witness = next(
        x for x in f.cells(f.h.STUDY.slug) if x.key == "root_n_and_efficiency-n_1000"
    )
    frame = f.h.law.LAW.draw(witness.n, witness.seed(772))
    result = f.h._estimator(witness.fit, witness.config, True).fit(
        frame, **f.h.law.LAW.columns()
    )
    name = f.h.contrast_name("rule", 3)
    risk = result[name]
    bands = sorted(result.simultaneous.bands)
    print(
        json.dumps(
            [
                record("policy_pair", key, current),
                record("policy_pair_off", key, original),
                dict(record(witness.key, 772, risk), bands=bands),
            ],
            allow_nan=False,
            sort_keys=True,
        )
    )


def draw(c, j):
    if c in ratios:
        (row,) = R.run_key(c, j, smoke=False)
        if row.get("error"):
            raise RuntimeError((c, j, row["error"]))
        assert row["read"] == "ratio" and not row["withheld"]
        return [row]
    cell = E.CELLS[c]
    frame = E.draw(cell, np.random.default_rng(E.seed_of(C.STREAM, c, j)))
    try:
        rows = E.key_records(cell, frame)
    except LongitudinalError:
        return []
    assert {(r["horizon"], r["arm"]) for r in rows} == {
        (h, a) for h in E.HORIZONS for a in cell.arms(h)
    }
    return [dict(row, replicate=j) for row in rows]


def path(c, i):
    return Path(f"{c}-{i}.jsonl")


def read(c, i):
    p = path(c, i)
    lines = p.read_bytes().splitlines(keepends=True)
    for j, line in enumerate(lines, i):
        assert line.endswith(b"\n") and j < parts[c, i]
        name, index, rows = json.loads(line)
        assert (name, index) == (c, j)
        assert all(
            r["cell"] == c and r["index" if c in ratios else "replicate"] == j
            for r in rows
        )
        yield rows


def work(c, i):
    stop = parts[c, i]
    p = path(c, i)
    if p.exists():
        data = p.read_bytes()
        if not data.endswith(b"\n"):
            p.write_bytes(data[: data.rfind(b"\n") + 1])
        start = i + len(list(read(c, i)))
    else:
        start = i
    with p.open("a", encoding="utf8", newline="\n") as f:
        for j in range(start, stop):
            print(
                json.dumps([c, j, draw(c, j)], default=lambda x: x.item()),
                file=f,
                flush=True,
            )


def reduce():
    old = pd.read_parquet(lib / "tests/canonical/policy_ratio_interval/rows.parquet")
    history = P.fit_records(
        pd.read_parquet(C.STUDY.artifacts / "property-replicates.parquet")
    )
    red = []
    before, after = [
        json.loads(Path(name + ".json").read_text()) for name in ("base", "joined")
    ]
    assert len(before) == len(after) == 3
    for left, right in zip(before, after, strict=True):
        print("difference", left, right)
        if left != right:
            red.append(str(left["cell"]))
    assert before[0]["limits"] is None and before[1]["limits"] is not None
    assert before[2]["limits"] is not None
    for c, (a, b) in jobs.items():
        samples = []
        for name, i in parts:
            if name == c:
                block = list(read(c, i))
                assert len(block) == parts[c, i] - i
                samples.extend(block)
        assert len(samples) == b - a
        new = pd.DataFrame([r for s in samples for r in s])
        if c in ratios:
            assert list(new["index"]) == list(range(a, b))
            ref = old.loc[old.cell == c].sort_values("index").reset_index(drop=True)
            assert list(ref["index"]) == list(range(b))
            head = ref.iloc[:a].copy()
            if a == 5:
                assert f"{c} ratio no 5 " in (prior / "repro-a.txt").read_text()
                assert not head.lost.any()
            else:
                # The stopped exception stays off even on formerly paid hits.
                audit = pd.read_csv(prior / f"{c}.csv", header=None)
                assert list(audit[0]) == list(range(a))
                hit = audit[1] > 0
                assert int(hit.sum()) == 1436
                head.loc[hit, "lost"] = 1
                head.loc[hit, "label"] = "lost"
            allrows = pd.concat([head, new], ignore_index=True)
            for label, frame in [("recorded", ref), ("current", allrows)]:
                summary, gates = R.gates(c, "ratio", frame)
                print(c, label, summary, gates)
                if label == "current" and not all(gates.values()):
                    red.append(c)
            print(c, "changed loss", int((allrows.lost != ref.lost).sum()))
        else:
            ref = history.loc[history.cell == c]
            missing = {j for j, s in enumerate(samples) if not s}
            assert missing == set(range(b)) - set(ref.replicate)
            keys = ["replicate", "horizon", "arm"]
            oldrows = ref.set_index(keys).sort_index()
            current = new.set_index(keys).sort_index()
            assert current.index.is_unique and current.index.equals(oldrows.index)
            assert not current.status_moved.any()
            for col in ["estimate", "std_error"]:
                x, y = current[col].to_numpy(float), oldrows[col].to_numpy(float)
                same = (x == y) | (np.isnan(x) & np.isnan(y))
                if not same.all():
                    print(c, col, "changed", current.index[~same].tolist())
                    red.append(c)
            assert not current.loc[current.withheld == 1, "covered"].any()
            moved = current.status != oldrows.status
            print(c, "moved keys", current.index[moved].tolist())
            print(
                c,
                "missing",
                sorted(missing),
                "status changes",
                int((current.status != oldrows.status).sum()),
            )
            print("before", E.gate_table(ref).to_string(index=False))
            for lost in (0, len(missing)):
                table = E.gate_table(new, {c: lost})
                print(c, lost, table.to_string(index=False))
                if (table.verdict != "pass").any():
                    red.append(c)
    if red:
        raise SystemExit(f"Red gates: {sorted(set(red))}")


if __name__ == "__main__":
    if sys.argv[1:] == ["differences"]:
        differences()
    elif sys.argv[1:] == ["list"]:
        for job in parts:
            print(*job)
    elif sys.argv[1:] == ["reduce"]:
        reduce()
    else:
        _, cell, offset = sys.argv
        work(cell, int(offset))

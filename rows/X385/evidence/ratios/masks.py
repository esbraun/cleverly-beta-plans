"""Cheap projection at the gated horizon. Independent of the fitting and replay code."""

from events import *
from audit import report
import tests.studies.canonical_thin_node_supplement as M
import tests.studies.thin_node_supplement_properties as P
import ast


def flag(c, j):
    cell = D.CELLS[c]
    f = D.draw(cell, np.random.default_rng(D.seed_of(M.STREAM, c, j)))
    a = f.A1.to_numpy()
    assert all(0 < p < 1 for p in cell.share)
    keep = np.ones(len(f), bool)
    flags = []
    for h in D.HORIZONS:
        y = f[f"Y{h}"].to_numpy()
        keep &= (a == f[f"A{h}"].to_numpy()) & np.isfinite(y)
        hit = 0
        if keep.any() and np.ptp(y[keep]) > 0:
            for v in [0, 1]:
                group = y[keep & (a == v)]
                if len(group) and np.ptp(group) == 0:
                    hit |= 1 + int(group[0])
        flags.append(hit)
        keep &= y == 0
    return flags


def main():
    rows = P.fit_records(
        pd.read_parquet(M.STUDY.artifacts / "property-replicates.parquet")
    )
    saved = {
        line.split()[0]: dict(ast.literal_eval(line.split(" ", 1)[1]))
        for line in (root / "repro-b.txt").read_text().splitlines()
    }
    for c in names:
        h = D.CELLS[c].horizon
        a = rows[rows.cell == c].copy()
        run("mask-" + c, D.CELLS[c].replicates - 2, lambda i: flag(c, i + 2))
        m = pd.read_csv(root / ("mask-" + c + ".csv"), header=None, index_col=0)
        m.index += 2
        assert list(m.index) == list(range(2, D.CELLS[c].replicates))
        before = D.gate_table(a)
        assert before.verdict.eq("pass").all()
        gated = a.horizon == h
        lost = a.replicate.map(m[h]).gt(0)
        for v in (0, 1):
            yes = saved[c].get((c, h, v, True), 0)
            no = saved[c].get((c, h, v, False), 0)
            assert not (yes and no)
            first = gated & (a.replicate < 2) & (a.flagged == v)
            assert sum(first & (a.arm == "rule")) == yes + no
            if yes:
                lost |= first
        rule = (a.arm == "rule") & gated
        change = lost & gated & (a.withheld == 0)
        print(
            c,
            "new losses",
            sum(change & rule),
            "outside flagged",
            sum(change & rule & (a.flagged == 0)),
        )
        report("before on new losses", a.loc[change & rule, "covered"])
        report("remaining flagged", a.loc[rule & ~lost & (a.flagged == 1), "covered"])
        a.loc[change, ["covered", "withheld", "status"]] = [
            0,
            1,
            D.CONSTANT_NODE_STATUS,
        ]
        report("projected scored", a.loc[rule & (a.flagged == 1), "covered"])
        missing = D.CELLS[c].replicates - a.replicate.nunique()
        for count in [0, missing] if missing else [0]:
            tab = D.gate_table(a, {c: count})
            print(
                "missing charged",
                count,
                "red",
                list(tab.gate[tab.verdict == "red"]),
                tab.value.round(6).tolist(),
            )


if __name__ == "__main__":
    import contextlib

    with (
        (root / "masks.txt").open("w", newline="\n") as out,
        contextlib.redirect_stdout(out),
    ):
        main()

"""Section 5a: the registered rule read on the committed sums with the parts of `splice.py` put in.

    PYTHONPATH=. python settle.py --input FOLDER --output cells.csv [--same]

Every cell is read with the run's gates. An estimate without a licence for the first control clause is read a second time
with it where a new pilot could give the licence (`relicensed`). An estimate that is still open after the run's last draw is
listed in `<output>.extend.csv`, for `splice.py --extend`; its parts are read here on the next call.

`--same` puts the run's own standard errors back in, so that every decision must be the committed one."""
import argparse, sys
from pathlib import Path
import numpy as np, pandas as pd
import pyarrow.compute as pc, pyarrow.parquet as pq
sys.path.insert(0, str(Path(__file__).resolve().parent))
from splice import D, K, S, configurations, law, shipped
from tests.studies import few_cluster_floor as floor, few_cluster_moments as fm, few_cluster_sequential as seq
from tests.studies.few_cluster_longitudinal_record import gates_path

ARMS = [arm for arm, _ in S.ARMS]
AUDIT = S.AUDIT_REPLICATES


def block_of(replicate):
    return 0 if replicate < AUDIT else 1 + next(i for i, look in enumerate(seq.LOOKS) if replicate < look)


def arm_rows(rows, column, clusters):
    out = []
    for r in rows.itertuples(index=False):
        read = S.floor.readings_of(r.estimate, getattr(r, column), r.df, r.trigger, iid=r.iid, clusters=clusters,
                                   covariates=S.BASELINE_COVARIATES, arms=ARMS)
        for arm, role in S.ARMS:
            out.append(floor.arm_row(read[arm], cell=f"{r.cell}__{arm}", role=role, replicate=int(r.replicate), n=0,
                                     requested=0, truth=r.truth, clusters=clusters))
    return pd.DataFrame(out)


def sums(rows, column, clusters, shift):
    """The moment blocks of the changed draws alone, centred as the run's are."""
    parts = []
    for block, own in rows.groupby(rows.replicate.map(block_of)):
        table = fm.moments(fm.wide(arm_rows(own, column, clusters), arms=ARMS), arms=ARMS, audit=0)
        table["block"] = block
        parts.append(K.reshift(table, shift))
    return pd.concat(parts, ignore_index=True).set_index(["cell", "block"])


def spliced(moments, rows, clusters, column):
    shift = moments.drop_duplicates("cell").set_index("cell")["shift"]
    out = moments.set_index(["cell", "block"]).copy()
    if rows.empty:
        return out.reset_index()
    old, new = (sums(rows, c, clusters, shift) for c in ("old", column))
    past = old.index.difference(out.index)  # looks that the run did not reach: every draw is in the parts
    if len(past):
        out = pd.concat([out, new.loc[past]])
        old, new = old.drop(past), new.drop(past)
    for name in out.columns:
        if name in fm.EXTREMA:
            continue
        out.loc[old.index, name] += new[name] - old[name]
    # The imputation of a lost draw reads the range of the shown standard errors. The run's lowest one stays, which can only
    # widen the range and so only make a pass harder.
    out.loc[old.index, "scmax"] = np.maximum(out.loc[old.index, "scmax"], new["scmax"])
    return out.reset_index()


def relicensed(table):
    """The estimates without a licence whose pilot ratio, times old over new mean standard error, is at most the adequacy
    ratio at every count read here. Any other estimate keeps a count above it, so no new pilot can license it."""
    group = ["family", "kind", "design", "sizes", "estimand"]
    pilot = pd.read_csv(D / "pilot-cells.csv.gz", usecols=["estimate_cell", "paired_ratio"], low_memory=False).set_index("estimate_cell")["paired_ratio"]
    t = table[~table.licensed].copy()
    t["scaled"] = t.cell.map(pilot).astype(float) * t.shrink
    worst = t.groupby(group)["scaled"].max()
    return {k for k, v in worst.items() if v <= floor.ADEQUATE_RATIO}


def decisions(cell, blocks, lost, gate):
    """The looks of one cell up to its verdict, or to the end of the committed draws."""
    out = []
    for index, look in enumerate(seq.LOOKS):
        if len(blocks) and not (blocks.block == index + 1).any():
            break
        row = fm.combine([blocks[blocks.block <= index + 1]], blocks=False).iloc[0].to_dict() if len(blocks) else K.empty_row()
        d = seq.decide(row, look=look, lost=int((lost < look).sum()), licensed=gate.licensed, heavy=gate.heavy, final=index == len(seq.LOOKS) - 1)
        out.append(d)
        if d.decision != seq.OPEN:
            break
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", type=Path, required=True); p.add_argument("--output", type=Path, required=True); p.add_argument("--same", action="store_true")
    a = p.parse_args()
    gates = K.gates_of(pd.read_csv(gates_path(S.S_L2), low_memory=False), S.S_L2)
    f = shipped()
    ship = {(r.family, r.design, r.kind): r.ship for r in f.itertuples()}
    lost = pd.read_parquet(D / "property-lost.parquet")
    out, again, extend = [], {}, []
    for _, fit, name, sizes, clusters, draws in configurations():
        files = [a.input / f"{fit}-{name}-{sizes}-{clusters}-{first}.parquet" for first in range(0, draws, 1000)]
        if not all(x.exists() for x in files):
            continue
        cells = {K.stem_of(fit, name, e.name, sizes, clusters): e for e in S.estimands(name)
                 if clusters >= ship.get((S.family_of(fit), name, e.kind), 99) and ship[(S.family_of(fit), name, e.kind)] < 40
                 and not ("rule" in e.kind or "stochastic" in e.kind)}
        cells = {c: e for c, e in cells.items() if gates(c).gated}
        gone = lost[(lost.fit == fit) & (lost.design == name) & (lost.sizes == sizes) & (lost.clusters == clusters)]
        whole = gone.loc[gone.estimand.fillna("") == "", "replicate"].to_numpy()
        missed = {c: np.concatenate([whole, gone.loc[gone.estimand == e.name, "replicate"].to_numpy()]) for c, e in cells.items()}
        files += sorted(a.input.glob(f"{fit}-{name}-{sizes}-{clusters}-*-full.parquet"))
        rows = pd.concat([pd.read_parquet(x) for x in files], ignore_index=True)
        rows = rows[rows.cell.isin(cells)]
        rows = rows[np.array([r not in missed[c] for c, r in zip(rows.cell, rows.replicate)], dtype=bool)]
        moments = pd.concat([pq.read_table(x, filters=pc.field("cell").isin(list(cells))).to_pandas() for x in sorted(D.glob("property-moments*parquet"))])
        looks = pq.read_table(D / "property-looks.parquet", filters=pc.field("cell").isin(list(cells))).to_pandas()
        done = looks[looks.decision != seq.OPEN].set_index("cell")
        put = spliced(moments, rows, clusters, "old" if a.same else "new")
        flagged = rows.groupby("cell").size()
        for c, e in cells.items():
            d = decisions(c, put[put.cell == c], missed[c], gates(c))
            last = d[-1]
            was = done.loc[c] if c in done.index else None
            own = put[put.cell == c]
            before, after = moments.loc[moments.cell == c, "qc1"].sum(), own.loc[own.block <= moments.block.max(), "qc1"].sum()
            again[c] = (own, missed[c], gates(c))
            if last.decision == seq.OPEN and not gates(c).deferred:
                reached = seq.LOOKS[int(own.block.max()) - 1] if len(own) else draws
                following = [x for x in seq.LOOKS if x > reached]
                if following:
                    extend.append((fit, name, sizes, clusters, reached, following[0]))
            out.append(dict(cell=c, sizes=sizes, estimand=e.name, shrink=before / after if after else np.nan, family=S.family_of(fit), design=name, kind=e.kind, clusters=clusters, entry=ship[(S.family_of(fit), name, e.kind)],
                            changed=int(flagged.get(c, 0)), draws=draws, decision=last.decision, look=last.look, deferred=gates(c).deferred,
                            was="open" if was is None else was.decision, was_look=0 if was is None else int(was["look"]),
                            C1=last.statistics.get("C1_pass_bound"), C2=last.statistics.get("C2_pass_bound"),
                            C2_was=np.nan if was is None else was.C2_pass_bound, cover=last.statistics.get("G1_pass_bound"), licensed=gates(c).licensed))
    t = pd.DataFrame(out)
    fresh = relicensed(t)
    names = ["family", "kind", "design", "sizes", "estimand"]
    t["relicensed"] = [not r.licensed and tuple(getattr(r, n) for n in names) in fresh for r in t.itertuples()]
    t["with_clause_one"] = [decisions(r.cell, *again[r.cell][:2], K.Gate(True, True, again[r.cell][2].heavy, again[r.cell][2].deferred))[-1].decision
                            if r.relicensed else "" for r in t.itertuples()]
    pd.DataFrame(sorted(set(extend)), columns="fit design sizes clusters first last".split()).to_csv(f"{a.output}.extend.csv", index=False)
    print("estimates that a new pilot could license:", len(fresh), "with a failure under clause one:", int((t.with_clause_one == "fail").sum()))
    t.to_csv(a.output, index=False)
    print(len(t), "cells;", pd.crosstab(t.was, t.decision).to_string())
    moved = t[(t.was != t.decision) | (t.was_look != t.look)]
    print("moved verdict or look:", len(moved))
    if a.same:
        print("C2 gap", float((t.C2 - t.C2_was).abs().max()))
        print(moved.head().to_string())


if __name__ == "__main__":
    main()

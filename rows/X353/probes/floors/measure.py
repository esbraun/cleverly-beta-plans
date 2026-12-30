"""Section 5a: the static floors of few-cluster-longitudinal-designs measured again on the shipped code.

    PYTHONPATH=. python measure.py --output FOLDER --shard I/K --jobs 4      one shard, resumable
    PYTHONPATH=. python measure.py --read FOLDER --table cells.csv           verdicts and floors
    ... --supported                                                          only the six entries that carry a supported label

The study's own driver (`run_key`) runs, on the run's streams, looks and gates. Two things are narrowed: only the four
kinds of static plans and the two policy kinds are gated, at and above their shipped entry, so the dynamic plans leave the
fit; and no cell at or above its entry is deferred, so each one gets a verdict."""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[v] = "1"
import argparse, dataclasses, json, sys, time, warnings
from pathlib import Path
import pandas as pd
from joblib import Parallel, delayed
sys.path.insert(0, str(Path(__file__).resolve().parent))
from screen import D, K, S, law, shipped
from tests.studies import few_cluster_sequential as seq
from tests.studies.few_cluster_longitudinal_record import gates_path

#: The entries below 40 under which an estimate can read `supported` (supported.py).
SUPPORTED = {("ltmle_in_sample", "k1_l2_none_end"): ("contrast_always_never", "arm_mean_always_never"),
             ("ltmle_cross_fitted", "k2_l2_censored_end"): ("contrast_always_never", "arm_mean_always_never", "rule_contrast", "rule_mean")}
ONLY_SUPPORTED = "--supported" in sys.argv


def entries():
    f = shipped()
    f = f[f.ship < 40]
    if ONLY_SUPPORTED:
        f = f[[r.kind in SUPPORTED.get((r.family, r.design), ()) for r in f.itertuples()]]
    else:
        f = f[~f.kind.str.contains("rule|stochastic")]
    return {(r.family, r.design, r.kind): int(r.ship) for r in f.itertuples()}


def gates():
    """The run's gates. A dynamic plan has none, so it leaves the fit. Below the lowest static entry of its family and design
    a static cell has none either; between that entry and its own it is read and holds nothing open."""
    table = pd.read_csv(gates_path(S.S_L2), low_memory=False)
    base, low, own = K.gates_of(table, S.S_L2), entries(), {}
    first = {}
    for (family, name, _), c in low.items():
        first[family, name] = min(c, first.get((family, name), 99))
    for fit, name, sizes, clusters, e in S.declared_cells(S.S_L2, K.property_keys(S.S_L2, table)):
        family = S.family_of(fit)
        dynamic = "rule" in e.kind or "stochastic" in e.kind
        static = (family, name, e.kind) in low if ONLY_SUPPORTED else not dynamic
        own[K.stem_of(fit, name, e.name, sizes, clusters)] = (static and clusters >= first.get((family, name), 99),
                                                              clusters < low.get((family, name, e.kind), 99))

    def read(cell):
        g, (gated, below) = base(cell), own.get(cell, (False, True))
        return dataclasses.replace(g, gated=g.gated and gated, deferred=below)

    return read


def keys():
    low = {}
    for (family, name, _), c in entries().items():
        low[name] = min(c, low.get(name, 99))
    t = pd.read_csv(D / "property-timing.csv")
    cost = t.groupby(["design", "sizes", "clusters"]).cpu_seconds.sum()
    out = [(c, k) for k, c in cost.items() if k[0] in low and k[2] >= low[k[0]]]
    return [k for _, k in sorted(out, reverse=True)]


_GATES = None


def one(key, output, scratch, only_supported):
    global _GATES, ONLY_SUPPORTED
    ONLY_SUPPORTED = only_supported
    warnings.simplefilter("ignore")
    _GATES = _GATES or gates()
    label = S.key_label(key).replace("/", "_").replace(":", "_")
    K.run_key(key, spec=S.S_L2, output=output / label, scratch=scratch / label, gates=_GATES)
    return label


def read(folder, table):
    """Every verdict at or above its shipped entry, the floors that follow, and what the first control clause would add where
    a new pilot could license it."""
    from settle import D as _, floor, relicensed
    low, g, rows, parts = entries(), gates(), [], []
    done = sorted((folder / "keys").glob("*/done"))
    if len(done) != len(keys()):
        print("INCOMPLETE:", len(done), "of", len(keys()), "keys")
    committed = pd.read_parquet(D / "property-looks.parquet", columns=["cell", "decision", "look", "C2_pass_bound"])
    committed = committed[committed.decision != seq.OPEN].set_index("cell")
    old = pd.concat([pd.read_parquet(x, columns=["cell", "qc1", "nq"]) for x in sorted(D.glob("property-moments*parquet"))]).groupby("cell").sum()
    names = {K.stem_of(fit, n, e.name, s, c): (fit, n, e, s, c) for fit, n, s, c, e in S.declared_cells(S.S_L2, K.property_keys(S.S_L2, pd.read_csv(gates_path(S.S_L2), low_memory=False)))}
    again = {}
    for mark in done:
        files = K.key_files(mark.parent)
        looks = files.looks
        new = files.moments.groupby("cell")[["qc1", "nq"]].sum()
        for cell, own in looks.groupby("cell"):
            fit, n, e, s, c = names[cell]
            entry = low.get((S.family_of(fit), n, e.kind), 99)
            if c < entry:
                continue
            last, was = own.sort_values("look").iloc[-1], committed.loc[cell] if cell in committed.index else None
            shrink = (old.qc1[cell] / old.nq[cell]) / (new.qc1[cell] / new.nq[cell]) if cell in new.index and new.nq[cell] and old.nq[cell] else float("nan")
            rows.append(dict(cell=cell, family=S.family_of(fit), design=n, kind=e.kind, sizes=s, estimand=e.name, clusters=c, entry=entry,
                             decision=last.decision, look=last["look"], was="" if was is None else was.decision, licensed=bool(g(cell).licensed), shrink=shrink,
                             **{x: last[x] for x in last.index if x.endswith("_pass_bound")}))
            again[cell] = (files.moments, files.lost)
    t = pd.DataFrame(rows)
    fresh, group = relicensed(t), ["family", "kind", "design", "sizes", "estimand"]
    t["relicensed"] = [not r.licensed and tuple(getattr(r, n) for n in group) in fresh for r in t.itertuples()]
    t["C1_fails"] = t.relicensed & ~(t.C1_pass_bound < 0.80)
    t.to_csv(table, index=False)
    for name, red in (("registered gates", t.decision != "pass"), ("with possible new licences", (t.decision != "pass") | t.C1_fails)):
        out = []
        for (family, design, kind), entry in low.items():
            top = t[red & (t.family == family) & (t.design == design) & (t.kind == kind)].clusters.max()
            ladder = S.LADDERS[family]
            floor_now = entry if pd.isna(top) else next((c for c in ladder if c > top), 40)
            out.append((family, design, kind, entry, max(entry, floor_now)))
        moved = [x for x in out if x[4] != x[3]]
        print(name, ":", len(moved), "of", len(out), "entries rise")
        for x in moved:
            print("  ", *x)
    lower = t[(t.decision == "fail") & ((t.G1_pass_bound < 0.90))]
    print("failures with a lower end of coverage under .90:", len(lower))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--read", type=Path); p.add_argument("--table", type=Path)
    p.add_argument("--output", type=Path); p.add_argument("--shard", default="1/1"); p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--only", help="design,sizes,clusters of one key"); p.add_argument("--list", action="store_true")
    p.add_argument("--supported", action="store_true")
    a = p.parse_args()
    if a.read:
        return read(a.read, a.table)
    i, k = map(int, a.shard.split("/"))
    todo = keys()[i - 1 :: k]
    if a.only:
        n, s, c = a.only.split(","); todo = [(n, s, int(c))]
    print(len(todo), "keys", flush=True)
    if a.list:
        return
    (a.output / "keys").mkdir(parents=True, exist_ok=True)
    start = time.time()
    jobs = (delayed(one)(key, a.output / "keys", a.output / "scratch", ONLY_SUPPORTED) for key in todo)
    for n, done in enumerate(Parallel(a.jobs, return_as="generator_unordered")(jobs), 1):
        print(n, "of", len(todo), done, round((time.time() - start) / 60, 1), "min", flush=True)


if __name__ == "__main__":
    main()

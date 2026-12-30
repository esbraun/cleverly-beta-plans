"""Section 5a: the six floors with a supported label, measured in full on the library in the current checkout.

    PYTHONPATH=src:. python measure_six.py run  --output FOLDER --jobs 4        pilots, gates, then the property keys; resumable
    PYTHONPATH=src:. python measure_six.py read --output FOLDER                 the verdict of each of the six
    PYTHONPATH=src:. python measure_six.py compare --output FOLDER              a run on the old library against the committed record

Every step is the study's own code: its pilot (400 draws, scaled and step latent), its gates, its driver with five looks and
its `decide`. Three things are declared here, before any draw:
- the study is narrowed to the two designs, and on each to the fits of the family that carries the label;
- a clause gates where the committed pilot or the fresh one says so, and no gated cell of the six is deferred;
- an entry stands only when every cell of its kind at every ladder count from the entry up reads `pass`. Otherwise it is 40.
X353_RECORD names the folder of the committed record, for a checkout that does not hold it.
`--frozen` leaves the fresh pilot's flags out, to compare with the committed run."""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[v] = "1"
import argparse, dataclasses, time, warnings
from pathlib import Path
import pandas as pd
from joblib import Parallel, delayed
from tests.studies import few_cluster_longitudinal_designs as S
from tests.studies import few_cluster_longitudinal_looks as K
from tests.studies import few_cluster_longitudinal_pilot as P
from tests.studies import few_cluster_sequential as seq

MEANS = ("contrast_always_never", "arm_mean_always_never")
#: (family, design) -> the entry of each kind that ships with a supported label.
SIX = {
    ("ltmle_in_sample", "k1_l2_none_end"): {"contrast_always_never": 6, "arm_mean_always_never": 12},
    ("ltmle_cross_fitted", "k2_l2_censored_end"): dict.fromkeys((*MEANS, "rule_contrast", "rule_mean"), 5),
}
FAMILY = {design: family for family, design in SIX}
RECORD = Path(os.environ.get("X353_RECORD", "tests/canonical/few_cluster_longitudinal_designs"))
NAMES, FLAGS = list(K.CELL_NAMES), [f.name for f in dataclasses.fields(K.Gate)]


def _fits(design, clusters):
    return tuple(fit for fit in S.S_L2.fits_of(design, clusters) if S.family_of(fit) == FAMILY[design.name])


def spec_of():
    return dataclasses.replace(S.S_L2, designs=tuple(FAMILY), fits_of=_fits)


SPEC = spec_of()


# ------------------------------------------------------------------------------------------ pilots


def _pilot_key(key, stream, latent, folder):
    """One pilot key by the study's own `run_shard`, on a study that holds that key alone."""
    warnings.simplefilter("ignore")
    label = S.key_label(key)
    everything = {k: 1.0 for k in S.keys(SPEC)}
    order = S.pack(everything, len(everything))
    at = next(i for i, chosen in enumerate(order) if chosen == [key])
    S.run_shard(stream=stream, replicates=S.PILOT_REPLICATES, shard=at, shards=len(everything), costs=everything,
                output=folder / stream, scratch=folder / f"{stream}-scratch", spec=SPEC, latent=latent)
    return label


def pilots(folder, jobs):
    """The scaled pilot's cells, then the step pilot's where the study's rule asks for them."""
    say(Parallel(jobs, return_as="generator_unordered")(delayed(_pilot_key)(k, "pilot", "scaled", folder) for k in S.keys(SPEC)), "pilot", len(S.keys(SPEC)))
    cells = P._pilot(folder / "pilot", SPEC, S.keys(SPEC))[0]
    pairs = P.step_pairs_needed(cells)
    print("step pilot on", pairs, flush=True)
    if pairs:
        chosen = [k for k in S.keys(SPEC) if k[:2] in set(pairs)]
        say(Parallel(jobs, return_as="generator_unordered")(delayed(_pilot_key)(k, S.STEP_STREAM, "step", folder) for k in chosen), "step", len(chosen))
        cells = pd.concat([cells, P.step_tables(folder / S.STEP_STREAM, SPEC, pairs)[0]], ignore_index=True)
    return P.gates_table(cells)


# ------------------------------------------------------------------------------------------- gates


def committed():
    """The committed gates of the narrowed study."""
    t = pd.read_csv(RECORD / P.GATES, low_memory=False)
    return t[[S.family_of(f) == FAMILY.get(d) for f, d in zip(t.fit, t.design)]].reset_index(drop=True)


def declare(fresh=None):
    """The gates of the property run: the union of the committed and the fresh flags, on the six entries' kinds alone. Below
    its entry a cell is read and holds nothing open."""
    tables = [committed()] + ([] if fresh is None else [fresh])
    both = pd.concat([t[[*NAMES, *FLAGS]] for t in tables], ignore_index=True)
    out = both.groupby(NAMES, as_index=False)[["gated", "licensed", "heavy"]].any()
    kind = {(d, e.name): e.kind for d in FAMILY for e in SPEC.estimands(d)}
    own = [SIX[S.family_of(r.fit), r.design].get(kind[r.design, r.estimand]) for r in out.itertuples()]
    out["gated"] = out.gated & pd.Series([entry is not None for entry in own], index=out.index)
    out["deferred"] = [bool(g) and c < entry for g, c, entry in zip(out.gated, out.clusters, own, strict=True)]
    out["licensed"] = out.licensed.where(~out.sizes.isin(S.STEP_LAWS), out.gated)
    K.gates_of(out, SPEC)  # the study's own refusals: missing, repeated, unknown or half-gated cells
    return out


def active(table):
    """The keys on which some fit holds a cell open. The others run no draw."""
    gates = K.gates_of(table, SPEC)
    return [k for k in K.property_keys(SPEC, table) if K.holding(K.stems_by_fit(k, SPEC, gates), gates)]


def required(table):
    """The cells that decide the six entries, by (family, design, kind)."""
    kind = {(d, e.name): e.kind for d in FAMILY for e in SPEC.estimands(d)}
    out = {(f, d, k): [] for (f, d), kinds in SIX.items() for k in kinds}
    for r in table[table.gated & ~table.deferred].itertuples():
        out[S.family_of(r.fit), r.design, kind[r.design, r.estimand]].append(K.stem_of(r.fit, r.design, r.estimand, r.sizes, r.clusters))
    return out


# ------------------------------------------------------------------------------------------- runs


def _property_key(key, table, folder):
    warnings.simplefilter("ignore")
    label = S.key_label(key)
    K.run_key(key, spec=SPEC, output=folder / "keys" / label, scratch=folder / "scratch" / label, gates=K.gates_of(table, SPEC))
    return label


def say(done, what, of):
    start = time.time()
    for n, label in enumerate(done, 1):
        print(what, n, "of", of, label, round((time.time() - start) / 60, 1), "min", flush=True)


def run(a):
    a.output.mkdir(parents=True, exist_ok=True)
    path = a.output / "gates.csv"
    if not path.exists():
        declare(None if a.frozen else pilots(a.output, a.jobs)).to_csv(path, index=False)
    table = pd.read_csv(path)
    keys = active(table)
    if a.only:
        keys = [k for k in keys if S.key_label(k) in a.only.split(",")]
    if a.pilots_only:
        return
    print(len(keys), "property keys", flush=True)
    keys = sorted(keys, key=lambda k: (k[0] == "k1_l2_none_end", -k[2]))
    say(Parallel(a.jobs, return_as="generator_unordered")(delayed(_property_key)(k, table, a.output) for k in keys), "key", len(keys))
    print("finished", flush=True)


# ------------------------------------------------------------------------------------------- reading


def verdicts(folder, table):
    """The terminal look of every cell read, each cell once."""
    frames = []
    for key in active(table):
        here = folder / "keys" / S.key_label(key)
        if (here / "done").exists():
            frames.append(K.key_files(here).looks)
    looks = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=["cell", "look", "decision"])
    last = looks[looks.decision != seq.OPEN]
    if last.cell.duplicated().any():
        raise ValueError("a cell has two terminal looks")
    return last.set_index("cell"), looks


def read(a):
    table = pd.read_csv(a.output / "gates.csv")
    last, _ = verdicts(a.output, table)
    if not a.frozen and not (a.output / "pilot").exists():
        print("NO FRESH PILOT in this folder: the gates are the committed ones")
    for (family, design, kind), cells in required(table).items():
        entry = SIX[family, design][kind]
        ladder = {c for c in S.LADDERS[family] if c >= entry}
        held = {int(c.rsplit("__j", 1)[1]) for c in cells}
        if held != ladder:
            raise ValueError(f"{family} {design} {kind}: the cells cover {sorted(held)}, not {sorted(ladder)}")
        missing = [c for c in cells if c not in last.index]
        red = [c for c in cells if c in last.index and last.decision[c] != "pass"]
        ships = entry if not missing and not red else 40
        print(family, design, kind, "entry", entry, "cells", len(cells), "missing", len(missing), "not passed", len(red), "->", ships)
        for c in red:
            r = last.loc[c]
            print("   ", c, r.decision, "at", r["look"], {x: round(float(r[x]), 4) for x in last.columns if x.endswith("_pass_bound")})


def compare(a):
    """The terminal looks of a run on the old library against the committed ones, and the fresh pilot's flags against the
    committed gates."""
    table = pd.read_csv(a.output / "gates.csv")
    last, looks = verdicts(a.output, table)
    old = pd.read_parquet(RECORD / "property-looks.parquet")
    new = looks.merge(old, on=["cell", "look"], how="left", suffixes=("", "_old"), indicator=True)
    here = new[new._merge == "both"]
    bounds = [c for c in looks.columns if c.endswith("_bound") and f"{c}_old" in here]
    gap = max(float((here[c] - here[f"{c}_old"]).abs().max()) for c in bounds)
    print(len(looks), "looks read,", len(here), "of them in the record; decisions that differ:",
          int((here.decision != here.decision_old).sum()), "; largest difference of a bound:", gap)
    if (a.output / "pilot").exists():
        cells = P._pilot(a.output / "pilot", SPEC, S.keys(SPEC))[0]
        pairs = P.step_pairs_needed(cells)
        if pairs:
            cells = pd.concat([cells, P.step_tables(a.output / S.STEP_STREAM, SPEC, pairs)[0]], ignore_index=True)
        both = P.gates_table(cells)[[*NAMES, *FLAGS]].merge(committed()[[*NAMES, *FLAGS]], on=NAMES, how="outer", suffixes=("", "_old"), indicator=True)
        print("pilot:", len(both), "cells; in one table only", int((both._merge != "both").sum()),
              "; flags that differ", {f: int((both[f] != both[f"{f}_old"]).sum()) for f in FLAGS})


def main():
    p = argparse.ArgumentParser()
    p.add_argument("what", choices=("run", "read", "compare"))
    p.add_argument("--output", type=Path, required=True); p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--frozen", action="store_true"); p.add_argument("--pilots-only", action="store_true")
    p.add_argument("--only", help="labels of property keys, for a check")
    a = p.parse_args()
    {"run": run, "read": read, "compare": compare}[a.what](a)


if __name__ == "__main__":
    main()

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
`--frozen` leaves the fresh pilot's flags out, to compare with the committed run. Its files are in `frozen/`, those of the real
run in `union/`, and neither is read for the other.

What a reading trusts. `run.json` names the commit and the versions, and each finished pilot and property key carries a seal: its
stamp, the draws of each fit and the digest of its files. One process draws a whole key: it reads no checkpoint, it checks the
replicates of every row that it draws, and it runs the checks of the reading before it seals. `run` refuses a folder of another
commit, version or stream. `read` needs the commit of the brief, builds the gates again from both pilots, and replays each key
from its moments before it takes a verdict. It refuses `--frozen`, because a verdict needs both pilots."""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[v] = "1"
import argparse, contextlib, dataclasses, hashlib, json, shutil, time, warnings
from pathlib import Path
import numpy as np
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
#: The digest of the committed gates, so that a cut or stale copy of the record is refused.
GATES_SHA256 = "86e6e7b78bc1fc8454ad7fee01f784a0d1d3c06f42bd89ff34207479cc09c155"
NAMES, FLAGS = list(K.CELL_NAMES), [f.name for f in dataclasses.fields(K.Gate)]


def _fits(design, clusters):
    return tuple(fit for fit in S.S_L2.fits_of(design, clusters) if S.family_of(fit) == FAMILY[design.name])


def spec_of():
    return dataclasses.replace(S.S_L2, designs=tuple(FAMILY), fits_of=_fits)


SPEC = spec_of()


# ------------------------------------------------------------------------------------------- seals

SEAL = "seal.json"
#: What a finished key's seal covers. The per-draw audit files decide nothing and are not archived.
SEALED = ("key.csv", "property-lost.csv", "property-moments.parquet", "pilot-follow.csv", K.LOOKS_FILE, K.STATE)


def code_of():
    """The commit and the versions, as the study's own stamp has them."""
    whole = K.stamp_of(S.keys(SPEC)[0], SPEC, lambda cell: K.Gate(), looks=seq.LOOKS, stream="")
    return {"commit": whole["commit"], "versions": whole["versions"]}


def digests(here):
    return {name: hashlib.sha256((here / name).read_bytes()).hexdigest() for name in SEALED if (here / name).exists()}


def write(path, value):
    """`value` as JSON in one rename, so that a stop never leaves half a file under the final name."""
    partial = path.with_suffix(".partial")
    partial.write_text(json.dumps(value, indent=1))
    partial.replace(path)


def seal(here, stamp, draws):
    write(here / SEAL, {"stamp": stamp, "draws": draws, "files": digests(here)})


def check_draws(rows, lost, fits, first, last):
    """Refuse rows in which some estimate does not hold each of the draws `first` to `last` - 1 once, kept or lost. The study
    keeps counts and sums of the replicates alone, which other draws can match."""
    want = list(range(first, last))
    gone = {}
    for record in lost:
        gone.setdefault((record["fit"], record["estimand"] or ""), []).append(int(record["replicate"]))
    for fit in fits:
        if not set(gone.get((fit, ""), [])) <= set(want):
            raise ValueError(f"{fit}: a lost draw outside {first} to {last - 1}")
    seen = set()
    for cell, kept in (rows.groupby("cell")["replicate"] if len(rows) else ()):
        fit, _, estimand = cell.split("__")[0].split("-", 2)
        seen.add(fit)
        if sorted([*kept, *gone.get((fit, ""), []), *gone.get((fit, estimand), [])]) != want:
            raise ValueError(f"{cell}: the rows do not hold the draws {first} to {last - 1} once each")
    for fit in set(fits) - seen:
        if sorted(gone.get((fit, ""), [])) != want:
            raise ValueError(f"{fit}: draws are neither kept nor lost")
    if other := seen - set(fits):
        raise ValueError(f"rows of other fits: {sorted(other)}")


@contextlib.contextmanager
def watched(stream):
    """Check each block of draws as the study makes it, and give the ranges that each fit drew from `stream`."""
    whole, drawn = S.key_rows, {}

    def key_rows(key, **kw):
        if kw["stream"] != stream:
            raise ValueError(f"{key} draws from {kw['stream']}, not from {stream}")
        rows = whole(key, **kw)
        fits = kw.get("fits") or SPEC.fits_of(S.law.DESIGNS_BY_NAME[key[0]], key[2])
        first, last = kw.get("first", 0), kw["replicates"]
        check_draws(rows, rows.attrs["lost"], fits, first, last)
        for fit in fits:
            drawn.setdefault(fit, []).append([first, last])
        return rows

    S.key_rows = key_rows
    try:
        yield drawn
    finally:
        S.key_rows = whole


def check_ranges(here, draws):
    """Refuse a key whose fits did not draw 0 up to the count of `key.csv`, range after range."""
    ran = pd.read_csv(here / "key.csv").set_index("fit")["replicates"].to_dict()
    if set(draws) != set(ran):
        raise ValueError(f"{here}: the checked draws are of {sorted(draws)}, the key of {sorted(ran)}")
    for fit, ranges in draws.items():
        ends = [0, *(last for _, last in ranges)]
        if [first for first, _ in ranges] != ends[:-1] or ends[-1] != ran[fit]:
            raise ValueError(f"{here}: {fit} drew {ranges}, and the key counts {ran[fit]}")


def restart(here, scratch):
    """Drop what an unsealed key left behind, its checkpoints too. Nothing ties their contents to a stream or a commit, so the
    key is drawn again from its first draw. The draws are seeded by replicate, so the result is the same."""
    label = here.name
    for path in (here, scratch / label, *scratch.glob(f"{label}.*")):
        if path.is_dir():
            shutil.rmtree(path)
        elif path.exists():
            path.unlink()


def ids_of(n, gone):
    """The count and the two id sums of draws 0 to n - 1 without the draws in `gone`."""
    return [n - len(gone), n * (n - 1) // 2 - int(gone.sum()), (n - 1) * n * (2 * n - 1) // 6 - int((gone**2).sum())]


def check_seal(here, stamp):
    """Refuse a key that is not finished, has another stamp, or whose files changed after it was sealed."""
    if not (here / "done").exists() or not (here / SEAL).exists():
        raise ValueError(f"{here} is not finished")
    found = json.loads((here / SEAL).read_text())
    if found["stamp"] != json.loads(json.dumps(stamp)):
        raise ValueError(f"{here} has the stamp of another run: {found['stamp']}")
    if found["files"] != digests(here):
        raise ValueError(f"{here} holds other files than the run sealed")
    check_ranges(here, found.get("draws") or {})


def fixed_code(folder, commit=None):
    """The code of the folder: written by its first command, and the same in each later one."""
    path = folder / "run.json"
    if commit is not None:
        code = json.loads(path.read_text())
        if code["commit"] != commit:
            raise ValueError(f"the folder was written by {code['commit']}, not by {commit}")
        return code
    code = code_of()
    if "+changes" in code["commit"]:
        raise ValueError("the checkout has changes")
    if not path.exists():
        write(path, code)
    if json.loads(path.read_text()) != code:
        raise ValueError(f"the folder was written by {path.read_text()}, and this is {code}")
    return code


# ------------------------------------------------------------------------------------------ pilots


def pilot_keys(pairs=None):
    """The keys with a fit. The in-sample ladder starts at six clusters, so its design has none at four and five."""
    fitted = [k for k in S.keys(SPEC) if SPEC.fits_of(S.law.DESIGNS_BY_NAME[k[0]], k[2])]
    return [k for k in fitted if pairs is None or k[:2] in set(pairs)]


def pilot_stamp(key, stream, latent, code):
    return {"key": list(key), "stream": stream, "latent": latent, "replicates": S.PILOT_REPLICATES, **code}


def _pilot_key(key, stream, latent, folder, code):
    """One pilot key by the study's own `run_shard`, on a study that holds that key alone."""
    warnings.simplefilter("ignore")
    label = S.key_label(key)
    here = folder / stream / label
    if (here / SEAL).exists():
        check_seal(here, pilot_stamp(key, stream, latent, code))
        return label
    restart(here, folder / f"{stream}-scratch")
    everything = {k: 1.0 for k in S.keys(SPEC)}
    order = S.pack(everything, len(everything))
    at = next(i for i, chosen in enumerate(order) if chosen == [key])
    with watched(stream) as draws:
        S.run_shard(stream=stream, replicates=S.PILOT_REPLICATES, shard=at, shards=len(everything), costs=everything,
                    output=folder / stream, scratch=folder / f"{stream}-scratch", spec=SPEC, latent=latent)
    reconcile(here, key)
    seal(here, pilot_stamp(key, stream, latent, code), draws)
    return label


def reconcile(here, key):
    """Refuse a pilot key without 400 draws of each of its fits, or whose kept and lost draws of a cell are not those 400."""
    n, (name, sizes, clusters) = S.PILOT_REPLICATES, key
    fits = SPEC.fits_of(S.law.DESIGNS_BY_NAME[name], clusters)
    timing = pd.read_csv(here / "key.csv")
    if sorted(timing.fit) != sorted(fits) or not (timing.replicates == n).all():
        raise ValueError(f"{here}: key.csv does not hold {n} draws of {fits}")
    if not ((timing.design == name) & (timing.sizes == sizes) & (timing.clusters == clusters)).all():
        raise ValueError(f"{here}: key.csv is of another key")
    lost = pd.read_csv(here / "property-lost.csv", keep_default_na=False)
    ids = ["present", "rid1", "rid2"]
    moments = here / "property-moments.parquet"
    kept = pd.read_parquet(moments).groupby("cell")[ids].sum() if moments.exists() else pd.DataFrame(columns=ids)
    declared = {K.stem_of(fit, name, e.name, sizes, clusters): (fit, e.name) for fit in fits for e in SPEC.estimands(name)}
    if other := sorted(set(kept.index) - set(declared)):
        raise ValueError(f"{here}: {len(other)} cells of another key, e.g. {other[:2]}")
    for cell, (fit, estimand) in declared.items():
        gone = lost.loc[(lost.fit == fit) & lost.estimand.isin(["", estimand]), "replicate"].astype(int)
        have = kept.loc[cell].to_numpy(dtype=float) if cell in kept.index else np.zeros(3)
        if not np.array_equal(ids_of(n, gone), np.round(have)):
            raise ValueError(f"{cell}: the kept and lost draws are not the {n} of the pilot")


def pilot_cells(folder, stream, latent, keys, code):
    """The cells of one pilot, each key checked first."""
    for key in keys:
        check_seal(folder / stream / S.key_label(key), pilot_stamp(key, stream, latent, code))
        reconcile(folder / stream / S.key_label(key), key)
    return P._pilot(folder / stream, SPEC, keys)[0]


def step_cells(folder, pairs, code):
    """`step_tables` of the study, on the keys with a fit."""
    cells = pilot_cells(folder, S.STEP_STREAM, "step", pilot_keys(pairs), code)
    cells = cells.assign(sizes=cells.sizes.map(S.step_name))
    cells["estimate_cell"] = [K.stem_of(r.fit, r.design, r.estimand, r.sizes, r.clusters) for r in cells.itertuples()]
    return cells


def fresh(folder, code):
    """The gates of the fresh pilot. A missing key or a missing step pilot is an error."""
    cells = pilot_cells(folder, "pilot", "scaled", pilot_keys(), code)
    if pairs := P.step_pairs_needed(cells):
        cells = pd.concat([cells, step_cells(folder, pairs, code)], ignore_index=True)
    return whole(P.gates_table(cells), "the fresh pilot")


def pilots(folder, jobs, code):
    """Run the scaled pilot, then the step pilot where the study's rule asks for it."""
    keys = pilot_keys()
    each = Parallel(jobs, return_as="generator_unordered")
    say(each(delayed(_pilot_key)(k, "pilot", "scaled", folder, code) for k in keys), "pilot", len(keys))
    pairs = P.step_pairs_needed(pilot_cells(folder, "pilot", "scaled", keys, code))
    print("step pilot on", pairs, flush=True)
    if pairs:
        keys = pilot_keys(pairs)
        say(each(delayed(_pilot_key)(k, S.STEP_STREAM, "step", folder, code) for k in keys), "step", len(keys))


# ------------------------------------------------------------------------------------------- gates


def whole(table, what):
    """`table` once it names every cell of the narrowed study once, by the study's own refusals."""
    try:
        K.gates_of(table, SPEC)
    except ValueError as error:
        raise ValueError(f"{what}: {error}") from error
    return table


def committed():
    """The committed gates of the narrowed study."""
    if hashlib.sha256((RECORD / P.GATES).read_bytes()).hexdigest() != GATES_SHA256:
        raise ValueError(f"{RECORD / P.GATES} is not the committed table")
    t = pd.read_csv(RECORD / P.GATES, low_memory=False)
    t = t[[S.family_of(f) == FAMILY.get(d) for f, d in zip(t.fit, t.design)]].reset_index(drop=True)
    return whole(t, "the committed gates")


def declare(new=None):
    """The gates of the property run: the union of the committed and the fresh flags, on the six entries' kinds alone. Below
    its entry a cell is read and holds nothing open."""
    tables = [committed()] + ([] if new is None else [whole(new, "the fresh pilot")])
    both = pd.concat([t[[*NAMES, *FLAGS]] for t in tables], ignore_index=True)
    out = both.groupby(NAMES, as_index=False)[["gated", "licensed", "heavy"]].any()
    kind = {(d, e.name): e.kind for d in FAMILY for e in SPEC.estimands(d)}
    own = [SIX[S.family_of(r.fit), r.design].get(kind[r.design, r.estimand]) for r in out.itertuples()]
    out["gated"] = out.gated & pd.Series([entry is not None for entry in own], index=out.index)
    out["deferred"] = [bool(g) and c < entry for g, c, entry in zip(out.gated, out.clusters, own, strict=True)]
    out["licensed"] = out.licensed.where(~out.sizes.isin(S.STEP_LAWS), out.gated)
    return whole(out, "the union")


def space(a):
    """The folder of the gates and keys of this reading."""
    return a.output / ("frozen" if a.frozen else "union")


def table_of(a, code):
    """The gates, built from their sources. A table that the folder already holds must be the same one."""
    table = declare(None if a.frozen else fresh(a.output, code))
    path = space(a) / "gates.csv"
    if path.exists():
        try:
            pd.testing.assert_frame_equal(pd.read_csv(path), table, check_dtype=False)
        except AssertionError as error:
            raise ValueError(f"{path} is not the table that its sources give") from error
    return table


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


def key_stamp(key, gates, code):
    """The study's stamp of a property key, with the code of the run in place of the reader's."""
    return {**K.stamp_of(key, SPEC, gates, looks=seq.LOOKS, stream=K.stream_of(key)), **code}


def _property_key(key, table, folder, code):
    warnings.simplefilter("ignore")
    label, gates = S.key_label(key), K.gates_of(table, SPEC)
    here = folder / "keys" / label
    if (here / SEAL).exists():
        check_seal(here, key_stamp(key, gates, code))
        return label
    restart(here, folder / "scratch")
    with watched(K.stream_of(key)) as draws:
        K.run_key(key, spec=SPEC, output=here, scratch=folder / "scratch" / label, gates=gates)
    check_key(here, key, gates, code)
    seal(here, key_stamp(key, gates, code), draws)
    return label


def say(done, what, of):
    start = time.time()
    for n, label in enumerate(done, 1):
        print(what, n, "of", of, label, round((time.time() - start) / 60, 1), "min", flush=True)


def chosen(a, table):
    """The active keys, or the ones that `--only` names."""
    keys = active(table)
    if a.only:
        labels = set(a.only.split(","))
        keys = [k for k in keys if S.key_label(k) in labels]
        if len(keys) != len(labels):
            raise ValueError("--only names a key that is not active")
    return keys


def run(a):
    space(a).mkdir(parents=True, exist_ok=True)
    code = fixed_code(a.output)
    if a.pilots_only or not a.frozen:
        pilots(a.output, a.jobs, code)
    if a.pilots_only:
        return
    table = table_of(a, code)
    table.to_csv(space(a) / "gates.csv", index=False)
    keys = sorted(chosen(a, table), key=lambda k: (k[0] == "k1_l2_none_end", -k[2]))
    print(len(keys), "property keys", flush=True)
    each = Parallel(a.jobs, return_as="generator_unordered")
    say(each(delayed(_property_key)(k, table, space(a), code) for k in keys), "key", len(keys))
    print("finished", flush=True)


# ------------------------------------------------------------------------------------------- reading


def reconcile_looks(here, key, files, gates):
    """Refuse a key in which a look of some cell does not hold the draws 0 to look - 1, kept or lost. The study's own check
    reads the draws once, at the end of a fit, so blocks in a wrong order could decide an earlier look."""
    name, sizes, clusters = key
    ids, blocks = ["present", "rid1", "rid2"], files.moments
    if other := set(blocks.block) - set(range(len(seq.LOOKS) + 1)):
        raise ValueError(f"{here}: unknown blocks {sorted(other)}")
    if "cell" not in blocks:  # every draw of the key was lost
        blocks = pd.DataFrame(columns=["cell", "block", *ids])
    ran = files.timing.set_index("fit")["replicates"]
    declared = {K.stem_of(fit, name, e.name, sizes, clusters): e.name for fit in ran.index for e in SPEC.estimands(name)}
    for index, look in enumerate(seq.LOOKS):
        kept = blocks[blocks.block <= index + 1].groupby("cell")[ids].sum()
        for fit, cells in K.stems_by_fit(key, SPEC, gates).items():
            if ran.get(fit, 0) < look:
                continue
            mine = files.lost[(files.lost.fit == fit) & (files.lost.replicate.astype(int) < look)]
            for cell in cells:
                gone = mine.loc[mine.estimand.isin(["", declared[cell]]), "replicate"].astype(int)
                have = kept.loc[cell].to_numpy(dtype=float) if cell in kept.index else np.zeros(3)
                if not np.array_equal(ids_of(look, gone), np.round(have)):
                    raise ValueError(f"{cell}: the {look} look does not hold the first {look} draws")


def check_key(here, key, gates, code):
    """The looks of one finished key, once its stamp fits and its moments give its decisions."""
    stamp = key_stamp(key, gates, code)
    if json.loads((here / K.STATE).read_text()).get("stamp") != json.loads(json.dumps(stamp)):
        raise ValueError(f"{here}: the study's own state has another stamp")
    files = K.key_files(here)
    own = {cell for cells in K.stems_by_fit(key, SPEC, gates).values() for cell in cells}
    if other := sorted(set(files.looks.cell) - own):
        raise ValueError(f"{here}: {len(other)} cells of another key, e.g. {other[:2]}")
    if files.looks.duplicated(["cell", "look"]).any():
        raise ValueError(f"{here}: a look is there twice")
    last = files.looks[files.looks.decision != seq.OPEN]
    if last.cell.duplicated().any():
        raise ValueError(f"{here}: a cell has two terminal looks")
    if wrong := K.key_differences(key, files, spec=SPEC, gates=gates):
        raise ValueError(f"{here}: the moments do not give the record: {wrong}")
    reconcile_looks(here, key, files, gates)
    return files.looks


def looks_of(folder, table, key, code):
    """The looks of one finished key, its seal checked first."""
    gates, here = K.gates_of(table, SPEC), folder / "keys" / S.key_label(key)
    check_seal(here, key_stamp(key, gates, code))
    return check_key(here, key, gates, code)


def verdicts(folder, table, keys, code):
    """Every look of `keys`, and the terminal look of each cell."""
    frames = [looks_of(folder, table, key, code) for key in keys]
    looks = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=["cell", "look", "decision"])
    return looks[looks.decision != seq.OPEN].set_index("cell"), looks


def read(a):
    """Every entry's verdict. A key that never ran leaves its cells missing; a key that does not check stops the reading."""
    if a.frozen:
        raise ValueError("a verdict needs both pilots, and --frozen leaves the fresh one out")
    if not a.commit:
        raise ValueError("a reading needs --commit, the commit of the brief")
    code = fixed_code(a.output, a.commit)
    table = table_of(a, code)
    if not (space(a) / "gates.csv").exists():
        raise ValueError("the folder holds no gates")
    keys = [k for k in active(table) if (space(a) / "keys" / S.key_label(k)).exists()]
    last, _ = verdicts(space(a), table, keys, code)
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


def same_looks(new, old, held):
    """How the looks of a run differ from the committed ones. `held` are the cells that hold a key open: they must have the same
    looks in both. Another cell can have more looks in the record, where other kinds kept its key open."""
    index = ["cell", "look"]
    new, old = new.set_index(index).sort_index(), old[old.cell.isin(set(new.cell) | set(held))].set_index(index).sort_index()
    if new.index.duplicated().any() or old.index.duplicated().any():
        return ["a look is there twice"]
    out = []
    if gap := sorted(new.index.difference(old.index)):
        out.append(f"{len(gap)} looks are not in the record, e.g. {gap[:2]}")
    if gap := sorted(i for i in old.index.difference(new.index) if i[0] in held):
        out.append(f"{len(gap)} looks of the record were not read, e.g. {gap[:2]}")
    both = new.index.intersection(old.index)
    new, old = new.loc[both], old.loc[both]
    bounds = sorted(c for c in old if c.endswith(("_bound", "_point", "_kurtosis")))
    new = new.reindex(columns=new.columns.union(bounds))  # a bound that no look of these keys has reads as empty
    if missing := [c for c in ("decision", "lost") if c not in new]:
        return [*out, f"columns are missing: {missing}"]
    for c in ("decision", "lost"):
        if n := int((new[c] != old[c]).sum()):
            out.append(f"{c}: {n} looks differ")
    for c in bounds:
        far = ~np.isclose(new[c].astype(float), old[c].astype(float), rtol=1e-8, atol=1e-10, equal_nan=True)
        if far.any():
            out.append(f"{c}: {int(far.sum())} looks differ, e.g. {both[far][0]}")
    return out


def same_flags(new, old):
    """How the flags of two gate tables differ, on the same cells."""
    new, old = (t.set_index(NAMES)[FLAGS].astype(bool).sort_index() for t in (new, old))
    if not new.index.equals(old.index):
        return [f"{len(new.index.symmetric_difference(old.index))} cells are in one table only"]
    return [f"{f}: {n} cells differ" for f in FLAGS if (n := int((new[f] != old[f]).sum()))]


def compare(a):
    """A `--frozen` run on the old library against the committed record: the flags of its pilot, and the looks of its keys."""
    a.frozen = True
    code = fixed_code(a.output, a.commit) if a.commit else json.loads((a.output / "run.json").read_text())
    print("code", code["commit"])
    table = table_of(a, code)
    keys = chosen(a, table)
    _, looks = verdicts(space(a), table, keys, code)
    gates = K.gates_of(table, SPEC)
    held = {c for k in keys for cells in K.holding(K.stems_by_fit(k, SPEC, gates), gates).values() for c in cells}
    wrong = same_looks(looks, pd.read_parquet(RECORD / "property-looks.parquet"), held)
    print(len(keys), "keys,", looks.cell.nunique(), "cells,", len(looks), "looks,", len(held), "cells that hold a key open:", wrong or "the same")
    flags = same_flags(fresh(a.output, code), committed())
    print("pilot flags of", len(committed()), "cells:", flags or "the same")
    if wrong or flags:
        raise SystemExit(1)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("what", choices=("run", "read", "compare"))
    p.add_argument("--output", type=Path, required=True); p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--frozen", action="store_true"); p.add_argument("--pilots-only", action="store_true")
    p.add_argument("--only", help="labels of property keys, for a check")
    p.add_argument("--commit", help="the commit that the brief names, for a reading")
    a = p.parse_args()
    {"run": run, "read": read, "compare": compare}[a.what](a)


if __name__ == "__main__":
    main()

"""check_measure.py FOLDER: does `measure_six.py` refuse a damaged record?

FOLDER holds a `--frozen` run with finished pilots and at least one finished key of `k1_l2_none_end`. Every fault is made in a
copy. Each line gives the fault and what the tool said; `ACCEPTED` is a fault that went through. `--pilots` tries the pilots alone.
    PYTHONPATH=src:. X353_RECORD=... python check_measure.py FOLDER"""
import contextlib, io, json, shutil, sys, tempfile
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0, str(Path(__file__).parent))
import measure_six as m
import pandas as pd

source = Path(sys.argv[1])
code = json.loads((source / "run.json").read_text())
bad = 0


def copy():
    to = Path(tempfile.mkdtemp(prefix="x353-check-")) / "run"
    shutil.copytree(source, to, ignore=shutil.ignore_patterns("*scratch*", "*audit*", "*draws*"))
    return to


def tried(what, damage, use, want=None):
    """Damage a copy, use it and print the refusal. `want` is the reading that a sound record gives."""
    global bad
    to = copy()
    try:
        damage(to)
        with contextlib.redirect_stdout(io.StringIO()):
            got = use(to)
        fine = want is not None and got == want
        bad += not fine
        print(f"{what}: {'as it should be' if fine else 'ACCEPTED'}", flush=True)
    except (ValueError, FileNotFoundError, SystemExit) as error:
        refused = want is None
        bad += not refused
        print(f"{what}: {'refused' if refused else 'REFUSED A SOUND RECORD'} ({str(error).splitlines()[0][:150]})", flush=True)
    finally:
        shutil.rmtree(to.parent)


def edit(path, change):
    read, write = (pd.read_parquet, "to_parquet") if path.suffix == ".parquet" else (pd.read_csv, "to_csv")
    getattr(change(read(path)), write)(path, index=False)


def reseal(here):
    """The seal of the damaged files, to see that the later checks find the fault too."""
    m.seal(here, json.loads((here / m.SEAL).read_text())["stamp"])


# ---------------------------------------------------------------------------------------- pilots
keys = m.pilot_keys()
print(len(m.S.keys(m.SPEC)), "keys,", len(keys), "with a fit")
one = m.S.key_label(keys[3])
other = m.S.key_label(keys[4])
scaled = lambda to: len(m.pilot_cells(to, "pilot", "scaled", keys, code))
tried("a sound pilot", lambda to: None, scaled, scaled(source))
tried("a pilot key is missing", lambda to: shutil.rmtree(to / "pilot" / one), scaled)
tried("no pilot folder", lambda to: shutil.rmtree(to / "pilot"), scaled)


def without(name, sealed):
    def damage(to):
        (to / "pilot" / one / name).unlink()
        if sealed:
            reseal(to / "pilot" / one)
    return damage


def changed(name, change, sealed=True):
    def damage(to):
        edit(to / "pilot" / one / name, change)
        if sealed:
            reseal(to / "pilot" / one)
    return damage


def swapped(to):
    shutil.rmtree(to / "pilot" / one)
    shutil.copytree(to / "pilot" / other, to / "pilot" / one)


def stream(to):
    here = to / "pilot" / one
    seal = json.loads((here / m.SEAL).read_text())
    m.seal(here, {**seal["stamp"], "stream": "property"})


tried("the moments file is gone", without("property-moments.parquet", False), scaled)
tried("the same, sealed again", without("property-moments.parquet", True), scaled)
tried("one cell's moments are gone, sealed again", changed("property-moments.parquet", lambda t: t[t.cell != t.cell.iloc[0]]), scaled)
tried("200 draws in place of 400, sealed again", changed("key.csv", lambda t: t.assign(replicates=200)), scaled)
tried("one fit is gone from the timing, sealed again", changed("key.csv", lambda t: t.iloc[:1]), scaled)
tried("a pilot key holds another key", swapped, scaled)
tried("a pilot key of another stream", stream, scaled)


def unsealed(to):
    """The files of another key, finished and without a seal: the run must draw the key again and not seal them."""
    swapped(to)
    (to / "pilot" / one / m.SEAL).unlink()


class Drawn(Exception):
    pass


def resumed(to):
    def draw(*args, **kw):
        raise Drawn
    whole, m.S.key_rows = m.S.key_rows, draw
    try:
        m._pilot_key(keys[3], "pilot", "scaled", to, code)
    except Drawn:
        return "drawn again"
    finally:
        m.S.key_rows = whole


tried("a finished pilot key without a seal is drawn again", unsealed, resumed, "drawn again")
if "--pilots" in sys.argv:
    sys.exit(bool(bad))

# ------------------------------------------------------------------------------------------ gates
frozen = SimpleNamespace(output=source, frozen=True)
table = m.table_of(frozen, code)
new = m.fresh(source, code)
print("the fresh pilot asks for", int(new.gated.sum()), "gated cells, the record for", int(m.committed().gated.sum()))


def gates_file(change):
    def damage(to):
        edit(to / "frozen" / "gates.csv", change)
    return damage


build = lambda to: m.active(m.table_of(SimpleNamespace(output=to, frozen=True), code)) == m.active(table)
tried("sound gates", lambda to: None, build, True)
tried("a table without the step laws", gates_file(lambda t: t[~t.sizes.isin(m.S.STEP_LAWS)]), build)
tried("a table with fewer licences", gates_file(lambda t: t.assign(licensed=False)), build)
tried("an empty fresh pilot", lambda to: None, lambda to: m.declare(new.iloc[:0]))
tried("a fresh pilot without the step laws of one design", lambda to: None, lambda to: m.declare(new[~((new.sizes == "equal40_step") & (new.clusters == 5))]))
union = SimpleNamespace(output=source, frozen=False)
print("union:", len(m.active(m.declare(new))), "active keys; frozen:", len(m.active(table)))

# ------------------------------------------------------------------------------------------- keys
have = [k for k in m.active(table) if (source / "frozen" / "keys" / m.S.key_label(k) / m.SEAL).exists()]


def swaps(k):
    """The key holds a cell with the blocks 2 and 3, so that two of its later blocks can change places."""
    blocks = m.K.key_files(source / "frozen" / "keys" / m.S.key_label(k)).moments.groupby("cell").block.agg(set)
    return any({2, 3} <= b for b in blocks)


key = next(k for k in have if swaps(k))
second = next(k for k in have if k != key)
label, label2 = m.S.key_label(key), m.S.key_label(second)
at = lambda to: to / "frozen" / "keys" / label
looks = lambda to: len(m.looks_of(to / "frozen", table, key, code))
tried("a sound key", lambda to: None, looks, looks(source))


def file(name, change, sealed=True):
    def damage(to):
        edit(at(to) / name, change)
        if sealed:
            reseal(at(to))
    return damage


def another(to):
    shutil.rmtree(at(to))
    shutil.copytree(at(to).parent / label2, at(to))


def state(to):
    path = at(to) / m.K.STATE
    found = json.loads(path.read_text())
    found["stamp"]["stream"] = "pilot"
    path.write_text(json.dumps(found))
    reseal(at(to))


def reorder(to):
    """Two later blocks of a cell change places and the study decides again, so that only the order of the draws is wrong."""
    gates = m.K.gates_of(table, m.SPEC)
    files = m.K.key_files(at(to))
    blocks = files.moments.groupby("cell").block.agg(set)
    cell = next(c for c, b in blocks.items() if {2, 3} <= b)
    pick = files.moments.cell == cell
    files.moments.loc[pick, "block"] = files.moments.loc[pick, "block"].replace({2: 3, 3: 2})
    again, _ = m.K.replay(key, files.moments, files.lost, spec=m.SPEC, gates=gates)
    files.moments.to_parquet(at(to) / "property-moments.parquet", index=False)
    again.to_csv(at(to) / m.K.LOOKS_FILE, index=False)
    reseal(at(to))
    left = m.K.key_differences(key, m.K.key_files(at(to)), spec=m.SPEC, gates=gates)
    print("the study's own check of the wrong order:", left or "nothing found", file=sys.stderr)


LOOKS, MOMENTS = m.K.LOOKS_FILE, "property-moments.parquet"
flip = lambda t: t.assign(decision=["pass" if d != m.seq.OPEN else d for d in t.decision])
tried("every decision is a pass, sealed again", file(LOOKS, lambda t: flip(t.assign(C2_pass_bound=0.5))), looks)
tried("a terminal look is gone, sealed again", file(LOOKS, lambda t: t.iloc[:-1]), looks)
tried("a terminal look is there twice, sealed again", file(LOOKS, lambda t: pd.concat([t, t.iloc[-1:]])), looks)
tried("moments of fewer draws, sealed again", file(MOMENTS, lambda t: t.iloc[:-1]), looks)
tried("two blocks of a cell in the wrong order, decided again and sealed", reorder, looks)
tried("moments changed, not sealed again", file(MOMENTS, lambda t: t.assign(ps1=t.ps1 * 1.0000001), False), looks)
tried("a key holds another key", another, looks)
tried("a key of the pilot's stream, sealed again", state, looks)

# ---------------------------------------------------------------------------------------- compare
record = pd.read_parquet(m.RECORD / "property-looks.parquet")
_, read = m.verdicts(source / "frozen", table, have, code)
gates = m.K.gates_of(table, m.SPEC)
held = {c for k in have for cells in m.K.holding(m.K.stems_by_fit(k, m.SPEC, gates), gates).values() for c in cells}
two = next(c for c in sorted(held) if (read.cell == c).sum() > 1)
print("the run against the record:", m.same_looks(read, record, held) or "the same")
for what, one_read in {
    "only the first look of a cell": read[~((read.cell == two) & (read["look"] > read.loc[read.cell == two, "look"].min()))],
    "a cell is gone": read[read.cell != two],
    "a bound is missing": read.assign(C2_pass_bound=float("nan")),
}.items():
    found = m.same_looks(one_read, record, held)
    bad += not found
    print(f"{what}: {found or 'ACCEPTED'}")
flags = m.committed()
found = m.same_flags(new.iloc[1:], flags)
bad += not found
print(f"a pilot cell is gone: {found or 'ACCEPTED'}")
print("faults that went through:", bad)
sys.exit(bool(bad))

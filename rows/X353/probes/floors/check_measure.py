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
    except Exception as error:
        bad += 1
        shutil.rmtree(to.parent)
        print(f"{what}: THE FAULT COULD NOT BE MADE ({type(error).__name__}: {error})", flush=True)
        return
    try:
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
    found = json.loads((here / m.SEAL).read_text())
    m.seal(here, found["stamp"], found["draws"])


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
    m.seal(here, {**seal["stamp"], "stream": "property"}, seal["draws"])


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
wrong = m.same_flags(new, m.committed())
bad += bool(wrong)
print("pilot flags of", len(new), "cells against the record:", wrong or "the same")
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


def ranges(change):
    """Change the ranges of the first fit that the run checked."""
    def damage(to):
        found = json.loads((at(to) / m.SEAL).read_text())
        fit = next(iter(found["draws"]))
        found["draws"][fit] = change(found["draws"][fit])
        m.write(at(to) / m.SEAL, found)
    return damage


def nothing_kept(to):
    """Every draw of the key is lost: the study decides again on no moments, at the first look that can fail."""
    here, gates = at(to), m.K.gates_of(table, m.SPEC)
    cells = m.K.holding(m.K.stems_by_fit(key, m.SPEC, gates), gates)
    lost = pd.DataFrame([dict(fit=f, design=key[0], sizes=key[1], clusters=key[2], replicate=i, error="lost", estimand="")
                         for f in cells for i in range(m.seq.FIRST_FAIL_LOOK)])
    again, ran = m.K.replay(key, pd.DataFrame({"block": []}), lost, spec=m.SPEC, gates=gates)
    assert set(ran.values()) == {m.seq.FIRST_FAIL_LOOK} and set(again.groupby("cell").decision.last()) == {"fail"}
    (here / "property-moments.parquet").unlink()
    lost.to_csv(here / "property-lost.csv", index=False)
    again.to_csv(here / LOOKS, index=False)
    edit(here / "key.csv", lambda t: t.assign(replicates=t.fit.map(ran)))
    m.seal(here, json.loads((here / m.SEAL).read_text())["stamp"], {f: [[0, int(n)]] for f, n in ran.items()})


tried("a checked range is gone", ranges(lambda r: r[1:]), looks)
tried("a checked range is there twice", ranges(lambda r: [r[0], *r]), looks)
tried("no range was checked", ranges(lambda r: []), looks)
tried("every draw was lost", nothing_kept, lambda to: set(m.looks_of(to / "frozen", table, key, code).groupby("cell").decision.last()), {"fail"})
tried("a verdict from the committed gates alone", lambda to: None,
      lambda to: m.read(SimpleNamespace(output=to, frozen=True, commit=code["commit"])))
tried("moments changed, not sealed again", file(MOMENTS, lambda t: t.assign(ps1=t.ps1 * 1.0000001), False), looks)
tried("a key holds another key", another, looks)
tried("a key of the pilot's stream, sealed again", state, looks)


# ------------------------------------------------------------------------------------------ draws
FIT = m.SPEC.fits_of(m.S.law.DESIGNS_BY_NAME["k1_l2_none_end"], 6)[0]
CELL = f"{FIT}-k1_l2_none_end-ey_regimen[never]__equal40__j6__t_reference"


def rows(kept, lost=()):
    gone = [dict(fit=FIT, estimand=e, replicate=i) for i, e in lost]
    return lambda to: m.check_draws(pd.DataFrame({"cell": CELL, "replicate": list(kept)}), gone, [FIT], 0, 500) or "sound"


swap = {100: 101, 104: 102, 105: 106}
collision = [swap.get(i, i) for i in range(500)]
assert m.ids_of(500, pd.Series(dtype=int)) == [500, sum(collision), sum(i * i for i in collision)], "the sums must not see it"
tried("sound draws, one lost", lambda to: None, rows([i for i in range(500) if i != 7], [(7, "")]), "sound")
tried("every draw lost", lambda to: None, rows([], [(i, "") for i in range(500)]), "sound")
tried("three draws replaced, with the same sums", lambda to: None, rows(collision))
tried("a draw is neither kept nor lost", lambda to: None, rows(range(499)))
tried("a draw is both kept and lost", lambda to: None, rows(range(500), [(7, "")]))


def mixed(to):
    """A checkpoint of the right key, stream and range over rows of another stream. The run must not read it."""
    here, scratch = at(to), to / "frozen" / "scratch" / label
    shutil.rmtree(here)
    scratch.mkdir(parents=True)
    (scratch / "slice-000000.json").write_text("{}")
    (scratch / "slice-000000.parquet").write_text("other rows")


def drawn(to):
    def draw(*args, **kw):
        raise Drawn(str((to / "frozen" / "scratch" / label / "slice-000000.json").exists()))
    whole, m.S.key_rows = m.S.key_rows, draw
    try:
        m._property_key(key, table, to / "frozen", code)
    except Drawn as found:
        return f"checkpoint read: {found}"
    finally:
        m.S.key_rows = whole


tried("a left checkpoint of a property key is dropped", mixed, drawn, "checkpoint read: False")


def half(to):
    (at(to) / m.SEAL).rename(at(to) / "seal.partial")


tried("a stop while the seal is written", half, drawn, "checkpoint read: False")

# ---------------------------------------------------------------------------------------- compare
record = pd.read_parquet(m.RECORD / "property-looks.parquet")
_, read = m.verdicts(source / "frozen", table, have, code)
gates = m.K.gates_of(table, m.SPEC)
held = {c for k in have for cells in m.K.holding(m.K.stems_by_fit(k, m.SPEC, gates), gates).values() for c in cells}
two = next(c for c in sorted(held) if (read.cell == c).sum() > 1)
wrong = m.same_looks(read, record, held)
bad += bool(wrong)
print(len(have), "keys,", len(read), "looks against the record:", wrong or "the same")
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

"""In-memory probes. Run from tmle with the library and tests on the import path."""

from unittest.mock import patch
from pathlib import Path
from dataclasses import replace
from tests.unit import test_method_evidence as M, test_red_cell_ledger as L
from tests.studies.mediation_incremental import STUDY as s


def invoke(name, *args):
    for suite in vars(M).values():
        if isinstance(suite, type) and hasattr(suite, name):
            return getattr(suite(), name)(s, *args)
    raise KeyError(name)


def trial(label, fn):
    fn()
    try:
        yield
    except AssertionError:
        print(label, "caught")
    else:
        print(label, "missed")


from contextlib import contextmanager

trial = contextmanager(trial)


def edit(label, file, func, transform):
    old = Path.read_text

    def read(path, *a, **kw):
        v = old(path, *a, **kw)
        return transform(v) if path == file else v

    assert transform(old(file, encoding="utf8")) != old(file, encoding="utf8")
    with trial(label, func), patch.object(Path, "read_text", read):
        func()


grid = lambda: invoke(
    "test_every_count_is_derived_from_the_committed_results", "theory properties"
)
table = lambda: invoke(
    "test_the_published_table_is_the_one_its_results_render", "properties"
)
edit(
    "grid count",
    M.GRID,
    grid,
    lambda v: v.replace("258/259 cells pass", "259/259 cells pass"),
)
edit("grid rate", M.GRID, grid, lambda v: v.replace("fails at 0.795", "fails at 0.995"))


def alter(v, source, target):
    return "\n".join(
        line.replace(source, target)
        if "S_ie_x2__alternative" in line and line.startswith("|")
        else line
        for line in v.split("\n")
    )


edit("table rate", s.document_path, table, lambda v: alter(v, "0.7950", "0.9950"))
edit("table verdict", s.document_path, table, lambda v: alter(v, "fail", "pass"))


def swap(v):
    x = "S_ie_x2__alternative"
    y = "S0_ie_x2__alternative"
    return v.replace(x, "TEMP").replace(y, x).replace("TEMP", y)


edit("table cell labels", s.document_path, table, swap)
edit(
    "page prose",
    s.document_path,
    table,
    lambda v: v.replace("rejects in 0.795", "rejects in 0.995"),
)
k = next(iter(L.POWER_EXCEPTIONS))
h = lambda: L.test_the_exception_covers_only_the_accepted_run(k)
with (
    trial("accepted digest", h),
    patch.dict(
        L.ACCEPTED_BY_EXCEPTION,
        {k: replace(L.ACCEPTED_BY_EXCEPTION[k], replicates_sha256="0" * 64)},
    ),
):
    h()
edit(
    "property digest vs exception alone",
    s.artifact("manifest.json"),
    h,
    lambda v: v.replace("7b781fd3", "00000000"),
)

edit(
    "property digest vs manifest check",
    s.artifact("manifest.json"),
    lambda: invoke("test_the_manifest_hashes_every_published_result"),
    lambda v: v.replace("7b781fd3", "00000000"),
)
read = M.property_verdicts.read_property_table
p = read(s)
mask = p.cell == "S_ie_x2__alternative"
other = p.cell == "S0_ie_x2__alternative"
assert mask.sum() == other.sum() == 1
probe = lambda: invoke(
    "test_paper_property_verdicts_are_recomputed_from_the_replication_rows"
)
for name, col, value in [
    ("count", "replicates", 999),
    ("rate", "rejection_rate", 0.895),
    ("verdict", "passed", True),
    ("swap", "cell", "S0_ie_x2__alternative"),
]:
    q = p.copy()
    q.loc[mask, col] = value
    if name == "swap":
        q.loc[other, col] = "S_ie_x2__alternative"
    with (
        trial("properties " + name, probe),
        patch.object(M.property_verdicts, "read_property_table", return_value=q),
    ):
        probe()

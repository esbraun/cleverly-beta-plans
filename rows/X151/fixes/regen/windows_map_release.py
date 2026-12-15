"""X151 F1+F5 regen on Windows: run a row's declared driver at its RUN commit, with the
map-release fix of ``write_spooled_rows`` applied in memory.

At RUN (cleverly-tmle 9029c60e, and its children 48b65a74, ded3efe5) ``write_spooled_rows``
leaves each column file memory-mapped, and Windows refuses to delete it when the scratch folder
closes (``PermissionError`` WinError 32 on ``.columns-*/<k>.arrow``). cleverly-tmle main fixed it
in 9391a58e (#1087, ``_mapped_table``), declared result-neutral. The fix cannot be committed onto
RUN for these runs: the resume key holds the git ``HEAD``, and a new commit would refuse every
checkpointed fit. This file lives outside the code tree, so the tree stays clean and the key is
unchanged. The function below is main's ``write_spooled_rows`` and ``_mapped_table``; it changes
only how the column files are closed, and writes the same bytes.

Run it from the code worktree at RUN, with that worktree's venv, in place of
``python -u -m tests.canonical.<DIR>.regenerate``. The first argument is the driver module; the
rest are the declared arguments unchanged::

    python -u <plans>/rows/X151/fixes/regen/windows_map_release.py \
        tests.canonical.<DIR>.regenerate --output <O> --jobs <J> [--skip-reference]
"""

import os
import runpy
import sys
import tempfile
from pathlib import Path

here = str(Path(__file__).resolve().parent)
sys.path[:] = [entry for entry in sys.path if entry and Path(entry).resolve() != Path(here)]
sys.path.insert(0, os.getcwd())

import pandas as pd  # noqa: E402
import pyarrow as pa  # noqa: E402

from tests.studies.evidence import manifest  # noqa: E402

ORIGINAL = manifest.write_spooled_rows


def _mapped_table(scratch, names):
    columns = []
    for position in range(len(names)):
        with pa.memory_map(str(scratch / f"{position}.arrow")) as source:
            columns.append(pa.ipc.open_file(source).read_all().column(0))
    return pa.Table.from_arrays(columns, names=names)


def write_spooled_rows(spooled, path, dtype=None):
    """``manifest.write_spooled_rows`` as on cleverly-tmle main after 9391a58e."""
    try:
        names = list(pd.read_csv(spooled, nrows=0).columns)
        per_pass = max(1, manifest.SPOOL_PASS_BYTES * len(names) // max(1, spooled.stat().st_size))
        with tempfile.TemporaryDirectory(prefix=".columns-", dir=spooled.parent) as scratch:
            for start in range(0, len(names), per_pass):
                positions = list(range(start, min(start + per_pass, len(names))))
                part = pd.read_csv(
                    spooled, usecols=positions, float_precision="round_trip", dtype=dtype
                )
                table = pa.Table.from_pandas(part, preserve_index=False)
                del part
                for position in positions:
                    column = table.column(position - start)
                    file = Path(scratch) / f"{position}.arrow"
                    schema = pa.schema([pa.field("value", column.type)])
                    with pa.OSFile(str(file), "wb") as sink, pa.ipc.new_file(sink, schema) as out:
                        for chunk in column.chunks:
                            out.write_batch(pa.record_batch([chunk], schema=schema))
                del table
                pa.default_memory_pool().release_unused()
            manifest._write_table(_mapped_table(Path(scratch), names), path)
    finally:
        spooled.unlink(missing_ok=True)


def install():
    """Replace every binding of the original, including ``from manifest import`` copies."""
    manifest.write_spooled_rows = write_spooled_rows
    import tests.canonical.regenerate  # noqa: F401  (binds the name by import)

    for module in list(sys.modules.values()):
        if getattr(module, "write_spooled_rows", None) is ORIGINAL:
            module.write_spooled_rows = write_spooled_rows


if __name__ == "__main__":
    if len(sys.argv) < 2 or not sys.argv[1].startswith("tests.canonical."):
        raise SystemExit("usage: windows_map_release.py tests.canonical.<DIR>.regenerate ARGS...")
    driver = sys.argv[1]
    sys.argv = [driver, *sys.argv[2:]]
    install()
    runpy.run_module(driver, run_name="__main__", alter_sys=True)

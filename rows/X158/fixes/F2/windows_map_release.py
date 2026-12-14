"""X158-F2 local assembly on Windows: the declared regenerate run at cleverly-tmle bdd6024e, with
the map-release fix of ``write_spooled_rows`` applied in memory.

The first local run (2026-12-10) failed at its last step: ``write_spooled_rows`` left the last
column file memory-mapped, and Windows refused to delete it when the scratch directory closed
(``PermissionError`` WinError 32 on ``.columns-*/14.arrow``). The fix releases every map before
the cleanup. It goes on the branch as a later commit (``claude/x158-f2-mapfix``), declared
result-neutral, but it cannot be committed before this run: the run key holds the git ``HEAD``,
and a new commit would refuse the cloud parts' 19,200 checkpoints. This file lives outside the
code tree, so the tree stays clean and the key is the parts' key. It changes only how the
column files are closed; the bytes of every artifact are the same.

Run it from the code worktree, with the code worktree's venv, in place of
``python -m tests.canonical.npcausal_stratified_incremental.regenerate``, passing the same
arguments (``--output DIR --jobs 8``).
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


def write_spooled_rows(spooled, path, dtype=None):
    """``manifest.write_spooled_rows`` with every map released before the cleanup."""
    try:
        names = list(pd.read_csv(spooled, nrows=0).columns)
        per_pass = max(1, manifest.SPOOL_PASS_BYTES * len(names) // max(1, spooled.stat().st_size))
        with tempfile.TemporaryDirectory(prefix=".columns-", dir=spooled.parent) as scratch:
            columns = []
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
            maps = [
                pa.memory_map(str(Path(scratch) / f"{position}.arrow"))
                for position in range(len(names))
            ]
            try:
                for source in maps:
                    columns.append(pa.ipc.open_file(source).read_all().column(0))
                manifest._write_table(pa.Table.from_arrays(columns, names=names), path)
            finally:
                columns.clear()
                for source in maps:
                    source.close()
                del maps
    finally:
        spooled.unlink(missing_ok=True)


manifest.write_spooled_rows = write_spooled_rows
runpy.run_module(
    "tests.canonical.npcausal_stratified_incremental.regenerate", run_name="__main__"
)

"""X31 vector_mtp Python property phase: resumable chunks, then the exact generate_property_rows assembly.

Study queue item 29. Run from a cleverly-tmle checkout at commit 8b0e5b9b (the script checks),
with PYTHONPATH=<checkout>/src and <checkout> (`;` on Windows). Each chunk is deterministic, so
any machine may compute any chunk. ``list`` prints the chunk indices. ``--down-to I`` runs the
chunks from the last one down to chunk I, so a second machine works from the far end.
``check`` runs a budget-2 smoke and compares it with the cloud's digest.

Each fit set of ``vector_mtp_properties.FIT_SETS`` is split into replicate chunks.  A chunk
whose file exists is skipped, so a killed run resumes where it stopped.  ``assemble`` builds
exactly what ``generate_property_rows`` returns (verified bit-identical on a budget-2 run with
``float_precision="round_trip"``), then writes the two committed artefacts.

    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
      python run_properties_chunked.py fit OUT --jobs 4 [--chunk 1200] [--budget B]
    python run_properties_chunked.py assemble OUT [--budget B]

Run from the repository root at the declared commit.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import subprocess
import sys
import time
import warnings
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))

import pandas as pd  # noqa: E402

from cleverly.utils.parallel import map_parallel  # noqa: E402
from tests.parallel import memory_capped_workers  # noqa: E402
from tests.studies import vector_mtp_properties as P  # noqa: E402
from tests.studies.evidence.manifest import write_csv  # noqa: E402
from tests.studies.evidence.properties import REPLICATE_COLUMNS  # noqa: E402
from tests.studies.evidence.property_verdicts import calibration_controls  # noqa: E402

GZ = {"method": "gzip", "mtime": 0}


def chunks(budget: int | None, size: int):
    for family, label, n, replicates in P.FIT_SETS:
        requested = replicates if budget is None else budget
        for start in range(0, requested, size):
            stop = min(start + size, requested)
            yield family, label, n, requested, start, stop


COMMIT = "8b0e5b9b"


def check_commit() -> None:
    head = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True)
    if not head.stdout.strip().startswith(COMMIT):
        sys.exit(f"HEAD is {head.stdout.strip()}, not {COMMIT}: check out the declared commit")


def digest(out: Path) -> str:
    with gzip.open(out / "property-replicates.csv.gz", "rb") as handle:
        body = handle.read()
    return hashlib.sha256(body + (out / "properties.csv").read_bytes()).hexdigest()


def fit(out: Path, jobs: int, size: int, budget: int | None, down_to: int | None = None) -> None:
    parts = out / "parts"
    parts.mkdir(parents=True, exist_ok=True)
    workers = memory_capped_workers(jobs, P.fit_bytes(max(n for _, _, n, _ in P.FIT_SETS)))
    todo = list(enumerate(chunks(budget, size)))
    if down_to is not None:
        todo = [item for item in reversed(todo) if item[0] >= down_to]
    for index, (family, label, n, requested, start, stop) in todo:
        path = parts / f"{family}__{label}__{start:06d}-{stop:06d}.csv.gz"
        if path.exists():
            continue
        began = time.time()
        payloads = [((family, label, r, n, requested),) for r in range(start, stop)]
        rows = map_parallel(P._fit_set_rows, payloads, n_jobs=workers)
        frame = pd.DataFrame([row for result in rows for row in result])
        tmp = path.with_name(path.name + ".tmp")
        write_csv(frame, tmp, compression=GZ)
        tmp.rename(path)
        print(f"[{index}] {path.name}: {stop - start} in {time.time() - began:.0f}s", flush=True)


def assemble(out: Path, budget: int | None, size: int) -> None:
    parts = out / "parts"
    frames = []
    for family, label, _, _, start, stop in chunks(budget, size):
        path = parts / f"{family}__{label}__{start:06d}-{stop:06d}.csv.gz"
        frames.append(pd.read_csv(path, float_precision="round_trip"))
    rows = pd.concat(frames, ignore_index=True)
    rows = pd.concat(
        [
            rows,
            calibration_controls(
                rows,
                P.STUDY,
                labels=tuple(P.CELLS),
                efficiency_bounds=P.EFFICIENCY_SD,
                calibration_n=P.CALIBRATION_N,
                shrunken_se_factor=P.SHRUNKEN_SE_FACTOR,
                critical=P.CRITICAL,
            ),
        ],
        ignore_index=True,
    )
    rows = rows.loc[:, list(REPLICATE_COLUMNS)].sort_values(
        ["property", "cell", "replicate"], ignore_index=True
    )
    write_csv(rows, out / "property-replicates.csv.gz", compression=GZ)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        summary = P.summarize_properties(rows)
    write_csv(summary, out / "properties.csv")
    print(summary[["property", "cell", "passed"]].to_string())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("fit", "assemble", "list", "check"))
    parser.add_argument("out", type=Path)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--chunk", type=int, default=1200)
    parser.add_argument("--budget", type=int, default=None, help="smoke only")
    parser.add_argument("--down-to", type=int, default=None)
    arguments = parser.parse_args()
    warnings.simplefilter("ignore")
    check_commit()
    if arguments.command == "list":
        for index, item in enumerate(chunks(arguments.budget, arguments.chunk)):
            print(index, *item)
    elif arguments.command == "check":
        fit(arguments.out, arguments.jobs, arguments.chunk, 2)
        assemble(arguments.out, 2, arguments.chunk)
        print("digest", digest(arguments.out))
    elif arguments.command == "fit":
        fit(arguments.out, arguments.jobs, arguments.chunk, arguments.budget, arguments.down_to)
    else:
        assemble(arguments.out, arguments.budget, arguments.chunk)

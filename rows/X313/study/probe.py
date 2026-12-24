"""Paired probe of plan 5.3: a registered study's own first replicates under one build of the library.

usage: PYTHONPATH=<src of the build>:<checkout> python probe.py SLUG OUTDIR [N] [JOBS]
Run it once with the src of b19edeba and once with the row's branch, then compare.py. The seeds are the study's own, so the two
runs and the committed rows share their samples. PRIMARY_ONLY=1 leaves the property rows out.
"""
import os, sys, inspect, importlib, time
for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"
import warnings; warnings.simplefilter("ignore")
from pathlib import Path
import pandas as pd
import cleverly
from tests.studies.evidence.registry import registered

slug, out = sys.argv[1], Path(sys.argv[2]); size = int((sys.argv[3:] or [200])[0]); jobs = int((sys.argv[4:] or [4])[0])
record = {r.slug: r for r in registered()}[slug]
out.mkdir(parents=True, exist_ok=True)
print(slug, cleverly.__file__, flush=True)
begun = time.time()
runner = importlib.import_module(record.runner_module)
if hasattr(runner, "draw_and_fit"):
    got = runner.draw_and_fit(replicates=min(size, record.replicates), n=record.n, n_jobs=jobs)
    rows = got if isinstance(got, pd.DataFrame) else getattr(got, "rows", got[0] if isinstance(got, tuple) else None)
    rows.to_parquet(out / f"{slug}-primary.parquet"); print("primary", len(rows), round(time.time() - begun), flush=True)
if record.properties_module and "PRIMARY_ONLY" not in os.environ:
    module = importlib.import_module(record.properties_module)
    if "budget" in inspect.signature(module.generate_property_rows).parameters:
        rows = module.generate_property_rows(n_jobs=jobs, budget=size)
        rows.to_parquet(out / f"{slug}-properties.parquet"); print("properties", len(rows), round(time.time() - begun), flush=True)
    else:
        print("properties: no budget argument")

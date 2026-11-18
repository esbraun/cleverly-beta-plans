"""The cells H17 reaches: each registered hazard multi-node fit label at its study n and the "base" fit at the root-n ladder sizes, with the
guard's (n, T, U, J, p), its predicted traced peak, and that peak per worker at the declared jobs.
Run from the code worktree root: PYTHONPATH=<wt>/src:<wt> python h17cells.py"""
import json, sys, warnings
warnings.simplefilter("ignore")
from cleverly.longitudinal import hazard
seen = []
original = hazard.path_peak
def recording(n, n_times, n_paths, n_causes, n_columns):
    value = original(n, n_times, n_paths, n_causes, n_columns)
    seen.append(dict(n=n, T=n_times, U=n_paths, J=n_causes, p=n_columns, bytes=value)); return value
hazard.path_peak = recording
from tests.studies import canonical_hazard_multinode as study
from tests.parallel import STUDY_JOBS
# Every fit label at the primary n, then the root-n ladder's other sizes (RATE_SIZES): the
# "base" fit on the "base" law (hazard_multinode_properties.py, root_n_and_efficiency).
CELLS = [(label, study.PRIMARY_N) for label in study.FITS]
CELLS += [("base", size) for size in study.RATE_SIZES if size != study.PRIMARY_N]
for label, size in CELLS:
    seen.clear()
    frame, _ = study.draw_scenario(study.FITS[label][0] if label in ("onestep",) else label, size, 0)
    try:
        study.fit(label, frame)
        status = "ok"
    except Exception as error:
        status = f"{type(error).__name__}: {str(error)[:120]}"
    row = dict(label=label, study_n=size, status=status, calls=len(seen), **(max(seen, key=lambda r: r["bytes"]) if seen else {}))
    if seen:
        row["mib"] = round(row["bytes"] / 2**20, 2); row["limit_mib"] = round(hazard.PATH_PEAK_LIMIT / 2**20)
        row["jobs"] = STUDY_JOBS; row["per_worker_mib_at_jobs"] = row["mib"]
    print(json.dumps(row))

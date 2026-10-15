"""Design pilot: calibration and K1 fit sets on an independent design stream, saved in chunks."""
import sys, time, warnings
from pathlib import Path
import pandas as pd
from joblib import Parallel, delayed
from tests.studies import sequential_baselines_properties as p
from tests.studies.evidence.seeds import stream_seed

OUT = Path("/tmp/claude-0/-home-claude/44609520-f6c1-558c-92f0-35550266fee3/scratchpad/pilot")
CHUNK = 50

def one(fit_set, r):
    warnings.simplefilter("ignore")
    law, n, _ = p.FIT_SETS[fit_set]
    t = time.process_time()
    frame = p.draw(law, n, stream_seed(p.STUDY, "design_pilot", fit_set, r))
    rows = p.fit_set_rows(fit_set, r, frame)
    cost = time.process_time() - t
    for row in rows:
        row["cpu_seconds"] = cost
    return rows

if __name__ == "__main__":
    total = int(sys.argv[1]); sets = sys.argv[2].split(","); jobs = int(sys.argv[3])
    for fit_set in sets:
        for start in range(0, total, CHUNK):
            path = OUT / f"{fit_set}_{start:05d}.csv"
            if path.exists():
                continue
            t = time.perf_counter()
            res = Parallel(n_jobs=jobs)(delayed(one)(fit_set, r) for r in range(start, start + CHUNK))
            frame = pd.DataFrame([row for rows in res for row in rows])
            tmp = path.with_suffix(".tmp")
            frame.to_csv(tmp, index=False, float_format="%.17g"); tmp.rename(path)
            print(fit_set, start, round(time.perf_counter() - t, 1), flush=True)

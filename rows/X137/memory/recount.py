"""recount.py REC CODE: read each cell's counts again with CODE's guard, before any fit, and put them in the records.

For a guard change that adds or corrects a count: the peaks do not depend on the counts."""
import dataclasses, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
REC, CODE = Path(sys.argv[1]), sys.argv[2]; sys.path[:0] = [CODE + "/src", CODE]
from tests.diagnostics.x137_baseline_memory.cases import CELLS, estimator, frame
from cleverly.longitudinal import _baseline_memory as guard
def one(name):
    seen = []; check = guard.check_baseline
    guard.check_baseline = lambda budget, counts: (seen.append(counts), check(budget, counts))[1]
    data, keywords = frame(CELLS[name]); model = estimator(CELLS[name]); model.max_memory_bytes = 10**15
    try: model._planned_fits(data, **keywords)
    finally: guard.check_baseline = check
    counts = json.loads(json.dumps(dataclasses.asdict(seen[0]))); moved = []
    for path in REC.rglob(f"{name}.json"):
        row = json.loads(path.read_text()); moved = sorted(k for k in counts if row["counts"].get(k) != counts[k])
        row["counts"] = counts; path.write_text(json.dumps(row) + "\n")
    return name, moved
if __name__ == "__main__":
    with ProcessPoolExecutor(2) as pool:
        for name, moved in pool.map(one, CELLS):
            if moved: print(name, moved, flush=True)

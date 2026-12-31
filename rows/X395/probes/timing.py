"""Time the first key of each registered group for scheduling. Use the refit ledger for actuals."""

import importlib, time
from refit import studies, home, tasks, found
from itertools import groupby

with (home / "timing.txt").open("w", newline="") as f:
    for i, s in enumerate(studies.values()):
        m = importlib.import_module(s.runner_module)
        p = importlib.import_module(s.properties_module) if s.properties_module else None
        try:
            for g, group in groupby(tasks(i, s, m, p), key=lambda task: task[0]):
                _, _, fn = next(group)
                found.clear()
                start = time.process_time()
                result = fn()
                elapsed = time.process_time() - start
                count = 1 + sum(1 for _ in group)
                print(
                    i,
                    g,
                    count,
                    len(found),
                    round(elapsed, 3),
                    round(count * elapsed / 3600, 3),
                    flush=True,
                    file=f,
                )
        except Exception as e:
            print(i, type(e).__name__, str(e)[:120], flush=True, file=f)

"""Measure one declared worker. Pass 0 or 1 for disjoint halves."""

import csv
import gc
import importlib
import inspect
import sys
import time
import warnings
from pathlib import Path

from tests.studies.evidence import replication as rep

here = Path(__file__).parent
part = int(sys.argv[1])
out = here / f"part{part}.csv"
if not out.exists():
    out.write_text("slug,module,cell,cpu,wall,result\n", newline="")
done = {
    x["slug"]
    for file in (here / "cost.csv", here / "special.csv", out)
    for x in csv.DictReader(file.open())
    if x["result"] in ("ok", "empty")
}


class Done(BaseException):
    pass


def one(keys, fit_one, **kw):
    global cell
    k = keys[0]
    if slug in ("learner-assessment-point", "learner-assessment-dose"):
        k = next(t for t in keys if t[0] == m.STATUS_FAMILY)
    if slug in ("learner-assessment-families", "learner-assessment-longitudinal"):
        k = next(t for t in keys if t[0] == "direct")
    cell = kw["cell_of"](k)
    draw = kw.get("draw")
    result = fit_one(k, draw(k) if draw else None)
    if kw.get("validate"):
        error = kw["validate"](result)
        if error:
            raise ValueError(error)
    assert result is not None
    raise Done


rep.fit_replicates = one
warnings.simplefilter("ignore")
for row in list(csv.DictReader((here / "registry.csv").open()))[part::2]:
    slug = row["slug"]
    if slug in done:
        continue
    gc.collect()
    print(slug, flush=True)
    cell = ""
    start, wall = time.process_time(), time.perf_counter()
    try:
        m = importlib.import_module("tests.studies." + row["module"])
        fn = m.generate_property_rows
        names = inspect.signature(fn).parameters
        kw = {k: 1 for k in ("budget", "replicates", "cap") if k in names}
        if "budget" in kw:
            kw.pop("replicates", None)
        fn(n_jobs=1, **kw)
        status = "no hook"
    except Done:
        status = "ok"
    except Exception as e:  # noqa: BLE001 - record the failure class
        status = type(e).__name__
        print(status, str(e)[:150], flush=True)
    with out.open("a", newline="") as file:
        csv.writer(file, lineterminator="\n").writerow(
            [
                slug,
                row["module"],
                cell,
                round(time.process_time() - start, 4),
                round(time.perf_counter() - wall, 4),
                status,
            ]
        )

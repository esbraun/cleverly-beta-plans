"""X142 I-b: the guard's FitCounts of every resident (rss) record, which rss_gap.py does not write.

For each ``out/*.json`` with ``mode: "rss"``, rebuild its case at its n and jobs with the grid's own
builder (``cases_ext.py``) and call the fit until the guard computes its counts, then stop it
(a spy on ``fit_counts`` raises right after the first call).  Usage: rss_counts.py OUT.jsonl
"""
import dataclasses, glob, json, os, sys, warnings
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import cases_ext  # noqa: E402,F401
from cases import DEFAULTS, build  # noqa: E402
from cleverly.longitudinal import _memory_guard as G  # noqa: E402


class Stop(Exception):
    pass


seen = []
real = G.fit_counts


def spy(*args, **kwargs):
    seen.append(real(*args, **kwargs))
    raise Stop


G.fit_counts = spy
with open(sys.argv[1], "w") as fh:
    for path in sorted(glob.glob(os.path.join(HERE, "out", "*.json"))):
        r = json.load(open(path))
        if r.get("mode") != "rss":
            continue
        case = {**DEFAULTS, **{k: v for k, v in r["case"].items() if k != "family"}, "n_jobs": r["jobs"]}
        seen.clear()
        _, call = build(case, r["n"])
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                call()
        except Stop:
            pass
        assert len(seen) == 1, r["id"]
        fh.write(json.dumps(dict(id=r["id"], counts=dataclasses.asdict(seen[0]))) + "\n")
        print(r["id"], seen[0].family, seen[0].jobs, flush=True)

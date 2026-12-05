"""Seventh probe (after study review B): the declared study's own key records on a probe stream (development only)."""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
sys.path.insert(0, ".")
from tests.studies import inverse_weight_calibration_longitudinal as S
STREAM = "x132-p0b5-probe"
def one(task):
    name, i, n = task
    g = S.GROUPS[name] if n is None else replace(S.GROUPS[name], n=n)
    rec = S.key_record(g, i, STREAM)
    return name, {k: v for k, v in rec.items() if isinstance(v, (int, float)) and v == v}
if __name__ == "__main__":
    jobs = []
    for a in sys.argv[2:]:
        name, count = a.split("="); start = 0
        if ":" in name:
            name, start = name.split(":"); start = int(start)
        n = None
        if "@" in name:
            name, n = name.split("@"); n = int(n)
        jobs += [(name, i, n) for i in range(start, start + int(count))]
    out = {}
    with ProcessPoolExecutor(int(__import__("os").cpu_count())) as ex:
        for k, (name, rec) in enumerate(ex.map(one, jobs, chunksize=2)):
            out.setdefault(name, []).append(rec)
            if k % 100 == 0:
                json.dump(out, open(sys.argv[1], "w"))
    json.dump(out, open(sys.argv[1], "w"))

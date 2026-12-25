"""Decide the cells that `bias_replay.py` leaves open under the correct variance (S-l3 only).

    PYTHONPATH=src:. python bias_open.py GATES CELL...

Each named cell's configuration is fitted again from replicate 0 on the property stream, past the look
where the run stopped it, and read at each look with `refit_sample.judge` and, for the bias, the half-width
times sqrt(v) with the cell's own v. A diagnostic beside the record: the verdicts of the run stand.
"""

import math
import sys
from concurrent.futures import ProcessPoolExecutor

import pandas as pd
import refit_sample as r


def one(task):
    gates_path, cell = task
    from tests.studies import few_cluster_longitudinal_designs as designs
    from tests.studies import few_cluster_longitudinal_looks as looks

    spec = r.specs()["s-l3"]
    gates = looks.gates_of(pd.read_csv(gates_path), spec)
    body, sizes, j = cell.rsplit("__", 2)
    fit, name, _ = body.split("-", 2)
    key = (name, sizes, int(j[1:]))
    out, kept, gone, first = [], [], [], 0
    for look in r.LOOKS:
        rows = designs.key_rows(key, stream=looks.stream_of(key), first=first, replicates=look,
                                fits=(fit,), requested=look, spec=spec,
                                exclude=looks.excluded(key, spec, gates))
        gone += rows.attrs["lost"]
        rows.attrs, first = {}, look
        s = r.slim(rows)
        kept.append(s[s["stem"] == cell])
        d = pd.concat(kept)
        lost = look - len(d)
        said, stats = r.judge(d, look, lost, gates(cell).licensed, gates(cell).heavy)
        e = (d["estimate"] - d["truth"]).to_numpy(float)
        u = (e - e.mean()) / e.std()
        base, tilt = 1 + 0.0625 * ((u**4).mean() - 1) / 4, 0.25 * (u**3).mean()
        z = (2.584 if look == 8000 else 3.89) / math.sqrt(len(e))
        b = e.mean() / e.std(ddof=1)
        clear = b - z * math.sqrt(base + tilt) >= -0.25 and b + z * math.sqrt(base - tilt) <= 0.25
        said = "open" if said == "pass" and not clear else said
        out.append((cell, look, lost, round(b, 4), said))
        if said != "open":
            break
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        for found in pool.map(one, [(sys.argv[1], c) for c in sys.argv[2:]]):
            for row in found:
                print(*row, flush=True)

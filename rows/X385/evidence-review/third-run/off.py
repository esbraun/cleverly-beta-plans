"""The flagged draws of a screen with the rule off. Use: off.py SCREEN.sqlite SLUG"""

import json
import sqlite3
import sys
import warnings

warnings.filterwarnings("ignore")
import inject
import streams
import worker

inject.observe(False)
want = {}
for i, d in sqlite3.connect(sys.argv[1]).execute("select id,data from draws"):
    d = json.loads(d)
    if d["flag"]:
        want[(d["primary"], d["index"], json.dumps(json.loads(i)[3]))] = d
for i, phase, key, seed, loop, rows in streams.binding(sys.argv[2], 0, 400):
    w = want.get(
        (
            phase,
            i,
            json.dumps(
                [list(x) for x in sorted({(r["family"], r["cell"]) for r in rows})]
            ),
        )
    )
    if not w:
        continue
    with worker.seeds() as seen:
        x = loop["draw"](key) if loop["draw"] else None
        same = seen[:] == w["on"]["sample_seeds"]
        try:
            loop["fit_one"](key, x)
            out = "shown"
        except Exception as e:
            import withheld

            f = withheld.held(e)
            out = f"hidden too: {f.inference}" if f else repr(e)
    print(i, rows[0]["cell"], "same seeds", same, out, flush=True)

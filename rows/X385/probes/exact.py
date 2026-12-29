"""The rule of section 2.2a on every draw of the two-node dynamic-rule studies.

usage: exact.py ARTIFACT_KEY SHARD SHARDS   (cwd: a cleverly-tmle checkout on PYTHONPATH)

Every registered draw of the study is made. A draw is fitted when, among the units with A1 = 1
and A2 = 1{L2 > 0} that are at risk and observed at node 2, one level of A2 has one outcome value.
"""

import collections
import sys
from importlib import import_module
from pathlib import Path

ARGS = sys.argv[1:]
sys.argv = ["exact"]
exec((Path(__file__).parent / "expected.py").read_text().split("table = {")[0])
E._judge_unseen_means = old
SEEN = {}


def record(data, estimates, contributors, support_of, scaler):
    done = old(data, estimates, contributors, support_of, scaler)
    SEEN.update(L.decide(data, done, contributors, scaler, REACH))
    return done


E._judge_unseen_means = record
name, shard, shards = ARGS[0], int(ARGS[1]), int(ARGS[2])
REACH = "sdr" not in name
r = {x.artifacts.name: x for x in registered()}[name]
run = r.runner()
props = import_module(r.properties_module)
for call in (
    lambda: run.draw_and_fit(replicates=r.replicates, n=r.n, n_jobs=1),
    lambda: props.generate_property_rows(n_jobs=1),
):
    patch()
    try:
        call()
    except (Stop, KeyError):
        pass


def flagged(f):
    x = {c: f[c].to_numpy(float) for c in f}
    on = (x["A1"] == 1) & (x["C2"] == 1) & (x["A2"] == (x["L2"] > 0))
    for c in ("Y2", "Y", "D2", "R2"):
        for a in (0, 1):
            y = x[c][on & (x["A2"] == a)] if c in x else np.empty(0)
            y = y[np.isfinite(y)]
            if y.size and np.ptp(y) == 0:
                return y.size
    return 0


count = collections.defaultdict(collections.Counter)
top = collections.defaultdict(lambda: [0.0, 0.0, 1.0, 10**9])
for label, keys, fit_one, draw in GOT:
    for i, key in enumerate(keys):
        if i % shards != shard:
            continue
        f = draw(key)
        g = f[0] if isinstance(f, tuple) else f
        tag = group(key)
        if not {"A2", "C2", "L2"} <= set(g):
            continue
        count[tag]["draws"] += 1
        m = flagged(g)
        if not m:
            continue
        count[tag]["flagged"] += 1
        SEEN.clear()
        fit_one(key, f)
        for est, row in SEEN.items():
            if "vs" not in est:
                count[tag][row[0] + " mean"] += 1
            else:
                count[tag][row[0] + " contrast"] += 1
            t = top[tag]
            top[tag] = [max(t[0], row[1]), max(t[1], row[2]), max(t[2], row[3]), min(t[3], m)]
for tag, c in count.items():
    if c["flagged"]:
        print(json.dumps([name, tag, dict(c), [round(v, 3) for v in top[tag]]]))
print(json.dumps([name, "END", sum(c["draws"] for c in count.values())]))

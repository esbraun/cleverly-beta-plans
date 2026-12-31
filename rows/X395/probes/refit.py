"""One worker per disjoint list of study indices. Checkpoint at each batch."""

import sys, time, warnings, json

warnings.filterwarnings("ignore")
import importlib
from inventory2 import studies, home
from cleverly.inference.influence import ParameterEstimate as PE

from threadpoolctl import threadpool_limits

threadpool_limits(1)
original = PE._interval_limits


def tap(e, *args, **kwargs):
    out = original(e, *args, **kwargs)
    if e.scale == "ratio" and "rr" in e.name.lower():
        found[id(e)] = e
    return out


PE._interval_limits = tap


def tasks(i, s, m, p):
    for sc, v in s.scenarios.items():
        if not any("rr" in k for k in v) or (i == 24 and sc != "E3"):
            continue
        if i == 8 and sc != m.SCENARIOS[0]:
            continue
        for r in range(s.replicates):
            key = sc, r, s.sizes(s.n)[sc]
            if i == 8:
                key = tuple(m.SCENARIOS.values()), r, s.n
            if i in (1, 2, 3, 5):
                yield sc, r, lambda: m.cleverly_rows(*m.draw_scenario(sc, key[2], r), sc, r)
            elif i in (16, 28, 29):
                base = m.gated if i == 29 else m
                yield sc, r, lambda: base._primary(s, key, base._sample(s, key))
            else:
                yield sc, r, lambda: m._replicate(key, m._draw(key))
    if i in (16, 28):
        for k in p._payloads(s, p.REPLICATES if i == 16 else p.CALIBRATION_REPLICATES):
            label, r, n = k[0][1:4]
            if i == 16 and p._group(label) != "ladder":
                continue
            yield "property/" + label, r, lambda: p._replication(k, p._draw(k))
    if i == 24:
        for r in range(p.PROPERTY_REPLICATES):
            yield "property/E3", r, lambda: p._replicate("E3", r, p._draw("E3", r))
    if i == 7:
        for k in p._payloads():
            if any("rr" in x for x in p._cells_of(k)):
                yield "property/" + k[0][1], k[0][2], lambda: p._fit_replication(k, p._draw(k))
    if i in (13, 15):
        for k in p.payloads(None):
            if any("rr__" in x for x in p.cells_of(k)):
                yield (
                    "property/" + p.cell_of(k),
                    p.replicate_of(k),
                    lambda: p.fit_drawn(k, p._draw(k)),
                )
    if i == 23:
        for c in p.CONFIGURATIONS:
            for r in range(c.replicates):
                k = c.name, r, c.replicates
                if any("rr__" in x for x in p._cells_of(k)):
                    yield "property/" + c.name, r, lambda: p._replication(k, p._draw(k))
    if i == 11:
        for k in p.payloads():
            if any("rr_" in x or "__rr__" in x for x in p.cells_of(k)):
                yield p.group_of(k), k[0][2], lambda: p.fit_payload(k, p.draw_payload(k))


def run(i):
    shard = i
    i = abs(i)
    s = list(studies.values())[i]
    m = importlib.import_module(s.runner_module)
    p = importlib.import_module(s.properties_module) if s.properties_module else None
    path = home / f"refit{shard}.jsonl"
    done = sum(json.loads(x)["n"] for x in path.read_text().splitlines()) if path.exists() else 0
    print(i, s.slug, done, flush=True)
    group = None

    def save():
        if not batch:
            return
        rec = dict(
            group=group,
            n=len(batch),
            first=batch[0],
            last=batch[-1],
            reads=count,
            eligible=eligible,
            maximum=round(top, 8),
            on=on,
            cpu=round(time.process_time() - start, 4),
        )
        with path.open("a", newline="") as f:
            print(json.dumps(rec), file=f)
        if batch[0] == 0 or on or batch[-1] % 1000 == 999:
            print(rec, flush=True)

    batch = []
    keys = tasks(i, s, m, p)
    if i == 11:
        keys = (key for key in keys if key[0].startswith("corrected_mar_inference/") == (shard < 0))
    for j, (g, r, fn) in enumerate(keys):
        if j < done:
            continue
        if group != g or len(batch) >= 25 or batch == [0]:
            save()
            group = g
            batch = []
            start = time.process_time()
            count = eligible = on = top = 0
        if (
            not batch
            and sum(
                json.loads(line)["cpu"]
                for file in home.glob("refit*.jsonl")
                for line in file.read_text().splitlines()
                if line.endswith("}")
            )
            > 70500
        ):
            sys.exit("audit budget reserve")
        found.clear()
        out = fn()
        if not found and not batch:
            print("no reads", g, str(out)[:180], flush=True)
        for e in found.values():
            count += 1
            if (
                e.supplies_inference
                and e.n_clusters == e.n
                and e.reference_df is None
                and not e.curve_t_reference
                and e.replicate is None
                and e.acceleration is not None
                and e.plugin_std_error > 0
            ):
                eligible += 1
                a = 2 * abs(e.acceleration) / e.plugin_std_error
                top = max(top, a)
                if a > 1:
                    on += 1
                    print("switch", g, r, e.name, e.support.label, e.psi, a, flush=True)
        batch.append(r)
    save()


found = {}
if __name__ == "__main__":
    for i in sys.argv[1:]:
        run(int(i))

"""Flags of draws 400 to 599 of the one open stream, with the rule off. usage: more.py OUT"""
import json, sys
from itertools import islice
from multiprocessing import Pool

SLUG, CELL = "learned-rule-ep", ("interval_calibration", "misspecified_limit__declared")


def part(w):
    import extend, worker
    extend.observe_only()
    out = []
    for token, i, key, seed, loop in islice(extend.registered(SLUG, {(False, *CELL): "s"}), 200):
        if i % 4 == w:
            d = dict(index=i, key=worker.stable(key), seed=seed, **extend.fit(SLUG, key, loop))
            out.append(json.loads(json.dumps(d, default=worker.convert)))
            with open(f"{sys.argv[1]}.{w}", "a") as f:
                f.write(json.dumps(out[-1]) + "\n")
    return out


if __name__ == "__main__":
    with Pool(4) as p:
        rows = sorted((d for x in p.map(part, range(4), chunksize=1) for d in x), key=lambda d: d["index"])
    assert [d["index"] for d in rows] == list(range(400, 600))
    with open(sys.argv[1], "w") as f:
        f.writelines(json.dumps(d) + "\n" for d in rows)
    print(len(rows), "flags", sum(d["flag"] for d in rows), "failures", sum("failure" in d for d in rows))

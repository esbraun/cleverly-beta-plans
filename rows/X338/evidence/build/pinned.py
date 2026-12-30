"""Check the old availability reader, including every term and both sides of each pair."""

import os

for var in ("OMP", "MKL", "OPENBLAS", "NUMEXPR", "BLIS"):
    os.environ[var + "_NUM_THREADS"] = "1"
import argparse
import json
from pathlib import Path
import warnings
import numpy as np
import cleverly
import tests.studies

root = Path.cwd()
assert Path(cleverly.__file__).resolve().is_relative_to(root / "src")
p = argparse.ArgumentParser()
p.add_argument("folder", type=Path)
p.add_argument("--law-root", type=Path)
p.add_argument("--stop", type=int, default=20)
args = p.parse_args()
if args.law_root:
    tests.studies.__path__.append(str(args.law_root.resolve() / "tests/studies"))
from tests.studies import _msm_cumulative_bound_law as law, msm_cumulative_bound as study

warnings.simplefilter("ignore")


def base(key, i):
    a, b, c = law.seeds(key, 0, i)
    d = law.draw(key, np.random.default_rng(a))
    out = {}
    for side, bound in [("reference", 1e-6), ("bounded", law.BOUNDS[key])]:
        f = law.fit(key, d, bound, int(b.generate_state(1)[0]), int(c.generate_state(1)[0]))

        def read(f):
            return {
                n: [
                    e.inference,
                    e.supplies_inference,
                    float(e.psi).hex(),
                    float(e.plugin_std_error).hex(),
                    e.support.label,
                    [float(x).hex() for x in e.plugin_interval],
                ]
                for n, e in f.estimates.items()
            }

        vals = read(f)
        for j, node in enumerate(getattr(f, "node_fits", ())):
            vals.update({f"node{j + 1}:" + n: r for n, r in read(node).items()})
        out[side] = vals
    return out


args.folder.mkdir(exist_ok=True, parents=True)
for key in law.STREAMS:
    n = 0
    failures = []
    for i in range(args.stop):
        path = args.folder / f"{key}-{i}.json"
        if args.law_root:
            if not path.exists():
                tmp = path.with_suffix(".partial")
                tmp.write_text(json.dumps(base(key, i)), encoding="utf8")
                tmp.replace(path)
            before = json.loads(path.read_text())
        else:
            import time

            for second in range(1800):
                if path.exists() and path.stat().st_size:
                    break
                time.sleep(1)
            before = json.loads(path.read_text())
            stamp = args.folder / f"{key}-{i}.changed"
            now = json.loads(stamp.read_text()) if stamp.exists() else study.pair(key, i)
            if not stamp.exists():
                stamp.write_text(
                    json.dumps(
                        {side: {"values": now[side]["values"]} for side in before},
                        default=lambda v: v.item(),
                    ),
                    encoding="utf8",
                )
            for side, old in before.items():
                rows = now[side]["values"]
                assert rows.keys() == old.keys()
                for name, ref in old.items():
                    r = rows[name]
                    present = [
                        r["before"],
                        r["eligible"],
                        float(r["psi"]).hex(),
                        float(r["se"]).hex(),
                        r["before_label"],
                        [float(x).hex() for x in r["before_limits"]],
                    ]
                    if (
                        ref != present
                        or (r["R"] >= 0.95 or r["H"] < 0.65)
                        and (ref[4] != r["label"] or ref[0] != r["status"])
                    ):
                        failures.append((i, side, name, ref, present))
        n += sum(len(v) for v in before.values())
    print(key, args.stop, n, len(failures), failures[:2], flush=True)
    if failures:
        raise AssertionError(key)

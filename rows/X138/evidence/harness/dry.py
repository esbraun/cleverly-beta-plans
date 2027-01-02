"""From workspace root with probes and library on PYTHONPATH. Isolated synthetic clock."""

import contextlib
import io
import json
import os
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import p02d_calibrate as h
import p03d_fit as f

orig = h.seed_of
h.seed_of = lambda name, *args: orig("dry-x138-isolated-" + name, *args)
h.proc_busy_s = lambda *a: None
h.hardware = lambda: {"nproc": 4, "cpu_model": "dry"}
for var in h.THREAD_VARS:
    os.environ.pop(var, None)
temp = tempfile.TemporaryDirectory(dir=".")
out = Path(temp.name).resolve()
args = SimpleNamespace(
    out=str(out),
    records=str(out),
    designs=str(out),
    dry=False,
    smoke=False,
    tmle="tmle/src",
    queue=None,
    laptop=None,
)
l, b, t, p, eng = h.inventory()
for name, n in eng.items():
    np.savez(
        out / (name + ".npz"),
        x=np.zeros((n, 4)),
        y=np.arange(n) % 2,
        name=name,
        task="regression" if name == "ate_outcome" else "classification",
    )
real = h.make_design


def fake(d, *args):
    if d["gen"] != "mixed":
        return real(d, *args)
    return h._synthetic(
        d["rows"], d["shape"], 96, np.random.default_rng(d["seed"])
    ), None


h.make_design = fake
h.cmd_queue(args)
q = json.loads((out / "queue.json").read_text())


class Crash(Exception):
    pass


class Sim(h.Run):
    def clock(self):
        return self.clock0

    def new_worker(self):
        self.worker = SimpleNamespace(pid=os.getpid())
        self.worker_seq += 1

    def kill_worker(self):
        self.worker = None

    def call(self, cmd, it):
        if cmd == "sentinel":
            self.clock0 += 14
            return [(1.0, 1.0)] * 3
        if self.session == 0 and self.fits_this_session == 30:
            raise Crash
        d = it["design"]
        n = d["rows"]
        shape = d.get("shape", [4, 0, 0, 0])
        pi = d.get("prev") or 0.5
        self.clock0 += 0.1 if it.get("filler") else 15
        model = f.MemberCost(
            f.Forest(
                0.05,
                1e-5,
                0.72,
                (1e-6, 2e-6, 4e-6, 6e-6),
                "log",
                (0.45, 0.75, 1.0, 1.25),
                0.35,
            ),
            0.32,
        )
        if it["member"] == "lasso" and it["task"] == "regression":
            model = f.MemberCost(
                f.LassoLinear(0.01, 1e-6, 1e-8, 1e-10, 1e-7, 1e-6, 1.25)
            )
        v = (
            model.one(n, shape, pi)
            if it["member"] != "lasso" or 0.8 * n > sum(shape)
            else 1.0
        )
        v *= 1.0001 ** (d["seed"] % 11 if "seed" in d else 1)
        fits = []
        for k in it["threads"]:
            cpu = wall = v
            if k > 1:
                if it["member"] == "lasso":
                    cpu = wall = v + 0.02
                else:
                    wall = max(v / k, 0.1 + 0.001 * sum(shape))
            fits.append({"threads": k, "cpu_s": cpu, "wall_s": wall, "reps": 1})
        return {
            "rows": n,
            "counts": shape,
            "encoded_width": sum(shape),
            "observed_prev": pi,
            "fits": fits,
        }


def run():
    r = Sim(out, {})
    r.inject = {"window_factor": {"5": 3.0, "8": 1.25}, "slow_window_sets": [3]}
    try:
        r.main()
    except h.Stop:
        print(buf.getvalue()[-1500:], file=sys.stderr)
        raise


with contextlib.redirect_stdout(io.StringIO()) as buf:
    try:
        run()
    except Crash:
        run()
    else:
        raise AssertionError
for line in buf.getvalue().splitlines():
    if line.startswith(("RESTART", "TOP-UP", "FINAL STATE", "RUN COMPLETE", "V1")):
        print(line)
progress = h._jsonl(out / "progress.jsonl")
grid = h._jsonl(out / "grid.jsonl")
ret = set(next(e["retained"] for e in progress if e["ev"] == "state_final"))


def reject(name, fn):
    try:
        fn()
    except (SystemExit, KeyError, FileExistsError) as e:
        print(
            name,
            "rejected",
            type(e).__name__ if isinstance(e, FileExistsError) else str(e)[:60],
        )
    else:
        raise AssertionError(name)


for name, rs in [
    ("missing", grid[1:]),
    ("duplicate", grid + [grid[0]]),
    ("foreign", [dict(grid[0], cell="foreign")] + grid[1:]),
]:
    reject(name, lambda rs=rs: f.check_records(q, progress, rs, "grid", ret))
with contextlib.redirect_stdout(io.StringIO()) as fitlog:
    f.cmd_fit(args)
file = out / "p03d-frozen.json"
frozen = json.loads(file.read_text())
print(
    "round trips",
    [
        (k, [r["pass"] for r in v.get("round_trip", [])])
        for k, v in frozen["pairs"].items()
    ],
)
assert len(frozen["costs"]) == 3
file.write_text(json.dumps(dict(frozen, costs={})))
reject("literal", lambda: f.cmd_final(args))
file.write_text(json.dumps(frozen))
with contextlib.redirect_stdout(io.StringIO()) as final:
    f.cmd_final(args)
for line in final.getvalue().splitlines():
    if " gated," in line or "threads k=" in line:
        print(line)
reject("repeat disclosure", lambda: f.cmd_final(args))
old = f.multi_start
f.multi_start = lambda *args: (None, {"failed": True})
assert f.fit_forest([], ("random_forest", "classification"), [])[0] is None
f.multi_start = old
print("failed fit unpriced")
# Separate state and replay fault controls on copies of the synthetic ledger.
f.multi_start = old
cfg = h.run_config(q)
passing = {w for w, s in h.SM.window_status(progress).items() if s == "pass"}
r = Sim(out, {})
r.clock0 = h.REAL_CONFIG["hard_h"] * 3600 + 1
r.in_topup = True
r.ledger = lambda ev: events.append(ev)
events = []
r.check_hard()
assert r.cut and events[0]["ev"] == "topup_cut"
j = next(i for i, e in enumerate(progress) if e["ev"] == "topup")
r.f_prog = out / "cut"
r.f_prog.write_text("".join(json.dumps(ev) + "\n" for ev in progress[: j + 1] + events))
assert not r.replay()["blocks"][4]
print("cut and restart after cut clear the remaining top-up")
r.f_prog = out / "progress.jsonl"
slow = {1, 2, 3, 4, 5, 6, 7, 8}


def scale(which, ratio, noise=0.0):
    rng = np.random.default_rng(h.seed_of("fault", ratio))
    return [
        dict(z, cpu_s=z["cpu_s"] * ratio * np.exp(rng.normal(0, noise)))
        if z["window"] in which
        else z
        for z in grid
    ]


r.grid_records = lambda: scale(slow, 3.0)
r.stop = lambda reason: sys.exit(reason)
reject("slow windows", r.state_check)
r.cfg = {**cfg, "stop_min_pooled": 200}
r.grid_records = lambda: scale({2, 3, 5, 7}, 1.45, 0.35)
reject("noise plus 45 percent drift", r.state_check)
r.grid_records = lambda: [
    dict(z, cpu_s=z["cpu_s"] * 3)
    if z["window"] in slow and h.SM.half_of(z["cell"])
    else z
    for z in grid
]
reject("V1", r.check_v1)
# One design with all readings shifted, perfectly adjusted but outside the raw band.
rs = [
    dict(z, cpu_s=1.8, wall_s=1.8)
    for z in grid
    if z["window"] in ret and not z["filler"]
]
cells = f.cells_of(rs, ret, {str(w): dict.fromkeys(h.MEMBERS, 1.8) for w in ret})
assert f.band(1 / cells[0]["cpu"]) and not f.band(1 / cells[0]["cpu_raw"])
print("adjusted passes, raw fails")

"""Random designs: is the changed forecast at least the traced peak, and by what factor?"""
import json, os, random, subprocess, sys
NEW, PY, seed, count = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
rng = random.Random(seed)
for _ in range(count):
    n = rng.choice([300, 1500, 6000, 30000]); m = rng.choice([1, 3, 6, 12, 25]); W = m + rng.choice([0, 5, 40])
    c = dict(n=n, m=m, W=W, folds=rng.choice([2, 5]), arms=rng.choice([2, 2, 3]))
    o = dict(simultaneous=rng.choice([None, False]), multiplier_kind=rng.choice(["mammen", "normal", "rademacher"]), repeats=rng.choice([1, 1, 2]))
    if rng.random() < .5: c["clusters"] = rng.choice([1, 3, 15, [[n // 4 // 10, 10], [1, n - n // 4 // 10 * 10]] , [[n // 2, 1], [n // 20, 10]]])
    if rng.random() < .4: c["strata"] = rng.choice([2, 6])
    if rng.random() < .3: c["scale"] = "log_ratio"
    if rng.random() < .3: c["weights"] = 1
    if rng.random() < .3 and n < 6001: o["n_bootstrap"] = 6
    if "clusters" not in c and "weights" not in c and "n_bootstrap" not in o and rng.random() < .4: c["jk"] = 40
    if rng.random() < .15: c["levels"] = 1
    if rng.random() < .2 and "strata" not in c: o["targeting_scheme"] = "fold"
    c["opts"] = o
    q = subprocess.run([PY, __file__.replace("fuzz", "probe"), json.dumps(c), "trace"], env=dict(os.environ, PYTHONPATH=NEW + "/src", OMP_NUM_THREADS="1"), capture_output=True, text=True)
    if q.returncode: print("ERR", json.dumps(c), q.stderr.strip().splitlines()[-1][:160], flush=True); continue
    r = json.loads(q.stdout.splitlines()[-1])
    print(f"{r['pred']/r['peak']:.2f} {r['peak']/1e6:.1f}MB {r['phase']}", json.dumps(c), flush=True)

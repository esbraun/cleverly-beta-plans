import os, sys, time, json, warnings, itertools
for v in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[v]="1"
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
TEST_N = 20000

def init():
    warnings.simplefilter("ignore")
    from cleverly.learners import set_thread_limit; set_thread_limit(1)

def job(args):
    name, cfg, lawname, task, n, seed = args
    import devlaws
    cfg = dict(cfg); cfg['activation'] = cfg.pop('act', 'relu')
    from cleverly.learners.torch import TorchMLPRegressor, TorchMLPClassifier
    gen = devlaws.LAWS.get(lawname) or (lambda r, m: devlaws.sa(int(r.integers(2**31)), m))
    rng = np.random.default_rng([seed, n, sum(map(ord, lawname))])
    test = gen(np.random.default_rng([10**6, sum(map(ord, lawname))]), TEST_N)
    w, a, g, y, q = gen(rng, n)
    tw, ta, tg, ty, tq = test
    t = time.process_time()
    if task == "reg":
        X = np.column_stack([a, w]); m = TorchMLPRegressor(random_state=seed, **cfg).fit(X, y)
        pred = m.predict(np.column_stack([ta, tw])); err = float(np.mean((pred - tq(ta, tw))**2))
        scale = float(np.var(tq(ta, tw)))
    else:
        m = TorchMLPClassifier(random_state=seed, **cfg).fit(w, a)
        p = np.clip(m.predict_proba(tw)[:, 1], 1e-7, 1-1e-7)
        err = float(np.mean(-(tg*np.log(p) + (1-tg)*np.log(1-p)) + (tg*np.log(tg) + (1-tg)*np.log(1-tg))))
        scale = 1.0
    dt = time.process_time() - t
    return dict(name=name, law=lawname, task=task, n=n, seed=seed, err=err, rel=err/scale, cpu=dt, epochs=int(m.n_epochs_), best=int(m.best_epoch_))

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]
    work = [(name, cfg, L, t, n, s) for name, cfg in spec["configs"].items() for L in spec["laws"] for t in spec["tasks"] for n in spec["ns"] for s in (spec["seeds"] if isinstance(spec["seeds"], list) else range(spec["seeds"]))]
    done = set()
    if os.path.exists(out):
        for line in open(out): r = json.loads(line); done.add((r["name"], r["law"], r["task"], r["n"], r["seed"]))
    work = [w for w in work if (w[0], w[2], w[3], w[4], w[5]) not in done]
    with Pool(2, initializer=init) as pool, open(out, "a") as fh:
        for r in pool.imap_unordered(job, work):
            fh.write(json.dumps(r) + "\n"); fh.flush()

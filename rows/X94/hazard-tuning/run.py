"""Tune HazardNetwork defaults on the development laws: one process, one thread.

python run.py spec.json out.jsonl   (resumes: skips rows already in out.jsonl)
"""
import os, sys, time, json, warnings
for v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[v] = "1"
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from cleverly.learners import set_thread_limit
set_thread_limit(1)
import torch
torch.set_num_threads(1)
from cleverly.learners.torch import HazardNetwork
import devlaws

N_GRID, N_TEST = 5000, 10000


def augment(design):
    a = design[:, -1:]
    return np.column_stack([design, a * design[:, :-1]])


def nll(h, risk, events):
    """Mean per at-risk cell competing-risks NLL of hazards h (m, T, J)."""
    h = np.clip(h, 1e-12, 1.0)
    none = np.clip(1.0 - h.sum(-1), 1e-12, 1.0)
    term = (events * np.log(h)).sum(-1) + (1.0 - events.sum(-1)) * np.log(none)
    return float(-(term * risk).sum() / risk.sum())


def job(name, cfg, lawname, n, seed):
    law = devlaws.LAWS[lawname]
    key = sum(map(ord, lawname))
    grid = law.covariates(np.random.default_rng([10**6, key]), N_GRID)
    td, tr, te, tw = law.draw(np.random.default_rng([2 * 10**6, key]), N_TEST)
    design, risk, events, _ = law.draw(np.random.default_rng([seed, n, key]), n)
    cfg = dict(cfg)
    inter = cfg.pop("inter", False)
    tf = augment if inter else (lambda d: d)
    t0 = time.process_time()
    net = HazardNetwork(random_state=seed, **cfg).fit_hazards(tf(design), risk, events)
    cpu = time.process_time() - t0
    out = dict(name=name, law=lawname, n=n, seed=seed, cpu=cpu, epochs=int(net.n_epochs_),
               best=int(net.best_epoch_))
    sq = {}
    for a in (0, 1):
        d = np.column_stack([grid, np.full(N_GRID, float(a))])
        sq[a] = (net.predict_hazards(tf(d)) - law.truth(a, grid)) ** 2
        out[f"rmse_a{a}"] = float(np.sqrt(sq[a].mean()))
    out["rmse"] = float(np.sqrt((sq[0].mean() + sq[1].mean()) / 2))
    if lawname == "modifier":
        m = grid[:, 1] > 0.4
        out["rmse_a1_scarce"] = float(np.sqrt(sq[1][m].mean()))
    out["xnll"] = nll(net.predict_hazards(tf(td)), tr, te) - nll(law.truth(td[:, -1], tw), tr, te)
    return out


if __name__ == "__main__":
    spec = json.load(open(sys.argv[1]))
    path = sys.argv[2]
    done = set()
    if os.path.exists(path):
        for line in open(path):
            r = json.loads(line)
            done.add((r["name"], r["law"], r["n"], r["seed"]))
    with open(path, "a") as fh:
        for n in spec["ns"]:
            for seed in spec["seeds"]:
                for lawname in spec["laws"]:
                    for name, cfg in spec["configs"].items():
                        if (name, lawname, n, seed) in done:
                            continue
                        fh.write(json.dumps(job(name, cfg, lawname, n, seed)) + "\n")
                        fh.flush()

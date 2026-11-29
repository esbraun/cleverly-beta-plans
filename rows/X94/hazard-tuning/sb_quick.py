"""S-b law quick read (not used to choose): arm-1/arm-0 hazard RMSE of one network fitted on each
whole pilot draw 0..19 (learners stream: its sample and its hazard seed), on a fixed W grid.

python sb_quick.py configs.json out.jsonl
"""
import os, sys, json, time, warnings
for v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[v] = "1"
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/x94-b")
import numpy as np
from cleverly.learners import set_thread_limit
set_thread_limit(1)
from cleverly.learners.torch import HazardNetwork
from tests.studies import _torch_hazard_network_law as law
from tests.studies.torch_hazard_network_pilot import pilot_seeds

grid = np.random.default_rng(99).uniform(-1, 1, (5000, 5))
true = {a: np.stack([np.column_stack(law.hazards(k, np.full(len(grid), float(a)), grid)) for k in law.NODES], 1) for a in (0, 1)}
configs = json.load(open(sys.argv[1]))
with open(sys.argv[2], "a") as fh:
    for draw in range(20):
        sample, _, seeds = pilot_seeds("learners", draw)
        fr = law.draw(law.N, sample)
        W = fr[list(law.COVARIATES)].to_numpy(); A = fr.A.to_numpy()
        c = fr[list(law.CENSORING_COLUMNS)].to_numpy()
        at_risk = c == 1
        e1 = np.nan_to_num(fr[list(law.EVENT_COLUMNS["cause1"])].to_numpy())
        e2 = np.nan_to_num(fr[list(law.EVENT_COLUMNS["cause2"])].to_numpy())
        events = np.stack([e1, e2], -1) * at_risk[..., None]
        design = np.column_stack([W, A])
        for name, cfg in configs.items():
            t0 = time.process_time()
            net = HazardNetwork(random_state=seeds.hazard, **cfg).fit_hazards(design, at_risk, events)
            cpu = time.process_time() - t0
            r = dict(name=name, draw=draw, cpu=cpu, epochs=int(net.n_epochs_), best=int(net.best_epoch_))
            for a in (0, 1):
                p = net.predict_hazards(np.column_stack([grid, np.full(len(grid), float(a))]))
                r[f"rmse_a{a}"] = float(np.sqrt(((p - true[a]) ** 2).mean()))
                r[f"rmse_a{a}_c1"] = float(np.sqrt(((p[..., 0] - true[a][..., 0]) ** 2).mean()))
            fh.write(json.dumps(r) + "\n"); fh.flush()

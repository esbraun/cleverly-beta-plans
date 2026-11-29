"""Outcome RMSE against Q0 on S-a pilot draws (missing law), with a given outcome network config."""
import os, sys, json, warnings
for v in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[v]="1"
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, "/home/user/x94")

def init():
    warnings.simplefilter("ignore")
    from cleverly.learners import set_thread_limit; set_thread_limit(1)

def job(args):
    tag, cfg, draw = args
    import time
    from tests.studies import _torch_mlp_law as law
    from tests.studies.torch_mlp_learners_pilot import pilot_seeds
    from cleverly.estimators import TMLE
    from cleverly.learners.torch import TorchMLPRegressor
    sample, fold, seeds = pilot_seeds("missing", "mlp", draw)
    frame = law.draw("missing", law.N, sample)
    lr = law.learners("oracle", "missing")
    lr["outcome_learner"] = TorchMLPRegressor(random_state=seeds.outcome, **cfg)
    t = time.process_time()
    res = TMLE(n_folds=law.N_FOLDS, q_bounds=law.Q_BOUNDS, estimands=[law.ESTIMAND], random_state=fold, **lr).fit(
        frame, outcome="Y", treatment="A", covariates=list(law.COVARIATES), delta="Delta").single()
    dt = time.process_time() - t
    nu = res.nuisance; c, tr = nu.outcome.levels
    q0 = np.asarray(nu.scaler.unscale_levels(nu.outcome.arms[c]), float); q1 = np.asarray(nu.scaler.unscale_levels(nu.outcome.arms[tr]), float)
    w = frame[list(law.COVARIATES)].to_numpy(float); a = frame["A"].to_numpy(float)
    est = np.where(a == 1, q1, q0); true = law.outcome_mean(a, w)
    return dict(tag=tag, draw=draw, q_rmse=float(np.sqrt(np.mean((est-true)**2))), cpu=dt)

if __name__ == "__main__":
    spec = json.loads(sys.argv[1]); out = sys.argv[2]; draws = [int(x) for x in sys.argv[3].split(",")] if "," in sys.argv[3] else range(*map(int, sys.argv[3].split(":")))
    work = [(t, c, d) for t, c in spec.items() for d in draws]
    with Pool(2, initializer=init) as pool, open(out, "a") as fh:
        for r in pool.imap_unordered(job, work): fh.write(json.dumps(r)+"\n"); fh.flush()

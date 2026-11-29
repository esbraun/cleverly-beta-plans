"""CPU of one S-b network-arm LTMLE fit (5 folds, n = 2,000) on pilot draws 0..2, one thread:
old (pre-merge MLP and hazard defaults) against new (all current defaults)."""
import os, sys, json, time, warnings
for v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[v] = "1"
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/x94-b")
from cleverly.learners import set_thread_limit
set_thread_limit(1)
from cleverly.learners.torch import HazardNetwork, TorchMLPClassifier
from tests.studies import _torch_hazard_network_law as law
from tests.studies.torch_hazard_network_pilot import pilot_seeds
OLD_H = dict(activation="relu", hidden=(64, 64), lr=1e-3, patience=20)
OLD_M = dict(activation="relu", lr=1e-3, patience=20)
real_h, real_m = law.HazardNetwork, law.TorchMLPClassifier
for draw in range(3):
    sample, fold, seeds = pilot_seeds("learners", draw)
    frame = law.draw(law.N, sample)
    for tag in ("old", "new"):
        if tag == "old":
            law.HazardNetwork = lambda **k: real_h(**{**OLD_H, **k})
            law.TorchMLPClassifier = lambda **k: real_m(**{**OLD_M, **k})
        else:
            law.HazardNetwork, law.TorchMLPClassifier = real_h, real_m
        t = time.process_time(); law.fit(frame, "network", fold, seeds); dt = time.process_time() - t
        print(json.dumps(dict(tag=tag, draw=draw, cpu=dt)), flush=True)

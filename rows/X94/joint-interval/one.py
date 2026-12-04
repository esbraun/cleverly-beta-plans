import sys, time, json, numpy as np, warnings
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies import deep_ltmle_crossfit as study
from tests.studies import deep_ltmle_crossfit_pilot as pilot
from cleverly.learners.torch import TDTransformer
import os
if os.environ.get("LAM"):
    sys.path.insert(0, "/tmp/claude-0/diag"); import lam; lam.LAM = float(os.environ["LAM"]); lam.WEIGHTED = bool(os.environ.get("WEIGHTED"))
rep = int(sys.argv[1]); kw = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
frame = study.sample(study.PRIMARY_N, pilot.pilot_seed(rep)); seed = pilot.pilot_fit_seed(rep)
t0 = time.time()
with study.shared_networks() as cache:
    res = study.fit_arm("J", frame, seed, network=TDTransformer(**kw))
    resK = study.fit_arm("K", frame, seed, network=TDTransformer(**kw))
fitted = next(iter(cache.values()))
law, noise = study.law_q(frame)
n = len(frame); q = np.full(law.shape, np.nan)
for _, test, net, p in fitted:
    q[:, :, test] = p.q_regimen
    print("epochs", net.n_epochs_, "best", net.best_epoch_, "val", [round(v,3) for v in net.training_record.validation_loss[::10]], "train", [round(v,3) for v in net.training_record.train_loss[::10]])
sq = (q - law) ** 2 - noise
for r in range(2):
    for h in range(2):
        print("r", r, "h", study.HORIZONS[h], "rmse by node", [round(float(np.sqrt(max(np.nanmean(sq[r,h,:,t]),0))),3) if np.isfinite(sq[r,h,:,t]).any() else None for t in range(5)],
              "bias", [round(float(np.nanmean((q-law)[r,h,:,t])),3) if np.isfinite(sq[r,h,:,t]).any() else None for t in range(5)],
              "law sd", [round(float(np.nanstd(law[r,h,:,t])),3) if np.isfinite(sq[r,h,:,t]).any() else None for t in range(5)])
print(study.nuisance_errors(frame, fitted))
for e in study.TARGETS.values():
    print(e, "J", round(float(res[e].psi - study.TRUTH[e]),4), round(float(res[e].std_error),4), "K", round(float(resK[e].psi - study.TRUTH[e]),4), round(float(resK[e].std_error),4))
print("secs", time.time() - t0)

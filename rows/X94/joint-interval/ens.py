import sys, os, numpy as np, warnings
sys.path.insert(0, "/home/user/cleverly-tmle"); warnings.simplefilter("ignore")
if os.environ.get("LAM"):
    sys.path.insert(0, "/tmp/claude-0/diag"); import lam; lam.LAM = float(os.environ["LAM"])
from tests.studies import deep_ltmle_crossfit as study
from tests.studies import deep_ltmle_crossfit_pilot as pilot
from cleverly.learners.torch import TDTransformer
rep = int(sys.argv[1]); k = int(sys.argv[2])
frame = study.sample(study.PRIMARY_N, pilot.pilot_seed(rep)); seed = pilot.pilot_fit_seed(rep)
law, noise = study.law_q(frame); n = len(frame)
qs, gs = [], []
for s in range(k):
    with study.shared_networks() as cache:
        study.fit_arm("K", frame, seed, network=TDTransformer(random_state=1000 + s))
    q = np.full(law.shape, np.nan); g = np.full((n, 5), np.nan)
    for _, test, net, p in next(iter(cache.values())):
        q[:, :, test] = p.q_regimen; g[test] = p.treatment
    qs.append(q); gs.append(g)
    for m in (1, len(qs)):
        qq = np.mean(qs[:m] if m == 1 else qs, axis=0); sq = (qq - law) ** 2 - noise
        ql = 1/(1+np.exp(-np.mean([np.log(np.clip(x,1e-6,1-1e-6)/(1-np.clip(x,1e-6,1-1e-6))) for x in qs], axis=0))); sl = (ql - law) ** 2 - noise
        print("logit-avg members", len(qs), round(float(np.sqrt(np.nanmean(sl[:, 1]))), 4), round(float(np.sqrt(np.nanmean(sl[:, 0]))), 4))
        print(s, "members", m, "q_error ate_t5-ish (both regimens, h5)", round(float(np.sqrt(np.nanmean(sq[:, 1]))), 4), "h3", round(float(np.sqrt(np.nanmean(sq[:, 0]))), 4), flush=True)

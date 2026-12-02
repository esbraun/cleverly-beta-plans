"""Train the authors' DeepLTMLE (dltmle@HEAD) on one S-c pilot draw; report Q error vs the law
and the in-sample Deep LTMLE estimate (per-node eps, as fit() uses common eps)."""
import sys, json, time, numpy as np, warnings, torch
sys.path.insert(0, "/home/user/cleverly-tmle"); sys.path.insert(0, "/tmp/claude-0/dltmle_src")
warnings.simplefilter("ignore")
from tests.studies import deep_ltmle_crossfit as study
from tests.studies import deep_ltmle_crossfit_pilot as pilot
from dltmle.model.dltmle import DeepLTMLE
from dltmle.function.fit import DatasetWLACYa
from dltmle.utils import seed_everything
import lightning.pytorch as pl
from torch.utils.data import DataLoader
import logging; logging.getLogger("lightning").setLevel(logging.ERROR); logging.getLogger("lightning.pytorch").setLevel(logging.ERROR)
rep = int(sys.argv[1]); hp = dict(dim_emb=16, dim_emb_time=8, dim_emb_type=8, hidden_size=64, num_layers=4, nhead=8, dropout=0.0, learning_rate=1e-3, alpha=0.01, beta=0.01, max_epochs=100, batch_size=64)
hp.update(json.loads(sys.argv[2]) if len(sys.argv) > 2 else {})
frame = study.sample(study.PRIMARY_N, pilot.pilot_seed(rep)); n = len(frame); T = 5
W = frame[["W1","W2","W3"]].to_numpy()
Lo = frame[[f"L{t}" for t in range(1,6)]].to_numpy(); Ao = frame[[f"A{t}" for t in range(1,6)]].to_numpy()
Co = frame[[f"C{t}" for t in range(1,6)]].to_numpy(); Yo = frame[[f"Y{t}" for t in range(1,6)]].to_numpy()
L = np.zeros((n,T)); A = np.zeros((n,T)); C = np.zeros((n,T)); Y = np.zeros((n,T))
for i in range(n):
    stop = None
    for t in range(T):
        if stop is not None:
            L[i,t], A[i,t], C[i,t], Y[i,t] = L[i,t-1], A[i,t-1], C[i,t-1], Y[i,t-1]; continue
        L[i,t] = Lo[i,t]; A[i,t] = Ao[i,t]
        if Co[i,t] == 0: C[i,t] = 1; Y[i,t] = 0; stop = t
        else:
            Y[i,t] = Yo[i,t]
            if Y[i,t] == 1: stop = t
law, noise = study.law_q(frame)
out = {}
for r, (label, arm) in enumerate(study.REGIMENS.items()):
    seed_everything(rep * 10 + r)
    ds = DatasetWLACYa(W, L[:,:,None], A[:,:,None], C[:,:,None], Y[:,:,None], np.full((n,T,1), float(arm)))
    model = DeepLTMLE(ds.dim_static, ds.dim_dynamic, ds.tau, **hp)
    trainer = pl.Trainer(max_epochs=hp["max_epochs"], accelerator="cpu", logger=False, enable_checkpointing=False, enable_progress_bar=False, enable_model_summary=False)
    t0 = time.time(); trainer.fit(model, DataLoader(ds, batch_size=hp["batch_size"], shuffle=True))
    loader = DataLoader(ds, batch_size=hp["batch_size"], shuffle=False)
    preds = trainer.predict(model, loader)
    V = torch.cat([x["V"] for x in preds]).numpy()[:, :, 0]   # V[:, t-1] = cf Q at node t
    h = study.HORIZONS.index(5)
    errs, biases = [], []
    for t in range(1, T+1):
        rows = np.isfinite(law[r, h, :, t-1])
        sq = (V[rows, t-1] - law[r, h, rows, t-1])**2 - noise[r, h, rows, t-1]
        errs.append(round(float(np.sqrt(max(sq.mean(), 0))), 3)); biases.append(round(float((V[rows, t-1] - law[r, h, rows, t-1]).mean()), 3))
    model.solve_canonical_gradient_common_eps(trainer, loader, ds.tau, stop_pnic_se_ratio=True)
    preds = trainer.predict(model, loader)
    est, se, ic = model.get_estimates_from_prediction(preds, loader, verbose=False)
    truth = study.TRUTH[f"risk_regimen[{label} @ t=5]"] if f"risk_regimen[{label} @ t=5]" in study.TRUTH else None
    print(label, "h5 rmse by node", errs, "bias", biases, "est-truth", None if truth is None else round(est - truth, 4), "se", round(se, 4), "secs", round(time.time()-t0), flush=True)

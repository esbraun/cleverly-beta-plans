"""Rev 3 screen preview on configurations the study does not gate with the option: law P price_down at
three nodes and price_up at five (exact ratio, primary learners), law B p2 and p3 (CorrectOutcome,
oracle hazard).  One fit per draw; the policy-weighted diagonal under d3 and d5; the shipped interval
max(sigma_IC, sigma_pw)."""
import sys, time, warnings, numpy as np, pandas as pd
from multiprocessing import Pool
warnings.simplefilter("ignore")
import comvar
from tests.studies import canonical_mtp_pricing as P, mtp_pricing_common as C
from tests.studies import canonical_mtp_boundaries as S, mtp_boundaries_common as B

def pricing_designs(frame, tau, label):
    w1 = frame.W1.to_numpy(); X, Xd, mean, l_ = [], [], [], []
    for t in range(1, tau + 1):
        a = frame[f"A{t}"].to_numpy(); l = frame[f"L{t}"].to_numpy()
        h = np.column_stack([w1] + [frame[f"L{s}"].to_numpy() for s in range(1, t + 1)] + [frame[f"A{s}"].to_numpy() for s in range(1, t)])
        gap = np.zeros(len(a)) if t == 1 else frame[f"A{t-1}"].to_numpy() - C.centre(frame[f"L{t-1}"].to_numpy())
        X.append(np.column_stack([a, h])); Xd.append(np.column_stack([C.MAPS[label](a, l), h]))
        mean.append(C.price_mean(w1, l, gap)); l_.append(l)
    return X, Xd, mean, l_

def lawb_designs(frame, label):
    w1, w2, a1, l2, a2 = (frame[c].to_numpy() for c in ("W1", "W2", "A1", "L2", "A2"))
    u = B.upper(w2); d1, d2 = B.MAPS[label]
    X = [np.column_stack([a1, w1, w2]), np.column_stack([a2, w1, w2, a1, l2])]
    Xd = [np.column_stack([d1(a1, u), w1, w2]), np.column_stack([d2(a2, u), w1, w2, a1, l2])]
    return X, Xd, [B.mean1(w1, w2), B.mean2(w1, w2, a1, l2)], u

def job(args):
    cfg, est, r = args
    if cfg.startswith("lawP"):
        _, label, tau = cfg.split(":"); tau = int(tau)
        frame = C.sample(5000, 8_000_000 + 1000 * tau + r, tau); truth = P.truth_of(tau)
        res = P.fit(frame, tau, ("natural_prices", label), estimator=est, alpha=P.PRIMARY_ALPHA if est == "ltmle" else None)
        X, Xd, mean, l = pricing_designs(frame, tau, label)
        rd = [C.ratio(label, Xd[t][:, 0], mean[t], l[t]) for t in range(tau)]
        ref = "natural_prices"
    else:
        _, label = cfg.split(":")
        frame = B.sample_b(4000, 9_300_000 + 10_000 * int(label[1]) + r)
        truth = {f"ey_regimen[{label}]": B.truth(label, "B"), f"ate_regimen[{label} vs natural]": B.contrast(label)}
        res = S.fit(frame, "B", (S.REFERENCE, label), estimator=est, outcome="correct",
                    pseudo_learner=B.UnitRangePseudo() if est == "sdr" else None)
        X, Xd, means, u = lawb_designs(frame, label)
        rd = [B.node_ratio(label, t + 1, Xd[t][:, 0], means[t], u) for t in range(2)]
        ref = "natural"
    fd, fn = res.fits[label], res.fits[ref]
    out = []
    comp = {}
    for lv in ("d3", "d5"):
        comvar.VARLEARNER = lv
        _, _, _, c = comvar.se_pair(fd, fn, X, Xd, rd)
        comp[lv] = c
    for name in (f"ey_regimen[{label}]", f"ate_regimen[{label} vs {ref}]"):
        e = res[name]; row = dict(cfg=cfg, est=est, rep=r, estimand=name, truth=truth[name], psi=float(e.psi), se_wald=float(e.std_error))
        for lv, c in comp.items():
            vd = c["vd_base"] + c["vd_comdiag"]
            v = vd if name.startswith("ey") else vd + c["vn_emp"] - 2 * (c["cr_base"] + c["cr_comdiag"])
            row[f"v_{lv}"] = v; row["n"] = c["n"]
        out.append(row)
    return out

if __name__ == "__main__":
    R = int(sys.argv[1]); Rb = int(sys.argv[2]); out = sys.argv[3]
    tasks = [(cfg, est, r) for cfg, rr in (("lawP:price_down:3", R), ("lawP:price_up:5", R), ("lawB:p2", Rb), ("lawB:p3", Rb))
             for r in range(rr) for est in ("ltmle", "sdr")]
    with Pool(4) as p: res = p.map(job, tasks, chunksize=2)
    pd.DataFrame([x for rs in res for x in rs]).to_parquet(out); print("done", len(res))

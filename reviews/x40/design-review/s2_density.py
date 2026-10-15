import numpy as np
from tests.studies import mtp_pricing_properties as P
from tests.studies import mtp_pricing_common as common
tau = 2
for seed in (9_100_001, 9_100_002):
    frame = common.sample(2000, seed, tau)
    out = {}
    for label in ("up_oracle_tau2", "up_learned_density_tau2"):
        r = P.calibration_fit(label, frame)
        out[label] = r
        print(label, "psi %.4f se %.4f truth %.4f" % (r[P.estimand()].psi, r[P.estimand()].std_error, P.truth(tau)))
    ro = out["up_oracle_tau2"].fits["price_up"].node_ratio
    rd = out["up_learned_density_tau2"].fits["price_up"].node_ratio
    for t in range(tau):
        l = frame[f"L{t+1}"].to_numpy(); a = frame[f"A{t+1}"].to_numpy()
        pos = (a - common.lower(l)) / 4.0
        err = np.log(np.clip(rd[:, t], 1e-6, None)) - np.log(np.clip(ro[:, t], 1e-6, None))
        for name, m in (("bottom 10% of support", pos < .1), ("middle", (pos >= .1) & (pos <= .9)), ("top 10%", pos > .9)):
            print(f" node {t+1} {name}: n={m.sum()} oracle mean {ro[m,t].mean():.3f} learned mean {rd[m,t].mean():.3f} log-err sd {err[m].std():.3f} mean {err[m].mean():.3f}")
    co, cd = np.prod(ro, 1), np.prod(rd, 1)
    print(" cumulative: oracle max %.2f sd %.3f; learned max %.2f sd %.3f" % (co.max(), co.std(), cd.max(), cd.std()))

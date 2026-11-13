import sys, warnings, numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, "/tmp/claude-0/-home-user/26855295-e998-5545-aeb6-1f462fe95998/scratchpad/g")
warnings.filterwarnings("ignore")
from hage_law import hage, truth
from cleverly.survival import ContinuousSurvivalTMLE
H = [0.5, 1.0, 2.0]
def one(seed):
    warnings.filterwarnings("ignore")
    r = ContinuousSurvivalTMLE(H, random_state=seed).fit(hage(1000, seed), time="time", event="event", treatment="Z", baseline=["X1","X2","X3"])
    return {k: (v.psi, v.std_error) for k, v in r.items()}, r.record.converged
if __name__ == "__main__":
    tr = truth(H)
    with ProcessPoolExecutor(4) as ex: out = list(ex.map(one, range(200)))
    keys = [k for k in out[0][0] if not k.startswith("rr")]
    print("converged", np.mean([c for _, c in out]))
    for k in keys:
        est = np.array([o[0][k][0] for o in out]); se = np.array([o[0][k][1] for o in out])
        cov = np.mean(np.abs(est - tr[k]) <= 1.96 * se)
        print(f"{k:32s} bias {est.mean()-tr[k]:+.4f} sd {est.std():.4f} se {se.mean():.4f} cov {cov:.3f}")

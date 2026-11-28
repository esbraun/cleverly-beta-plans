"""S-k2 F1 probe (plan 5.3): paired IID-to-cluster mean-SE ratio of each regimen mean of the
cross-fitted LTMLE (S-b's subject) on equal40 and unequal40, 150 draws at J4 and J10.

Rule: if an arm reads above 0.70, an arm-mean variant of the longitudinal law is declared."""
import sys, time, warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np
warnings.simplefilter("ignore")
import tests.studies.few_cluster_floor_ltmle as b
from tests.studies.few_cluster_floor import influence_variance
from tests.studies.clustered_crossfit_ltmle import ID, NODES
from tests.studies.evidence.seeds import stream_seed
NAMES = ("ey_regimen[always]", "ey_regimen[never]", "ate_regimen[always vs never]")

def one(args):
    law, J, r = args
    frame, truth = b.draw(law, J, int(stream_seed(b.STUDY, "x54-k2-probe", f"{law}/J{J}", r)))
    try:
        res = b.subject(J).fit(frame, outcome="Y", id=ID, **NODES)
    except Exception as e:
        return law, J, r, None
    out = {}
    for k in NAMES:
        e = res[k]
        out[k] = (float(np.sqrt(influence_variance(e.influence_curve))), float(e.plugin_std_error),
                  float(e.psi), float(truth[k]), bool(e.supplies_inference))
    return law, J, r, out

if __name__ == "__main__":
    R = int(sys.argv[1]); Js = [int(j) for j in sys.argv[2].split(",")]
    tasks = [(law, J, r) for law in b.SIZE_LAWS for J in Js for r in range(R)]
    t0 = time.time()
    with ProcessPoolExecutor(int(sys.argv[3])) as ex:
        results = list(ex.map(one, tasks, chunksize=4))
    for law in b.SIZE_LAWS:
        for J in Js:
            got = [o for (l, j, _, o) in results if l == law and j == J and o is not None]
            parts = []
            for k in NAMES:
                a = np.array([o[k][:4] for o in got if o[k][4]])
                ratio = a[:, 0].mean() / a[:, 1].mean()
                parts.append(f"{k} ratio {ratio:.3f} SE/SD {a[:,1].mean()/a[:,2].std(ddof=1):.2f} shown {len(a)}")
            print(law, f"J{J}", len(got), " | ".join(parts), flush=True)
    print("seconds", round(time.time() - t0, 1))

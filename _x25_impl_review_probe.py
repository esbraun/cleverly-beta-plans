"""X25 implementation review probe: control SE ratios (design power), off-declared streams."""
import sys, time
import numpy as np
import cleverly
assert "cleverly-tmle-beta-x25" in cleverly.__file__.replace("\\", "/"), cleverly.__file__
from cleverly.inference import influence_variance
from tests.studies import clustered_longitudinal_laws as law
from tests.studies.few_cluster_crossfit_ltmle import fit_cleverly
from tests.studies.canonical_ltmle_crossfit import CONTRAST_NAMES

def run(label, clusters, sizes, latent, reps, targets):
    est = {t: [] for t in targets}; cl = {t: [] for t in targets}; iid = {t: [] for t in targets}
    fails = 0; t0 = time.time()
    for r in range(reps):
        seed = 990_000_000 + 1000 * clusters + r + (500_000 if sizes == "unequal40" else 0)
        frame, truth = law.draw_end_of_study(clusters, sizes, seed, latent=latent)
        try:
            res = fit_cleverly(frame)
        except Exception:
            fails += 1; continue
        for t in targets:
            e = res[t]
            est[t].append(e.psi); cl[t].append(e.plugin_std_error)
            iid[t].append(float(np.sqrt(influence_variance(e.influence_curve))))
    for t in targets:
        sd = np.std(est[t], ddof=1)
        print(f"{label} {t}: kept {len(est[t])}/{reps} fails {fails} cluster/SD {np.mean(cl[t])/sd:.3f} iid/SD {np.mean(iid[t])/sd:.3f} ({time.time()-t0:.0f}s)", flush=True)

which = sys.argv[1]
if which == "B":
    for sizes in ("equal40", "unequal40"):
        for j in (20, 30):
            run(f"B {sizes} J{j}", j, sizes, "scaled", 600, [CONTRAST_NAMES[0]])
else:
    run("A equal40 J100 rademacher", 100, "equal40", "rademacher", 300, list(CONTRAST_NAMES))

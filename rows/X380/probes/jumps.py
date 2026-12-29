"""One cluster's leverage correction with and without X337's outcome floor.

    PYTHONPATH=. python .../jumps.py      (from a cleverly-tmle checkout at 15be3f69 or later)

Refits five draws of S-l3 (cross-fitted LTMLE(msm=), identity link) at the default limit and at the
old one, .0005 to .9995. Prints the largest standard error over the cell's median, and the largest
norm of a cluster's correction A_g with the eigenvalues of W_g and V_g there, over V_g's largest.
"""
import contextlib
import warnings

import numpy as np

from cleverly.inference import _projection_leverage as leverage
from tests.studies import clustered_panel_laws as law
from tests.studies import few_cluster_longitudinal_designs as designs
from tests.studies import few_cluster_longitudinal_msm as msm
from tests.unit._recorded_floor import recorded_limit

warnings.simplefilter("ignore")
FIT = "ltmle_cross_fitted_estimated_identity"
DRAWS = {("k2_l2_none_survival", 11): (5193, 598, 4485), ("k2_l3_none_survival", 20): (1755, 3532)}
plain, log = leverage._unit_roots, []


def roots(variance, pull, total):
    out = plain(variance, pull, total)
    cross = pull @ variance
    fitted = leverage._symmetric(
        variance - cross - np.swapaxes(cross, 1, 2) + pull @ total @ np.swapaxes(pull, 1, 2)
    )
    norm = np.linalg.norm(out[0], 2, axis=(1, 2))
    g = int(np.argmax(norm))
    own = np.linalg.eigvalsh(variance[g])
    log.append((norm[g], np.linalg.eigvalsh(fitted[g])[0] / own[-1], own[0] / own[-1]))
    return out


leverage._unit_roots = roots
for (name, clusters), draws in DRAWS.items():
    design = law.DESIGNS_BY_NAME[name]
    for draw in draws:
        seed = designs.draw_seed(name, "unequal40", clusters, draw, "property", msm.SEED)
        frame = law.draw(design, clusters, "unequal40", seed, latent="scaled")
        for label, limit in (("auto", contextlib.nullcontext()), (".0005", recorded_limit())):
            log.clear()
            with limit:
                fit = msm.fit_draw(FIT, design, clusters, frame)
            e = fit.estimates["msm_regimen[t]"]
            norm, w, v = max(log)
            print(f"{name} J={clusters} draw {draw} limit {label}: SE of t {e.plugin_std_error:.4f}, "
                  f"largest |A_g| {norm:.1f}, least eigenvalue of W_g {w:.1e}, of V_g {v:.1e}")

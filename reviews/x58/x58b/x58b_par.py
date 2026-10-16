# Run from the cleverly-tmle clone: .venv/bin/python -I -c "import sys; sys.path[:0]=['.','src']; exec(open('../cleverly-beta-plans/reviews/x58/x58b/<script>').read())"
"""X58b plan probe: par/paf SDs, stacked vs shipped, on the binary quadrature laws."""

import numpy as np

from tests.studies import oat_parametric_quadrature as quad

for law in (quad.BINARY_ACTIVE, quad.SHARED_PROGNOSIS, quad.U_SHAPED):
    fit = quad.population_fit(law, nodes=30)
    mass = fit.grid.mass
    y = fit.grid.outcome
    psi_obs = float(mass @ y)
    obs = y - psi_obs
    stacked = quad.arm_curves(fit)
    shipped = quad.shipped_curves(fit)
    out = {}
    for label, arms in (("stacked", stacked), ("shipped", shipped)):
        ref = fit.psi_star[0]
        par = obs - arms[:, 0]
        paf = -arms[:, 0] / psi_obs + ref * obs / psi_obs**2
        ate = arms[:, 1] - arms[:, 0]
        out[label] = {
            "ey0": np.sqrt(mass @ arms[:, 0] ** 2),
            "ey1": np.sqrt(mass @ arms[:, 1] ** 2),
            "ate": np.sqrt(mass @ ate**2),
            "par": np.sqrt(mass @ par**2),
            "paf": np.sqrt(mass @ paf**2),
        }
    print(law.name, "psi_obs", round(psi_obs, 4))
    for key in out["stacked"]:
        s, h = out["stacked"][key], out["shipped"][key]
        print(f"  {key}: stacked {s:.4f} shipped {h:.4f} ratio {h / s:.3f}")

"""Compare the 2024 Biometrika correction's Theorem 5 with the enumerated one-step remainder.

``dlm`` is ``tests/discrete_law_mediation.py`` of cleverly-tmle, run at origin/main 628f4134.
"""

import importlib.util
import itertools
import sys

import numpy as np

# Usage: python <this file> <path to tests/discrete_law_mediation.py of cleverly-tmle>
sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("dlm", sys.argv[1])
dlm = importlib.util.module_from_spec(_spec)
sys.modules["dlm"] = dlm
_spec.loader.exec_module(dlm)

law = dlm.draw()
truth = {k: law.nuisances()[k] for k in "gqhrb"}
wrong = dlm.perturbed(law)
t = law.nuisances()


def corrected_theorem5(nuisance, block, wrong_pseudo):
    """The correction notice's Theorem 5, term by term, binary Z."""
    a1, astar = block  # a', a*
    one = {k: np.asarray(nuisance[k]) for k in "gqhrb"}
    du1, v1 = dlm.pseudo(law, one, block, wrong=wrong_pseudo)
    du0, v0 = dlm.pseudo(law, truth, block)
    total = np.zeros(dlm.N_W)
    for w in range(dlm.N_W):
        gp, gs = t["g"][w, a1], t["g"][w, astar]
        gp1, gs1 = one["g"][w, a1], one["g"][w, astar]
        # p(m | a*), marginal over z
        pm_star = sum(t["pm"][w, astar, z] * t["q"][w, astar, z] for z in range(2))
        term = (v1[w] - v0[w]) * (1 - gs / gs1)
        for z in range(2):
            dq = one["q"][w, a1, z] - t["q"][w, a1, z]  # q1 - q
            for m in range(dlm.N_M):
                joint = t["pm"][w, a1, z, m] * t["q"][w, a1, z]  # p(m, z | a')
                b, b1 = t["b"][w, a1, z, m], one["b"][w, a1, z, m]
                gap = dlm._kappa(law, one, w, block, z, m) - dlm._kappa(law, t, w, block, z, m)
                term += gp / gs1 * gap * (b - b1) * joint
                term += (gs / gs1 - 1) * b1 * pm_star[m] * dq
                term += (b1 - b) * dq * pm_star[m]
        dq1 = one["q"][w, a1, 1] - t["q"][w, a1, 1]
        term += (gp / gp1 - 1) * du1[w] * (-dq1)
        term += (du0[w] - du1[w]) * dq1
        total[w] = term
    return float((t["pw"] * total).sum())


names = "gqhrbp"
cells = ["+".join(c) for k in range(len(names) + 1) for c in itertools.combinations(names, k)]
worst_corr = worst_typeset = 0.0
for cell in cells:
    nuisance = dlm.mix(truth, wrong, cell.replace("+", "").replace("p", ""))
    for block in dlm.BLOCKS:
        wp = "p" in cell
        enum = dlm.one_step_limit(law, nuisance, block, wrong_pseudo=wp)
        corr = corrected_theorem5(nuisance, block, wp)
        typ = dlm.remainder(law, nuisance, block, wrong_pseudo=wp, typeset=True)
        worst_corr = max(worst_corr, abs(corr - enum))
        worst_typeset = max(worst_typeset, abs(typ - enum))
print("cells", len(cells), "blocks", dlm.BLOCKS)
print("max |correction - enumeration|", worst_corr)
print("max |typeset - enumeration|", worst_typeset)
nuisance = dlm.mix(truth, wrong, "gq")
print(
    "g+q, block (1,0): enum %.10e corr %.10e typeset %.10e"
    % (
        dlm.one_step_limit(law, nuisance, (1, 0)),
        corrected_theorem5(nuisance, (1, 0), False),
        dlm.remainder(law, nuisance, (1, 0), typeset=True),
    )
)

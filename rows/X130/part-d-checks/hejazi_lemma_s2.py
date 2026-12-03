"""Compare Hejazi et al. (2023) supplement Lemma S2 with the enumerated one-step remainder.

``dlm`` is ``tests/discrete_law_mediation.py`` of cleverly-tmle, run at origin/main 628f4134.
Letters: paper m -> dlm b (outcome), paper L -> dlm z, paper Z -> dlm m (mediator),
paper b(l|a,w) -> dlm q, paper d(l|z,a,w) -> dlm r, paper e(a|z,w) -> dlm h.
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
pm_a = np.einsum("wazm,waz->wam", t["pm"], t["q"])  # p(mediator | a, w)
h_w = dlm._mediator_marginal(law)  # p(mediator | w)


def lemma_s2(nuisance, block, wrong_pseudo, fifth_sign, s_sign=1.0, extra=0.0):
    delta, which = block
    one = {k: np.asarray(nuisance[k]) for k in "gqhrb"}
    p1 = dlm.ipsi_pseudo(law, one, wrong=wrong_pseudo)
    p0 = dlm.ipsi_pseudo(law, truth)
    total = np.zeros(dlm.N_W)
    for w in range(dlm.N_W):
        g = np.array([1 - t["g"][w, 1], t["g"][w, 1]])
        g1 = np.array([1 - one["g"][w, 1], one["g"][w, 1]])
        expo = np.array([1.0, delta])
        c, c1 = 1.0 / (expo * g).sum(), 1.0 / (expo * g1).sum()
        gd, gd1 = c * expo * g, c1 * expo * g1
        if which == 1:
            u1bar, ubar = p1["ubar"][w], p0["ubar"][w]
            pseudo1 = u1bar
        else:
            pseudo1 = np.array([0.0, p1["q2"][w]])
            pseudo0 = np.array([0.0, p0["q2"][w]])
        value = 0.0
        for a in range(2):
            for z in range(2):  # paper's L
                for m in range(dlm.N_M):  # paper's Z
                    d = t["r"][w, a, m, z]
                    d1 = one["r"][w, a, m, z]
                    diff = t["b"][w, a, z, m] - one["b"][w, a, z, m]
                    q1 = one["q"][w, a, z]
                    if which == 1:
                        ratio = g[a] / g1[a] * d / d1
                        value += (ratio - 1) * diff * q1 * pm_a[w, a, m] * gd1[a]
                        value += (g[a] / g1[a] - 1) * (-diff) * q1 * pm_a[w, a, m] * gd1[a]
                    else:
                        ratio = t["h"][w, m, a] / one["h"][w, m, a] * d / d1
                        value += (ratio - 1) * diff * q1 * h_w[w, m] * gd1[a]
            dq = one["q"][w, a, 1] - t["q"][w, a, 1]  # (b1 - b) at L = 1
            if which == 1:
                dv = p1["dv"][w, a] - p0["dv"][w, a]
                value += -(g[a] / g1[a]) * dq * dv * gd1[a]
                value += -(g[a] / g1[a] - 1) * (u1bar[a] - ubar[a]) * gd1[a]
                value += fifth_sign * (u1bar[a] - ubar[a]) * (gd1[a] - gd[a])
            else:
                ds = p1["ds"][w, a] - p0["ds"][w, a]
                value += s_sign * (g[a] / g1[a]) * dq * ds * gd1[a]
                value += -extra * (g[a] / g1[a] - 1) * dq * p0["ds"][w, a] * gd1[a]
                value += -(pseudo1[a] - pseudo0[a]) * (gd1[a] - gd[a])
        value += -((c1 - c) ** 2) * (expo * g1 * pseudo1).sum() * (expo * g).sum()
        value += (c1 - c) * (expo * pseudo1 * (g - g1)).sum()
        total[w] = value
    return float((t["pw"] * total).sum())


names = "gqhrbp"
cells = ["+".join(c) for k in range(len(names) + 1) for c in itertools.combinations(names, k)]
blocks = dlm.ipsi_blocks(dlm.DELTAS)
worst = {}
for cell in cells:
    nuisance = dlm.mix(truth, wrong, cell.replace("+", "").replace("p", ""))
    wp = "p" in cell
    enum = dlm.ipsi_one_step_limit(law, nuisance, dlm.DELTAS, wrong_pseudo=wp)
    for value, block in zip(enum, blocks):
        if block[1] == 1:
            variants = {"typeset": dict(fifth_sign=1.0), "fifth sign minus": dict(fifth_sign=-1.0)}
        else:
            variants = {
                "typeset": dict(fifth_sign=0.0),
                "s term minus": dict(fifth_sign=0.0, s_sign=-1.0),
                "s term minus + g*b term": dict(fifth_sign=0.0, s_sign=-1.0, extra=1.0),
                "typeset + g*b term": dict(fifth_sign=0.0, extra=1.0),
            }
        for label, kw in variants.items():
            key = (block[1], label)
            err = abs(lemma_s2(nuisance, block, wp, **kw) - value)
            worst[key] = max(worst.get(key, 0.0), err)
print("cells", len(cells), "blocks", blocks)
for key, err in sorted(worst.items()):
    print("psi%d %-12s max |closed - enumeration| = %.3e" % (key[0], key[1], err))

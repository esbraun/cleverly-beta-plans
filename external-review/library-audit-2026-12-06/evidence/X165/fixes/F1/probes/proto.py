"""Prototype r_k by monkeypatching StructuralNestedMean._check_positivity."""
import numpy as np
from cleverly.longitudinal import structural as S
from cleverly.longitudinal._blip_features import _phi, _coding

RECORD = []
_orig = S.StructuralNestedMean._check_positivity

def _wvar(x, w):
    m = np.average(x, weights=w); return np.average((x - m) ** 2, weights=w)

def patched(self, nodes, stage, data):
    w = np.asarray(data.weights, float); w = w / w.mean()
    out = []
    for node in nodes:
        t = node.time
        own = stage.z_res[(t, t)]
        phi = _phi(data, node); c = _coding(data, t)
        block = (own * w[:, None]).T @ own / data.n
        eig = S._smallest_eigenvalue(block)
        # marginal comparator M = E[w phi phi'] kron Cov_w(c) over all rows (no H, no support restriction)
        P = (phi * w[:, None]).T @ phi / data.n
        cc = c - np.average(c, axis=0, weights=w)
        Sc = (cc * w[:, None]).T @ cc / data.n
        M = np.kron(P, Sc)
        try:
            Lc = np.linalg.cholesky(M)
            Li = np.linalg.inv(Lc); gen = float(np.linalg.eigvalsh(Li @ block @ Li.T)[0])
        except np.linalg.LinAlgError:
            gen = float("nan")
        rows = []
        for k, f in enumerate(node.features):
            for l in range(node.d):
                col = k * node.d + l
                num = np.mean(w * own[:, col] ** 2)
                sup = phi[:, k] != 0
                cbar2 = _wvar(c[sup, l], w[sup]) if sup.any() else 0.0
                den_plan = np.mean(w * phi[:, k] ** 2) * cbar2
                wf = w * phi[:, k] ** 2
                den_phi2 = np.mean(wf) * _wvar(c[:, l], w)  # marginal variance over all rows
                if node.continuous:
                    cnt = int(sup.sum())
                else:
                    cnt = int(min((c[sup, l] == 1).sum(), (c[sup, l] == 0).sum()))
                rows.append((f.name, node.levels[l], num / den_plan if den_plan > 0 else np.inf,
                             num / den_phi2 if den_phi2 > 0 else 0.0, cnt))
        out.append(dict(node=t, eig=eig, gen=gen, rows=rows))
    RECORD.append(out)
    return _orig(self, nodes, stage, data)

S.StructuralNestedMean._check_positivity = patched

def show(tag, rec=None):
    rec = rec or RECORD[-1]
    for nd in rec:
        cols = "; ".join(f"{f}:{l} r={rp:.2e}/{r2:.2e} n_min={cnt}" for f, l, rp, r2, cnt in nd["rows"])
        print(f"{tag} node{nd['node']} eig={nd['eig']:.4f} gen={nd['gen']:.2e} | {cols}")

def minr(rec):
    return min(r for nd in rec for (_, _, r, _, _) in nd["rows"])

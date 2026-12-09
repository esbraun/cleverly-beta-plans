import sys, numpy as np
from tests.studies import structural_nested_mean_laws as laws
from tests.studies import canonical_structural_nested_mean as study
from cleverly.longitudinal import structural as module
class Stop(Exception): pass
rec = []
orig = module._refuse_unidentified_cells
def keff(data, node, codes, present):
    orig(data, node, codes, present)
    rows = present
    disc = [f for f in node.features if all(module._is_discrete_factor(data, g, rows) for g in f.factors)]
    if not rows.any() or not disc or node.n_levels < 2: return
    phi = np.column_stack([module._product(data, f.factors) for f in disc])[rows]
    lev = codes[rows].astype(int)
    cells, inv = np.unique(phi, axis=0, return_inverse=True); inv = np.asarray(inv).reshape(-1)
    K = node.n_levels; cnt = np.zeros((len(cells), K)); np.add.at(cnt, (inv, lev), 1)
    p = cells.shape[1]; J = np.zeros((p*(K-1),)*2)
    for ph, n in zip(cells, cnt):
        nc = n.sum(); pc = n[1:]/nc
        J += nc*np.kron(np.outer(ph, ph), np.diag(pc)-np.outer(pc, pc))
    Ji = np.linalg.pinv(J); q = 0
    for ph in cells:
        for l in range(K-1):
            e = np.zeros(K-1); e[l] = 1; v = np.kron(ph, e); q = max(q, v@Ji@v)
    rec.append(1/q)
def stop(*a, **k): raise Stop
module._refuse_unidentified_cells = keff
module._fit_nuisances = stop
n = int(sys.argv[1]); R = int(sys.argv[2])
names = sys.argv[3].split(",") if len(sys.argv) > 3 else laws.setups()
for name in names:
    mins = []
    for s in range(R):
        rec.clear()
        try: study.fit(name, laws.sample(name, n, 9000+s))
        except Stop: pass
        except Exception as e: mins.append(np.nan); continue
        mins.append(min(rec) if rec else np.inf)
    m = np.array(mins)
    print(name, n, {K: round(float(np.mean(m < K)), 4) for K in (5, 6, 8, 10, 12, 16, 20)}, f"min {np.nanmin(m):.1f} p05 {np.nanpercentile(m,5):.1f} median {np.nanmedian(m):.1f}", flush=True)

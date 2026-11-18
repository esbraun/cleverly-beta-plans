import numpy as np, sys, json
sys.path.insert(0, "/tmp/claude-0/fix9-review")
import law, grids, mm
from outlier import bin_probs, gap
from cleverly.learners.density import bin_edges, default_density_bins
def hyb(a, k, hw, m_min=20):
    e = bin_edges(a, k)
    pieces = [e[:1]]
    for lo, hi in zip(e[:-1], e[1:]):
        parts = int(np.ceil((hi - lo) / hw - 1e-9)); pieces.append(np.linspace(lo, hi, max(parts, 1) + 1)[1:])
    cand = np.unique(np.concatenate(pieces)); s = np.sort(a)
    cnt = lambda lo, hi: np.searchsorted(s, hi, "right") - np.searchsorted(s, lo, "left")
    med = np.median(a); keep = [cand[0], cand[-1]]; top = cand[-1]
    for edge in cand[-2::-1]:
        if edge <= med: break
        if cnt(edge, top) >= m_min: keep.append(edge); top = edge
    bottom = cand[0]
    for edge in cand[1:]:
        if edge >= med: break
        if cnt(bottom, edge) >= m_min: keep.append(edge); bottom = edge
    return np.unique(np.concatenate([keep, cand[(cand > bottom) & (cand < top)]]))
n = 20000
for d in range(2):
    f = law.draw(n, 777 * n + d); w1, w2, a = (f[k].to_numpy(float) for k in ("W1", "W2", "A")); c = law.c_of(w1, w2)
    k = default_density_bins(n); mask = np.ones(n, bool); mask[0] = False
    b = a.copy(); b[0] = c[0] + 25.0
    e_clean = bin_edges(a, k); h_clean = (e_clean[-1] - e_clean[0]) / k
    e_b = hyb(b, k, h_clean)
    print(json.dumps(dict(draw=d, outlier_grid_clean_h=round(gap(e_b, mm.mm_density, b, c, w1, w2, mask), 4),
          top_widths=np.round(np.diff(e_b)[-3:], 2).tolist())))

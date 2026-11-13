"""W3b: exponential bin masses on unequal widths are read back exactly with corrected secants.
Reports the max relative error by iteration count, and the two mutations."""
import json, sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import recon, mm
S = -1.3
e = np.array([0, .3, .5, 1.2, 1.4, 2.5, 2.7, 4.0])
F = lambda x: np.exp(S * x)
p = (F(e[:-1]) - F(e[1:])); p /= p.sum()
occ = np.ones(e.size - 1, bool)
true = lambda v: abs(S) * np.exp(S * v) / (F(e[0]) - F(e[-1]))


def err(fn, bins):
    out = []
    for b in bins:
        v = np.linspace(e[b], e[b + 1], 41)[1:-1]
        out.append(np.max(np.abs(fn(v) / true(v) - 1)))
    return float(max(out))


def seg(iters):
    s = recon.segment_slopes(p[None], e, occ, iters=iters)
    return lambda v: mm.mm_density(np.repeat(p[None], v.size, 0), e, v, s=np.repeat(s, v.size, 0))


out = {}
for it in (4, 10, 20, 30, 50):
    out[f"corrected_iters{it}_interior"] = err(seg(it), range(1, e.size - 2))
    out[f"corrected_iters{it}_outer"] = err(seg(it), (0, e.size - 2))
out["mutation_uncorrected_minmod_rev1"] = err(lambda v: mm.mm_density(np.repeat(p[None], v.size, 0), e, v), range(1, e.size - 2))
s = recon.segment_slopes(p[None], e, occ, iters=50)
c = recon._ell(p[None], e) - recon.phi(s * np.diff(e)[None])
m = 0.5 * (e[:-1] + e[1:]); sec = np.diff(c, axis=1) / np.diff(m)[None]
s2 = s.copy(); s2[:, -1] = sec[:, -1] * 0 + (recon._ell(p[None], e)[:, -1] - recon._ell(p[None], e)[:, -2]) / (m[-1] - m[-2])
out["mutation_outer_uncorrected_outer_secant"] = err(lambda v: mm.mm_density(np.repeat(p[None], v.size, 0), e, v, s=np.repeat(s2, v.size, 0)), (e.size - 2,))
print(json.dumps(out))

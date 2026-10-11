"""Check Kennedy Algorithm-1 form (npcausal ifvals) equals Lemma 2 + Lemma 3/4 form on the probe law."""
import itertools, importlib.util, io, contextlib
import numpy as np
spec = importlib.util.spec_from_file_location("p", "_x19_law_probe.py")
with contextlib.redirect_stdout(io.StringIO()):
    p = importlib.util.module_from_spec(spec); spec.loader.exec_module(p)
for d in (0.5, 2.0, 3.0):
    psi, *_r = p.analyse(d)
    phis = _r[5]
    cells = list(itertools.product([0, 1], repeat=6))
    out = []
    for c in cells:
        w, a1, l2, a2, l3, a3 = c
        pis = [p.pi1(w), p.pi2(w, a1, l2), p.pi3(w, a1, l2, a2, l3)]
        As = [a1, a2, a3]
        # m_t(H_t, a) tilted pseudo-outcomes R_t = sum_a q_t(a) m_t(H_t, a)
        def m1(a): return p.pl2(w, a) * R2(a, 1) + (1 - p.pl2(w, a)) * R2(a, 0)
        def R2(a1_, l2_):
            q = p.tilt(p.pi2(w, a1_, l2_), d)
            return q * m2(a1_, l2_, 1) + (1 - q) * m2(a1_, l2_, 0)
        def m2(a1_, l2_, a2_):
            pl = p.pl3(w, a1_, l2_, a2_)
            return pl * R3(a1_, l2_, a2_, 1) + (1 - pl) * R3(a1_, l2_, a2_, 0)
        def R3(a1_, l2_, a2_, l3_):
            q = p.tilt(p.pi3(w, a1_, l2_, a2_, l3_), d)
            return q * p.mu(w, a1_, l2_, a2_, l3_, 1) + (1 - q) * p.mu(w, a1_, l2_, a2_, l3_, 0)
        q1 = p.tilt(pis[0], d)
        Rs = [q1 * m1(1) + (1 - q1) * m1(0), R2(a1, l2), R3(a1, l2, a2, l3)]
        W = 1.0; total = 0.0
        for t in range(3):
            W *= (d * As[t] + 1 - As[t]) / (d * pis[t] + 1 - pis[t])
            V = (1 - d) * (As[t] * (1 - pis[t]) - (1 - As[t]) * d * pis[t]) / d
            total += W * V * Rs[t]
        total += W * p.mu(*c)
        out.append(total)
    out = np.array(out)
    print(d, "max |alg - (lemma form + psi)| =", np.max(np.abs(out - (phis + psi))))

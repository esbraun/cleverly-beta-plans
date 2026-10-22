"""X82 rev 2, B1: exact enumeration of the longitudinal placebo null on a survival panel with
censoring. Placebo: a covariate-free first-order Markov treatment trajectory, drawn
independently of the panel, then masked by the observed at-risk pattern."""
import itertools
def b(p, x): return p if x == 1 else 1 - p
def panel():  # yields (prob, record) of the ORIGINAL panel; None = nan (not at risk)
    for W, A1, C1, Y1, L2, A2, C2, Y2 in itertools.product((0, 1), repeat=8):
        p = 0.5 * b(0.3 + 0.4 * W, A1) * b(0.1 + 0.1 * A1 + 0.1 * W, C1)
        if C1: 
            if (Y1, L2, A2, C2, Y2) != (0, 0, 0, 0, 0): continue
            yield p, dict(W=W, C1=1, Y1=None, L2=None, C2=None, Y2=None, exitY=0); continue
        p *= b(0.1 + 0.2 * A1 + 0.1 * W, Y1)
        if Y1:
            if (L2, A2, C2, Y2) != (0, 0, 0, 0): continue
            yield p, dict(W=W, C1=0, Y1=1, L2=None, C2=None, Y2=None, exitY=1); continue
        p *= b(0.3 + 0.4 * A1, L2) * b(0.2 + 0.3 * L2 + 0.4 * A1, A2) * b(0.1 + 0.2 * L2, C2)
        if C2:
            if Y2: continue
            yield p, dict(W=W, C1=0, Y1=0, L2=L2, C2=1, Y2=None, exitY=0); continue
        p *= b(0.1 + 0.2 * A2 + 0.2 * L2 + 0.1 * W, Y2)
        yield p, dict(W=W, C1=0, Y1=0, L2=L2, C2=0, Y2=Y2, exitY=Y2)
def placebo_law(mutant):
    law = []
    for p, r in panel():
        for a1, a2 in itertools.product((0, 1), repeat=2):
            p1 = (0.7 if r["exitY"] else 0.3) if mutant else 0.45   # mutant: depends on the follow-up pattern
            q = p * b(p1, a1) * b(0.8 if a1 else 0.15, a2)          # persistence kept
            rec = dict(r, A1=a1, A2=a2 if r["L2"] is not None else None)  # mask after exit
            law.append((q, rec))
    return law
def P(law, cond):
    return sum(q for q, r in law if cond(r))
def risk(law, a1, a2):  # sequential g-formula (no-censoring intervention), risk by node 2
    tot = 0.0
    for W in (0, 1):
        pw = P(law, lambda r: r["W"] == W)
        base = lambda r: r["W"] == W and r["A1"] == a1 and r["C1"] == 0
        h1 = P(law, lambda r: base(r) and r["Y1"] == 1) / P(law, base)
        s = 0.0
        for L2 in (0, 1):
            atr = lambda r: base(r) and r["Y1"] == 0
            pl = P(law, lambda r: atr(r) and r["L2"] == L2) / P(law, atr)
            b2 = lambda r: atr(r) and r["L2"] == L2 and r["A2"] == a2 and r["C2"] == 0
            s += pl * P(law, lambda r: b2(r) and r["Y2"] == 1) / P(law, b2)
        tot += pw * (h1 + (1 - h1) * s)
    return tot
for mutant in (False, True):
    law = placebo_law(mutant)
    r11, r00, r10 = risk(law, 1, 1), risk(law, 0, 0), risk(law, 1, 0)
    print(f"{'mutant (A1 law depends on follow-up pattern)' if mutant else 'placebo (independent Markov)'}: "
          f"risk(always)={r11:.12f} risk(never)={r00:.12f} risk(1,0)={r10:.12f} contrast={r11 - r00:+.3e}")

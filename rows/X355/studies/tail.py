"""Chance of an empty history, and of a withheld interval, in every long-horizon cell.

    python tail.py SLUG [SIMS]

The treatment paths of the followers of one sample are multinomial counts under the exact law of
the cell.  SIMS such samples are drawn.  A plan's share in a sample is the sum, over the paths
whose last step nobody received although the path before it is held, of the chance that the plan
sends a person down that path.  B adds the shares of the plans that the estimate reads, each times
one standard deviation of the outcome, and divides by the standard error of the efficient curve at
the cell's n (n - n / V for a cross-fitted fit reads all rows, so the same counts serve).
"expected" is the chance of B >= .5 times the registered draws.
"""
import sys
import numpy as np
from tests import discrete_law_longitudinal_horizon as H
from tests.studies import long_horizon_properties as P
from tests.studies.evidence.registry import registered

SLUG, SIMS = sys.argv[1], int((sys.argv[2:] or [40_000])[0]); DRAWN = {"mix", "coin", "mixlast", "coinlast", "taper", "uniform", "mix_noprev", "mix_norot", "mix_node1", "mix_reversed"}
record = next(r for r in registered() if r.slug == SLUG); record.properties(); module = record.runner()
rng = np.random.default_rng(355)


def shares(K, m, law, n, plans):
    sup, w = H.support(K, m), H.masses(K, m, law); w = w / w.sum(); last = np.where(sup.kind == 0, sup.end - 1, sup.end)
    code, codes = np.zeros(sup.rows, int), {}
    for t in range(1, K + 1): code = code * m + np.where(last >= t, sup.arm[:, t - 1], 0); codes[t] = code
    ratio = {q: H._ratios(K, m, H.gformula(K, m, q, law), law) for q in plans}
    reach = {q: {t: np.bincount(codes[t][last >= t], (w * ratio[q][:, t - 1])[last >= t], m**t) for t in codes} for q in plans}
    follow = {t: n * np.bincount(codes[t][last >= t], w[last >= t], m**t) for t in codes}
    least = {q: min(follow[t][reach[q][t] > 1e-15].min() for t in codes) for q in plans}
    p = np.concatenate([[w[last == 0].sum()], *(np.bincount(codes[t][last == t], w[last == t], m**t) for t in codes)]); ends = np.cumsum([1, *(m**t for t in codes)])
    out = {q: np.zeros(SIMS) for q in plans}
    if min(least.values()) > 40: return out, least
    for b in range(0, SIMS, 5_000):
        size = min(5_000, SIMS - b); counts = rng.multinomial(n, p / p.sum(), size=size); here = None
        for t in range(K, 0, -1):
            low = counts[:, ends[t - 1]:ends[t]]; here = low if here is None else low + here.reshape(size, -1, m).sum(2)
            held = here.reshape(size, -1, m).sum(2) + (counts[:, ends[t - 2]:ends[t - 1]] if t > 1 else 0)
            empty = (here == 0) & np.repeat(held > 0, m, axis=1)
            for q in plans: out[q][b:b + size] += empty @ reach[q][t]
    return out, least


def report(where, K, m, law, n, reps, pairs, folds):
    plans = sorted({q for pair in pairs for q in pair if q in DRAWN})
    if not plans: return
    share, least = shares(K, m, law, n, plans); w = H.masses(K, m, law); w = w / w.sum()
    for first, second in pairs:
        read = [q for q in (first, second) if q in DRAWN]
        if not read: continue
        curve = H.eif(K, m, first, law) - (H.eif(K, m, second, law) if second else 0.0)
        B = sum(share[q] * np.sqrt((s := H.truth(K, m, q, law)) * (1 - s)) for q in read) / np.sqrt(np.sum(w * curve**2) / n)
        any_ = sum(share[q] for q in read) > 0
        print(f"{where} | {first}{' vs ' + second if second else ''} | {n} | {folds} | {reps} | {min(least[q] for q in read):.1f} | {any_.mean():.5f} | {np.quantile(B, .999):.2f} | {B.max():.2f} | {reps * np.mean(B >= .5):.2f}", flush=True)


print("cell | estimate | n | folds | draws | least expected holders | chance of an empty history | B, 99.9% | largest B | expected withheld")
for name in dir(module):
    value = getattr(module, name)
    if isinstance(value, tuple) and value and type(value[0]).__name__ == "Scenario":
        for s in value:
            pairs = [(q, "") for q in s.plans] + [(q, s.plans[0]) for q in s.plans[1:]] + list(s.paired)
            if not s.msm: report("primary " + s.name, s.K, s.m, s.law, s.n, record.replicates, pairs, s.n_folds)
        break
props = record.properties()
for f in P.fit_sets(props.TAG):
    pairs = [k for a in f.arms if not a.config.msm for k in ([(q, "") for q in a.plans] or [(a.config.first, a.config.second)])]
    for law in {a.config.law for a in f.arms}:
        report(f"{f.family} {f.name}", f.K, f.m, law, f.n, props.REPLICATES[f.family], list(dict.fromkeys(pairs)), "/".join(sorted({str(getattr(a.config, "n_folds", "")) for a in f.arms})))

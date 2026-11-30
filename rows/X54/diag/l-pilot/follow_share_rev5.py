"""Rev 5 follow-share bounds of plan 1.2 items 2 and 3 (review 4 M1, m5).

numpy only; reads no package code. Run: python follow_share_rev5.py > follow_share_rev5.txt.

Point part. The regime fit of plan 5.1 runs on the seven binary laws. For the follow share only
the covariates, the sizes and the treatment matter, so the laws reduce to five shapes:
  noV_equal    equal10, equal10_arms        10 rows, g = expit(0.3 W1 + 0.6 W2)
  noV_unequal  unequal_informative, unequal_arms   sizes uniform on 2..18, same g
  V_equal      equal10_share                10 rows, g = expit(0.3 W1 + 0.6 W2 + 0.8 V), V per cluster
  V_unequal    unequal_share                sizes 2..18, same g
  crd          equal10_crd                  10 rows, 5 treated per cluster at random
The non-static regimes of rev 5: Rule(1{W1 > t}) for t in (0.8416, 0, -0.8416), Stochastic
q_b(1 | W) = expit(b + 0.5 W1) for b in (-1.45, 0, 1.45), and the two adverse rules 1{W1 < 0} and
the propensity-index rule 1{index < 0} (index 0.3 W1 + 0.6 W2 + 0.8 V on the V laws, 0.3 W1 +
0.6 W2 on the others, so it reads only the fit's covariates). Follow share: the mean over rows of
q*(A_i | W_i).

Two bound definitions are printed at every ladder count:
  pooled    the 5th percentile of all regimes' realized follow shares pooled over the laws (rev 4);
  per-key   the smallest, over (regime, law), of that regime's own 5th percentile (rev 5).
f_min is the largest over the ladder counts. Noise readings at the rev 5 bound: each measured
regime's own draws below f_min, a neutral rule (an independent fair coin per row) below f_min, and
the constructed witness (the V-law covariates with the propensity index doubled, and the rule
1{index < 0}) at or above f_min.

LTMLE part. The panel law of plan 5.2 (treatment, L_k, censoring, and for curve outcomes the
all-cause hazard with its per-node, per-A1-level scaled latents), sizes equal40 and unequal40
(10 to 70). Follow share as rev 5 defines it (review 4 m5): a row contributes the product over the
treatment nodes it reaches of q_k(A_k | H_k) if it is uncensored through its last node, and 0 if it
is censored; a row whose event occurs at node k reaches nodes 1..k. Regimens: the measured rule
(top at node 1, then top iff L_k = 1; 1{W1 > 0} at one node), the rev 5 adverse rule (top iff
W2 < 0 at node 1, top iff L_k = 0 at node k >= 2, level 0 otherwise), the stochastic regimen
(q_k(top) = expit(0.4 + 0.8 L_k), level 0 otherwise), a neutral rule (a level drawn uniformly
per row and node, independent of the data), and the test-1 witness (the level the mechanism makes
least likely given (W2, L_k): level 0 if 0.4 W2 + 0.5 L_k > 0, else the top level). Survival and
competing designs share the all-cause hazard, so they share the follow share; they are run once as
"curve".
"""
from __future__ import annotations

import time

import numpy as np
from scipy.special import expit

t0 = time.process_time()
rng = np.random.default_rng(20261130)

# ------------------------------------------------------------------------------------------ point
POINT_LADDER = [6, 7, 8, 9, 10, 15, 20, 30, 39]
FOLD_LADDER = [8, 9, 10, 15, 20, 30, 39]
LAWS = ("noV_equal", "noV_unequal", "V_equal", "V_unequal", "crd")
REGIMES = ("rule>0.84", "rule>0", "rule>-0.84", "stoch-1.45", "stoch0", "stoch+1.45", "rule W1<0", "rule index<0")
FAVOURABLE = REGIMES[:6]
DRAWS = 4000


def point_block(law: str, J: int, R: int, scale: float = 1.0):
    """R draws of J clusters: (draw id, W1, W2, V, A, index)."""
    if law.endswith("unequal"):
        n_j = rng.integers(2, 19, size=(R, J))
    else:
        n_j = np.full((R, J), 10)
    sizes = n_j.ravel()
    cl = np.repeat(np.arange(R * J), sizes)
    draw = cl // J
    n = cl.size
    w1, w2 = rng.normal(size=(2, n))
    v = rng.normal(size=R * J)[cl] if law.startswith("V") else np.zeros(n)
    index = scale * (0.3 * w1 + 0.6 * w2 + 0.8 * v)
    if law == "crd":
        a = np.zeros(n)
        order = np.argsort(rng.random(n) + cl)  # random order within each cluster
        rank = np.empty(n, dtype=int)
        starts = np.r_[0, np.cumsum(sizes)[:-1]]
        rank[order] = np.arange(n) - np.repeat(starts, sizes)
        a = (rank < 5).astype(float)
    else:
        a = rng.binomial(1, expit(index)).astype(float)
    return draw, w1, w2, v, a, index


def follow(draw, R, a, q1):
    """Per-draw follow share of a regime with probability q1 of arm 1."""
    per_row = np.where(a == 1, q1, 1 - q1)
    return np.bincount(draw, per_row, minlength=R) / np.bincount(draw, minlength=R)


def point_shares(law: str, J: int, R: int):
    draw, w1, w2, v, a, index = point_block(law, J, R)
    out = {}
    for t, name in zip((0.8416, 0.0, -0.8416), REGIMES[:3]):
        out[name] = follow(draw, R, a, (w1 > t).astype(float))
    for b, name in zip((-1.45, 0.0, 1.45), REGIMES[3:6]):
        out[name] = follow(draw, R, a, expit(b + 0.5 * w1))
    out["rule W1<0"] = follow(draw, R, a, (w1 < 0).astype(float))
    out["rule index<0"] = follow(draw, R, a, (index < 0).astype(float))
    out["neutral"] = follow(draw, R, a, rng.binomial(1, 0.5, size=a.size).astype(float))
    return out


# population figures on the V law (4e6 rows): treated share, follow share, E[1 / g(d(W) | W)]
n = 4_000_000
w1, w2, v = rng.normal(size=(3, n))
idx = 0.3 * w1 + 0.6 * w2 + 0.8 * v
g = expit(idx)
print("point, V law population (treated share, follow share, E[1/g(d|W)]):")
for name, q in (("Static(1)", np.ones(n)), ("rule W1>0", (w1 > 0) * 1.0), ("rule W1<0", (w1 < 0) * 1.0),
                ("rule index<0", (idx < 0) * 1.0), ("witness 1{2 index<0} on doubled law", (idx < 0) * 1.0)):
    gg = expit(2 * idx) if name.startswith("witness") else g
    fs = np.mean(q * gg + (1 - q) * (1 - gg))
    iw = np.mean(q / gg + (1 - q) / (1 - gg))
    print(f"  {name:38s} treated {q.mean():.3f}  follow {fs:.3f}  E[1/g] {iw:.3f}")
idx0 = 0.3 * w1 + 0.6 * w2
g0 = expit(idx0)
print(f"  {'rule index<0 on the laws without V':38s} treated {np.mean(idx0 < 0):.3f}  follow "
      f"{np.mean(np.where(idx0 < 0, g0, 1 - g0)):.3f}")
del w1, w2, v, idx, g, idx0, g0

pooled_q5, perkey_q5, which = {}, {}, {}
store = {}
for J in POINT_LADDER:
    pooled = []
    best = (np.inf, None)
    for law in LAWS:
        s = point_shares(law, J, DRAWS)
        store[(law, J)] = s
        for r in REGIMES:
            pooled.append(s[r])
            q = float(np.quantile(s[r], 0.05))
            if q < best[0]:
                best = (q, (r, law))
    pooled_q5[J] = float(np.quantile(np.concatenate(pooled), 0.05))
    perkey_q5[J], which[J] = best
f_pool = max(pooled_q5.values())
f_min = max(perkey_q5.values())
f_min_fold = max(perkey_q5[J] for J in FOLD_LADDER)
print("\npoint 5th percentiles by count (pooled over regimes and laws | smallest per (regime, law)):")
for J in POINT_LADDER:
    print(f"  J={J:<2d} pooled {pooled_q5[J]:.3f} | per-key {perkey_q5[J]:.3f} ({which[J][0]}, {which[J][1]})")
print(f"point f_min: rev 4 pooled definition {f_pool:.3f}; rev 5 per-key definition {f_min:.3f} "
      f"(in-sample, stacked ladder), {f_min_fold:.3f} (fold-evaluated ladder; the same draws)")
print(f"share of the rule index<0 draws on the V laws below the pooled bound {f_pool:.3f}: " + ", ".join(
    f"J{J} {np.mean(np.r_[store[('V_equal', J)]['rule index<0'], store[('V_unequal', J)]['rule index<0']] < f_pool):.2f}"
    for J in (6, 10, 39)))

print(f"\npoint noise at the rev 5 bound f_min = {f_min:.3f}:")
for J in POINT_LADDER:
    fav = np.concatenate([store[(law, J)][r] for law in LAWS for r in FAVOURABLE])
    w1lt = np.concatenate([store[(law, J)]["rule W1<0"] for law in LAWS])
    idxr = np.concatenate([store[(law, J)]["rule index<0"] for law in LAWS])
    worst_key = max(float(np.mean(store[(law, J)][r] < f_min)) for law in LAWS for r in REGIMES)
    neu = np.concatenate([store[(law, J)]["neutral"] for law in LAWS])
    print(f"  J={J:<2d} measured draws below f_min: favourable six {np.mean(fav < f_min):.4f}, rule W1<0 "
          f"{np.mean(w1lt < f_min):.4f}, rule index<0 {np.mean(idxr < f_min):.3f}, largest (regime, law) "
          f"{worst_key:.3f}; neutral rule below f_min {np.mean(neu < f_min):.4f}")
for J in POINT_LADDER:
    draw, w1, w2, v, a, index = point_block("V_equal", J, DRAWS, scale=2.0)
    wit_e = follow(draw, DRAWS, a, (index < 0).astype(float))
    draw, w1, w2, v, a, index = point_block("V_unequal", J, DRAWS, scale=2.0)
    wit_u = follow(draw, DRAWS, a, (index < 0).astype(float))
    print(f"  J={J:<2d} constructed witness (doubled index) at or above f_min: equal {np.mean(wit_e >= f_min):.4f}, "
          f"unequal {np.mean(wit_u >= f_min):.4f}")

# ------------------------------------------------------------------------------------------ LTMLE
IN_LADDER = list(range(6, 21)) + [30, 39]
X_LADDER = list(range(4, 21)) + [30, 39]
L_DRAWS = 1000


def level_probs(x, levels):
    """Known treatment probabilities, proportional to exp{(j - (l-1)/2) x}."""
    j = np.arange(levels) - (levels - 1) / 2
    e = np.exp(np.outer(x, j))
    return e / e.sum(axis=1, keepdims=True)


def panel_block(K, levels, censored, curve, J, R, size_law):
    if size_law == "equal40":
        n_j = np.full((R, J), 40)
    else:
        n_j = rng.integers(10, 71, size=(R, J))
    sizes = n_j.ravel()
    cl = np.repeat(np.arange(R * J), sizes)
    draw = cl // J
    n = cl.size
    top = levels - 1
    w1, w2 = rng.normal(size=(2, n))
    alive = np.ones(n, dtype=bool)      # still under follow-up (no event, not censored)
    uncens = np.ones(n, dtype=bool)
    reg = ("rule", "adverse", "stochastic", "neutral", "witness")
    prod = {r: np.ones(n) for r in reg}
    a_prev = np.zeros(n)
    a1 = None
    for k in range(1, K + 1):
        if k == 1:
            lk = np.zeros(n)
        else:
            lk = rng.binomial(1, expit(-0.3 + 0.5 * w1 + 0.6 * a_prev / top)).astype(float)
        x = 0.4 * w2 + 0.5 * lk
        p = level_probs(x, levels)
        u = rng.random(n)
        a = (u[:, None] > np.cumsum(p, axis=1)).sum(axis=1).astype(float)
        a = np.minimum(a, top)
        if a1 is None:
            a1 = a.copy()
        if K == 1:
            d_rule = np.where(w1 > 0, top, 0)
        else:
            d_rule = np.full(n, top) if k == 1 else np.where(lk == 1, top, 0)
        d_adv = np.where(w2 < 0, top, 0) if k == 1 else np.where(lk == 0, top, 0)
        d_wit = np.where(x > 0, 0, top)
        d_neu = rng.integers(0, levels, size=n)
        rows = np.arange(n)
        q_obs = {
            "rule": (a == d_rule) * 1.0,
            "adverse": (a == d_adv) * 1.0,
            "witness": (a == d_wit) * 1.0,
            "neutral": (a == d_neu) * 1.0,
        }
        qs = expit(0.4 + 0.8 * lk)
        q_obs["stochastic"] = np.where(a == top, qs, np.where(a == 0, 1 - qs, 0.0))
        for r in reg:
            prod[r] = np.where(alive, prod[r] * q_obs[r], prod[r])
        if censored:
            c = rng.binomial(1, expit(-2.5 + 0.3 * w1 + 0.3 * lk)).astype(bool) & alive
            uncens &= ~c
            alive &= ~c
        if curve:
            b = 0.2 if k == 1 else -1.5
            h = expit(b + 0.4 * w1 + 0.3 * w2 - 0.4 * a / top + 0.3 * lk)
            # one scaled latent per cluster, node and A1 level: u = s v
            lat = (rng.choice([-1.0, 1.0], size=(R * J, levels)) * rng.uniform(0.5, 1.0, size=(R * J, levels)))
            uu = lat[cl, a1.astype(int)]
            h = h + 0.95 * uu * np.minimum(h, 1 - h)
            ev = (rng.random(n) < h) & alive
            alive &= ~ev
        a_prev = a
        del rows
    counts = np.bincount(draw, minlength=R)
    return {r: np.bincount(draw, prod[r] * uncens, minlength=R) / counts for r in reg}


print("\nLTMLE follow shares: per design, population (equal40, 39 clusters, mean over draws) and the rev 5 bound")
print("  f_min(key) = largest over the family's ladder of the smallest, over the kind's measured regimens and size laws,")
print("  of the 5th percentile; rule key over {rule, adverse}, stochastic key over {stochastic}.")
summary = []
for outcome in ("end", "curve"):
    for K in ((1, 2, 3) if outcome == "end" else (2, 3)):
        for levels in (2, 3):
            for censored in (False, True):
                q5 = {}
                pop = None
                res39 = {}
                for J in sorted(set(IN_LADDER) | set(X_LADDER)):
                    per = {}
                    for size_law in ("equal40", "unequal40"):
                        s = panel_block(K, levels, censored, outcome == "curve", J, L_DRAWS if J < 30 else L_DRAWS // 2, size_law)
                        per[size_law] = s
                    q5[J] = {r: min(float(np.quantile(per[sl][r], 0.05)) for sl in per) for r in ("rule", "adverse", "stochastic")}
                    if J == 39:
                        res39 = per
                        pop = {r: float(np.mean(per["equal40"][r])) for r in per["equal40"]}
                bounds = {}
                for fam, ladder in (("in", IN_LADDER), ("x", X_LADDER)):
                    bounds[(fam, "rule")] = max(min(q5[J]["rule"], q5[J]["adverse"]) for J in ladder)
                    bounds[(fam, "rule_rev4")] = max(q5[J]["rule"] for J in ladder)
                    bounds[(fam, "stochastic")] = max(q5[J]["stochastic"] for J in ladder)
                fr = bounds[("x", "rule")]
                fr4 = bounds[("x", "rule_rev4")]
                noise = {}
                for J in (4, 10, 39):
                    per = {}
                    for size_law in ("equal40", "unequal40"):
                        per[size_law] = panel_block(K, levels, censored, outcome == "curve", J, L_DRAWS // 2, size_law)
                    cat = {r: np.concatenate([per[sl][r] for sl in per]) for r in per["equal40"]}
                    noise[J] = (float(np.mean(cat["rule"] < fr)), float(np.mean(cat["adverse"] < fr)),
                                float(np.mean(cat["neutral"] < fr)), float(np.mean(cat["neutral"] < fr4)),
                                float(np.mean(cat["witness"] >= fr)))
                tag = f"({K}, {levels}, {'censored' if censored else 'none'}, {outcome})"
                print(f"  {tag:28s} pop rule {pop['rule']:.3f} adverse {pop['adverse']:.3f} stoch {pop['stochastic']:.3f} "
                      f"neutral {pop['neutral']:.3f} witness {pop['witness']:.3f} | f_min rule (cross-fitted, in-sample) "
                      f"{fr:.3f}, {bounds[('in', 'rule')]:.3f} [rev 4 rule only {fr4:.3f}]; stochastic {bounds[('x', 'stochastic')]:.3f}")
                for J in (4, 10, 39):
                    r_, a_, n_, n4, w_ = noise[J]
                    print(f"      J={J:<2d} below rule f_min: rule {r_:.3f} adverse {a_:.3f} neutral {n_:.3f} "
                          f"(rev 4 bound {n4:.3f}); witness at or above {w_:.3f}")
                summary.append((tag, noise))
worst = {J: tuple(max(s[1][J][i] for s in summary) for i in range(5)) for J in (4, 10, 39)}
print("LTMLE worst over designs: " + "; ".join(
    f"J={J}: rule below {w[0]:.3f}, adverse below {w[1]:.3f}, neutral below {w[2]:.3f} (rev 4 bound {w[3]:.3f}), witness at or above {w[4]:.3f}"
    for J, w in worst.items()))
print(f"cpu {time.process_time() - t0:.0f} s")

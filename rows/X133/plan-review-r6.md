# X133 plan review, round 6

**Verdict: amend then implement.** Round 5's blocker is closed, and step 5 is the right quantity with the right signs. No wrong proof and no wrong limit claim was found. Two majors remain. Step 5 blocks the rejection in 0.12 to 0.56 of draws of ten ordinary designs with a real violation
(normal noise with a small arm, or a moderately skewed outcome), and the plan says that it costs nothing. And a law with one extreme value per 1,250 rows still makes the shipped rule reject 0.16 of draws, so the plan's "hardest input, 0.0042" and its end condition need new text.

Read: rev 6, plans commit `7f9e9f1c880d22fe3f6beb74ec5082db3167e15a`, as a diff from `92653f1ffba09e78cbd11f164a22af6a7a979837`. Library: cleverly-tmle `eccc61e2`, as the plan cites it. Only round 5's fixes and the statements they touch were read.

New findings: 0 blockers, 2 majors, 2 minors, 1 nit. Of round 5's 5 findings, all 5 are closed.

"Python" is `/home/user/cleverly-tmle/.venv/bin/python -B -W ignore` with one BLAS thread, run in one folder that holds the appendix scripts.

## Round 5's findings

| finding | closed? | why |
| --- | --- | --- |
| 1, blocker: the counts miss combinations of columns | yes | Step 5 counts the two combinations that carry the statistic's noise (`hajek.py`). Round 5's laws give 0 with it and 0.09 to 0.37 without it. I reproduce cells 57, 61, 70, 72, 77 and 81 to four digits. What is left is a different cause (new finding 2) |
| 2, minor: L8's outcome bounds | yes | ±5,000 is declared, and the design test checks the draws of the run. The chance that any of 40 million outcomes leaves it is about 0.01 |
| 3, minor: step 4 flattens the others first | yes | A covariate whose own line exceeds the leverage limit leaves before the budget (pilot `alone`) |
| 4, minor: more covariates than training rows | yes | The regression takes at most a fifth as many columns as the smallest arm has training rows |
| 5, nit: L8 only tests a refusal | yes | Cell 57: refused 0.123, blocked 0.424, combined 0 |

## New findings

### 1. Major: step 5 blocks real rejections in ordinary designs, and the plan says that it does not

Section 2a.1 says "No rejection is blocked", 2a.3 says "ordinary designs count 170 or more", and round 5's remediation table says "Power is unchanged". That holds for the one design tried: normal noise, half treated. `Python pow7.py` (200 draws a line, five covariates, nuisances as in `pilot.py`, `δ = 0.75`)
gives, as shares of all draws:

| design, ridge learners | n | K | passes the threshold | **blocked by step 5** | median outcome count (limit 50) | blocked, unseen term as three events | blocked, no unseen term |
| --- | --- | --- | --- | --- | --- | --- | --- |
| normal noise, ATE, 25% treated | 5,000 | 5 | 1.00 | **0.35** | 54 | 0.01 | 0.01 |
| normal noise, ATE, 25% treated | 2,500 | 2 | 1.00 | **0.22** | 61 | 0.01 | 0.01 |
| normal noise, ATE, 14% treated | 5,000 | 2 | 1.00 | **0.18** | 64 | 0.00 | 0.00 |
| normal noise, arm mean, half treated | 5,000 | 10 | 0.97 | **0.12** | 60 | 0.00 | 0.00 |
| gamma outcome, shape 4 (skewness 1) | 5,000 | 2 | 0.99 | **0.17** | 80 | 0.01 | 0.01 |
| gamma outcome, shape 2 (skewness 1.4) | 5,000 | 2 | 0.94 | **0.34** | 64 | 0.05 | 0.02 |
| gamma outcome, shape 1 (skewness 2) | 5,000 | 2 | 0.77 | **0.40** | 47 | 0.05 | 0.04 |
| lognormal noise, log SD 0.5 (skewness 1.8) | 5,000 | 2 | 0.98 | **0.12** | 89 | 0.01 | 0.00 |
| lognormal noise, log SD 0.7 (skewness 2.9) | 5,000 | 2 | 0.84 | **0.56** | 42 | 0.01 | 0.01 |
| zero for about half the rows, else lognormal (log SD 0.7) | 5,000 | 2 | 0.62 | **0.40** | 43 | 0.01 | 0.01 |
| normal, ATE, half treated | 5,000; 2,500 | 5 | 1.00 | 0.00 | 239; 99 | 0.00 | 0.00 |
| binary, base rate 0.18, 25% treated | 5,000 | 5 | 0.10 | 0.00 | 89 | 0.00 | 0.00 |
| gamma outcome, shape 2 (`ridge0.1`) | 50,000 | 2 | 1.00 | 0.01 | 765 | 0.00 | 0.00 |

`Python pow6.py` adds binary outcomes (base rates 0.18 and 0.08, half treated, `K = 2` and 5) with nothing blocked, and a nearest-neighbour fit with weaker overlap, where the propensity count falls to 51 at the tenth percentile and 0.10 is blocked. These are large violations: the statistic is 4 to 6 SE on most of the lines above.

**Cause.** The last two columns show it. The unseen term is one event with three times the arm's largest squared residual, so it enters the fourth-moment sum as 9 times that value squared. For normal noise the largest squared residual of an arm is already about 12 times the variance. The term then swamps an arm with a few hundred to a thousand rows. Its stated reason
is **three** expected events. Three events of the largest size give 3 there, not 9.

**Remediation.** Any of these closes it; a choice is needed.

- Enter the unseen term as three separate events, not one. Blocks fall to 0.05 or less. A region with no seen noise still counts about 9, so it is still blocked. `brk6.py` with `div=1/3` on round 5's laws: rare 2 events 0; rare 1 event 0; skewed log SD 2.5, SD 0.15 gives 0; the same, SD 1 with three more covariates, 0. The cost is on the rare laws with five more covariates:
  0.0132 instead of 0.0018 (2 events) and **0.0367** instead of 0.0018 (1 event). Keeping the single lump for two-valued outcomes, where it blocked nothing in the designs tried, and three events otherwise, keeps both.
- Or keep the rule, and state this table in 2a.1, in the docs and in the Blocked text.
- In both cases correct the three sentences above, and add ordinary designs with a minority arm and with a moderately skewed outcome to the `power` command and to P1 or D2. No cell of section 5 would show overblocking today: L7 and L8 pass when step 5 blocks everything, and P1 is the easy design.

### 2. Major: an extreme value that the sample happens to miss still gives rates well above 0.05, and the plan's text calls 0.0042 the hardest

**The law** (`spike` in `brk6.py`). The errors sit in a level that half the rows hold. Its outcome noise is normal with SD 0.4, and on average one treated row of the whole sample carries a value `M` above the rest. Elsewhere the noise is normal with SD 1. Half treated, `ĝ = 0.1` against 0.5, two folds, 5,000 rows, fixed nuisances.
In 0.37 of samples the value does not occur. The residuals then look normal, all counts pass, and the unseen term is too small. If the value occurs, step 1 refuses.

`Python brk6.py "law='spike',s=.5,sd=.4,lam=1,M=...,tp=8,frac=...,n=5000,K=2,g=.5,full=0"`; `frac` scales `CS` below the boundary.

| `M` | `CS` in population SEs | **combined, shipped** (SE) | rate of rejections with the null true by the reported SE | interval with true nuisances covers |
| --- | --- | --- | --- | --- |
| 25 | 0.75 | **0.0975** (0.007) | 0 | 0.948 |
| 30 | 0.75 | **0.159** (0.006) | 0 | 0.941 |
| 35 | 0.75 | **0.225** (0.009) | 0 | 0.936 |
| 35 | 0.26 | **0.060** (0.005) | **0.060** | 0.936 |
| 40 | 0.23 | **0.088** (0.004) | **0.088** | 0.923 |
| 45 | 0.22 | **0.134** (0.008) | **0.134** | 0.914 |

With `frac` 0.35 or less the null holds against the reported SE in every draw, so the last three rows are failures under **both** readings. The interval with true nuisances is sound at `M` of 35 or less and mildly low above it. The other variants: `ĝ = 0.31` against 0.8 gives 0.1075; the level with its own column gives 0.2275, so the coding does not matter;
50,000 rows (`M = 100`) gives 0.062. A smooth version, normal noise plus lognormal noise of log SD 2.5 (`mix`), gives at most 0.020.

**Which kind.** This is a finite-sample excess of the kind the plan discloses: "Skewed noise whose large values have not occurred in the sample cannot be seen by any check." It is not a wrong limit claim. At a fixed law the value occurs many times as `n` grows. The law is extreme: one row in 1,250 at 25 to 45 SDs of the ordinary noise. No check on the data can repair it.
It is a major, not a minor, because the rate is large and because two statements do not survive it:

- 2a.4 ends the row when "a law inside the null, with overlap and `k` within the default budget" makes the rule reject more than `alpha` and "no change of variance or budget repairs it". This law does that. 2.4 already says that no test of this form keeps its level at every law and finite `n`, so the condition as written is always met.
- 2a.3's "Hardest inputs under the shipped rule: ... 0.0042", which the docs are to follow.

**Remediation.** Text only.

- Reword the end condition: a fixed law at which the rate stays above `alpha` as `n` grows, or a law with noise that the sample shows.
- Give this law and its rates in 2a.3 under "What the checks do not promise", and name it as the hardest input. State the rate in the docs, not only that such noise "cannot be seen".
- Report the law as an ungated line of D1, with both readings of the null. It must not be a gate.

### 3. Minor: L7 cannot detect a missing unseen term

With two events the level is empty over both folds in only 0.02 of samples. `Python brk6.py "law='refrare',s=.75,q=...,tp=8,un=0,R=4000,n=5000,K=2,g=.5,full=0"` removes the term:

| events per fold and arm | combined, no step 5 | combined, step 5 without the unseen term | combined, shipped |
| --- | --- | --- | --- |
| 2 (L7) | 0.0995 | **0.0185**, passes L7's gate | 0 |
| 1 | 0.139 | **0.139**, fails it | 0 |

So a build that forgets the term passes the study. W13 has a unit case for it, which is why this is minor. Remediation: use one event per fold and arm in L7 and M2. M2 then expects 0.13, further above its gate.

### 4. Minor: statements that disagree after the change

- 2.4 ("reached 0.43") and 2a.3 ("up to 0.43 where noise is very skewed") give the largest single fold tail. `Python pilot_dictionary.py 0.07 57 58` prints **0.4752** for the curved cost law, a law of the same section.
- 2.3 says that the worst fold tail at the limit of the checks is 2.2 times nominal. 2a.3 now says up to 3 times (20 events, 0.037). Section 5's reason for a fold-tail gate on ordinary laws is not affected.
- 2.5, step 5 says "the arm's largest squared residual". For the second sum the pilot takes the largest `c²` over **all** rows, treated or not. Its "typical value of the combination" `Σf⁴/Σf²` is a typical value of its **square**. An implementer who follows the text would build something else.
- Section 7 lists nothing about a blocked rejection for the user guide, though 2a.3 says that the docs explain it. Section 3 gives `_product_rate_item` `WARNING` on a rejection and `COMPLETED` otherwise, so `assess` would show a blocked rejection like an ordinary non-rejection. Say which status it gets, and that its text says "blocked".

### 5. Nit: a sentence in 2.5

"An outcome whose skewed noise covariates explain linearly is often refused at step 1" reads as if covariates explain noise. The law meant is skewed noise behind a signal that is linear in the covariates.

## Checks with no finding

- **The two combinations and their signs.** Write `f = z'Σ̂⁻¹E[z c]` and `h = z'Σ̂⁻¹E[z x]`. The first-order term of `T` given the training rows is `x f + c h − R f h`, summed over arms with their signs. With `x = R(b̂ − Y)` and `h` the projection of `b̂ − b`, `x f − R f h` is `−u f`, where `u` is the outcome residual. That leaves `−u f + c h`, the plan's two sums.
  `Python hajek.py` holds the training fold fixed and draws 3,000 evaluation folds, ATE, errors partly outside the span:

```
errors 0.03 1.5 | SD of T 0.02093, of the two-part sum 0.02036 (u part 0.02036, c part 0.00024), mean s 0.02057 | correlation with T: sum 0.992, u - c 0.991, arm sign flipped -0.135
errors 0.3 0.1 | SD of T 0.00371, of the two-part sum 0.00307 (u part 0.00136, c part 0.00273), mean s 0.00427 | correlation with T: sum 0.752, u - c -0.416, arm sign flipped 0.582
errors 0.15 0.4 | SD of T 0.00615, of the two-part sum 0.00570 (u part 0.00549, c part 0.00133), mean s 0.00648 | correlation with T: sum 0.910, u - c 0.820, arm sign flipped -0.016
```

  The rest is the degenerate part, which is large only where both errors are small. The arm sign matters, and the pilot has it. The minus sign on `u` does not matter, because the two sums are counted apart. The matrix is the training fold's, `mean of R z z'` over training rows, as in the statistic.
- **`direction_counts` and `readable`.** They do what 2.5 says, apart from the wording in finding 4: both expectations on the fold, sums over all rows, scaling by `n_v/n`, the smaller of two counts against `r_n/2`, every fold. `power_one` computes the check in every draw but counts a block only above the threshold.
- **It may only block.** Right. The set of rejecting draws can only shrink, and no reported number changes. Asking only above the threshold changes no decision, and it stops needless refusals. A blocked call says something about the data, but not about the null, and the text says so.
- **Outcome error outside the dictionary.** `u` lets `b̂` have a free coefficient, so a spiky `b̂` can hide from the count. Its part of the noise is at most of order `CS/√n`, so this cannot move the level.
- **The pilot's numbers.** Cells 57, 61, 70, 72, 77 and 81 and all seven `power` lines reproduce exactly (0.09, 1, 0.69, 1, 1, 0, 0.99).
- **Zero-inflated costs** (`zinf`): refused in nearly every draw, combined at most 0.0005.
- **Moderate skewness in the left-out level** (log SD 1.2 and 1.5, SD 1): 0.0010 and 0.
- **M2 and M3** fail for the right reason: only step 5 differs, and 0.09 and 0.42 are far above the gate at 8,000 draws. The sizes hold.
- **Not tried.** The public `TMLE` call; learned nuisances on the laws of finding 2; the 50,000-row cells of 2a.3; `dependent`.

## Appendix: scripts

`run.sh` sets `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1`. Arguments are quoted strings, one per line of output.

`brk6.py`

```python
import sys, numpy as np
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X133")
from concurrent.futures import ProcessPoolExecutor
from pilot import critical, third_order
import pilot_dictionary as pd, inspect
exec(inspect.getsource(pd.direction_counts).replace('(w**2).sum()', '((w**2).sum() - (1 - DIV) * sum(x*x for x in unseen))'), pd.__dict__)
from pilot_dictionary import dictionary, readable

def dummies(c, full):
    return np.c_[c == 0, c == 1, c == 2][:, 0 if full else 1:] * 1.0

# each law: (n, rng) -> X, A, Y, b, g, h ; errors: bhat = b + t h, 1/ghat = 1/g + tp h, so CS is an equality
def refrare(a, n, rng):      # 3-level category; level 0 has share s, outcome rate q; coin flips elsewhere
    s, q, g, full = a["s"], a["q"], a["g"], a["full"]
    c = np.where(rng.random(n) < s, 0, 1 + (rng.random(n) < .5)); h = (c == 0) * 1.
    X = np.c_[dummies(c, full), rng.random((n, a.get("d", 0)))]
    b = np.where(c == 0, q, .5); G = np.full(n, g)
    return X, (rng.random(n) < G) * 1., (rng.random(n) < b) * 1., b, G, h

def refquiet(a, n, rng):     # level 0 has share s and noise SD a["sd"]; SD 1 elsewhere
    c = np.where(rng.random(n) < a["s"], 0, 1 + (rng.random(n) < .5)); h = (c == 0) * 1.
    X = np.c_[dummies(c, a["full"]), rng.random((n, a.get("d", 0)))]; G = np.full(n, a["g"]); b = 0 * h
    return X, (rng.random(n) < G) * 1., np.where(h == 1, a["sd"], 1.) * rng.normal(size=n), b, G, h

def refskew(a, n, rng):      # level 0: centred lognormal noise, SD a["sd"]; normal SD 1 elsewhere
    c = np.where(rng.random(n) < a["s"], 0, 1 + (rng.random(n) < .5)); h = (c == 0) * 1.; q = a["q"]
    X = np.c_[dummies(c, a["full"]), rng.random((n, a.get("d", 0)))]; G = np.full(n, a["g"]); b = 0 * h
    e = (np.exp(q * rng.normal(size=n)) - np.exp(q * q / 2)) / np.sqrt((np.exp(q * q) - 1) * np.exp(q * q))
    return X, (rng.random(n) < G) * 1., np.where(h == 1, a["sd"] * e, a.get("other", 1.) * rng.normal(size=n)), b, G, h

def overlap(a, n, rng):      # share s has g = a["glow"] and quiet outcomes; both errors constant
    r = (rng.random(n) < a["s"]) * 1.; X = np.c_[r, rng.random((n, a.get("d", 0)))] if not a.get("hid") else rng.random((n, 2))
    if a.get("hid"): r = ((X < a["s"]**.5).all(1)) * 1.
    G = np.where(r == 1, a["glow"], a["g"]); b = 0 * r
    return X, (rng.random(n) < G) * 1., np.where(r == 1, a["sd"], 1.) * rng.normal(size=n), b, G, 0 * r + 1

def middle(a, n, rng):       # the same with nested indicators (stage >= 1, stage >= 2); the region is stage 1
    X, A, Y, b, G, h = refrare(a, n, rng); c = np.where(h == 1, 1, 2 * X[:, 0])
    return np.c_[c >= 1, c >= 2] * 1., A, Y, b, G, h

def spike(a, n, rng):        # level 0 (share s): normal noise SD sd plus a spike of size M with probability lam/(n s g) ; SD other elsewhere
    c = np.where(rng.random(n) < a["s"], 0, 1 + (rng.random(n) < .5)); h = (c == 0) * 1.; N = a["n"]
    X = np.c_[h[:, None] if a.get("own") else dummies(c, a["full"]), rng.random((n, a.get("d", 0)))]; G = np.full(n, a["g"]); b = 0 * h
    r = a["lam"] / (N * a["s"] * a["g"]); e = a["sd"] * rng.normal(size=n) + a["M"] * ((rng.random(n) < r) - r)
    return X, (rng.random(n) < G) * 1., np.where(h == 1, e, a.get("other", 1.) * rng.normal(size=n)), b, G, h

def mix(a, n, rng):          # level 0: normal noise SD sd plus centred lognormal noise (log SD q, SD big)
    X, A, Y, b, G, h = refskew(a | dict(sd=a["big"], full=0), n, rng)
    return (h[:, None] if a.get("own") else X), A, Y + h * a["sd"] * rng.normal(size=n), b, G, h

def zinf(a, n, rng):         # level 0: a cost that is 0 but for a share r, lognormal (log SD q) there, plus normal noise; b is the mean
    c = np.where(rng.random(n) < a["s"], 0, 1 + (rng.random(n) < .5)); h = (c == 0) * 1.; q = a["q"]
    X = np.c_[h[:, None] if a.get("own") else dummies(c, a["full"]), rng.random((n, a.get("d", 0)))]; G = np.full(n, a["g"])
    r = np.where(h == 1, a["r"], a["r2"]); m = np.exp(q * q / 2); Y = (rng.random(n) < r) * np.exp(q * rng.normal(size=n)) / m
    return X, (rng.random(n) < G) * 1., Y, r * 1., G, h

LAWS = {f.__name__: f for f in (refrare, refquiet, refskew, overlap, middle, spike, zinf, mix)}

def run(j):
    a, seed, R = j; law = LAWS[a["law"]]; n, K, tp, ate = a["n"], a["K"], a["tp"], a.get("ate", 0)
    arms = lambda A, b, g, h, t: [(1, A, b + t * h, 1 / g + tp * h, 1 / g, g)] + ([(-1, 1 - A, b - t * h, 1 / (1 - g) + a["tp0"] * h, 1 / (1 - g), 1 - g)] if ate else [])
    ic = lambda Y, L: sum(s * (B * p * (Y - m) + m) for s, B, m, p, _, _ in L)
    X, A, Y, b, g, h = law(a, 1000000, np.random.default_rng(5)); t = .001
    size = sum(abs(tp if s > 0 else a["tp0"]) * np.mean(G * h * h) for s, _, _, _, _, G in arms(A, b, g, h, 0))
    for _ in range(60): t = .5 * t + .5 * a.get("frac", 1.) * .75 * ic(Y, arms(A, b, g, h, t)).std() / n**.5 / size
    theta = 0 if ate else b.mean(); z = critical(K); out = []; rng = np.random.default_rng([seed, n, 77]); pd.VETO = a.get('veto', .5); pd.DIV = a.get('div', 1.); pd.UNSEEN = a.get('un', 3)
    for _ in range(R):
        X, A, Y, b, g, h = law(a, n, rng); L = arms(A, b, g, h, t)
        se = ic(Y, L).std(ddof=1) / n**.5
        o = sum(s * (B * p * (Y - m) + m) for (s, B, _, _, p, _), m in zip(L, (b, b)))
        cover = abs(o.mean() - theta) < 1.96 * o.std(ddof=1) / n**.5
        fold = rng.permutation(np.arange(n) % K); T, S, k, kept = [], [], 0, []
        for v in range(K):
            e, tr = fold == v, fold != v; Z = dictionary(X, tr, [x[1] for x in L], e.sum(), .07, Y)
            if Z is None: break
            kept.append((Z, e, tr))
            th, V = third_order(Z[e], [(s, B[e], B[e] * (m - Y)[e], B[e] * p[e] - 1, (Z[tr] * B[tr][:, None]).T @ Z[tr] / tr.sum()) for s, B, m, p, _, _ in L])
            T.append(th); S.append(V**.5); k = Z.shape[1]
        null = size * t <= .75 * se
        if Z is None: out.append((0, 0, null, 0, cover, 1, 0, null*0, np.nan)); continue
        over = abs(np.mean(T)) > .75 * se + z * np.mean(S); rej = over and all(readable(*f, [x[:4] for x in L], Y) for f in kept)
        out.append((abs(T[0]) > .75 * se + z * S[0], rej, null, rej and null, cover, 0, over and not rej, over, k))
    return out

if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        for c in sys.argv[1:]:
            a = eval("dict(" + c + ")"); R = a.get("R", 2000)
            o = np.array(sum(pool.map(run, [(a, s, R // 4) for s in range(4)]), []))
            m = o[:, :8].mean(0)
            print(c, "| fold %.4f combined %.4f null(rep SE) %.3f both %.4f | oracle cover %.3f refused %.3f blocked %.4f without step 5 %.4f k %.1f" % (*m, np.nanmean(o[:, 8])), flush=True)
```

`pow6.py`

```python
# power of the shipped rule and what step 5 blocks, on ordinary designs with learned nuisances and a real violation
import sys, numpy as np
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X133")
from concurrent.futures import ProcessPoolExecutor
import pilot
from pilot import critical, third_order
from pilot_dictionary import dictionary, direction_counts, rows_needed
def one(j):
    a, seed = j; n, K = a["n"], a["K"]; rng = np.random.default_rng([seed, n, K, 6])
    X = rng.random((n, 5)); C = X - .5; w = .6 * np.sin(2 * np.pi * X[:, 3]); o = a.get("ov", 1.)
    ex = lambda v: 1 / (1 + np.exp(-v))
    g = ex(a.get("sh", 0) + o * (1.2 * C[:, 0] + 1.2 * C[:, 1] - C[:, 2] + w)); A = (rng.random(n) < g) * 1.
    mu = 1.5 * C[:, 0] + C[:, 1] - C[:, 2] + w + .5 * C[:, 4] + .4 * A
    y = a["y"]
    if y == "normal": Y = mu + rng.normal(size=n)
    elif y == "bin": Y = (rng.random(n) < ex(a["b0"] + mu)) * 1.
    elif y == "logn": q = a["q"]; Y = mu + (np.exp(q * rng.normal(size=n)) - np.exp(q * q / 2)) / np.sqrt((np.exp(q * q) - 1) * np.exp(q * q))
    elif y == "gam": Y = np.exp(.6 * mu) * rng.gamma(a["q"], 1 / a["q"], n)
    elif y == "zi": Y = (rng.random(n) < ex(a["b0"] + mu)) * np.exp(a["q"] * rng.normal(size=n) + .3 * mu)
    fold = rng.permutation(np.arange(n) % K); gh, h1, h0 = np.empty(n), np.empty(n), np.empty(n)
    for v in range(K):
        e = fold == v; ((gh[e], h1[e], h0[e]),) = pilot.nuisances(a["l"], X, A, Y, ~e, [X[e]])
    L = [(1, A, h1, 1 / gh)] + ([(-1, 1 - A, h0, 1 / (1 - gh))] if a.get("ate", 1) else [])
    se = sum(s * (B * p * (Y - m) + m) for s, B, m, p in L).std(ddof=1) / n**.5
    T, S, c, k, hz = [], [], [], 0, []
    for v in range(K):
        e, tr = fold == v, fold != v; Z = dictionary(X, tr, [x[1] for x in L], e.sum(), .07, Y)
        if Z is None: return 0, 0, 1, np.nan, np.nan, np.nan, np.nan, np.nan
        t, V = third_order(Z[e], [(s, B[e], B[e] * (m - Y)[e], B[e] * p[e] - 1, (Z[tr] * B[tr][:, None]).T @ Z[tr] / tr.sum()) for s, B, m, p in L])
        T.append(t); S.append(V**.5); c.append(direction_counts(Z, e, tr, L, Y)); k = Z.shape[1]
    t, th = abs(np.mean(T)) / se, .75 + critical(K) * np.mean(S) / se; c = np.array(c); over = t > th
    return over, over and c.min() < rows_needed(n) / 2, 0, t, th, k, c[:, 0].min(), c[:, 1].min()
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        for q in sys.argv[1:]:
            a = eval("dict(" + q + ")"); r = np.array(list(pool.map(one, [(a, s) for s in range(a.get("R", 80))])), float); m = np.nanmean(r, 0); b = r[r[:, 0] == 1]
            print(q, "| over %.2f blocked %.2f refused %.2f | T %.2f threshold %.2f k %.1f | counts, 10/50%% u %s c %s" % (*m[:6], *(np.nanquantile(r[:, i], [.1, .5]).round() for i in (6, 7))), flush=True)
```

`pow7.py`

```python
# same power, with the unseen term as shipped (one event of 3 max), as three events of size max, and without it
import sys, numpy as np, inspect, pow6, pilot_dictionary as P
from concurrent.futures import ProcessPoolExecutor
src = inspect.getsource(P.direction_counts).replace("(w**2).sum()", "((w**2).sum() - (1 - DIV) * sum(x*x for x in unseen))")
P.DIV = 1.; exec(src, P.__dict__); new = P.direction_counts
def job(j):
    a, seed, mode = j
    P.UNSEEN, P.DIV = {"shipped": (3, 1.), "three": (3, 1/3), "none": (0, 1.)}[mode]
    pow6.direction_counts = new
    return pow6.one((a, seed))
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        for q in sys.argv[1:]:
            a = eval("dict(" + q + ")"); o = []
            for m in ("shipped", "three", "none"):
                r = np.array(list(pool.map(job, [(a, s, m) for s in range(200)])), float); o.append("%s blocked %.2f count %.0f" % (m, r[:, 1].mean(), np.nanmedian(r[:, 6])))
            print(q, "| over %.2f refused %.2f |" % (r[:, 0].mean(), r[:, 2].mean()), " | ".join(o), flush=True)
```

`hajek.py`

```python
# is T - E[T | training] the mean of -u_i f_i + c_i h_i, summed over arms with their signs? fixed training fold, fixed nuisances, many evaluation folds
import sys, numpy as np; sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X133")
from pilot import third_order
rng = np.random.default_rng(3); n = 2500
def draw(n):
    X = rng.random((n, 3)); C = X - .5; g = 1 / (1 + np.exp(-(C[:, 0] + C[:, 1] - .8))); A = (rng.random(n) < g) * 1.
    b1, b0 = C[:, 0] + .4 * C[:, 2] + .5, C[:, 0]; Y = np.where(A == 1, b1, b0) + rng.normal(size=n)
    return X, A, Y, g, b1, b0
def arms(X, A, g, b1, b0, sb, sp):   # errors partly outside the span
    C = X - .5; h = C[:, 0] + .5 * C[:, 1] + C[:, 2]**2; q = .7 + C[:, 0] - .6 * C[:, 1]
    return [(1, A, b1 + sb * h, 1 / g + sp * q, b1), (-1, 1 - A, b0 - .5 * sb * h, 1 / (1 - g) + .8 * sp * q, b0)]
Zf = lambda X: np.c_[np.ones(len(X)), X - .5]
for sb, sp in ((.03, 1.5), (.3, .1), (.15, .4)):
    X, A, Y, g, b1, b0 = draw(n); Zt = Zf(X); Sg = [(Zt * B[:, None]).T @ Zt / n for _, B, *_ in arms(X, A, g, b1, b0, sb, sp)]
    big = draw(1000000); Zb = Zf(big[0]); P = []
    for (s, B, bh, p, b), S in zip(arms(big[0], big[1], *big[3:], sb, sp), Sg):
        e = (1 / b.size); M = np.linalg.inv(S); P.append((M @ (Zb.T @ (B * p - 1)) * e, M @ (Zb.T @ (B * (bh - big[2]))) * e))
    out = []
    for _ in range(3000):
        X, A, Y, g, b1, b0 = draw(n); Z = Zf(X); L = arms(X, A, g, b1, b0, sb, sp)
        T, V = third_order(Z, [(s, B, B * (bh - Y), B * p - 1, S) for (s, B, bh, p, _), S in zip(L, Sg)])
        a = [[], []]
        for (s, B, bh, p, b), (f, h) in zip(L, P): a[0].append(-s * np.mean(B * (Y - bh + Z @ h) * (Z @ f))); a[1].append(s * np.mean((B * p - 1) * (Z @ h)))
        u, c = map(sum, a); out.append((T, V**.5, u, c, a[0][0] - a[0][1] + a[1][0] - a[1][1]))
    o = np.array(out); r = lambda x: np.corrcoef(o[:, 0], x)[0, 1]
    print("errors", sb, sp, "| SD of T %.5f, of the two-part sum %.5f (u part %.5f, c part %.5f), mean s %.5f | correlation with T: sum %.3f, u - c %.3f, arm sign flipped %.3f" % (o[:, 0].std(), (o[:, 2] + o[:, 3]).std(), o[:, 2].std(), o[:, 3].std(), o[:, 1].mean(), r(o[:, 2] + o[:, 3]), r(o[:, 2] - o[:, 3]), r(o[:, 4])))
```

Commands of finding 1, in the table's order:

```
Python pow7.py "l='ridge0.2',y='normal',n=5000,K=5,sh=-1.2" "l='ridge0.2',y='normal',n=2500,K=2,sh=-1.2" "l='ridge0.1',y='normal',n=5000,K=2,sh=-2" "l='ridge0.2',y='normal',n=5000,K=10,ate=0" "l='ridge0.2',y='gam',q=4,n=5000,K=2" "l='ridge0.2',y='gam',q=2,n=5000,K=2" "l='ridge0.2',y='gam',q=1,n=5000,K=2" "l='ridge0.2',y='logn',q=.5,n=5000,K=2" "l='ridge0.2',y='logn',q=.7,n=5000,K=2" "l='ridge0.2',y='zi',b0=0,q=.7,n=5000,K=2" "l='ridge0.2',y='normal',n=5000,K=5" "l='ridge0.2',y='normal',n=2500,K=5" "l='ridge0.2',y='bin',b0=-1.5,n=5000,K=5,sh=-1.2" "l='ridge0.1',y='gam',q=2,n=50000,K=2"
Python pow6.py "l='ridge0.2',y='bin',b0=-1.5,n=5000,K=2" "l='ridge0.2',y='bin',b0=-1.5,n=5000,K=5" "l='ridge0.2',y='bin',b0=-2.5,n=5000,K=2" "l='knn4',y='normal',n=5000,K=2,ov=2.5"
```

Commands of finding 2 beside the table (`S` is `n=5000,K=2,full=0`):

```
Python brk6.py "law='spike',s=.5,sd=.5,lam=1,M=35,tp=2,g=.8,S" "law='spike',s=.5,sd=.4,lam=1,M=35,tp=8,own=1,g=.5,S" "law='spike',s=.5,sd=.5,lam=1,M=100,tp=8,g=.8,full=0,n=50000,K=2,R=600" "law='mix',s=.6,q=2.5,sd=.4,big=1,tp=8,g=.5,S"
```

`R` is 2,000 except for `M = 30` and `M = 40`, which use `R=4000`.

## Remediation in rev 7

| finding | outcome |
| --- | --- |
| 1, major | adopted, the first remedy with its refinement: three separate unseen events, and one of three times the size only for a two-valued outcome. On 13 ordinary designs (`pilot_dictionary.py designs`) at most 0.03 of draws are blocked. The false-rejection rate on the laws of 2a.3 stays at 0.0057 or less. The wrong sentences are corrected, P2 gates overblocking, W13 has a case |
| 2, major | adopted: 2a.3 names the law as the hardest input, with its rates by both SEs under the new rule (0.11 to 0.29, and 0.07 to 0.16), the docs and D1 carry it, and the end condition of 2a.4 is reworded |
| 3, minor | adopted: L7 and M2 use one event per fold and arm, and M2 drops the unseen events |
| 4, minor | adopted: 0.48, "3 times", the propensity side of step 5, the status in `assess` and the docs row |
| 5, nit | adopted |

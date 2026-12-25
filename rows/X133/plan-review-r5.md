# X133 plan review, round 5

**Verdict: amend then implement.** The plan should not go to the independent challenge yet. Both counts look at one column at a time. The test itself can point in any direction that the columns span together. The level that dummy coding leaves out
is such a direction, and the library's own coding of a categorical covariate leaves one out. When the outcome is rare or skewed in that level, nothing refuses, and the combined rule rejects 0.094 of draws of a rare-outcome law and 0.27 to 0.37 of draws of
a skewed-cost law. Overlap is perfect, and a 95% interval with correct nuisances covers 0.945 to 0.955 on these laws.

Read: rev 5, plans commit `92653f1ffba09e78cbd11f164a22af6a7a979837`, as a diff from `18075934cf58d8e9dbb2e9810f90f45fdb92a22e`. Library: cleverly-tmle `eccc61e2`. Only round 4's fixes and the statements they touch were read.

New findings: 1 blocker, 0 major, 3 minors, 1 nit. Of round 4's 5 findings, 4 are closed (2, 3, 4, 5) and 1 is closed in part (1).

"Python" is `/home/user/cleverly-tmle/.venv/bin/python -B -W ignore` with one BLAS thread. The scripts are in the appendix.

## Round 4's findings

| finding | closed? | why |
| --- | --- | --- |
| 1, blocker: the count reads the outcome, not its noise | **in part** | Its own laws are repaired: `pilot_dictionary.py 0.07 45 47` and `0.07 52 53` refuse every draw. The curved laws are repaired by step 5: 0.4238 without it, 0 with it. The cause is wider than the outcome's signal (new finding 1) |
| 2, major: L6 cannot detect a missing count | yes | M2 and M3 fail when the check is present and pass when it is absent. I reproduce 0.0890 and 0.4238. L8 needs its outcome bounds stated (new finding 2) |
| 3, minor: step 4 drops the treatment's driver | yes | `Python r4.py`: kept in 20 of 20 draws at slopes 1, 3 and 6. The new order has a cost (new finding 3) |
| 4, minor: the refusal at `m < 15` | yes | `Python r4.py`: 1,500 rows with ten folds and 900 with five refuse, 2,500 with ten run. Sections 1, 2.5, 2a.2 and W9 agree |
| 5, minor: constant outcome; no command | yes | `Python r4.py`: constants 0, 0.1 and 0.3, and a level without an event, all count 0. `pilot_dictionary.py reviewed` gives the plan's five rates |

## New findings

### 1. Blocker: the counts pass column by column, but the statistic can rest on a direction that no column shows

With columns `z`, the statistic is close to the mean of `x_i m(W_i)`, where `m` is the projected propensity error. `m` can be **any** combination of the columns. Steps 1 and 5 count each level or column on its own, so they do not see a combination.

Take a covariate with three levels, entered as two dummies `d1` and `d2`. The left-out level is `1 − d1 − d2`. Its rows are only seen inside `{d1 = 0}` and `{d2 = 0}`, mixed with rows of another level. If that other level has ordinary noise, both counts pass. The errors in the
left-out level are exactly in the span, so `T` rests on the rare or skewed noise there. A full set of dummies does not help: step 1 drops the failing dummy, but the intercept and the other two still span it.

This is the library's default coding. `causal_data.py:627` says that a categorical covariate is coded "with the first (sorted) level dropped", and `Python enc.py` prints `covariates: ('risk__b_one', 'risk__c_two')` for levels `a_none`, `b_one`, `c_two`.

**The laws.** One covariate with three levels, constant overlap, proportional errors confined to one level, fixed nuisance functions, `CS = 0.75` population SE. The other two levels share the remaining rows equally.

- *rare*: the outcome has rate `q` in the level and is a coin flip elsewhere. This is L7's law, with the level left out of the coding instead of having its own column.
- *skewed*: centred lognormal noise in the level, normal noise of SD 1 elsewhere, no signal at all.

`Python brk.py "law=..., ..."` (5,000 rows, two folds, `g = 0.5`, `s` the level's share, `tp` the propensity error, `full=1` all three dummies, `d` extra continuous covariates) prints:

```
law='refrare',s=.75,q=.0021333,g=.5,full=0,n=5000,K=2,tp=8,R=8000 | fold 0.1331 combined 0.0936 null(rep SE) 0.481 both 0.0000 cover 0.950 refused 0.000 k 3.0
law='refrare',s=.75,q=.0021333,g=.5,full=1,n=5000,K=2,tp=8 | fold 0.1290 combined 0.0875 null(rep SE) 0.486 both 0.0000 cover 0.955 refused 0.000 k 3.0
law='middle',s=.75,q=.0021333,g=.5,full=0,n=5000,K=2,tp=8 | fold 0.1290 combined 0.0875 null(rep SE) 0.486 both 0.0000 cover 0.955 refused 0.000 k 3.0
law='refrare',s=.4,q=.004,g=.5,full=1,n=5000,K=2,tp=8 | fold 0.1310 combined 0.0825 null(rep SE) 0.506 both 0.0000 cover 0.952 refused 0.000 k 3.0
law='refrare',s=.75,q=.0021333,g=.5,full=0,n=5000,K=2,tp=4 | fold 0.1275 combined 0.0600 null(rep SE) 0.488 both 0.0000 cover 0.955 refused 0.000 k 3.0
law='refrare',s=.4,q=.004,g=.5,full=1,n=5000,K=2,tp=4,R=4000 | fold 0.1315 combined 0.0352 null(rep SE) 0.514 both 0.0000 cover 0.946 refused 0.000 k 3.0
law='refrare',s=.75,q=.005,g=.5,full=0,n=5000,K=2,tp=8 | fold 0.0565 combined 0.0225 null(rep SE) 0.493 both 0.0000 cover 0.953 refused 0.000 k 3.0
law='refrare',s=.75,q=.0021333,g=.5,full=0,n=5000,K=2,tp=8,d=5 | fold 0.1270 combined 0.0385 null(rep SE) 0.463 both 0.0000 cover 0.958 refused 0.000 k 19.1
law='refrare',s=.75,q=.0002,g=.5,full=0,n=50000,K=2,tp=8,R=800 | fold 0.1288 combined 0.0975 null(rep SE) 0.479 both 0.0000 cover 0.945 refused 0.000 k 3.0
law='refrare',s=.75,q=.0021333,g=.5,full=0,n=5000,K=2,tp=8,ate=1,tp0=-.889 | fold 0.1285 combined 0.0290 null(rep SE) 0.485 both 0.0000 cover 0.961 refused 0.000 k 3.0
law='refrare',s=.75,q=.0021333,g=.5,full=0,n=5000,K=3,tp=8 | fold 0.1505 combined 0.0120 null(rep SE) 0.486 both 0.0000 cover 0.955 refused 0.000 k 2.4
law='refskew',s=.6,q=2.5,sd=1,other=1,g=.5,full=0,n=5000,K=2,tp=1,d=3,R=1000 | fold 0.3690 combined 0.3740 null(rep SE) 0.075 both 0.0000 cover 0.945 refused 0.413 k 5.6
law='refskew',s=.6,q=2.5,sd=1,other=1,g=.5,full=1,n=5000,K=2,tp=1,R=2000 | fold 0.3195 combined 0.3235 null(rep SE) 0.112 both 0.0000 cover 0.954 refused 0.374 k 2.7
law='refskew',s=.5,q=2.5,sd=1,other=1,g=.5,full=0,n=5000,K=2,tp=1,R=2000 | fold 0.2875 combined 0.2695 null(rep SE) 0.123 both 0.0000 cover 0.953 refused 0.280 k 2.8
law='refskew',s=.5,q=2,sd=1,other=1,g=.5,full=0,n=5000,K=2,tp=2 | fold 0.1230 combined 0.1125 null(rep SE) 0.171 both 0.0000 cover 0.951 refused 0.564 k 2.4
law='refskew',s=.6,q=1.5,sd=.5,other=1,g=.5,full=0,n=5000,K=2,tp=2 | fold 0.0665 combined 0.0265 null(rep SE) 0.245 both 0.0000 cover 0.955 refused 0.285 k 2.6
law='refskew',s=.5,q=2.5,sd=1,other=1,g=.5,full=0,n=50000,K=2,tp=2,R=400 | fold 0.1375 combined 0.1150 null(rep SE) 0.263 both 0.0000 cover 0.938 refused 0.487 k 2.5
law='refskew',s=.6,q=2.5,sd=1,other=1,g=.5,full=0,n=5000,K=3,tp=1,R=2000 | fold 0.1865 combined 0.1960 null(rep SE) 0.112 both 0.0000 cover 0.954 refused 0.431 k 2.4
law='refskew',s=.5,q=2.5,sd=.15,other=1,g=.5,full=0,n=5000,K=2,tp=8,frac=.88,R=6000 | fold 0.1520 combined 0.0628 null(rep SE) 0.961 both 0.0535 cover 0.954 refused 0.015 k 3.0
law='refskew',s=.6,q=2.5,sd=1,other=1,g=.5,full=0,n=5000,K=2,tp=1,ate=1,tp0=-.5,R=2000 | fold 0.0000 combined 0.0000 null(rep SE) 0.123 both 0.0000 cover 0.954 refused 0.600 k 2.4
```

"Combined" is the shipped decision with steps 1 to 5; a refusal counts as no rejection. "Cover" is the interval of the same draws with the true nuisances. `R` is 2,000 where it is not shown. "middle" codes the covariate as "stage 1 or more" and "stage 2 or more", so it needs no left-out
level: the same span gives the same rate.

| law | combined (SE) | how extreme |
| --- | --- | --- |
| skewed, log SD 2.5, three more covariates | **0.374** (0.015) | very skewed noise, as in L8. The propensity error is mild: `ĝ = 1/3` against 0.5 in one level. Hardest law found |
| skewed, log SD 2 | **0.113** (0.007) | `ĝ = 1/4` against 0.5 |
| rare, about 2 events per fold and arm | **0.0936** (0.0033) | few events in the largest level; large error, `ĝ = 0.1` against 0.5 |
| the same | **0.060** (0.005) | `ĝ = 1/6` against 0.5 |

**Which null.** In every line `CS` is at most 0.75 population SEs, the convention of 2a.3 and section 5. By the reported SE the null also holds in the rejecting draws of only one kind of law: the skewed one with noise SD 0.15 and `ĝ = 0.1`, with 0.0535 (SE 0.0029). That is not clearly above 0.05.
So the clear failures are by the population SE, as for L7's and L8's laws, which the plan treats as failures.

**Why a blocker.** The laws are those that L7 and L8 were added to gate. Only the coding of the covariate changes, and it changes to the library's default. The limit theorem is not contradicted: at a fixed law the rates fall as `n` grows. But three statements are wrong:

- 2a.3: "No law of that kind was found above 0.05."
- 2.4: the union bound "allows about 0.055 at `K = 2`", from a worst fold tail of 0.0275. Fold tails of 0.13 to 0.37 pass the checks.
- 2.4: "at most 0.0033 on the laws ... that the checks let through" no longer describes the reachable laws.

**Remediation.** Take the outcome count over **all directions** of the dictionary: the smallest `3(Σ f²u²)²/Σ f⁴u⁴` over `f = a'z`. It is the largest kurtosis of a linear combination of the vectors `u_i z_i`, which a short fixed-point iteration finds. A direction with no residual spread counts as 0.
`Python dir.py` compares it with step 5's count (5,000 rows, two folds, 40 draws). The last figure in each line is step 5's limit:

```
ordinary, 5 covariates            k 21 | step 5's count, median 170  | over all directions, 5/50/95% [42 64 82]    | limit 50
refrare, s .75, q .0021           k 3  | step 5's count, median 197  | over all directions, 5/50/95% [2 6 11]      | limit 50
refrare with 5 more covariates    k 23 | step 5's count, median 137  | over all directions, 5/50/95% [4 8 13]      | limit 50
refskew, s .5, log SD 2.5, SD 1   k 0  | step 5's count, median 367  | over all directions, 5/50/95% [2 8 95]      | limit 50
refrare, s .4, rate .05           k 3  | step 5's count, median 692  | over all directions, 5/50/95% [65 83 115]   | limit 50
```

(The labels are shortened; `k` is that of the last draw, 0 for a refusal.) With this count as an extra refusal at 30, `brk.py` with `dir=30` gives:

```
law='refrare',s=.75,q=.0021333,g=.5,full=0,n=5000,K=2,tp=8,dir=30 | fold 0.1290 combined 0.0000 null(rep SE) 0.486 both 0.0000 cover 0.955 refused 1.000 k 3.0
law='refrare',s=.75,q=.0008,g=.5,full=0,n=5000,K=2,tp=8,dir=30 | fold 0.4370 combined 0.0000 null(rep SE) 0.445 both 0.0000 cover 0.955 refused 1.000 k 3.0
law='refskew',s=.6,q=2.5,sd=1,other=1,g=.5,full=0,n=5000,K=2,tp=2,dir=30 | fold 0.3230 combined 0.0020 null(rep SE) 0.112 both 0.0000 cover 0.954 refused 0.975 k 2.7
law='refskew',s=.5,q=2.5,sd=.15,other=1,g=.5,full=0,n=5000,K=2,tp=8,frac=.88,dir=30 | fold 0.1555 combined 0.0005 null(rep SE) 0.961 both 0.0005 cover 0.956 refused 0.999 k 3.0
```

The value 30 is only what separated these few laws. Then do the following.

- Choose the limit by a search, and say how it grows with `n`. Take the count on training rows in step 1 first, so that a covariate can be demoted, and in step 5 after that. Report power and refusals on the ordinary designs. An ordinary design with 21 columns has a 5% point of 42, so step 5's limit of 50 would be too strict for it.
- A count of each level of each categorical covariate, the left-out one included, is not enough: the "middle" law has no such level.
- Add the rare and the skewed law, with the level left out, to 2a.3, W13 and the gated cells beside L7 and L8, each with its mutated twin. Pass the covariate as a categorical column, so that the library's own coding is tested.
- Correct the three statements above.

2a.4's end condition is not met: this repair brings each law tried with it to 0.002 or less.

### 2. Minor: L8 does not state outcome bounds, and the study's bounds would stop a third of its fits

Section 5 declares `q_bounds = (−12, 12)` for the boundary law and gives no other. L8's noise is lognormal with a long right tail. `Python qb.py` prints:

```
L8 draws with an outcome over 12: 0.334 max quantiles 50/99% [ 8.8 93.1] 478.0674595605666
```

The library raises on an outcome outside the bounds (`utils/bounds.py:345`), so L8 and M3 would lose a third of their fits. The pilot has no scaler and cannot show this. L5 and L6 need no change.

Remediation: give L8 its own bounds, wide enough for the whole run (40 million draws of `Y`; a million is safe), and let the design test check them. Say that a raise from the fit is not a refusal of the test.

### 3. Minor: step 4 now flattens every other covariate before it drops the one that causes the leverage

The least associated covariate goes first, whichever one has the high leverage. If a skewed covariate drives treatment and outcome, it goes last and the others lose their splines first. `Python order.py` (5,000 rows, five uniform covariates and one lognormal driver, 20 draws) prints:

```
log SD of the covariate 0.5 | k 13.2 | k without that covariate 21.0 | leverage of its line alone 0.096
log SD of the covariate 0.6 | k 18.85 | k without that covariate 20.85 | leverage of its line alone 0.142
```

At log SD 0.5 the line of that covariate alone has leverage 0.096, above 0.07. No demotion of the others can help, so they are flattened for nothing. The level is not affected; power in those directions is lost.

Remediation: before step 4, leave out any covariate whose own linear column with the intercept exceeds the leverage limit. Otherwise state the loss.

### 4. Minor: with more covariates than training rows in an arm, step 1 always refuses, and the text blames the outcome

The regression then fits exactly, every residual is 0 and the count is 0. `Python order.py` (2,000 rows, two folds, normal outcome, 100 needed) prints:

```
n 2000 p 300 normal outcome: count on the intercept 500
n 2000 p 450 normal outcome: count on the intercept 479
n 2000 p 520 normal outcome: count on the intercept 0
```

The refusal says "too few outcome events that the covariates do not predict", which is false here. Remediation: give this case its own sentence in section 1, or regress on the covariates with the largest associations only.

### 5. Nit: L8 only ever tests a refusal

L8 refuses in every draw, so it never exercises the decision. The curved law with log SD 1 refuses in 0.625 of draws and rejects 0.0020; it would test both. Remediation: report it beside L8, or swap it in and keep log SD 2.5 for M3.

## Checks with no finding

- **Step 5 may only refuse.** The argument is right. The final check changes neither the dictionary nor the statistic, so the set of draws that reject can only shrink. The rate **among fits that run** can rise, because the refusals leave the denominator: 0.0020 becomes 0.0053 on the curved law with log SD 1. One sentence in 2.4 would help.
- **`readable` matches the plan.** It uses all rows of the arm, times `n_v/n`, the residual of `Y` on the fold's columns and that arm's out-of-fold `b̂`, and half of `r_n`. It is called for each fold and arm, and its result only removes rejections.
- **Step 1 is on training rows only**, so the conditional argument stands.
- **Heavy inverse weights.** The counts do not read the propensity side. I tried 5% or 10% of rows with a true treatment probability of 0.02 or 0.01, quiet outcomes there and constant errors (`law='overlap'`). The combined rate was at most 0.0010.
- **A level with few rows, left out of the coding** (`law='refquiet'`, 3% and 4% of rows): fold tail 0.025 and 0.030, combined 0. The leverage limit holds these.
- **Folds.** With five folds the rare law gives 0, because the smaller folds no longer support the dummies.
- **The pilot's numbers.** These reproduce exactly: the cells `0.07 29 31`, `45 47`, `52 53`, `57 58`, `61 62` and `68 70`; the two-event cells without the outcome count (0.0890 and 0.0330); the curved cost law with `VETO = 0` (0.4238); `reviewed`; and the first four power cells (0.09, 1, 0.69, 1).
- **Gates.** M2's expected 0.089 and M3's 0.42 clear their lower bounds easily at 8,000 draws.
- **Not tried.** Learned nuisances on the laws of finding 1; the public `TMLE` call; the last three power cells; `dependent`; the propensity side in directions that no column shows.

## Appendix: scripts

Run from one folder. `dir.py` and `brk.py` import each other's functions.

`brk.py`

```python
import sys, numpy as np
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X133")
from concurrent.futures import ProcessPoolExecutor
from pilot import critical, third_order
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

LAWS = {f.__name__: f for f in (refrare, refquiet, refskew, overlap, middle)}

def run(j):
    a, seed, R = j; law = LAWS[a["law"]]; n, K, tp, ate = a["n"], a["K"], a["tp"], a.get("ate", 0)
    arms = lambda A, b, g, h, t: [(1, A, b + t * h, 1 / g + tp * h, 1 / g, g)] + ([(-1, 1 - A, b - t * h, 1 / (1 - g) + a["tp0"] * h, 1 / (1 - g), 1 - g)] if ate else [])
    ic = lambda Y, L: sum(s * (B * p * (Y - m) + m) for s, B, m, p, _, _ in L)
    X, A, Y, b, g, h = law(a, 1000000, np.random.default_rng(5)); t = .001
    size = sum(abs(tp if s > 0 else a["tp0"]) * np.mean(G * h * h) for s, _, _, _, _, G in arms(A, b, g, h, 0))
    for _ in range(60): t = .5 * t + .5 * a.get("frac", 1.) * .75 * ic(Y, arms(A, b, g, h, t)).std() / n**.5 / size
    theta = 0 if ate else b.mean(); z = critical(K); out = []; rng = np.random.default_rng([seed, n, 77])
    for _ in range(R):
        X, A, Y, b, g, h = law(a, n, rng); L = arms(A, b, g, h, t)
        se = ic(Y, L).std(ddof=1) / n**.5
        o = sum(s * (B * p * (Y - m) + m) for (s, B, _, _, p, _), m in zip(L, (b, b)))
        cover = abs(o.mean() - theta) < 1.96 * o.std(ddof=1) / n**.5
        fold = rng.permutation(np.arange(n) % K); T, S, k, fine = [], [], 0, True
        for v in range(K):
            e, tr = fold == v, fold != v; Z = dictionary(X, tr, [x[1] for x in L], e.sum(), .07, Y)
            if Z is None: break
            fine &= readable(Z, [x[1] for x in L], [x[2] for x in L], Y, e.sum())
            if a.get("dir") and fine:
                from dir import worst
                fine &= all(worst(Z, x[1], Y, x[2], e.sum(), 5) >= a["dir"] for x in L)
            th, V = third_order(Z[e], [(s, B[e], B[e] * (m - Y)[e], B[e] * p[e] - 1, (Z[tr] * B[tr][:, None]).T @ Z[tr] / tr.sum()) for s, B, m, p, _, _ in L])
            T.append(th); S.append(V**.5); k = Z.shape[1]
        null = size * t <= .75 * se
        if Z is None: out.append((0, 0, null, 0, cover, 1, np.nan)); continue
        rej = fine and abs(np.mean(T)) > .75 * se + z * np.mean(S)
        out.append((abs(T[0]) > .75 * se + z * S[0], rej, null, rej and null, cover, not fine, k))
    return out

if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        for c in sys.argv[1:]:
            a = eval("dict(" + c + ")"); R = a.get("R", 2000)
            o = np.array(sum(pool.map(run, [(a, s, R // 4) for s in range(4)]), []))
            print(c, "| fold %.4f combined %.4f null(rep SE) %.3f both %.4f cover %.3f refused %.3f k %.1f" % (*o[:, :6].mean(0), np.nanmean(o[:, 6])), flush=True)
```

`dir.py`

```python
# smallest outcome count over ALL directions of the chosen dictionary (fixed point for the largest kurtosis), both folds pooled as in step 5
import sys, numpy as np; sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X133")
from pilot_dictionary import dictionary, support
from brk import LAWS
def worst(Z, A, Y, bh, n_eval, starts=20):
    r = A == 1; F = np.c_[Z, bh][r]; u = Y[r] - F @ np.linalg.lstsq(F, Y[r], rcond=1e-10)[0]
    B = Z[r] * u[:, None]; w, Q = np.linalg.eigh(B.T @ B)
    if w[0] <= 1e-12 * w[-1]: return 0.
    B = B @ (Q / w**.5)     # B'B = I
    lev = (B**2).sum(1); best = np.inf
    for i in np.argsort(-lev)[:starts]:
        a = B[i] / np.linalg.norm(B[i])
        for _ in range(100): a = B.T @ (B @ a)**3; a /= np.linalg.norm(a)
        best = min(best, 3 / ((B @ a)**4).sum())
    return best * n_eval / len(Y)
def ordinary(a, n, rng):
    X = rng.random((n, a["d"])); C = X - .5; g = 1 / (1 + np.exp(-(1.2 * C[:, 0] + 1.2 * C[:, 1] - C[:, 2])))
    return X, (rng.random(n) < g) * 1., X[:, 0] + X[:, 1] + rng.normal(size=n), X[:, 0] + X[:, 1], g, C[:, 0]
LAWS["ordinary"] = ordinary
if __name__ == "__main__":
    for a in (dict(law="ordinary", d=5), dict(law="ordinary", d=3), dict(law="refrare", s=.75, q=.0021333, g=.5, full=0), dict(law="refrare", s=.4, q=.05, g=.5, full=1), dict(law="refrare", s=.75, q=.0021333, g=.5, full=0, d=5), dict(law="refskew", s=.5, q=2.5, sd=1, g=.5, full=0), dict(law="refquiet", s=.03, sd=.05, g=.5, full=1)):
        o = []; c = []
        for s in range(40):
            rng = np.random.default_rng(s); X, A, Y, b, g, h = LAWS[a["law"]](a, 5000, rng); tr = rng.permutation(5000) < 2500
            Z = dictionary(X, tr, [A], 2500, .07, Y)
            if Z is None: continue
            o.append(worst(Z, A, Y, b, 2500)); c.append(support(Z, tr | True, [A], 2500, Y, np.c_[Z, b]))
        print(a, "k", Z.shape[1] if Z is not None else 0, "| step 5's count, median %.0f | smallest over all directions, 5/50/95%% %s | limit 50" % (np.median(c), np.quantile(o, [.05, .5, .95]).round()), flush=True)
```

`enc.py`

```python
import numpy as np, pandas as pd
from cleverly.data.causal_data import CausalData
rng = np.random.default_rng(0); n = 400
d = pd.DataFrame(dict(y=rng.random(n), a=rng.integers(0, 2, n), risk=rng.choice(["a_none", "b_one", "c_two"], n)))
c = CausalData.from_frame(d, outcome="y", treatment="a"); print("covariates:", c.covariate_names)
```

`qb.py`

```python
import numpy as np
q=2.5; r=np.random.default_rng(0); sp=np.sqrt((np.exp(q*q)-1)*np.exp(q*q)); o=[]
for _ in range(2000):
    X=r.random((5000,2)); Y=2**.5*np.cos(2*np.pi*X[:,0])*np.sign(X[:,1]-.5)+.5*(np.exp(q*r.normal(size=5000))-np.exp(q*q/2))/sp; o.append((Y.max()>12,Y.max()))
o=np.array(o); print("L8 draws with an outcome over 12: %.3f"%o[:,0].mean(), "max quantiles 50/99%", np.quantile(o[:,1],[.5,.99]).round(1), o[:,1].max())
```

`order.py`

```python
import sys, numpy as np; sys.path.insert(0,"/home/user/cleverly-beta-plans/rows/X133")
import pilot_dictionary as P
# one skewed covariate drives treatment and outcome beside five uniform ones
for sd in (.5,.6,.7,.8,1.):
    k=[];s1=[];alone=[]
    for s in range(20):
        r=np.random.default_rng(s);n=5000;x=np.exp(sd*r.normal(size=n));X=np.c_[x,r.random((n,5))];g=1/(1+np.exp(-.8*(np.log(x)/sd)));A=(r.random(n)<g)*1.;Y=np.log(x)+r.normal(size=n);tr=np.arange(n)<2500
        Z=P.dictionary(X,tr,[A,1-A],2500,.07,Y);k.append(Z.shape[1]);k0=P.dictionary(X[:,1:],tr,[A,1-A],2500,.07,Y);alone.append(k0.shape[1]);L=np.c_[np.ones(n),X];s1.append(P.leverage(np.c_[np.ones(n),x],tr,[A,1-A],2500))
    print("log SD of the covariate",sd,"| k",np.mean(k),"| k without that covariate",np.mean(alone),"| leverage of its line alone %.3f"%np.mean(s1))
# many covariates: step 1's regression
for n,K,p in ((2000,2,50),(2000,2,300),(2000,2,450),(2000,2,520)):
    r=np.random.default_rng(1);X=r.normal(size=(n,p));A=(r.random(n)<.5)*1.;Y=r.normal(size=n);tr=np.arange(n)<n//2;L=np.c_[np.ones(n),X]
    print("n",n,"p",p,"normal outcome: count on the intercept %.0f"%P.support(L[:,:1],tr,[A,1-A],n//2,Y,L))
```

`r4.py`

```python
import sys; sys.path.insert(0,"/home/user/cleverly-beta-plans/rows/X133")
import numpy as np, pilot_dictionary as P
n=5000; tr=np.arange(n)<2500
for slope in (1,3,6):
    r=[]
    for s in range(20):
        rng=np.random.default_rng(s);X=rng.random((n,40));g=1/(1+np.exp(-slope*(X[:,39]-.5)));A=(rng.random(n)<g)*1.;Y=rng.normal(size=n)
        Z=P.dictionary(X,tr,[A,1-A],500,.07,Y);r.append(Z.shape[1]>1 and abs(np.corrcoef(Z[:,1:].T,X[:,39])[-1,:-1]).max()>.99)
    print("slope",slope,"last covariate kept",np.mean(r))
rng=np.random.default_rng(0);x=rng.random(n);A=(rng.random(n)<.5)*1.;L=np.c_[np.ones(n),x];d=(rng.random(n)<.5)*1.
for c in (0.,.3,.1): print("constant outcome",c,"count",P.support(L,tr,[A],2500,np.full(n,c),L))
Y=np.where(d==1,.3,rng.random(n)<.5);D=np.c_[np.ones(n),d];print("level without an event, count",P.support((d==1)[:,None]*1.,tr,[A],2500,Y,D))
for N,K in ((1500,10),(2500,10),(900,5)):
    X=rng.random((N,3));a=(rng.random(N)<.5)*1.;t=np.arange(N)>=N//K;print("n",N,"K",K,"refuses",P.dictionary(X,t,[a,1-a],N//K,.07,rng.normal(size=N)) is None)
```

## Remediation in rev 6

| finding | outcome |
| --- | --- |
| 1, blocker | adopted with another check. The smallest count over all directions falls with the number of columns, so its limit would be hard to set. Step 5 now reads the two combinations that `T`'s own linear part uses, with the arms' signs, over all rows. Ordinary designs count 170 or more and the failing laws mostly 25 or less, against a limit of 50. A term for one unseen event closes the case where the event never occurs. The check is asked only of a rejection, so a fit below the threshold is never refused. This review's laws, coded without the level, fall from 0.06 to 0.43 to at most 0.0020; the largest rate anywhere is 0.0042. Power is unchanged, and no rejection of the power cells is blocked. The three statements in 2.4 and 2a.3 are corrected; L7 uses a categorical column, and M2 drops step 5 |
| 2, minor | adopted: L8 declares bounds of ±5,000, checked by the design test |
| 3, minor | adopted: a covariate whose own line exceeds the leverage limit is left out before the budget |
| 4, minor | adopted: the regression of step 1 takes at most a fifth as many columns as the smallest arm has training rows |
| 5, nit | adopted by the new step 5: L8 now runs, passes the threshold in about 0.42 of draws and is blocked there |

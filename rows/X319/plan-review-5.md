**Verdict: amend then implement.** The estimand, the correction, the df, the size of the joint test and the study design hold. Two parts of the rev 5 text do not do what they say: the reported upper bound of an unresolved joint p-value is not a bound, and the stored fields do not carry the design df to every joint test. Each needs a few sentences and one test.

# X319 plan review 5

Plan rev 5 read at plans `e476530e`, code at cleverly-tmle `f82cf47f`. 2026-12-24. Counts: **0 blockers, 2 majors, 3 minors, 0 nits**.

Scope: the diff from `8840da08` and the sections it touched. Abbreviations are the plan's. New scripts are in the appendix; they ran beside a copy of `pilot/joint.py` with `OMP_NUM_THREADS=1`.

## Verified claims

| claim | verdict |
| --- | --- |
| size 4.9% to 5.4% at 24, 30 and 38 clusters with the Hotelling bound | reproduced to the digit (`joint.py few`). The largest, 0.0539 at 38 clusters, is noise: two other designs of that shape give 0.0495 and 0.0471 (`few.py`) |
| cluster-level weights: 4.1% and 2.2%, chi-square 19% and 21% | reproduced (`joint.py weights`): 0.0407 and 0.0219, 0.1862 and 0.2057 |
| the refusal and the Hotelling p-value read the smallest `reference_df` of the tested coefficients today | right (`effect_curves.py:235-236`, `:238`, `:288-296`) |
| today's `reference_df` is set by the counts of the fit | right in effect. It is read with each coefficient's curve (`I:920-937`), so it can differ by coefficient at unequal cluster masses. The smallest over the tested ones, as today, is the right reading |
| at 40 or more effective clusters today's df is `None` | right for every projection (`C:1943`). The fold-evaluated reference, which has a df at every count, cannot reach one: `T:4546` refuses it |
| a jackknife fit needs its own joint reference | no gap: `cluster_variance="jackknife"` refuses an effect-modification projection (`T:2537`, run) |
| the margin `max(0, T - m)^2`, with T the root of the statistic | right against `effect_curves.py:277-287` and `point-treatment-tmle.md:1047` |
| the p-value's standard error is 11% to 17% at 0.001 and about 100% at 0.00001 with a term on four rows | consistent with finding 1's runs. The use made of it is not: finding 1 |
| cost: 960,000 thin and joint fits, 44 CPU-hours for the joint reference, 94 in total, 24 hours on 4 cores | right (16 x 60,000; review 4's 2.62 CPU-seconds x 60,000; 80 - 30 + 44) |
| the study's joint cells do not reach the resolution rule in a way that moves a gate | right: they test the true coefficients at 0.05 and 0.01, where the error is a few percent |
| `test_conditional_contrast.py:564` asserts the rule the row removes | right. It is not the only one: finding 3 |
| `conditional-effects.md:217` and `:650`, `E:2068` | right |

## Majors

### 1. "The p-value plus two standard errors" is not an upper bound where the test says it is

Section 2: where the standard error still exceeds 20% of the p-value after the draws double, "the test reports the p-value plus two standard errors as an upper bound, prints 'p <'". The mean there rests on rare draws of `S`. A run that misses them has a small mean *and* a small standard error, so the sum is small too.

The truth has a proven lower bound to check against. With one term on K equal rows, `T^2` is at least the squared t of that term, which is exactly `t(K - 1)` in the working law. So the true p-value is at least that coefficient's own. `bern.py`, 12 seeds a line, at the plan's first and last number of matrices:

| design | matrices | T^2 | proven lower bound of p | "p <" as the plan reports it | runs below the proven bound |
| --- | --- | --- | --- | --- | --- |
| 4 rows, 2 terms | 320,000 | 10,000 | 2.2e-06 | 9.5e-07 to 8.6e-06 | 17% |
| 4 rows, 2 terms | 320,000 | 100,000 | 7.0e-08 | 1.4e-13 to 4.4e-07 | 83% |
| 5 rows, 4 terms | 320,000 | 3,000 | 6.7e-07 | 5.4e-07 to 6.4e-06 | 33% |
| 5 rows, 4 terms | 320,000 | 10,000 | 6.0e-08 | 4.9e-10 to 1.4e-06 | 67% |
| 5 rows, 4 terms | 320,000 | 100,000 | 6.0e-10 | 2.8e-49 to 4.1e-12 | 100% |

At `T^2` of 1,000,000, 7 of 12 runs of the second design give exactly 0 with a standard error of 0. The rule "exceeds 20% of the p-value" is then false (0 > 0), so the test prints p = 0 as *resolved*. Such statistics are ordinary: the reference depends on `T^2` alone, so a strong dense term beside one thin term reaches them at moderate n. No gate sees this. Section 4 asks only that "an unresolved p-value is reported as a bound", which passes whatever the bound is. No decision at 0.05 or 0.01 changes, so this is not a blocker, but the printed inequality is false, by many orders of magnitude.

*Fix.* Report a bound that holds. The average over the eight directions of one matrix is a variable in [0, 1] and the matrices are independent, so the empirical Bernstein bound holds with probability at least 1 - delta at any law:

    p + sqrt(2 v log(2/delta) / N) + 7 log(2/delta) / (3 (N - 1)),

with N the number of matrices and v the sample variance of those averages. At delta = 0.01 it reads 3.9e-05 to 6.8e-05 in every unresolved run at 320,000 matrices, and 6.2e-04 and above at 20,000 (`bern.py`). State the consequence: with a thin term the test resolves to about 4e-05 and prints "p < 4e-05" below it.
Call the value unresolved also when it is 0 or below that last term and its relative error is not finite. Section 4: at `T^2` of 3,000, 10,000 and 1,000,000 with one term on four or five rows, the reported bound is at least the thin term's own `t(K - 1)` p-value on 20 seeds, and `p + 2 SE` as a mutation must fail.

### 2. `design_df` as declared cannot tell the two cases apart, and a repeated fit loses it

Section 3 keeps the design df on an estimate "whenever `deciding_df` lowers `reference_df`", and the test reads it "below 40 effective clusters only". Three facts of the code break this.

- *The test does not know the effective count.* `heterogeneity_test` receives the estimates and the cluster codes (`effect_curves.py:166-176`, called at `E:2107`), and neither gives the count, which reads weights, strata and arms. The fields must say it, and they do not:

  | fit, coefficient | `reference_df` | `design_df` as declared | right design df |
  | --- | --- | --- | --- |
  | 24 clusters, dense and not lowered | 22 | `None` | 22 |
  | 24 clusters, thin | 6.8 | 22 | 22 |
  | 200 clusters, thin | 4 | `None` (there is none to keep) | `None` |

  Rows 1 and 3 look alike. A reader that falls back to `reference_df` refuses six terms at 200 clusters. One that does not fall back drops the refusal and the Hotelling bound on a fit where no coefficient is lowered.
- *Repeats.* Section 2 wants the smallest over the splits. `median_estimates` builds a new `ParameterEstimate` from a written-out list of fields (from `I:4670`), so an unlisted field is lost, while `reference_df` takes the smallest `d_e`. The plan's row for `I:4536` names `deciding_df` only. A repeated few-cluster fit then has the smallest `d_e` and no design df, which is the defect of review 4's finding 1 again: rejection of 0% to 1.7%, or a refusal. Section 4 tests the few-cluster rules on exact designs and has no repeated case.
- *The stamp.* A point fit is stamped by `stamp_inference` (`I:1116-1175`) and not by `restamp_cluster_reference`. Both call `ClusterReference.reference_df`, which returns the lowered df alone (`I:937-948`).

*Fix.* Set `design_df` on *every* clustered projection coefficient that shows an interval, lowered or not: the value `ClusterReference` computes before `deciding_df`, and `None` at 40 or more. Then `None` means exactly "no few-cluster rule", and the test takes the smallest `design_df` of the tested coefficients and never reads `reference_df`, except on a replicate-weight fit. That holds per stratum too, because the value reads the stratum's rows (`I:928`).
Give `ClusterReference` a method that returns it, call it in both stamps, and add `design_df` (the smallest of the draws) to the `I:4536` row. Section 4: a fit of 24 clusters with a thin term on one split and on three, one with no lowered coefficient, one with unequal weights and 40 or more clusters but fewer than 40 effective, and a stratified one, each compared with the design df read from the counts.

## Minors

3. *A second existing test changes.* `test_a_few_cluster_heterogeneity_test_reads_the_hotelling_reference` (`tests/unit/test_conditional_contrast.py:545`) asserts that the p-value equals the Hotelling one to 1e-12 at 5 and 20 clusters and that `str` holds "Hotelling F reference". The reported p-value is now the larger of two, and on designs of that shape the new reference is the larger one at 20 clusters: 0.0475 against 0.0439 at `T^2` = 8 (`hot.py`; at 5 clusters Hotelling is larger). Its printed text changes too. Name it beside the many-cluster test. `test_a_basis_with_more_terms_than_the_reference_df_is_refused` (`:572`) sets `reference_df` by `replace`, so it must set `design_df`.
   The chi-square equality of `test_rule_widened_interval.py:1017` (two terms) holds only if that fit has no unit above the bound. Check it.
4. *The time of the doubled draws is not stated.* "Double up to four times" is 16 times the draws, if it means four doublings: 80,000 matrices for a large fit. On review 4's figures that is 29 CPU-seconds for 8 terms on 2,000 rows and 4.5 minutes for 20 terms on 5,000 rows, a split, against the stated 17 seconds. It runs whenever a thin term sits beside a strong effect. Say which is meant. Stop doubling once the bound of finding 1 is below a stated value such as 0.001, and correct the time in the docs text.
5. *Error of the size tests.* "At most the level plus error" must count two errors: the samples' (0.0015 at 20,000) and that of the reference's own critical value (up to 4% of the p-value, 0.002 at 0.05). The prototype's 0.0539 is 2.5 of the first alone. State the tolerance as three of the combined error, about 0.0575, which the chi-square exceeds on every few-cluster design (0.129 and above).

## Review 4's findings

| finding | state |
| --- | --- |
| 1 which df the few-cluster rules read | the rule is right and its size is confirmed. How the df reaches the test is open: finding 2 |
| 2 cost and memory | fixed for the undoubled draws. Finding 4 for the rest |
| 3 weights on dense fits | fixed |
| 4 small p-values | the error is computed, and the bound built on it fails: finding 1 |
| 5 same statistic, and the margin | fixed |
| 6 code and docs entries | fixed, apart from finding 3 |

## Checks

| check | result |
| --- | --- |
| 1 code claims | finding 2. No other finding on a changed citation |
| 2 theory | finding 1. The law of the joint statistic, its Hotelling bound and its margin are right |
| 3 sources, 10 nuisances | not touched |
| 4 scope | no finding |
| 5 tests | findings 1, 2, 3 and 5. The stamped-df mutation fails on the thin designs, where review 4 read 0.0000 to 0.017. It does not fail at 24 clusters with dense terms (0.041), so tie the mutation to the thin designs |
| 6, 12 study, cost, memory | no finding on the study. Finding 4 on the time of a test |
| 7 plots and assessment | no finding. The new fields are listed |
| 8 docs | no finding |
| 9 open questions | both recommendations stand: no new row or kind for a clustered projection, and the unclustered SNMM with its model check as its own row |
| 11 joint test and `design_df` | finding 2. The code can supply the value at every site, strata and repeats included, once it is stamped always and carried by the median |
| 13 contradictions | sections 2 and 3 disagree on repeats (finding 2). None other found |

## Appendix: scripts

`bern.py`, `few.py` and `hot.py`, in this order, with their output. The bound column of finding 1 is "p+2SE".

```python
import numpy as np, joint; from scipy import stats
def G(X):
    L=np.linalg.cholesky(X.T@X); Z=np.linalg.solve(L,X.T).T; return np.einsum('ip,iq->ipq',Z,Z)
rng=np.random.default_rng(0)
for K,q in ((4,2),(5,4)):
    X=rng.normal(size=(8000,q)); X[:,0]=0; X[:K,0]=1; H=G(X)
    for N in (20000,320000):
        F=[joint.reference(H,N=N,seed=300+s).reshape(-1,8) for s in range(12)]
        for t in (3000,10000,100000,1000000):
            P=[stats.chi2.sf(t/f,q).mean(1) for f in F]; m=np.array([p.mean() for p in P]); v=np.array([p.var(ddof=1) for p in P]); L=np.log(2/.01)
            eb=m+np.sqrt(2*v*L/N)+7*L/(3*(N-1)); own=2*stats.t.sf(np.sqrt(t),K-1)
            print(f"K {K} q {q} N {N} T2 {t}: own t p {own:.1e}; p+2SE {min(m+2*np.sqrt(v/N)):.1e} to {max(m+2*np.sqrt(v/N)):.1e}; exact zeros {np.sum(m==0)}/12; p+2SE below own t p {np.mean(m+2*np.sqrt(v/N)<own):.2f}; empirical Bernstein {eb.min():.1e} to {eb.max():.1e}",flush=True)
```

```python
import numpy as np, joint
for s in (11,12):
    rng=np.random.default_rng(s)
    for J,q in ((38,6),(24,2)):
        c=np.repeat(np.arange(J),10); X=rng.normal(size=(10*J,q))+rng.normal(size=(J,q))[c]; X[:,0]=(c<5)*1.
        joint.size(X,c,name=f"seed {s}: {J} clusters, terms {q}, one on five",fit_df=J-2)
```

```python
# the existing 5- and 20-cluster unit tests: reference p against the Hotelling p for two dense terms
import numpy as np, joint; from scipy import stats
rng=np.random.default_rng(6)
for J,m in ((5,40),(20,10)):
    c=np.repeat(np.arange(J),m); X=rng.normal(size=(J*m,2)); H=np.zeros((J,2,2)); np.add.at(H,c,np.einsum('ip,iq->ipq',X,X)); L=np.linalg.inv(np.linalg.cholesky(X.T@X)); G=L@H@L.T; nu=J-2
    for T in (3,8,20): print(J,"clusters T2",T,"reference %.5f Hotelling %.5f"%(joint.pvalue(T,G),stats.f.sf(T*(nu-1)/(2*nu),2,nu-1)))
```

```text
bern.py
K 4 q 2 N 20000 T2 3000: own t p 1.3e-05; p+2SE 1.4e-06 to 1.0e-04; exact zeros 0/12; p+2SE below own t p 0.42; empirical Bernstein 6.2e-04 to 7.5e-04
K 4 q 2 N 20000 T2 10000: own t p 2.2e-06; p+2SE 6.3e-11 to 2.9e-05; exact zeros 0/12; p+2SE below own t p 0.58; empirical Bernstein 6.2e-04 to 6.6e-04
K 4 q 2 N 20000 T2 100000: own t p 7.0e-08; p+2SE 4.8e-63 to 2.1e-08; exact zeros 0/12; p+2SE below own t p 1.00; empirical Bernstein 6.2e-04 to 6.2e-04
K 4 q 2 N 20000 T2 1000000: own t p 2.2e-09; p+2SE 0.0e+00 to 4.1e-37; exact zeros 2/12; p+2SE below own t p 1.00; empirical Bernstein 6.2e-04 to 6.2e-04
K 4 q 2 N 320000 T2 3000: own t p 1.3e-05; p+2SE 9.3e-06 to 2.4e-05; exact zeros 0/12; p+2SE below own t p 0.08; empirical Bernstein 5.0e-05 to 6.8e-05
K 4 q 2 N 320000 T2 10000: own t p 2.2e-06; p+2SE 9.5e-07 to 8.6e-06; exact zeros 0/12; p+2SE below own t p 0.17; empirical Bernstein 4.0e-05 to 5.0e-05
K 4 q 2 N 320000 T2 100000: own t p 7.0e-08; p+2SE 1.4e-13 to 4.4e-07; exact zeros 0/12; p+2SE below own t p 0.83; empirical Bernstein 3.9e-05 to 3.9e-05
K 4 q 2 N 320000 T2 1000000: own t p 2.2e-09; p+2SE 8.6e-79 to 8.5e-17; exact zeros 0/12; p+2SE below own t p 1.00; empirical Bernstein 3.9e-05 to 3.9e-05
K 5 q 4 N 20000 T2 3000: own t p 6.7e-07; p+2SE 2.5e-12 to 2.4e-06; exact zeros 0/12; p+2SE below own t p 0.83; empirical Bernstein 6.2e-04 to 6.2e-04
K 5 q 4 N 20000 T2 10000: own t p 6.0e-08; p+2SE 5.2e-31 to 4.5e-10; exact zeros 0/12; p+2SE below own t p 1.00; empirical Bernstein 6.2e-04 to 6.2e-04
K 5 q 4 N 20000 T2 100000: own t p 6.0e-10; p+2SE 9.8e-277 to 2.9e-61; exact zeros 0/12; p+2SE below own t p 1.00; empirical Bernstein 6.2e-04 to 6.2e-04
K 5 q 4 N 20000 T2 1000000: own t p 6.0e-12; p+2SE 0.0e+00 to 0.0e+00; exact zeros 12/12; p+2SE below own t p 1.00; empirical Bernstein 6.2e-04 to 6.2e-04
K 5 q 4 N 320000 T2 3000: own t p 6.7e-07; p+2SE 5.4e-07 to 6.4e-06; exact zeros 0/12; p+2SE below own t p 0.33; empirical Bernstein 3.9e-05 to 4.7e-05
K 5 q 4 N 320000 T2 10000: own t p 6.0e-08; p+2SE 4.9e-10 to 1.4e-06; exact zeros 0/12; p+2SE below own t p 0.67; empirical Bernstein 3.9e-05 to 4.1e-05
K 5 q 4 N 320000 T2 100000: own t p 6.0e-10; p+2SE 2.8e-49 to 4.1e-12; exact zeros 0/12; p+2SE below own t p 1.00; empirical Bernstein 3.9e-05 to 3.9e-05
K 5 q 4 N 320000 T2 1000000: own t p 6.0e-12; p+2SE 0.0e+00 to 3.9e-71; exact zeros 7/12; p+2SE below own t p 1.00; empirical Bernstein 3.9e-05 to 3.9e-05

few.py
seed 11: 38 clusters, terms 6, one on five: reference 0.0495 and 0.0098 at 0.05 and 0.01, chi-square 0.1863 and 0.0900
seed 11: 24 clusters, terms 2, one on five: reference 0.0515 and 0.0111 at 0.05 and 0.01, chi-square 0.1289 and 0.0636
seed 12: 38 clusters, terms 6, one on five: reference 0.0471 and 0.0092 at 0.05 and 0.01, chi-square 0.1783 and 0.0859
seed 12: 24 clusters, terms 2, one on five: reference 0.0517 and 0.0113 at 0.05 and 0.01, chi-square 0.1348 and 0.0669

hot.py
5 clusters T2 3 reference 0.43388 Hotelling 0.50000
5 clusters T2 8 reference 0.19425 Hotelling 0.27273
5 clusters T2 20 reference 0.06885 Hotelling 0.13043
20 clusters T2 3 reference 0.27526 Hotelling 0.26974
20 clusters T2 8 reference 0.04749 Hotelling 0.04391
20 clusters T2 20 reference 0.00215 Hotelling 0.00174
```

## Remediation, plan rev 6

| finding | verdict | what changed |
| --- | --- | --- |
| 1 | adopted | the empirical Bernstein bound replaces the mean plus two standard errors, zero counts as unresolved, and the bound is tested against the thin term's own p-value (sections 2 and 4) |
| 2 | adopted | `design_df` on every clustered projection coefficient, set in both stamps and carried through the median, with tests on repeats, strata and unequal weights (sections 3 and 4) |
| 3 | adopted | the three existing tests are named (section 4) |
| 4 | adopted | four doublings at most, a stop at a bound below 0.001, and the time stated (section 2) |
| 5 | adopted | the tolerance counts both errors: 0.0575 at 0.05 (section 4) |

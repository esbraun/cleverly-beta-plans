# X340 independent plan review, repeat

**Verdict — reopen before coding the reach.** Rev 14 repairs the two original blockers, but I found a new counterexample on a listed route and disproved the revised variance bound. The decision about accepting approximately .90 coverage remains with the owner.

## Blocker

### B4. One nearly zero fitted probability can conceal the other clipped followers

**Plan §2, lines 60–61, 75–77. High confidence in the counterexample.**

The omitted-weight RMS can be dominated by a follower whose residual is almost zero. The reach then discounts substantial errors among the other clipped followers.

I fitted this one-visit, unweighted LTMLE example, with bounds `(.4, 1)`, one fold, no censoring and no upper clipping.

| Stratum | Rows | Treated | Fitted treatment probability | Outcome |
|---|---:|---:|---:|---|
| 0 | 60,000 | 30,000 | .5 | Balanced .49 and .51 |
| 1 | 120 | 12 | .1 | Treatment indicator |
| 2 | 10 | 1 | .00004 | .5 |

The outcome learner pools strata 0 and 1 and distinguishes stratum 2. The treatment learner uses empirical cell probabilities except for the deliberately underestimated probability in stratum 2.

| Estimate | R | Reach | Rev 14 |
|---|---:|---:|---|
| Never | 1.000 | 0 | Show |
| Always | .118 | .540 | Show |
| Always minus never | .183 | .343 | Show |

The true contrast is **.00199568**.

| Fit | Estimate | Plugin 95% interval |
|---|---:|---|
| Clipped | .00124766 | [.00096222, .00154631] |
| Reference, lower bound `1e-7` | .00176140 | [.00085992, .00260702] |

The clipped contrast misses by **5.16 reported standard errors**. The coded ratio withholds it. Both contributing levels pass the proposed exemption, so inheritance does not rescue the decision.

Changing only the last fitted probability to its empirical value .1 leaves the clipped contrast practically unchanged, but raises its reach from .343 to **5.368**. It is then withheld.

The mechanism is straightforward. The one quiet follower receives omitted weight 24,997.5. The 12 materially wrong followers together receive 90. The RMS reads almost entirely the quiet follower.

This is a fixed-frame counterexample involving a misspecified treatment learner. It establishes a failure of the decision on that input, without establishing its repeated-sampling frequency.

**Smallest fix:** refuse the exemption when the omitted-weight RMS is dominated by an individual follower or cluster. Add this frame and its empirical-probability control to test 13. Investigate the concentration threshold before declaring it. An additional ordinary clipped-follower RMS also catches this particular example.

Neither P1 nor the existing *Mix* controls exercise this failure.

## Major

### M1. The revised Cauchy–Schwarz bound is false

**Plan §2, line 77. High confidence.**

I reproduced this with correct cell means and empirical cell probabilities.

| Stratum | Rows | Treated | Treated outcomes |
|---|---:|---:|---|
| 0 | 50 | 4 | 0, 0, 1, 1 |
| 1 | 1,001 | 100 | All .5 |

Use `always`, bounds `(.1, 1)` and one fold. Both strata clip.

| Quantity | Measured |
|---|---:|
| Bounded SE | .00951928 |
| Raw SE | .01189910 |
| R | .800000 |
| Reach | .524155 |
| Clipped followers | 104 |
| Actual raw/bounded SE | **1.250** |
| Claimed upper bound | **1.0514** |

The 100 essentially harmless followers inflate \(k\) while contributing no residual variance. Counting them cannot establish the asserted square-root improvement. The same issue applies to unequal cluster contributions.

**Smallest fix:** delete the general bound and its numerical coverage consequences. The implementation already has the omitted curve needed to measure the raw SE directly, in `inference/influence.py:4820–4860`. If the exemption needs a variance safeguard, use that measurement.

Add this example as a regression test. No amended test currently checks the asserted inequality.

### M6. Pooled retention bypasses the proposed implementation

**Plan §3, lines 175–177. `longitudinal/sequential.py:2041–2047`, `longitudinal/pooled_hazards.py:380–406`. High confidence.**

The amendment assigns arm-specific predictions to `_retention_factor`. A pooled censoring fit bypasses that helper entirely.

I fitted the balanced P1 frame with `hazard_pooling="pooled"`, 40,000 rows, a stochastic policy and iterated means. The route is accepted. It returns:

- `censoring_models=()`
- Observed retention .2 on 800 rows and 1 on 39,200 rows
- \(R=.328113\)

The correct arm-specific mass is .155556. The observed-arm calculation gives .003111. The returned record cannot supply the missing predictions after fitting.

The proposed fallback to infinity is safe if applied here. The implementation description nevertheless promises arm-specific predictions wherever a retention model is fitted, and the pooled path cannot deliver them through the named helper.

**Smallest fix:** extend the pooled prediction designs before `cross_fit_predictions`, or explicitly classify pooled retention as ratio-only. Require test 13 to run P1 with pooling enabled. For eliminated competing events, require the arm-specific product of both retention factors, as `sequential.py:2077–2115` does for the existing mechanism.

## Original findings

| Finding | Rev 14 disposition | Theory and test sensitivity |
|---|---|---|
| **B1** | Closed in principle, subject to M6 | Arm-specific retention is correct. Test 13 and P1 distinguish .155556 from .003111. |
| **B2** | Closed | Refusing the exemption when the upper bound clips a supported at-risk arm is sound. Test 13 would reject a finite mass on the specified upper-clipping fixture. |
| **B3** | Pending owner decision | `scope.md:52–58` explicitly replaces the previous acceptance criteria. The amendment is candid. No statistical gate establishes owner agreement. |
| **M1** | Partially closed | The telescoping explanation and residual-proxy qualification are improved. The replacement variance theorem fails on the example above. No named test detects it. |
| **M2** | Closed as a planned requirement | The registered builder, named estimates, composed contrasts, 30 designs and escalation to 1,000 draws address the gap. The probability of missing a true 7% loss at screening is .0064. The census remains to be executed. |
| **M3** | Substantially closed | K4 now gates the added subset. P1 tests the dropout failure. B1 has a pilot count and the red-cell decisions are specified. The K4 gate would detect poor added-set coverage hidden by the other draws. |
| **M5, separable** | Closed | Ratio-only is justified by the missing composed/factual survival factor. Test 13 explicitly requires infinity. The .8 versus .08 example would otherwise undercount by tenfold. |
| **E1** | Closed for the identified mechanism | One bounds a risk-regression error. Test 13 explicitly controls against .5. P1 alone would not distinguish these constants. The cost on good hazard fits remains unmeasured. |

## Minor

**Plan §5, lines 292 and 308.** B1 receives a pilot threshold of .90 in rule (c), but rule (c) still names only K and E cells. B1 is separately classified as *price*. Explicitly include B1 in the pilot predicate and test a pilot coverage of .899. High confidence.

No other minor finding from the amendments.

## Commits and command record

- Library `ad6f53f6e1df8fdbcc6bd009e144f0a159d57e1c`
- Plan comparison `3bf83ddd62c6d7c67ea22acefe45ed65858aa90b` → `1370affb6a197ef6f1a1165c628e2295320a8e5c`

The full chronological command list, including setup, inspection, dependency installation, unsuccessful probes, Python source and subsequent corrections, is in [commands.txt](sandbox:/dev/shm/commands.txt). Repository account components are redacted as requested.

The final reproduction scripts are [contrast](sandbox:/dev/shm/x340.py), [variance](sandbox:/dev/shm/variance.py) and [pooled retention](sandbox:/dev/shm/pool.py).

**Tools used:** one persistent Bash shell through `exec_command` and `write_stdin`, invoked through the tool dispatcher. Shell commands used `git`, `cd`, `export`, `printf`, `pwd`, `df`, `ls`, `grep`, `head`, `tail`, `sed`, `cat`, `echo`, `history`, `python` and `python -m pip`. Installed `narwhals` and `cloudpickle` under `/dev/shm`. No app, connector, `gh`, test suite or study. No push or post.
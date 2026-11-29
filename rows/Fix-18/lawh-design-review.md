# Fix-18 law H study design review (Opus, medium), round 1, on cleverly-tmle 6d2cf52

Reviewed: `rows/Fix-18/lawh-study.md` (rev 1), cleverly-tmle `claude/fix18-lawh` at `6d2cf52`, plan
`default-change-plan.md` ("The change", "Law H") on `origin/claude/project-thread-x2kb3b`.

## Verdict: queue after fixes

The law, its truth, its EIF, the oracles and the seeding are correct. I recomputed two of them
independently. The pilot will see the defect. Two declaration defects have to be fixed before the
pilot is read:

- reading 5's net part fails a working remedy;
- the pilot's "raise R" rule cannot be satisfied.

Separately, and before anyone commits the runner hours, Eric should see one decision finding (D1):
**at n = 2,000 on law H, the new default is effectively the old default.** Its node-2 Super Learner
gives the lasso weight 1.0, so at 2,000 the study's answer is already very likely "reading 3 fails".

Counts: 2 blockers, 4 should-fix, 2 nits, 1 decision finding.

## Readings: pass probability, power and smallest cell

"Working remedy" means X behaves as the targeted candidate did on the matched law (Stage 4: 4b
against 4g, 4a against 4e, 4c against 1b, 400 pairs each). To get these numbers I ran the law H
reader's own functions on those artifacts (`matched.py`, `h4size.py`). "Power" is whether the old
default (Stage 2/3 on the matched law, plus law H probes of H1) fails the reading. Smallest cell:
each Super Learner inner training fold holds 800 units at n = 2,000 (5 outer folds, then 2 learner
folds). The held band A2 > 5.5 holds 7.4% of the mass, so about 59 units there (237 at 8,000). The
lowest band [0, 2) holds about 46 units.

| reading | pass probability, working remedy, R = 400 | power against the old default | smallest per-fold cell |
| --- | --- | --- | --- |
| 1 net(X)-net(O) <= 0.05, H2 | 0.99 (2,000; gap -0.0067, SD 0.024), 1.00 (8,000; SD 0.013) | none: H1 gap -0.100 / -0.031, which passes | 59 units, held band |
| 1 same, H4 | 0.78 per contrast at 2,000 (4c prior +0.0325, SD 0.023); 0.78 to 0.99 at 8,000 depending on the prior | none | same |
| 2 rate, H2 | about 1.00 (matched X var_R 0.091 to 0.024, ratio 3.8) | yes: H1 ratio 0.115 / 0.073 = 1.57 < 2 | same |
| 3 \|curve(X)-curve(O)\| <= 0.05 | 0.995 (2,000; gap -0.019, SD 0.012), 1.00 (8,000) | yes: H1 gap -0.24 / -0.19 matched; -0.16 to -0.45 on 4 law H probes | same |
| 3 SE-ratio 99% interval holds 1 | about 0.93 at 2,000 (X's SE ratio 1.043, as the oracle's 1.044), 0.99 at 8,000 | none at 2,000 (H1 interval [0.870, 1.067]); yes at 8,000 ([0.825, 0.982]) | same |
| 4 efficiency, 8,000 | about 1.00 (gap -0.009, SD 0.014) | none: H1 gap -0.031 | 237 units |
| 5 net(H2)-net(H1) <= 0.02, as declared | **0.001 at 2,000, 0.45 at 8,000** (B1) | not applicable | 59 units |
| 5 SE-ratio distance, upper bound <= 0.02 | about 1 (upper bound -0.022 / -0.040) | not applicable | same |
| 5 coverage(H2) >= coverage(H1) - 0.02 | high (+0.005 / +0.030) | not applicable | same |
| Family as declared | **at most 0.001** (reading 5); 0.13 to 0.29 from `predict` on eight 50-draw matched-law pilots | | |

## Checks

### 1. Law: no finding

- **Truth.** I recomputed it with independent code (`truth_indep.py`). It writes its own density,
  uses probabilists' Gauss-Hermite with 200 nodes in W2 and its own dose cuts. It agrees with
  `TRUTH` to -1.5e-11 on all three plans, and to 1e-12 on the contrasts.
- **var(D0)**, recomputed on 2,000,000 fresh draws (seed 424242): `scale` 0.16618, `up` 0.10318. The
  mean per-draw `var_d0` of 40 to 200 probe frames is 0.16617 and 0.10298.
  - Over 1,000 blocks of 2,000 draws, n·Var(block mean)/var(D0) is 0.954 and 0.943. Over 300 exact
    frames it is 1.02 and 1.06.
  - E[r2] = 0.9997 and 0.9998, which checks the ratio's normalization.
- **Positivity.** Over 2e6 draws: E[r2²] = 1.71 (`scale`) and 1.45 (`up`); max 53 and 10.8;
  P(r2 > 5) = 0.0045 and 0.0010. `g_bounds` (0.001, 1) does not bind.
  - D0's kurtosis is 93 on `scale`, so the per-draw `var_d0` has a relative SD of 0.21. The plan
    says "the per-draw curve is precise", but per draw the H3 curve/var(D0) has an SD of 0.12 to
    0.14 at 2,000 and 0.07 to 0.08 at 8,000. The paired differences are still precise enough
    (below).
- **EIF and `node_ratio`** match Theorem 2 with r1 = 1:
  - the hold is strict, as `Shift`/`Scale` hold when `forward(a) > cap` (`policy.py:1866`, `:1927`);
  - the moved source applies only for b <= 5.5;
  - the Jacobian is 1/1.25.
- **Designs.** I patched the oracles to log the designs the route passes, and matched the rows to the
  frame row by row (`probe_design.py`):
  - classifier node 2: `[A2, W1, W2, W3, L2, A1]`; node 1: `[A1, W1, W2, W3]` (steps omitted);
  - outcome: `[W1, W2, W3, L2, A1, A2]`, so `CorrectOutcomeH`'s last column is A2;
  - pseudo: `[W1, W2, W3, A1]`.

  All are as the oracles assume. The oracle is good:
  - H3 over 200 probe draws at 2,000: var_R/V 0.013, mean R/√V -0.004 / -0.001, median curve 1.02
    to 1.03, ratio MSE 0.002 to 0.003;
  - over 30 draws at 8,000: var_R/V 0.003.
  - Mean SE/√(var(D0)/n) = 1.01 at both sizes, so the oracle's SE is calibrated. Its 200-draw SE
    ratio of 0.92 to 0.94 comes from noise in Var(P_n D0) over the draws (1.11 to 1.14 of
    var(D0)/n in that set).

### 2. Controls: H1 is the old default exactly; the defect is visible (no finding)

- `default_library` is byte-identical before and after the change.
- H1's explicit `SuperLearner(library=default_library(...))` is resolved by `seed_unset` with the
  integer learner seed. Its members are seeded at fit time with `self.random_state`
  (`super_learner.py:342-367`). That is the same as `default_library(random_state=seed)` on the
  old `library=None` path.
- H1 keeps the ungrouped lasso.
- On law H, H1 against H3 at 2,000 (4 probe draws):
  - curve gaps on `scale`: -0.16, -0.43, -0.45, -0.38; on `up`: -0.07, -0.19, -0.23, -0.25;
  - the median gap far exceeds 0.08, so "sees the defect" will pass;
  - H1 fails reading 3 decisively.

### 3. Sizes: no finding

The smallest per-fold cells are about 46 to 59 units at 2,000 (table above). HGB uses
`min_samples_leaf=20` and RF uses 10, both feasible. The lasso, the dose second-order candidate
(about 23 features on 1,600 stacked rows) and the oracles all fit. The 2,000 cells see the
candidate overfit (D1); that is a finding about the remedy, not about the size.

### 4. Pass probability and `predict`: see B1, B2

### 5. Something to measure: see D1

Readings 1 and 4 have no power against the old default on either law. That is acceptable only
because they are declared as guards (Q3 below). Reading 5 at 2,000 measures nothing on law H (D1).

### 6. Declaration and reader: see S2, S3

The seeds are disjoint. The test asserts 1,600 distinct states. The bound seed is an integer
`default_rng` seed outside the `SeedSequence` tree. Pilot and full are separate phases. The
bootstrap resamples arms jointly where they are paired. The rate reading resamples the two sizes
independently, which is correct because their frames are independent. The escape clause
(|var_R(X,8000) - var_R(O,8000)| <= 0.005) cannot pass a large remainder for the wrong reason: O's
share at 8,000 is 0.003, so the escape needs X <= 0.008.

## Findings

### B1 (blocker). Reading 5's net part fails a working remedy

**Fix changes the declaration** (plan reading 5, `lawh-study.md`, reader).

`mtp_ratio_second_order_read.py:245-249` gates `net(H2) - net(H1) <= 0.02`. The old default's
`net` is *negative* (Cov(P_n D0, R) < 0), so a remedy that moves `net` up to the oracle's fails.

I ran the reader's own `stats_of` and `bootstrap` on the matched law, with Stage 2/3 as H1, 4b/4a
as H2 and 4g/4e as H3:

| n | net(H1) | net(H2) | net(H3) | net(H2) - net(H1) | P(pass), bootstrap |
| --- | --- | --- | --- | --- | --- |
| 2,000 | -0.075 | 0.018 | 0.025 | **+0.093** | 0.001 |
| 8,000 | -0.022 | 0.001 | 0.009 | **+0.022** | 0.45 |

So the reading would have failed the remedy that Stage 4 accepted. It also passes trivially when
H2 equals H1 (D1). A negative `net` is not a virtue: the coverage defect is the curve and SE
shortfall, not the excess variance.

**Smallest fix** (margin unchanged): `net(H2) <= max(net(H1), net(H3)) + 0.02`, so H2 adds no
excess variance beyond the worse of the old default and the oracle. On the matched law that gives
0.018 <= 0.045 and 0.001 <= 0.029, so it passes. An alternative is the distance form already used
for the SE ratio: `|net(H2)-net(H3)| - |net(H1)-net(H3)| <= 0.02`. Add a synthetic test to
`test_mtp_ratio_second_order_law.py` in which H1's `net` is below O's and H2 equals O. With the
current code that test would fail.

### B2 (blocker). The pilot's sizing rule cannot be satisfied, and `predict` is not a sound way to size R

This is open question 1. **Fix changes the declaration.**

`predict` (`read.py:272-309`) has four problems:

- **It cannot reach 0.90.** It multiplies in `(two_sided*0.99)**8`, which is at most 0.923, and the
  H4 net factor four times. On eight disjoint 50-draw "pilots" cut from the matched law (Stage 2
  against 4g), `predict` returns a family of **0.13 to 0.29** (`predict_eval.py`). Raising R never
  passes the rule, so after the pilot R would be chosen by hand.
- **It omits readings 2 and 5.** Reading 5 is the reading that fails (B1).
- **Its noise is a biased proxy:**
  - It uses H1 against H3 noise in place of X against O. On the matched law at 8,000 the net SD is
    0.026 for H1 against O but 0.013 for X against O. The curve SD is 0.0047 against 0.0077, which
    goes the other way.
  - It applies the 2,000 SD to the 8,000 readings.
  - The bootstrap SD of 50 heavy-tailed pairs (kurtosis 93) gave net_sd 0.025 to 0.041 against a
    true 0.024.
- **It treats `up` and `scale` as independent.** They share every draw.

**Recommended rule, declared before the pilot is read (margins unchanged):**

1. **Noise.** Take each reading's paired X against O SD at R = 400 from the matched law's 400-pair
   artifacts:
   - net: 0.024 at 2,000 and 0.013 at 8,000;
   - curve: 0.012 and 0.0077;
   - efficiency: 0.014 at 8,000;
   - H4 net: 0.023.

   Scale them by the law-H-to-matched ratio of the H1 against H3 bootstrap SD. Compute that ratio
   the same way on 50 draws on both laws: the pilot's 50 pairs against Stage 2 / 4g replicates
   0 to 49. The pilot then measures only a noise ratio, and the precise levels come from 400
   pairs.
2. **Gaps.** Use the Stage 4 matched gaps, as now.
3. **Target.** Use per-reading targets, not a product: every margin reading (1, 2, 3 curve, 4, 5 with
   the B1 fix) at least 0.95 on each contrast and size. The SE-ratio intervals are fixed-level 99%
   tests whose false-fail rate does not depend on R. Exclude them from sizing and state their joint
   false-fail rate: at most 4% on H2 (2 sizes, with the contrasts highly correlated).
4. **R.** R is the smallest of {400, 800, 1,200, 1,600} that meets the targets, per arm pair.
5. **H4.** Under the 4c prior, H4's net at 2,000 reaches 0.86 / 0.91 / 0.94 / 0.97 at
   R = 800 / 1,200 / 1,600 / 2,400. Eric chooses one of these now, before the pilot:
   - (a) run H4 and H5 at 2,000 with R = 1,600 (about +28 CPU-h; H5 is negligible);
   - (b) H4's net at 2,000 becomes reported-only.

   I recommend (b). On law H the registered learners are almost correct: H5 matches H3 to the
   third decimal over 200 probe draws (curve 1.029 against 1.028, var_R/V 0.013 against 0.013, SE
   ratio 0.939 against 0.939). So the H4 readings largely duplicate H2's, and the 4c prior is a
   matched-law artifact.

### D1 (decision finding, for Eric before the queue). At 2,000 on law H the new default is the old default

These came from five H2 probe fits on probe-only seeds (`7_770_000 + ...`, outside the study's
`SeedSequence` tree), with the node-2 Super Learner patched to log its members and weights
(`probe_weights.py`):

- **Weights at 2,000.** The lasso gets weight 1.0 in 7 of 10 node-2 fits, and 0.76 to 0.94 in the
  rest. The two `dose_second_order` candidates' CV log loss is 0.002 to 0.005 above the lasso's,
  which is about the p/2N overfitting cost of about 23 features on 3,200 stacked rows.
- **Weights at 8,000.** The candidates take 0.34 to 0.77 of the weight, and their CV risk is about
  0.001 below the lasso's.
- **Curves at 2,000.** H2's per-draw curves are within 0.01 of H1's on all 4 paired draws. They are
  0.16 to 0.44 below H3's on `scale` and 0.07 to 0.26 below on `up`.

Expected consequences:

- reading 3 (curve) on H2 at 2,000 fails almost surely;
- reading 5 at 2,000 measures nothing (H2 equals H1);
- the default question is decided at 8,000.

This is the evidence the study exists to produce, not a design flaw. It is still worth Eric's
decision before the runners spend about 90 CPU-h on an outcome at 2,000 that is already largely
known. **The law must not be redesigned in response.** The pilot's only redesign trigger is
"H1 does not see the defect", and these probes show it does. The declaration should record that a
reviewer fitted 4 H2 draws at 2,000 and 1 at 8,000 on probe seeds before the freeze. The rev-1
one-draw check also fitted H2 and H4 on pilot replicate 0, against "no H2 or H4 draw comes before".

Fix (no declaration change): S3's weight record turns this into a reported reading.

### S1 (should-fix). Oracle sanity stop on H3 and H5 at both sizes

This is open question 2. **Fix changes the declaration** (it adds a stop).

Adopt Stage 4's check 0 at each size: Var(R)/V <= 0.03, |mean R|/√V <= 0.05, and the SE-ratio
99% interval holds 1. If an oracle fails, the reader stops and nothing is read. Without the stop,
an oracle with a broken design or a truth error would silently move every paired reading.

The thresholds are feasible on law H:

| statistic | H3, n = 2,000 | H3, n = 8,000 | H5 |
| --- | --- | --- | --- |
| Var(R)/V | 0.013 | 0.003 | 0.012 to 0.013 |
| \|mean R\|/√V | 0.004 or less | 0.022 | 0.008 or less |

The SE of mean R/√V at R = 400 is about 0.006. Implement it in `readings()` before the gated
readings, using the `mean_R` that `stats_of` already computes but no reading uses.

### S2 (should-fix). The reader checks neither phase nor completeness

**No declaration change.**

- `load` (`read.py:86-99`) checks arm and n but not `row["phase"]`. A `pilot DIR` holding full-run
  files would read full draws before the freeze, and a full read could include pilot lines.
- `paired` (`read.py:102-103`) and reading 5 (`:241`) pair on the intersection, so a lost lane
  silently shrinks R.
- Reading 2 compares X at 2,000 with X at 8,000, with no count check.
- `run.py:219` resumes by replicate only, whatever the arm, phase or n of the existing lines.

Fix:

- require `row["phase"]` equal to the mode (`"pilot"` or `"full"`);
- require each arm's replicate set to equal `range(R)` (50 or the declared R), or stop;
- make `run` refuse a file with a line of another arm, phase or n.

### S3 (should-fix). H2 and H4 do not verify or record that the candidates are fitted

**No declaration change** (reported values).

`run.py:144-147` asserts only the classifier route, and `_require_new_default` only that
`ratio_library` imports. If the candidates ever failed to attach on the longitudinal path, H2 would
equal H1 and reading 5 would pass trivially, which is exactly the D1 pattern. Record per draw, for
each moving plan and outer fold, the node-2 Super Learner's `learner_names_`, `coef_` and
`cv_risk_`. Assert that both `dose_second_order_*` names are present for H2 and H4 and absent for
H1. Report the median candidate weight per size as reading 6.

### S4 (should-fix). Open question 3: reading 1 is one-sided

**Clarifying change to the declaration's text only.**

Keep reading 1 one-sided. Its job is a guard: it catches a remedy whose remainder adds variance
that the curve would not show. Readings 1 and 4 have no power against the old default on either
law (H1's net gap is -0.10 / -0.03; its efficiency gap at 8,000 is -0.031). The declaration should
state this, and name the defect detectors:

- reading 3, curve (H1 gap -0.24 / -0.19 matched, at most -0.16 on law H);
- reading 3, SE interval at 8,000;
- reading 2 (H1 ratio 1.57).

Making reading 1 two-sided would wrongly fail a remedy whose `net` stays negative like the old
default's, and it would not detect the coverage defect any better.

### N1 (nit)

The cost placeholders `{T8_H1}`, `{T8_H2}` and `{FULL_CPU}` are unfilled (`lawh-study.md:68-69`).
The runner brief needs them.

### N2 (nit)

The SE-ratio bootstraps of H2 and H4, and of `up` and `scale`, share one seed offset (`n`,
`read.py:195`). The resample indices are therefore identical across those four intervals, which
correlates their 1% false-fail events. That is harmless, but it should be stated, or the offsets
made distinct.

## Probe files (scratch, kept because cited)

All under `/tmp/claude-0/-home-user/d452d445-3a7d-5da2-852c-0a8c90c4c98c/scratchpad/review1/`:

- `truth_indep.py`: the independent truth;
- `matched.py`: law H's reader applied to Stage 2/3/4, the source of B1 and the table;
- `h4size.py`: the H4 net R curve;
- `predict_eval.py`: `predict` on eight 50-draw matched pilots;
- `probe_design.py`: design column order;
- `probe_weights.py` and `w8000.log`: Super Learner weights;
- `probe_fits.py`, `summ.py`, and `h1_2000.jsonl`, `h2_2000.jsonl`, `h3_2000.jsonl`,
  `h3_8000.jsonl`, `h5_2000.jsonl`: probe fits on seeds outside the study tree.

# Fix-9 plan review of rev 3.1

Reviewer: Opus, cloud subagent, 2026-11-14. Plan reviewed: `rows/Fix-9/plan.md` rev 3.1 (commit
`1712b1d`). Scope: only what rev 3.1 changed, that is 3.6 (PR 4), 3.7 (PR 5), 5.1 (the new classifier
cells, `cluster_warning`, R = 3,200, the budget), Table 5b, 5.3 (the route rule, the pins, the
526.8 CPU-h total, the cells that leave the list because of `policy_steps = "omit"`), 7 and 8. PR 1's
code was not reviewed. Code was read with `git show` at `0ffb28e5` (the plan's ref) and `1b3148dd`
(origin/main). The plans branch has no copy of X77's study, so claims about it were taken from the
plan.

Scripts and outputs are in `rows/Fix-9/probes/review31/`. Run them with
`/home/user/cleverly-tmle/.venv/bin/python`. `drclf.py` imports cleverly from an extracted `0ffb28e5`
tree at `/tmp/claude-0/fix9-review31/src0/src`, plus rev 3's `laws.py` and `truth2.json`, which were
copied beside it. Its `sys.path` lines need editing to rerun it elsewhere.

## Verdict

**Amend, then implement.** The PR 4 step construction is sound. The resolved default is the right
shape. The two gaps are both in the evidence plan:

- The gated classifier DR cells assert a calibration claim that the theory does not give, and their
  pass probability is computed at a target they do not sit at. The reason the plan gives for running
  them at 8,000 runs against the measured scaling (finding 1).
- PR 5's resolution misses estimators whose own checks refuse anything other than `"density"`
  (finding 2).

Counts: **1 blocker, 4 major, 7 minor, 3 nits.**

## Checks that pass (no finding)

- **The steps are a standard step with a correct remainder argument.** Given the policy and the
  bounds (declared, or computed on the fold's training rows), each column is a fixed indicator
  function of `(x, h)`. So the classifier's design is a fixed, finite feature map. The product
  remainder `E0[(r^ - r0)(Q0 - Q^)]` keeps its form, and the steps change only approximation, not
  identification. This is feature engineering for a Section 5.4 classifier. It needs no new limit
  theorem, and the plan claims no rate from it (3.6, "Theory"). No finding.
- **Each branch kind and cap shape gets the right indicators.** I checked these against the lowered
  maps at `policy.py:1733-1760` (Shift), 1808-1832 (Scale), 1880-1905 (Piecewise, with the
  `uncovered` identity piece) and 1969-2000 (ModifiedPolicy, per-row bounds):
  - A capped shift gives `s = 1{x <= c}` and `t = 1{x > c - delta}`. On Gcap these are the two
    jumps of `r0` (`_shift_ratio`, 1754-1772).
  - Scale has the same structure.
  - Piecewise and ModifiedPolicy pieces carry their row-specific bounds.
  - A `to_atom` interval adds nothing to the continuous part. The ends of a collapsed interval are
    ends of the neighbouring pieces, so the identity and image indicators place them.
  - The image of a declared atom must be a declared atom (`check_continuous_policy`, 2295-2326), so
    an atom's mass never lands on a continuous dose that no step covers.
  - On a mixed dose, a step column evaluated at an atom row is one more feature beside the atom
    indicator. It changes nothing about the dominating measure, as the plan says.
  - The exceptions are degenerate columns: see finding 8.
- **The per-fold steps are leak-free under cross-fitting, as specified.** In `classifier_ratio`,
  fold `f` trains on `train` and predicts on `test` (`density_ratio.py:166-178`), and
  `assigned_by_fold` already carries fold `f`'s tuned map. If `steps(dose, rows, fold)` takes its
  bounds from fold `f`'s training rows and its branch from `by_fold[f]`, nothing about a held-out row
  enters its own features. The row set is wrong for longitudinal nodes, though (finding 3), and no
  test pins the training-rows rule (finding 9).
- **The arithmetic in 5.1 and 5.3.** I recomputed every figure (`checks.py`, output below). The
  arm pass probability is 0.9975 at R = 3,200 and the ten-arm family 0.975. At 2,800 the arm is
  0.9922 and the family 0.925. Table 5b reproduces: T 0.597, B 0.555, G 0.931, U 0.878, the 3.0
  clauses 0.866, 0.709 and 0.582, the 20,000 clause 0.617, and the family 0.0042. The
  `cluster_warning` clauses give 0.977 (at least 26 of 30 C draws warn) and 0.961 (at most 6 of 220
  G and T draws warn). The 5.1 budget lines sum to 1,060.5, or 1,325.6 with margin. The 5.3 rows sum
  to 526.8, or 658.5 with margin.
- **Table 5b's at-risk declaration is honest.** The tail reading belongs to *reported* cells, and
  its thresholds are unchanged. The plan states the low pass probabilities and why (zero-count
  clauses on 10 to 60 draws, and the grid trade-off on T and B). All three marks of the misfit
  signature are numeric, computable from cached fits, and declared before the run:
  - exact masses on the same grid read at most 0.15;
  - the five worst rows carry at least half the squared error;
  - the worst row's fitted bin log probability is off by at least 2.

  A breach without all three marks is a defect suspect. This is routing declared in advance, not a
  relabelled red cell. One refinement is in finding 10.
- **`policy_steps = "omit"` and the cells that leave the list.** mtp-pricing's `QuadraticLogistic`
  adds `piece_indicators` (`mtp_pricing_common.py:669-692`), the breaks `1.12 l`, `u / 1.12`,
  `l / 0.85` and `0.85 u`. Those are exactly the jumps of `price_up` and `price_down`
  (`node_policy`, 183-201, and `induced`, 211-224). So opting out loses no step on law P. `OracleRatio`
  and `OracleLogOdds` are oracles. Dropping Fix-5's `QuadraticLogistic` cells, X77's cells and the
  refuter band from the PR 4 list is correct, provided W11c's byte-identity check holds. The claim
  about how W11c's mutation fails is wrong, though (finding 7).

## Findings

### 1 (blocker). The gated classifier DR cells assert a calibration claim the theory does not give; 8,000 is not more favourable than 2,000

**What the plan says.** The plan adds gated `double_robustness` cells on the classifier route (G and
T at 8,000, R = 3,200). They use the wrong Q (OLS on `[1, A, W1, W2]`) and the estimated classifier
ratio. Their pass probability is computed *at target* (0.9975 per arm). The plan keeps 8,000 for two
reasons: the density DR cells run there, and "T's classifier error falls slowly with n (Table 3b),
which a 2,000 cell would read at a larger remainder."

**The theory.** With Q wrong, the remainder `E0[(r^ - r0)(Q0 - Q̄)]` is *linear* in the ratio
error, which is the linear-remainder pattern of `guide/science.md`. In SE units it is
`sqrt(n) E[(r^ - r0)(Q0 - Q̄)] / sigma`. That goes to zero only if the classifier's error in this
functional is `o(n^-1/2)`, and no nonparametric classifier delivers that. So the TMLE stays
consistent under a wrong Q, but its Wald interval is not guaranteed to be calibrated. The density DR
cells avoid this because they use the **oracle** density, so the remainder is exactly zero. The two
families are not comparable at any n, which removes the first reason.

**Measured.** I ran `drclf.py`: wrong Q, classifier route, cross-fitted, with the lowered-map steps,
on rev 3's laws. It reports `rem = sqrt(n) E_n[(r_n - r0)(Q0 - Q_ols)] / SD(D0)`, the
`drproxy4.py` remainder proxy, in SE units.

`summ.py drclf_logit.jsonl` (`LogisticRegression` with the steps, `run_logit.sh`):

```text
law n variant draws | ratio median | rem mean (sd) | z mean | cover | se_proxy mean | sec
('G', 2000, 'logitsteps') 40 | 0.0195 | -0.044 (0.167) | 0.289 | 0.95 | 1.078 | 0.1
('G', 8000, 'logitsteps') 30 | 0.0097 | -0.033 (0.146) | 0.114 | 0.9 | 1.079 | 0.1
('G', 32000, 'logitsteps') 10 | 0.0054 | 0.052 (0.131) | 0.03 | 1.0 | 1.076 | 0.3
('T', 2000, 'logitsteps') 40 | 0.0477 | -0.267 (0.141) | 0.142 | 0.95 | 1.065 | 0.1
('T', 8000, 'logitsteps') 30 | 0.0347 | -0.418 (0.142) | -0.247 | 0.967 | 1.051 | 0.2
('T', 32000, 'logitsteps') 10 | 0.0299 | -0.743 (0.170) | -0.509 | 0.9 | 1.051 | 0.8
```

`summ.py drclf_stack.jsonl` (the gated configuration: the default stack with the steps,
`run_stack.sh`):

```text
law n variant draws | ratio median | rem mean (sd) | z mean | cover | se_proxy mean | sec
('G', 2000, 'steps') 4 | 0.0312 | -0.097 (0.126) | 1.346 | 0.75 | 1.083 | 107.4
('T', 2000, 'steps') 6 | 0.0656 | -0.392 (0.134) | 0.23 | 1.0 | 1.082 | 117.8
('T', 8000, 'steps') 3 | 0.0335 | -0.415 (0.101) | -0.075 | 1.0 | 1.044 | 418.4
```

I stopped the stack run before its G draws at 8,000, to stay inside the machine share. Six, three
and four draws are few. The per-draw `rem` values are tight, though: T at 2,000 runs from -0.21 to
-0.57, and T at 8,000 from -0.30 to -0.48 (`drclf_stack.jsonl`).

Reading the tables:

- **On T the remainder does not shrink with n in SE units; it grows.** With the logistic learner it
  goes from -0.27 to -0.42 to -0.74 SE (2,000, 8,000, 32,000), and the mean z of the estimate follows
  it (0.14, -0.25, -0.51). With the default stack it is -0.39 SE at 2,000 and -0.42 SE at
  8,000. This is the scaling the plan's second reason gets backwards. A slowly falling ratio error
  times `sqrt(n)` gives a *larger* remainder at 8,000, not a smaller one.
- **On G the remainder is near zero** for the logistic learner. That is expected, because the log
  ratio of a Gaussian shift is linear in `(a, c(w))`, so the logistic classifier is correctly
  specified. With the default stack, G at 2,000 reads -0.10 SE over 4 draws.
- **The pass probability is not 0.9975 on T.** A bias b moves coverage to
  `Phi(1.96 - b) - Phi(-1.96 - b)`: 0.930 at b = 0.42, 0.921 at 0.5 and 0.885 at 0.74 (`checks.py`).
  The coverage clause's floor of 0.92 therefore sits at about b = 0.5. On the stack's measured remainder (about 0.4 SE at both sizes) the T cell reads about 0.93, one to
  two coverage SDs (0.0046 at R = 3,200) above the floor, before any other finite-sample bias. That is
  not 0.9975, and with the logistic learner's growth it is worse at 8,000. A red T cell would then be neither a finite-sample red
  (its coverage would not be consistent with 0.95) nor a defect. The declared red-cell reading has no
  route for it, and `guide/studies.md` says an unfixed defect never ends as an owner row.

**My call on 8,000 against 2,000.** On statistical merits, 2,000 gives the same evidence. On T the stack's remainder in SE units is level
(-0.39 against -0.42), and the logistic learner's grows (-0.27, -0.42, -0.74). 8,000 gains nothing:

- the density DR comparison it was meant to match uses an oracle density;
- the remainder in SE units is no smaller at 8,000 on either learner, and larger with the logistic
  one;
- a fixed-size defect becomes `sqrt(4) = 2` times easier to see, but so does the honest remainder.

Neither size turns the claim into one the theory supports. The 8,000 cells cost 664 CPU-h of the
study's 1,060.5. At 2,000 the same arms cost about 3,200 x (100 + 100) s = 178 CPU-h with steps, or
150 at the plan's 70 s figure (see finding 6).

**Remediation.**

1. State in 2.2 and 2.7 that a learned ratio with a wrong Q has a remainder linear in the ratio
   error, so the classifier route claims DR *consistency* and not DR interval calibration.
2. Then do one of the following:
   - (a), preferred: make the classifier DR cells **reported** at 2,000 (G and T, about 400 draws).
     Their declared reading is the bias in SE units, the remainder proxy, and coverage. Keep the
     both-wrong control as a reported contrast. At 2,000 its TMLE-limit bias is about 1.09 SE on G
     (2.18 / 2), so coverage is about 0.81, still clearly separated.
   - (b): keep them gated at 2,000, scope the claim to "at n = 2,000 on G and T", and have the
     design test compute the pass probability with the pilot's measured remainder rather than at
     target, raising R or declaring T at risk in advance as Table 5b does.

   Either way, drop the 8,000 classifier arms. The family then has eight gated arms (or ten at
   2,000), and the arm-pooled sizing is recomputed.
3. Remove the sentence "which a 2,000 cell would read at a larger remainder".

### 2 (major). The resolved default misses estimators whose own checks refuse anything other than `"density"`

3.7 lists the sites that change: `methods.py:512`, `methods.py:532`, `tmle.py` 1303 and 1536,
`longitudinal/estimator.py` 4506, and docstrings. It resolves to density "where the classifier is
refused … every method whose `_ratio_refusal` is set." That misses the following.

- **`SurvivalCTMLE` and `SurvivalDRTMLE`.** These are subclasses of `LTMLE` with their own `__init__`
  default (`collaborative.py:1524`, `drift.py:1587`, both `ratio: str = "density"`). Each has its own
  refusal: `if self.density_bins is not None or self.ratio != "density"` (`collaborative.py:1687`,
  `drift.py:1672`). The study route passes `models.ratio` through (`methods.py:1280`). Under
  `ModelSpec(ratio=None)`, every study fit with these engines would be refused, with a message about
  `ratio='classifier'` that the user never set. These classes do not use `_ratio_refusal`, so the
  plan's rule does not reach them. The task named collaborative and drift explicitly.
- **The methods-level guard.** `methods.py:1157` refuses when `self.models.ratio != "density" and
  self._ratio_refusal is not None`. With `None`, that refuses `CollaborativeTMLEMethod`,
  `DRTMLEMethod`, `AdaptiveIPTWMethod` and `IPSIMethod` (1623, 1798, 1944, 2712) under the default.
  It has to read `== "classifier"`, or run after resolution. The plan never says which.
- **Other signatures that keep `"density"` and get no mention:** `longitudinal/estimator.py` 7057
  (`LTMLE.__init__`), 7328 (`SDR.__init__`), 7846 (`_Baseline.__init__`, the longitudinal
  baselines), `sdr.py:444`, `sequential.py` 1077 and 1299, and `_support_rows.py:3397`. Only their
  docstrings are listed. Unless each public signature takes `None`, the "resolved default" is the
  default of `TMLE` and `ModelSpec` only.
- **Hazard MTP after #646.** This is `LTMLE(survival_model="hazard")` with a continuous node, which
  resolves to the classifier under the plan's rule. The plan pins `G61.density`, but the resolution
  table (W13) has no hazard case.

Commands:

```text
git grep -n 'ratio: str = "density"\|ratio: Literal\[' 0ffb28e5 -- src   # 13 sites
git show 0ffb28e5:src/cleverly/longitudinal/collaborative.py | sed -n 1687p
git show 0ffb28e5:src/cleverly/methods.py | sed -n 1157p
```

**Remediation.** Give 3.7 the full list:

- every public `ratio` signature (TMLE, LTMLE, SDR, `_Baseline`, `SurvivalCTMLE`, `SurvivalDRTMLE`,
  `ModelSpec`);
- every guard that reads `!= "density"`, where it sits, and whether it runs before or after
  resolution;
- the rule for the two survival subclasses (`None` resolves to density and the check accepts `None`).

Extend W13 to one row per estimator class (point TMLE, CTMLE, DR-TMLE, LTMLE, SDR, the sequential and
iterated mean, `survival_model="hazard"`, `SurvivalCTMLE`, `SurvivalDRTMLE`, longitudinal baselines),
plus the study route through `ModelSpec`. Give it a mutation: resolution that always returns
`"classifier"` must be refused on the survival subclasses and on a declared mechanism.

### 3 (major). The empirical bound on a longitudinal node is taken over the wrong rows

3.6 takes `[L, U]` as "the observed minimum and maximum of the dose over the fold's training rows".
At a longitudinal node the classifier is fitted on `keep = rows[mask[rows]]`, where `fit_mask=fit_at`
is the at-risk rows (`density_ratio.py:149`, `sequential.py:2300-2312`). The node's dose array is
`np.nan_to_num(data.node_codes(time), nan=0.0)` (`sequential.py:2155`). So rows that are not at risk
carry a filler dose of 0.

On law P (doses in `[4, 10]`) with censoring, and no declared support, a bound taken over all of
fold `f`'s training rows has `L = 0`. The bottom step then lands at `0 + delta`, outside the data,
and the true bottom jump at `min(A_t) + delta` gets no column. That is the stall that Table 3b's
bottom region shows (+0.17 bias without a bottom step), returning on the default route. This applies
to the sequential path, to SDR's `fit_rows`, to X77's censored law if a learner without
`policy_steps = "omit"` is used, and to hazard-mtp. The same trap applies to which doses
`isolated_dose_clusters` reads at a node.

**Remediation.** Define the bound as the minimum and maximum over `train ∩ fit_mask`, the rows the
classifier trains on. State that the cluster warning reads the at-risk doses of each node. Add a W11b
case on a censored two-node law without a declared support. Its mutation, a bound over all training
rows, must change the columns and fail.

### 4 (major). The longitudinal default route has no gated evidence and no steps witness, and 5.3 does not say which regenerated cells move route

PR 5 makes the classifier route, with the default stack and the per-node steps, the default for
LTMLE, SDR, sequential and hazard MTP fits. 5.1 gates the classifier only on point TMLE. W11 is
point-only (the four laws are fitted with `TMLE`), and W11c checks column bytes on law P for opt-out
learners. Nothing exercises the steps built at `sequential.py` 2300 and 2365 (one node's history
frame, its fold plans, per-row bounds) on a generic learner.

5.3's rule is that every unpinned default-route cell "moves to the classifier on purpose and its row
says so". Yet no row of the table names a moved cell. `longitudinal-mtp`'s "G10 continuous
scenarios", `longitudinal-sdr`'s "continuous SDR scenarios" and `shift-policies` could each be
pinned or moved under the rule. A cell that changes estimator route changes its design. Its pass
probability and controls were sized for the density route, and `guide/studies.md` ("Design review")
requires a review before a rerun that changes them.

**Remediation.**

- Add W11d: a two-node longitudinal law (law P at `tau = 2`, or the longitudinal-mtp law) with a
  capped or knee policy and a generic logistic learner. Steps against no steps, with the
  image-indicator mutation, as in W11.
- In 5.3, name every cell that moves route under PR 5, by study and cell. For each, require a pilot
  and a design-review line (pass probability on the classifier route) before PR 3 queues it.
- Or, if the plan intends the regenerated longitudinal cells to be the longitudinal default's
  evidence, say so in 5.2's grid rows and size them.

### 5 (major). The cluster warning's false-alarm clause has no control

The C clause has a control: the gap rule disabled finds no cluster and fails with probability 1. The
G and T clause ("at most 6 of 220") does not. A helper that warns too eagerly passes the C clause, so
only the G and T clause can catch it, and nothing shows that clause can fail.

**Remediation.** Add a control that warns too eagerly, for example `min_rows=1` with the relative gap
test replaced by an absolute one. It must fail the G and T clause, and the design test checks this
from the probe's cluster counts. Put W13 and W14 in the 4.1 witness table with their mutations. They
appear only in 3.7.

### 6 (minor). The classifier budget uses step-free times for cells that run with the steps

5.1 budgets the gated classifier cells at 70 s for G and S at 2,000 and 242 s for G at 8,000. Those
are the default stack without steps. The gated cells run "with the steps of 3.6". Measured with the
steps at 2,000: G 84.7 to 97.7 s (mean 90.3), S 68.8 to 93.1 s (mean 79.4) (`clf_other2k.jsonl`,
variant `indmin`). On T the steps cost 1.65 times at 2,000 (107 against 65 s) and 1.72 times at
20,000 (1,109 against 645 s). G at 8,000 with the steps is not measured; scaled the same way it is
about 420 s.

The underestimate is about 3,200 x (20 + 9) s = 26 CPU-h on calibration. On the 8,000 DR arm it is
about (3,200 + 400) x 180 s = 180 CPU-h, which makes 206 of the 265 CPU-h margin. Finding 1 removes
most of this. Re-cost whatever remains with the step times.

Command: the `collections` summary over `clf_*.jsonl` `sec` fields (output in this review's session:
`('G', 2000, 'indmin') 10 84.7 97.7 90.3`, `('S', 2000, 'indmin') 10 68.8 93.1 79.4`).

### 7 (minor). W11c's mutation does not fail the way the plan says

The plan says that with the attribute ignored, `QuadraticLogistic` raises on the width. In fact
`price_up` and `price_down` are two-piece `ModifiedPolicy` branches (`mtp_pricing_common.py:197-200`),
so PR 4 appends two columns. The width `x[:, 1:]` stays even, and `_history_node`
(`mtp_pricing_common.py:530-534`) returns `t + 1`. `node_columns(t + 1, t + 1)` then reads a wrong
column without raising. At `t = 1` it reads `W1` as `L_2`.

W11c still fails under the mutation, because it compares the received design byte for byte. But the
plan's claim that "nothing breaks" rests on the wrong mechanism. A learner the grep misses would
misread silently, not crash.

**Remediation.** Phrase W11c's mutation as "the received design differs from the `steps=None`
design". Keep the grep. Optionally, have `classifier_ratio` record the step count on the learner
(an attribute such as `n_policy_steps_`), so a width-reading study learner can assert it.

### 8 (minor). Degenerate step columns: constant, or duplicates of an atom indicator

Two cases produce degenerate columns:

- `Piecewise.lowered` always appends `uncovered` as an identity piece (`policy.py:1903`). When the
  declared pieces cover the line, that column is identically zero.
- A ModifiedPolicy identity piece `[a0, a0]` on a declared atom duplicates the atom indicator.
  Empirical bounds can also give constant columns (Gneg, and Bp2's lower image end).

The default stack and `LogisticRegression` tolerate these. An unpenalized GLM member, or a user
learner, may not.

**Remediation.** Either drop columns that are constant on the stacked training rows of a fold, and
columns equal to an atom indicator (and say so in the W11c contract), or state that learners must
tolerate them and add one W11 case with a covering `Piecewise`.

### 9 (minor). Nothing pins "training rows only", and the per-row-bound mutation is weak

clf4's probe used the whole-sample minimum and maximum. Its docstring says the plan asks for each
fold's training rows. W11b checks only `by_fold` caps.

Bp2's realistic regression is rev 3's dose-only steps, built from `held()` and a pooled knee. No W11
mutation measures that. Dropping the identity columns is a weaker mutation.

**Remediation.** Add two things to W11b:

- the bound of fold `f` equals the minimum and maximum over fold `f`'s fitted training rows (mutation:
  the whole sample);
- a W11 mutation "rev 3's dose-only steps" on Bp2 and Gcap that must raise the median by at least
  1.3 times.

### 10 (minor). The misfit signature has no control and no count ceiling

**No control.** All 5 probe breaches carry the signature, but nothing shows the signature can be
*absent* on a defect. Mark 1 uses exact masses through the same reading, so it would catch a reading
defect that also shows with exact masses. It would not catch a defect that only appears with learned
masses on the out-of-fold path.

**No count ceiling.** The routing has no ceiling on the count. Ten breaches in twenty would all be
reported as a learner limitation.

**Remediation.**

- Run the three marks once, in the design test, on breaches produced by a deliberately broken
  reading. Use review 2's W3 mutation, or occupancy computed from the wrong sample on the out-of-fold
  path. At least one mark must fail.
- Declare a ceiling: more than the 0.95 predictive quantile of exceedances from Table 5b's posterior
  (T: compute it in `tailpp.py`) reopens the grid choice for that law, whatever the signature says.
  1.2 already records that the equal-mass grid has no draw above 1.0 on T and B.

### 11 (minor). Explicit `density_bins` or a hazard learner under `ratio=None` is silently ignored or misfed

The library refuses settings that would change nothing (`study.py:6230`, `_unused_ratio_refusal`).
Under PR 5, a user who sets `density_bins=30` and no `ratio` gets the classifier, and the setting is
silently unused. A learner that declares `bin_design = "index"` (`SplineHazard`, the oracle hazards)
passed without `ratio=` would be handed the classifier's `[A, atoms, steps, H]` design.

**Remediation.** Resolve `None` to `"density"` when `density_bins` is set or the treatment learner
declares `bin_design`. Otherwise refuse with the reason. Add both cases to W13.

### 12 (minor). Calibration sizing names the wrong rule

5.1 says "the arm-pooled rule takes the smallest multiple of 400 that reaches 0.95". It then computes
that at target, not predictively. With 400-draw classifier pilots, the predictive SD of the SE ratio
is about `1/sqrt(800) = 0.035`, half the 0.07 band. `guide/studies.md` (Sizing) says that in this case
the arm-pooled predictive rule cannot size the family. Each arm is then sized at target, with a
family product of at least 0.95, and any arm whose plug-in pass probability is below 0.90 has its
pilot extended.

The numbers are the same (R = 3,200), but the design test must implement the fallback, including the
pilot extension. On the classifier arms, unlike the oracle density arms, departure from target is
plausible (IC gap 0.055 on T).

**Remediation.** Cite the fallback and implement it.

### Nits

1. W11 calls Gneg (`Shift(-1)`) "a decreasing map". It is an increasing map that moves doses down,
   on an unbounded dose. So finding 1c's case (the top bound of a downward map on a *bounded*
   support) has no witness. Add law T with `Shift(-1)` floored at -2, or law P's `price_down`, to W11
   with the support-drop mutation. Each fit costs 0.1 s.
2. 5.3's `mtp-pricing-censored` row says one draw "per classifier cell" must match to 1e-12. X77's
   study is not on any branch I can read. If it has a density-route or default-route cell, PR 1 or
   PR 5 moves it. Either cite X77's declaration that every continuous-node fit sets
   `ratio="classifier"` with an opt-out learner, or extend the identity check to every cell.
3. At 2,000 the warning misses C in 5 of 20 draws, and C's classifier error there is 0.73. The docs
   line should say that a far cluster of 1 or 2 rows is not detected. The plan states the rate but not
   this consequence for the user.

## Output of `checks.py`

```text
T 2/20 -> 0.597 B 1/10 0.555 G 2/60 0.931 U 0/10 0.878
3.0: G 0.866 T 0.709 B 0.582
20k 0/2 0.617
family 0.0042
C >=26/30 given 20/20: 0.977
GT <=6/220 given 0/80: 0.961
2400 0.977 0.793 0.89
2800 0.9922 0.925 0.962
3200 0.9975 0.975 0.988
bias 0.27 coverage 0.9416
bias 0.42 coverage 0.9296
bias 0.5 coverage 0.9209
bias 0.6 coverage 0.9079
bias 0.74 coverage 0.8853
bias 0.9 coverage 0.8533
```

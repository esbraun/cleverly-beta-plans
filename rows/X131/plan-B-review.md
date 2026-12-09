# X131 Part B plan review (plan-B.md rev 1)

**Verdict: amend then implement.**

Plans commit read: the brief names `e654a797`, which does not exist in this repository
(`git cat-file -t e654a797`: "Not a valid object name"). I read HEAD `ef17a8e` (branch
`claude/project-thread-a3gr5k`); `plan-B.md` is identical at `37c149c` and `ef17a8e`, since `git diff
37c149c ef17a8e --stat` touches only `progress.md`. Code: cleverly-tmle `7fec4e78`.

Counts: blocker 0, major 5, minor 11, nit 4.

## Verified plan claims

| claim | verdict |
| --- | --- |
| `seed_unset` exists and `engine.py:461` uses it | true. `learners/_fitting.py:137`: it sets each unset `random_state` (at any depth) to the seed, keeps an explicit seed, and is a no-op for `seed=None`. It raises `MethodConfigurationError` when a nested object cannot take the seed |
| Part A arrays are read at the received arm, out of fold, in row order | true. `engine.py:1774-1777` and `:1803-1804` index `survival[arm, …]` and `retention[A[lo:hi], …]`. The docstrings at `engine.py:343-367` say "at the arm it received" and "predicted as `p1` is", and `p1` is out of fold when the fit is cross-fitted (`:324-328`). So `E[c \| A, L] = w` is the right null for both runs (check 11) |
| a continuous-time fit has no clusters (`engine.py:2417-2420`) | true, but the locator is wrong (nit 1). The `_Units` docstring is at `engine.py:2629-2633`; lines 2417-2420 are the variance flush |
| `_reading` `:639-723`, array selection `:670-675`, `IN_SAMPLE_TEXT`, `NO_DATA_TEXT`, refusals `:841-847` | true (`diagnostics.py:201-209`, `:639-723`, `:672-675`, `:841-847`) |
| `_pit.py:313-314` are `_intervals` then `interval_bins` | true |
| `calibration()` `_diagnostics.py:358`, dispatch `:521-524`; `_continuous.py:672-707` | true (the dispatch is at 520-526) |
| `_interpretation.py`: `censored_pit_configuration` `:644`, `_plain_inference` `:2651`, `_censored_pit_rows` `:1668`, joined `:2484`, `_share_axis_problems` PIT rule | true |
| Kim and Ramdas Lemma 2.1 (conditional Berry-Esseen, from Bentkus-Götze Thm 1.1), Thm 2.3, Remark 2.4 ("Effect of studentization": product of normals; "p-value"), eq. (31), `m = ⌊n/2⌋` | true (`/tmp/src/2011.05068.txt` lines 673-700, 760, 780-830, 1671-1677). For the locators of the degenerate case and of "one split", see nit 3 |
| "the averaged statistic has no normal-limit theory" (why one split) | true, and the source supports it more strongly than the plan says. K&R Section 5 ("Multiple sample splitting") and App. A, Prop. A.1: a cross-fitted statistic converges to a sum of two dependent normals, which is not Gaussian (lines 1801-1806, 2002-2060) |
| Zhao Thm 1, Thm 2, Cor 1, Alg 1 (MC null redraws `U ⊥ X`), Alg 3 (Supp B), the MSE remark (Section 3.1) | true (`/tmp/zhao2.txt` 231-400, 1220, 1336). `S` is defined in Section 3.1, not in Supp B (nit 2) |
| the pointwise null (2.1) for the true curve, and no model of the other curve | true. Exact enumeration, below: per-stratum deviation 8.3e-17 under censoring that differs by stratum |
| pilot table (section 5.1) | true. Every rate, mean `t` and sd reproduces from the jsonl files (`summ.py`, plus my summary of `same_p`): oC1+oC2 = 400 oracle C draws; mC holds 40/40 `same_half` rejections in both runs |
| local p-value at a chosen `x` "not offered" | sound. Zhao's MC null needs `U ⊥ X` and, under censoring, a censoring model. A pointwise p-value needs nonparametric pointwise inference, which no source read here gives. No parameter requests it, so nothing needs refusing |
| HGB default reproducible from the seed | true at the study's n. False above 20,000 rows unless early stopping is fixed off (minor 2) |
| `KINDS` | there is no `KINDS` in `src/`, so "no new kind in KINDS" points to nothing (harmless) |

## Commands run

All ran from the scratch folder with `.venv/bin/python`. The scripts are inlined in short form because the scratch folder was deleted.

- **E1, exact two strata** (`strata_enum.py`). Discrete `T` on {1..5} with a different law per
  stratum; censoring either the same or different across strata. The script computes `E[c]` with
  `_pit._intervals` and `interval_bins` (B = 10) by full enumeration, under the true curve and
  under the pooled `S(·)`. Output:
  ```
  C same across strata   true        max|pooled mean-1/B|=9.71e-17  max|stratum mean-1/B|=9.71e-17
  C same across strata   pooled S(.) max|pooled mean-1/B|=8.33e-17  max|stratum mean-1/B|=6.20e-02
  C differs by stratum   true        max|pooled mean-1/B|=8.33e-17  max|stratum mean-1/B|=8.33e-17
  C differs by stratum   pooled S(.) max|pooled mean-1/B|=8.57e-03  max|stratum mean-1/B|=6.60e-02
  ```
- **E2, HGB determinism** (`hgb.py`, sklearn 1.9.1, the plan's settings). Output:
  ```
  sklearn 1.9.1 early_stopping default auto
  1000 n_iter 100 es False threads1==4 True seed1==seed2 True None==None True
  15000 n_iter 14 es True threads1==4 True seed1==seed2 False None==None False
  ```
- **E3, gate pass probabilities** (`passprob.py`, exact binomial with Wilson 95% limits):
  ```
  size R=3000 rate 0.05 P(pass)=0.9999 / 0.055 0.9931 / 0.06 0.8965 / 0.065 0.5484
  power R=1000 true 0.75 0.0254 / 0.78 0.6079 / 0.80 0.9671 / 0.82 0.9998 / 0.85 1.0000
  mutation R=500 true 0.90 0.0186 / 0.93 0.6126 / 0.95 0.9876 / 1.0 1.0000
  CINT 32/34 Wilson ['0.809', '0.984']
  family-wise at size .05 x12, power .85 x3, mutation .95 x2: 0.9742
  CINT mean t 2.94 -> power 0.887 / 3.31 -> 0.940 / 3.68 -> 0.971
  ```
- **E4, M2 pilot** (`m2.py`). Twenty oracle draws of law C (seeds 90000-90019). The script applies
  `_pit._intervals(..., "no_spreading")` and the pilot's `split_test` with HGB. Output:
  ```
  survival no_spreading: reject 20/20, t min 15.0 median 17.4
  censoring no_spreading: reject 20/20, t min 21.0 median 22.9
  elapsed 39s
  ```
- **E5, cost** (`cost.py`): ten single-threaded HGB fits with prediction, the plan's settings.
  `train rows 500: 0.76s; train rows 1000: 1.09s`.
- **E6, where-table witness**: `L1, L2 ~ N(0,1)`, 1000 rows, `D = (L1 L2)^2`. Output:
  `top-decile mean L1 -0.110, mean |L1| 1.567, 80th pct L1 0.777, 80th pct |L1| 1.246`.

## Findings

### 1. major: test item 1's witness cannot pass as specified

Section 4 item 1 sets censoring that differs between strata, then requires that the pooled-law curve
`Ŝ(·|x) = S(·)` give pooled bin means `1/B` to 1e-12. Under stratum-dependent censoring, `C` and `T`
are dependent marginally, so the pooled curve's global means are not `1/B`. E1 measures 8.57e-3. The
plan's own 2.1 says the same thing ("under censoring the global means of such a curve are only close
to `w`"). 2.1 also says "Section 4 item 1 makes the uncensored case exact", but item 1 is censored.

**Remediation.** Split item 1 into two exact checks:
- (a) The pointwise null, under censoring that differs by stratum. Per-stratum `E[c_k | x] = 1/B` to
  1e-12, for both runs.
- (b) The Thm 1 witness, under censoring that is the same in both strata (or no censoring). Pooled
  means equal `1/B` to 1e-12, and the stratum means are off by more than 1e-2. E1 gives 8.3e-17 and
  6.2e-2.

Fix 2.1's last sentence to match.

### 2. major: the registration as written fails `check_scope_containment`, and the censoring rule has no competing-risks power cell

`check_scope_containment` (`_interpretation.py:2849-2944`) requires a passing **power** cell among
the row's named cells. It also requires one passing cell for every combination of the categorical
axes, including `outcome_families`.

The plan's study tuple is `("survival-calibration-local", "F1/<curve>", "F2/<curve>", "F3/<curve>")`,
which names size cells only. Both rows would therefore read "no passing power cell". Part A's rows
name their D cells too (`:1642-1665`).

Naming the D cells fixes the survival rule (D1 INT and D2 INTc are both gated). It does not fix
the censoring rule. Its only gated power cell is D3 (CINT, single cause, "event as C"), and D5 (CW)
is a reading. A censoring row with `causes={1,2}` then has no passing power cell for
`competing_risks`. Test item 8 checks containment "against stand-in passing cells", so it would
pass while the real registration fails.

**Remediation.**
- Name the gated D cells in each row's study tuple.
- Add a gated `CINTc` cell (CINT with the competing cause) for the censoring rule, or declare now
  that the censoring rule is narrowed to `outcome_families={"survival"}` and `causes={1}`.
- Have test 8 read the declared cell list, not stand-ins.

### 3. major: no red-cell reading is declared for the F, O, D or M cells

Only the primary phase has a declared red reading. Part A declared one for every gate before its
run (Part A plan, "Red-cell reading, declared now"):
- a size row above its gate makes the rule descriptive for that configuration;
- a red power cell narrows the scope by outcome family;
- a red mutation control is a blocker.

Part B must do the same before the declaration, for:
- F1-F3 and O1-O3 red: which rule turns descriptive, and whether the thread diagnoses first;
- D1, D2 and D3 red: the scope narrowing that finding 2 implies;
- M1 or M2 red: a blocker;
- a red O cell under green F cells: the statistic is mis-sized and the F gates cannot see it, so it
  is a blocker for both rules.

### 4. major: no test or cell fails when `A` is dropped from `X`, and the treatment needs encoding

Every interaction in the planned witnesses is `L1·L2`:
- INT and INTc (`_survival_calibration_laws.py:197`, `:239`);
- CINT (pilot `draw_cint`);
- test item 4 drops "the covariate an interaction runs through".

So an implementation that regresses on `L` alone, or on `(A, L)` with `A` misaligned, passes every
planned test and every gate.

Separately, `ContinuousSurvivalData.treatment` holds the raw column (`data.py:126`; labels may be
strings), and the engine codes it through `_arms` (`engine.py:732-760`). `X_i = (A_i, L_i)` built
from `data.treatment` crashes HGB on a string-labelled arm, or carries an arbitrary coding.

**Remediation.**
- Build `A` as the fit's arm code (`estimator._arms(data.treatment)[1]`, or the code the record
  reads), and test it on a string-labelled treatment.
- Add a witness that fails when `A` is dropped. One option is the true curve of the reduction
  `S(·|L)` on a law with an `A×L1` effect and censoring independent of `A`. `E[c | L] = w` there
  exactly (Zhao Thm 1 with `g(a, l) = l`), so a regression on `L` alone has no power while `(A, L)`
  rejects. Use it in test item 4 (rejects in more than 80%; with the `A` column dropped, under 20%).

### 5. major: the survival run's power gates read only a saturated signal

The pilot reads INT at γ = 1 with mean `t` 8.23 (53/53). D1 and D2 therefore pass with probability
1, and D2 (INTc) was never piloted. The non-saturated survival cell, D6 (INT55), is a reading only,
and it was not piloted either: the pilot's γ = 0.55 runs were CINT, a censoring law. The registered
scope sentence will then state survival power only on laws where `t ≈ 8`.

The censoring run does have a near-gate cell (D3, power about 0.94).

**Remediation.** Pilot INT55 (200 fits, as CINT) and gate it like D3 (Wilson lower at least 0.75,
power target at least 0.85). If the pilot reads below 0.85, choose γ before the declaration. Keep
D1 and D2 as detection controls. The scope sentence quotes the INT55 rate.

### 6. minor: the 2.4 heuristic has the wrong sign; the O cells must run the shipped path

The plan's 2.4 heuristic predicts a liberal `O(1)` shift. The pilot reads conservative: mean `t`
−0.37 for survival and −0.17 for censoring on fitted C. That direction has a short argument.

Under cross-fitting, row `i`'s curve is fitted on other folds, which include training-half rows `l`.
The out-of-fold estimation error then moves `c_i` opposite to `c_l`'s own noise in the score
directions (the leave-out negative covariance). `f̄` is therefore biased down, by an amount of order
`p/√(p+q)` in `t` that does not vanish with `n`. That shift costs power, not size.

**Remediation.**
- Replace the heuristic with this argument. Keep "measured, not proved".
- State, as Part A did, that the F gates cannot see a moderate anti-conservative defect.
- Have the O cells call the same function `local_calibration` calls after the record read. That
  covers `X` assembly, the `A` coding, the split and the seeding, so that only the record read is
  F-only.

### 7. minor: HGB early stopping switches on above 20,000 rows

The default regressor turns on early stopping above 10,000 training rows (n above 20,000). E2 shows
the effects:
- on noise, the fit stops at 14 iterations instead of 100;
- the fit then depends on `random_state`;
- with `random_state=None` it is not reproducible.

The licensed default would therefore change behaviour between the study's n = 2000 and the audit
sizes Q1 cites.

**Remediation.** Fix `early_stopping=False` in the default. The HGB fit is then deterministic at
every n (E2: equal across 1 and 4 threads), and the seed drives the split only. Say so in item 5.

### 8. minor: the `LocalCalibration` fields are incomplete

- `backend` is missing. `tests/unit/test_estimator_contract.py:586-597` fails for any class with
  `to_frame` that has no `BACKEND_ROUTES` row, and Part A's `CensoredPIT` routes it as a "field".
- `seeded` is missing: item 6 promises it, but item 2 does not list it.
- The class must join `tests/unit/test_summary_coverage.py` (as `CensoredPIT`, `:94`, `:191`).
- Behaviour when `result.estimator is None` is not stated (treat the reading as unseeded).

### 9. minor: the code table omits the evidence pipeline

Part A touched these files, and Part B needs the equivalents:
- `tests/studies/evidence/registry.py` (`:921`);
- `descriptions.py` `PROPERTIES` (`:16767`);
- `document.py`'s family branch (`:679`);
- `interval_audit.py`'s exemption (`:542`);
- `asymmetric_audit.py` (`:213`);
- `tests/unit/test_method_evidence.py` (`:2800`);
- a registry test like `test_survival_calibration_continuous_registry.py`, so that the fast suite
  recomputes the rows from the committed artifact;
- `tests/tiers.py` entries for both of those test modules.

**Remediation.** List them in section 3.

### 10. minor: the docs list is incomplete

Grepping `docs/` finds these pages naming the censored PIT that the plan omits:
- `docs/api/methods.md:117-132` and `docs/api/object-index.rst:151-153`: the new public names
  belong there, and `-W` builds read them;
- `docs/api/plotting.md:139`: the `calibration` sources;
- `docs/technical-reference/index.md:65`: the evidence column names the censored PIT study;
- `docs/technical-reference/validation-methods.md:578`.

`docs/user-guide/plots.md` does not exist. Section 7 should name the existing pages.

### 11. minor: test item 6 fails by design on a symmetric interaction

`D(x) = ‖r̂ − w‖²` does not depend on the sign of the deviation. On an `L1·L2` interaction, the top
decile holds both tails of `L1`, so its mean `L1` is near 0. E6 measures −0.11 against an 80th
percentile of 0.78.

**Remediation.** Test the mean of `|L1|` or of `L1·L2`, or use a witness whose dropped covariate acts
monotonically. The `A`-reduction of finding 4 is one: `A` is binary, so test the top decile's
treated share.

### 12. minor: the pass-probability figures are off, and M2 tests nothing in the split test

"M1 and M2 pass with probability above 0.999 when their true rate is at least 0.95" is false. E3
gives 0.9876 at 0.95. The family-wise figure is therefore 0.974, not "about 0.999" (it is about 1
at the observed mutation rate of 1.0).

The pilot did not run M2 ("pilot reads them" is untrue). E4 shows M2 at `t` 15-23, so it passes,
but it fails only if the contributions are ignored entirely. It is no witness for the split,
studentization, covariate or array choice.

The `"unstudentized"` mutation (section 3) has no consumer. Studentization is witnessed by test
item 2's hand computation, which is sufficient.

**Remediation.**
- Correct the figures.
- Replace M2 with an `X`-column permutation (or the `A`-dropped variant of finding 4) on the D1 law,
  gated by a rejection rate whose Wilson upper limit is at most 0.20. That cell fails if the
  covariates stop reaching the regression.
- Drop the unused mutation, or use it in test 3.

### 13. minor: test 3 is too slow for the fast suite, and the study budget is understated

Ten HGB fits cost 0.76 s on 500 training rows and 1.09 s on 1,000, single-threaded (E5).

- **Test 3** (400 draws at n = 1000, split and `same_half`) costs at least 400 × 2 × 0.76 ≈ 10 minutes
  for one run in the fast suite. Shrink it: fewer draws, a cheaper regressor (`max_iter=20`), or
  only the `same_half` half (the O cells hold the size claim).
- **The study budget** assumes about 1.4 s per reading, but E5 gives about 2.2 s. That puts the
  study at about 27 CPU-hours, not 22. The smoke re-measures it; restate the brief's estimate.

### 14. minor: the CINT `γ_c` confirmation has no declared decision rule

32/34 has a Wilson interval of [0.809, 0.984] (E3), so `γ_c = 0.55` is plausible. The plan says
200 design fits confirm it, but not what happens if they read low.

**Remediation.** Declare the rule now. For example: proceed if the 200-fit rate is at least 0.85;
otherwise take the smallest γ_c in {0.6, 0.7} whose 200-fit rate is at least 0.85, as Part A did for
NPH and CW.

### 15. minor: the plot and assessment answers are incomplete

`calibration(LocalCalibration)` "draws one panel per curve", but a `LocalCalibration` holds one
curve. The plan must say whether the tuple is accepted, as for `CensoredPIT`, and when `ax=` is
refused. It must also say that `regimen`, `horizon` and `cause` are refused, and what a no-data
reading does: refuse, as `_continuous.py`'s CensoredPIT path does.

The section 6 table omits `confounding`, `notes`, `sensitivity`, `targeting` and `zipper` from
`plotting.__all__`. Each needs an answer ("unchanged").

### 16. minor: the plan does not address the nuisance standard (check 10)

Its content complies:
1. HGB is "a learner a validation tool fits" (point 1; decisions 2026-11-30).
2. The licensing reads the **tool's own** regressor, not a nuisance learner. The rows add no
   learner axis (Part A's `CalibrationScope` has none, `:1684-1701`).
3. `CoxHazard("main")` in the study is the law's correct or deliberately wrong arm, and nothing
   gates it as a learner.

Point 4 is not met in text: the `nuisance-learners.md` item does not say the page leads with
"the user picks and validates their learners" and points to the tool.

**Remediation.** Add a paragraph naming the four points. Shipped: the default HGB in
`local_calibration`. Read only in the study: the Cox learners.

## Nits

1. Locators. `engine.py:2417-2420` should be `:2629-2633`. Zhao's `S` is defined in Section 3.1,
   not Supp. B.
2. Q3 "power-optimal". K&R's balanced-split optimality is from Theorems 2.6 and 3.2, for the mean
   and covariance tests. With a learned regression, a larger `D_2` improves `r̂`, so call half a
   default backed by those results, not optimal here.
3. K&R's discussion of the degenerate (shrinking) case is at the end of Section 2.1, not in Remark
   2.4. Cite Section 5 and App. A, Prop. A.1, for "one split".
4. 2.3: "the noise of `r̂` adds a mean-zero term". A regularized `r̂` is biased toward the mean. The
   sign argument still holds if `r̂` shrinks toward `w`; say that instead.

## Open questions

- **Q1.** Agree: keep it out of `nuisance_models()`. Record in scope.md that this replaces "readings
  go into `nuisance_models()` first" for Part B.
- **Q2.** Agree on HGB, with `early_stopping=False` fixed (minor 7).
- **Q3.** Agree on half, worded as in nit 2.
- **Q4.** Agree on deriving the seed from the fit's `random_state`. Add the `seeded` field, and
  treat a result with no estimator as unseeded (minor 8).

## Checks with no finding

- **Check 2.** The null law under true curves and the one-sided form hold. Studentization is
  required (Remark 2.4). One split is required (Prop. A.1).
- **Check 4.** The local p-value reasoning holds. No choice trades statistical quality for study
  time.
- **Check 11.** Received arm and out of fold: confirmed.
- **Check 12.** `seed_unset` exists and works as the plan uses it. The early-stopping caveat is
  minor 7.

## Remediation (plan rev 2)

| finding | adopted or rejected | section changed | note |
| --- | --- | --- | --- |
| 1 | adopted | 4 item 1 (a)/(b); 2.1 last sentence | |
| 2 | adopted | 5 laws (CINTc, INT55c), cells D1-D4, Registration tuples; 4 item 8 reads the declared `CELLS` | gated CINTc added rather than narrowing the censoring rule |
| 3 | adopted | 5 "Red-cell reading, declared now" | |
| 4 | adopted | 1 item 1 (arm code); 4 items 4 and 6 (treatment witness with string labels, `A`-dropped mutation) | |
| 5 | adopted, modified | 5 laws (INT55, INT55c), cells D1-D2 gated, D5 the saturated reading; "Interaction sizes" rule | the 200-fit confirmation of each `γ = 0.55` law runs in the design test before the declaration (with a declared fallback rule), not in this plan's pilot; the pilot reads a first INT55 sample (5.1) |
| 6 | adopted | 2.4 item 1 and the closing paragraph; 3 (`_pit.local_reading`); 5 (every reading through it) | |
| 7 | adopted | 1 item 5; 4 item 5 (`n_iter_` at 24,000 rows) | |
| 8 | adopted | 1 items 2 and 6; 3 (contract and summary tests) | |
| 9 | adopted | 3 | |
| 10 | adopted | 7 | |
| 11 | adopted | 1 item 4 (absolute column means); 4 item 6 (treated share on the treatment witness) | |
| 12 | adopted | 5 pass probabilities; M2 replaced by `permute_x` on D1's fits; `unstudentized` mutation dropped (3) | |
| 13 | adopted | 4 item 3 (60 draws, n = 400, `max_iter=20`); 5 budget (2.2 s per reading, about 29 CPU-h) | |
| 14 | adopted | 5 "Interaction sizes, decided before the declaration" | |
| 15 | adopted | 1 item 8; 6 | |
| 16 | adopted | 5 "The nuisance standard"; 7 (nuisance-learners item) | |
| nits 1-4 | adopted | 0, 2.3, 9 Q3 | |
| Q1-Q4 | adopted | 9; scope.md Part B records Q1 | |

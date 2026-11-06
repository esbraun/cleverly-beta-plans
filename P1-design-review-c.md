# P1 part (c): design review of the `learned-rule-ep` study

Reviewed: the declared `learned-rule-ep` study in `/home/user/cleverly-tmle-prc`, branch `p1-prc`
at `a8c62c1c`. I read the driver, the law module, the properties module, both pilots and their
CSVs, `regenerate.py`, the README and the design test. I checked them against P1-plan.md 5.0, 5.5
and the rev 2.5 and rev 2.6 amendments, and against P1-progress-c.md. PR-a's and PR-b's design
reviews set the standard. Reviewer: design-review subagent, 2026-11-06.

Probes are in
`/tmp/claude-0/-home-user/b1a57f55-acf2-574c-a239-db51ada81161/scratchpad/prc-design-review/`.
Each script has its log beside it.

| script | what it does |
| --- | --- |
| `assurance.py`, `assurance.log`, `assurance_R.log` | re-derives the assurance from the raw size-pilot records, with sensitivity readings and an empirical pass rate of the shipped gate |
| `verdicts.py`, `verdicts.log` | runs synthetic full-size rows through the shipped `summarize_properties`, with four mutations |
| `mutate.py`, `mutate.log` | in-process mutations: a harness refit that differs, and a rule learner that never treats |
| `timing_spy.py`, `timing2_*.log` | times one run replicate per calibration cell at n = 16,000 and records every learner fit |
| `smoke2/` | the runner-brief smoke, end to end, from a clean snapshot of `a8c62c1c` (`tree/`) |
| `smoke/` | the first smoke. **It is contaminated**; see "The shared worktree" below |

How the probes ran:

- Thread variables were 1.
- Probe draws used new streams (`review_c_*`) of the study record. The smokes use the throwaway
  record of rule L9, as designed.
- The probes used about 0.6 CPU-hours.
- Nothing in the repository was edited. `git status` is clean at `a8c62c1c`.

## Verdict

**Fix first. The fixes are small, and none touches a margin, a count or a seed.**

- The design is sound. The laws, learners, seeds, gates, controls and cost all check out.
- B1 is a one-line fix, but the run writes that line into `manifest.json`.
- The runner brief's run command would be refused (R1), so the brief needs correcting before
  dispatch.
- The assurance question is answered below. Relying on the paired reading is partly justified.

## Blockers

### B1. The manifest would record calibration n = 4,000

`tests/studies/learned_rule_ep.py:136-139`: `CONFIGURATION["fit"]` says "interval_calibration
n = 4000". The smoke manifest shows the driver copies this string into `manifest.json`
(`configuration.fit`). Rev 2.6 changed `CALIBRATION_N` but missed this line.

- **Fix.** Change it to `interval_calibration n = 16000`.
- Also update the stale "rev 2.5" in the module docstring (`:20`).
- Consider having a design test assert that the string contains `properties.CALIBRATION_N`.

## Should-fix (before the run if cheap; none blocks)

### S1. The assurance claim: per cell it holds, family-wise it depends on an assumption

I re-derived every number from the raw size-pilot records (`assurance.log`). The CSV
reproduces them, and the design test's figures are right.

| reading at R = 7,200 | `non_exceptional` | `misspecified_limit` | `optimal_known_g` | family |
| --- | --- | --- | --- | --- |
| unpaired (pilot SE ratio, SD 0.020) | 0.965 | 0.917 | 0.953 | **0.84** |
| paired, limit-fit ratio fixed at 1 | 1.000 | 0.972 | 0.996 | 0.97 |
| paired, limit-fit ratio ~ N(1, 0.01) | 0.997 | 0.970 | 0.978 | 0.95 |
| paired, limit-fit ratio ~ N(1, 0.02) | 0.954 | 0.932 | 0.907 | 0.84 |
| paired, limit-fit ratio pooled from the pilot, 1.012 (SD 0.011) | 0.973 | 0.965 | 0.996 | **0.94** |
| paired, limit-fit ratio 1.03 fixed | 0.867 | 0.939 | 0.998 | 0.81 |

**The per-cell target is met on every reading.** Rev 2.5 B2 states the 0.9 target per gate:
"each gate's pass probability averaged over the pilot's uncertainty". The weakest cell is
`misspecified_limit` at 0.917, unpaired. So the declaration meets the plan's rule without the
paired assumption, as the design test's docstring says.

**Family-wise, the unpaired reading gives 0.84.** That is about a 16% chance that at least one
gated cell reads red under a correct method. The project's own precedents ask more:

- PR-b's families were brought to 0.926 and 0.930.
- `mtp_study_tools` requires 0.95 family-wise.

**What the paired reading assumes.** By definition, ρ_learned = ρ_limit × paired. The paired
reading's 0.97 fixes ρ_limit, the limit-rule CV-TMLE's own SE ratio, at exactly 1.

- That is plausible at `non_exceptional`, where Q is correct, and at the optimal cell, where g
  is known.
- At `misspecified_limit` the outcome regression is wrong and g is estimated. There the
  IC-based variance of a fixed-rule TMLE is asymptotically conservative, so ρ_limit ≥ 1. The
  pilot reads 1.015 (SD 0.019).
- The per-cell limit ratios are 0.993, 1.015 and 1.026.

**My reading.** Pooling the measured limit ratios across the three cells gives the most
defensible number: family 0.94, every cell at least 0.965. It uses the pairing and the data, and
it does not take ρ_limit = 1 on faith. Even this reading is not robust: a limit ratio of 1.03
drops the family to 0.81. The unpaired family reaches 0.90 only at about R = 9,600 and 0.94 at
14,400 (`assurance_R.log`). The plan's rule allows only 4,800 or 7,200.

**Fix** (text and design test only):

- In the README, the design test and rev 2.6, report the unpaired family 0.84 and the
  pooled-limit-ratio family 0.94.
- Say that 0.97 assumes ρ_limit = 1, which theory does not give at `misspecified_limit`.
- The design test's `paired >= 0.95` floor rests on that assumption. Replace it with the
  pooled-limit reading.
- Also record that the remaining ~16% (unpaired) is a predicted false-red rate the readings
  must absorb (S2). Whether 0.84 is acceptable family-wise, or R moves above the rule's
  7,200, is the owner's call. The rule as written allows only 7,200.

**The SE-ratio model is right.**

- A bootstrap of the pilot SE ratio gives SD 0.019, against `pilot_sigma` 0.0202, so the model
  is slightly conservative.
- At R = 7,200 the run's 99% bootstrap interval is ±0.022, as `cell_pass` assumes.
- 40 resamples of 7,200 rows from each pilot cell, through the shipped `ratio_intervals` and the
  Clopper-Pearson interval, passed 40 of 40 for every cell.

### S2. Red-cell readings: the most likely reds are not the ones the readings explain

The likely reds, unpaired:

| red | probability | current reading |
| --- | --- | --- |
| primary floor | 0.23, about 0.77 assurance | "finite-sample, reported" (fine) |
| `misspecified_limit` or optimal SE ratio *above* the band | about 4% each | "variance defect suspect" |
| `misspecified_limit` coverage low | 2.8% | "fold-locality or harness defect suspect" |
| `non_exceptional` SE ratio outside the band | about 3.5% | reading 1, or "defect suspect" above the band |

**Gap.** An above-band red at `misspecified_limit` has a known non-defect mechanism: the
conservative fixed-rule variance under a misspecified Q. The declared run cannot separate that
mechanism from a rule-learner defect, because it does not fit the limit-rule fit the size pilot
used.

**Fix** (cheap, before data):

1. Add the size pilot's limit-rule fit to each calibration replicate. It costs about 0.25 CPU-s
   per replicate, about 1.5 CPU-h in all. Publish `limit_estimate`, `limit_std_error` and
   `limit_truth` as descriptive columns.
2. Declare this reading: a `<law>__declared` cell red above the band, with its limit-rule fit's
   SE ratio also above 1 by about the same amount, is the fixed-rule CV-TMLE's conservative
   variance. It goes to `reporting`, with no `T49` row for that law, and it is not a
   rule-learner defect.
3. The paired variance ratio of the run's own rows then shows directly whether rule learning
   adds variance at 16k.
4. Extend reading 1 (an SE ratio below the band with the oracle-SE ratio below one alike) to
   `optimal_known_g__declared`.
   - The size pilot reads a variance ratio of 1.034 (SD 0.015) there, and a paired ratio of
     0.983 (0.007). Rule variability does reach the optimal value's error at 16k.
   - The README's "error variance within 1% of the limit fit" holds only for the learned-value
     cells. Say so.
   - Today an optimal-cell red of that kind would read as a "defect suspect".

### S3. The exceptional reading is declared but no code publishes it

`learned_rule_ep_properties.py:419` `exceptional_reading` is never called; I grepped the tree.
`summarize_properties` writes no reading column, yet the `regenerate.py` docstring says the
cell publishes "the declared reading of `exceptional_reading`". The boundary study writes its
own (`learned_rule_cvtmle_boundary.py:144`).

**Fix.** Call it in `summarize_properties` and publish it. The design test already pins its
resolution at 2,252 covered.

### S4. Only the optimal cell sees whether the rule learner learns a good rule

The target adapts to the learned rule, so both `<law>__declared` cells, the primary phase and
the diagnostics are blind to rule quality.

**Mutation evidence** (`mutate.log`, n = 2,000): a rule learner that never treats.

| cell | unmutated z | never-treat z |
| --- | --- | --- |
| declared | -1.38 | -1.81 (still covered) |
| optimal | -1.61 | **-5.94** |

At 16k the optimal z would be about -17. This is by design: the claim is the value of the
learned rule. It means:

- `T49.optimal` is the only study-level witness of the EP rule's quality.
- The EP curve's `1/g` weight is not seen at study level. At `non_exceptional` the main-terms Q
  is correct, so that term vanishes (the PR-b B1 class). The unit witness W-c1
  (`test_learned_rule_ep.py:418`, `unit_inverse_g`) covers it.

**Fix.** State this in the docstring and the technical reference, as PR-b restated its CRR
rescue claim.

### S5. The T49 scope must name n = 16,000

The redeclaration is legitimate (see below). Because it moved the size after a pilot found a
deficit at 4k, the `T49` and `T49.optimal` limits must say:

- "calibrated at n = 16,000 at these laws";
- the 4k pilot reading: SE ratio 0.970, coverage 0.9365, about 6.5% excess variance.

They must say this in every case, not only when the primary phase is red (the current reading 6
wording). The technical reference already records the 4k reading. Make the support-row limits
carry it.

## Nits

- `learned_rule_ep_properties.py:131`: "at least 0.92" should be 0.917.
- `README.md` Run section: it exports only three thread variables. The declared-run guard needs
  all five (see R1).
- `misspecified_limit` has no 2k primary pilot; only `non_exceptional__primary` was piloted.
  Its 4k pilot (0.990, coverage 0.963) suggests no problem.
- The CSV's `seconds` is CPU-time of the fit with the pilot's rule *replay*. The cost model's
  doubling for the run's refit matches what I measured (below).

## Checks that pass

**The law matches its source.**

- The EP study reuses the RM30 module unchanged: `logit g0 = 0.3 W1 - 0.2 W2` and
  `logit Qbar0 = 0.2 + 0.5 W1 - 0.3 W2 + a b(W)`. The blips are `0.1 + W1` (`non_exceptional`),
  `0.8 W1 + W1^2 - 0.3` (`misspecified_limit`) and 0 (`exceptional`), as plan 5.5 and the RM30
  roadmap state.
- The EP limit is the additive projection. The design test checks orthogonality, the crossings
  and the regret: 2.5e-5, which is 0.0048 SE at 16k.
- The efficiency bounds match the fitted SE: 0.00525 × √16000 = 0.664.

**The declared learners are used** (spy, one 16k replicate per cell):

- Outcome: `Pipeline(PolynomialFeatures(interaction_only), LogisticRegression(C=1e6,
  max_iter=5000))` on 3 columns (6 features). There are 630 fits per learned-value replicate:
  10 outer, 300 inner and inner-inner, 300 harness refits, and 20 for the plug-in fit and its
  refits.
- Treatment: `LogisticRegression(C=1e6, max_iter=1000)` on 2 columns, 620 fits.
- The optimal cell makes **0** treatment fits, so g0 is supplied at every level, inner levels
  included.
- `loss='ep'`, modifiers `(W1, W2)`, the default sieve, `g_bounds` auto (0.0041, 0.9959), 10
  folds.

**Seeds are distinct.**

- The record is 20261481 and the resampling seed 20261482. The pilots' record is
  20261131/20261132. None of these values appears in any other module (grep).
- The design test checks every pilot sample and fold seed, for both pilots, against every
  declared sample seed of every learned-rule study and against this study's fold seeds. It also
  checks own sample against own fold seeds, and that the suffixes are `()`.
- The seed was fixed by its search rule at R = 7,200 under rev 2.5, before the size pilot, so it
  depends on no data. The size pilot's streams were renamed `_1` after a collision found before
  it ran.
- `tests/unit/test_learned_rule_ep_design.py` passes: 17 tests in 22 s.

**The redeclaration is legitimate.** `git diff e488ef7d a8c62c1c`:

- The study modules change only `CALIBRATION_N` (4,000 to 16,000), `T49_ADMITTED`, which follows
  from the rule, and docstrings.
- No margin, band, law, learner, control, count rule or seed moved.
- The readings change only the size they name.
- No declared draw has happened: the seeds are disjoint, and only pilot streams were drawn.
- Rev 2.6 records the reason, the maintainer's choice and the 4k finding.
- The sizing arithmetic is right. 0.997 - 0.0202 = 0.977, at least 0.975, gives 4,800. The
  assurance then raises it to 7,200, the rule's other count, which the rule allows.
- One caveat: the 5.5 rule was written for a 2,000-draw pilot, and the 16k pilot has 1,400
  draws (SE 0.020 rather than 0.017). The reading clears 0.975 by 0.002, but a larger SE only
  makes the rule stricter.

**Gates and controls are read by code and fail as declared** (`verdicts.log`, synthetic
full-size rows through the shipped `summarize_properties`):

| case | verdict |
| --- | --- |
| calibrated | every positive cell green; shrunken (about 0.70) and noise (about 0.70) controls leave the band; the validation control at coverage 0.04 reads green |
| SE × 0.92 at `non_exceptional` | red |
| SE × 1.08 at `misspecified_limit` | red |
| optimal bias 0.5 SD | red (coverage 0.922) |
| unbiased validation control | red |

- The diagnostic families publish `passed True` with role `diagnostic`.
- `value_gain_*` are filled.
- The harness flip mutation is stopped by rule L4 ("fold 3: the refit rule differs ... on 200 of
  200 validation rows").
- The fold-locality control's first-pilot coverage is 0.017, so its assurance at 500 draws is
  above 0.999.

**Cost** (CPU-s per run replicate at n = 16,000, harness refit and plug-in fit included):

| cell | measured | design-test model |
| --- | --- | --- |
| `non_exceptional` | 14.6 and 16.0 | 17.7 |
| `misspecified_limit` | 15.0 and 16.0 | 14.6 |
| optimal | 12.1 and 13.0 | 12.2 |

- That puts the calibration cells at about 87 CPU-h, against the declared 89. The 112 CPU-h
  total is plausible.
- Memory is about 236 MB per worker.

**Smoke, end to end** (`smoke2/`, the runner-brief command with `--jobs 3`, from a clean snapshot):

- It exited 0 in 100 s of wall time and wrote 7 artifacts and a manifest.
- The harness check fitted 26 rows. Rule agreement is True and solver warnings are 0 in every
  cell.
- The truths are sensible: `non_exceptional` 0.5768, `misspecified_limit` 0.5599 against
  plug-in 0.5545, optimal estimates 0.581 and 0.586 against 0.5771.
- `summarize_properties` also runs on the cap-2 rows.
- `--property-harness-check 2` works here, and the implementer's cap-1 smoke also ran. The PR-b
  budget-1 crash does not arise in this driver.

## The shared worktree (read before dispatch)

My first smoke (`smoke/`) ran from `/home/user/cleverly-tmle-prc` while the PR-c implementation
reviewer's `prc-impl-review/mutate.py` was rewriting `_rule_learners.py`, `learned.py` and
`_support.py` **on disk** in that same worktree. It restores them by hash, so `git status` is
clean afterwards.

**What the contaminated smoke showed.**

- Every EP fit learned "treat nobody": truth 0.512179, the never-treat value, in every cell.
- It still exited 0, with rule agreement True and 0 warnings in every cell.
- Only the optimal rows missed (estimates 0.51 against 0.577).

**What follows.**

1. The smoke's pass criteria cannot see a broken rule learner (R2).
2. A run started from a worktree another agent mutates can be silently wrong, while its manifest
   reports a clean tree.

The clean re-run (`smoke2/`, from a `git archive` snapshot) is the valid one.

## Runner-brief corrections

**R1. The declared-run command would be refused.**

- The guard (`declared_run.py:59-61`, `rm18_shared.THREAD_VARIABLES`) needs all five thread
  variables set to 1: `OMP`, `OPENBLAS`, `MKL`, `VECLIB_MAXIMUM_THREADS` and
  `NUMEXPR_NUM_THREADS`. The brief exports three. Fix the README Run section the same way.
- The guard also needs a clean tree with `HEAD` equal to its upstream. `p1-prc` is not pushed,
  so push it first.
- Rule L7 refuses this box's venv: Python 3.13.18, numpy 2.5.4, scipy 1.18.1, pandas 3.1.1,
  scikit-learn 1.9.1. The runner must provision the pinned stack: 3.13.7, numpy 2.4.6, scipy
  1.18.0, pandas 3.0.5, scikit-learn 1.9.0, joblib 1.5.3.

**R2. Add these smoke pass criteria** beyond "rule agreement True, 0 warnings":

- No `__declared` or `__n1000` row has truth 0.512179, the never-treat value. That value is
  expected only on `exceptional__n2000`.
- Every `optimal_known_g__declared` estimate lies within 4 SE of 0.577115.
- `misspecified_limit` truths are above about 0.55.

**R3. Run from a dedicated, clean checkout** that no other agent touches.

- Record `git rev-parse HEAD` and a hash of `src/` before and after.
- Do not run in `/home/user/cleverly-tmle-prc` while reviews mutate it.

**R4. Memory** is about 240 MB per worker, not 200.

**R5. Expected reds the runner must not "fix":**

- The primary coverage floor, about 23%, read as finite-sample.
- About 16% (unpaired) or 6% (pooled-paired) that some gated cell is red, most likely
  `misspecified_limit` or the optimal cell above the band, or `misspecified_limit` coverage.
- Quote the reading. Until S2 lands, an above-band red reads "variance defect suspect", so stop
  and report.

**R6. Smoke cost.** About 3 CPU-min for the primary phase and 3 for the harness check: about 100 s
of wall time on 3 jobs. Budget 2 is fine.

**R7. The brief's step 1 is fine otherwise.** Keep `--property-harness-check 2`. The smoke never
runs `summarize_properties`. I ran it on the smoke rows and on synthetic full-size rows, and both
work.

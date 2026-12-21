# X310 plan: two-fold single-split coverage at n = 500

Rev 1, 2026-12-21

Base: cleverly-tmle main `fbfcb136`. Origin: X165-F10b decision D7
(`external-review/library-audit-2026-12-06/evidence/X165/fixes/F10b/plan.md`, sections 1 and 6).

## 0. Sources read

| source | locator | what it gives |
| --- | --- | --- |
| Chernozhukov, Chetverikov, Demirer, Duflo, Hansen, Newey, Robins (2018), Econometrics Journal 21(1), C1-C68 | Remark 3.1; Section 3.4, Definition 3.3, eq. (3.14) (read first-hand by X165-F10b, cited in its plan section 1) | K is fixed in the theory; in small samples K = 4 or 5 works better than K = 2. Repeated splits with the median rule and the split-adjusted variance. |
| X165-F10 pilot gate review | `.../X165/fixes/F10/pilot-gate-review.md` | Paired 2-fold against 10-fold SNMM fits at n = 500: true error SD 0.359 vs 0.345 (GLM) and 0.650 vs 0.367 (spline) with the same reported SE and df; shipped coverage 0.942 vs 0.953 and 0.933 vs 0.949. |
| X165-F10b plan and decision records | `.../X165/fixes/F10b/plan.md` sections 1-3, `plan-decision-records.md` sections 0 and 4 | Mechanism, the gates G1 and G2 (margin -0.005), the fix shape Eric chose for the SNMM (option B), the arm names and the witness design. |

No new paper is needed for rev 1. If a fix beyond X165's shape is chosen after the pilot, its
sources are read first-hand before plan rev 2.

## 1. Scope

**Question.** For each of `TMLE` (point ATE), `LTMLE`, `SDR`, `IPSI` and `BlipProjection`: does a
fit with one outer split of two folds at n = 500 report intervals that cover at their level, and
does it lose coverage against ten folds on the same data?

**Why it matters now.** Every one of the five accepts `n_folds=2` with `repeats=1`, the docstring
examples of `TMLE` and `BlipProjection` use it (`estimators/tmle.py:71`,
`longitudinal/blip.py:904`), and their support keys hold no fold count: only the repeated
structural key has `outer_folds` (`_support.py:1036-1050`). A two-fold fit therefore reads
whatever label its other axes reach, on evidence measured at five or ten folds. The registered
two-fold cells for these estimators are few (`tests/studies/support_cases.py:513,524` for learned
rules; none for `LTMLE`, `SDR`, `IPSI` or `BlipProjection` point coverage).

**What ships, by outcome per estimator (decided by the gated study, section 5):**

- *No defect* (gates G1 and G2 pass on both arms): the estimator's support rows state in their
  limits that single-split fits were measured at 2 and 10 folds at n = 500 on the study's law, and
  the study registers as evidence. No code change.
- *Defect* (a gate fails and the diagnosis finds the split-noise mechanism, not a design bug):
  the composition that under-covers is refused, following X165's shape so the library keeps one
  rule. A single split with 2 to 4 realized folds refuses with a message naming
  `n_folds >= 5`, `repeats >= 11` where the estimator offers the median rule, or `n_folds=1`; the
  refusal checks realized folds in `fit` and in `refit(frozen_folds=...)`, as
  `longitudinal/structural.py:3118-3150` does. The new lowest allowed compositions (5-fold single
  split; 2-fold with 11 repeats where offered) are gated arms of the same study, so the fix is
  measured, not assumed. Whether to refuse or to add a repeated route is a goal choice that went
  to Eric as a card for the SNMM; the same card goes to him for these estimators once the pilot
  shows a defect, recommending X165's option B for consistency.
- *A defect on the adaptive arm only*: the same refusal (the library cannot read which learner
  class is in use without breaking the nuisance standard, guide/science.md point 2), so one rule
  covers every learner.

**Refusal text (if needed), modelled on the SNMM's:** "A single cross-fitted split with
{k} folds under-covers at small n: the interval cannot see the split-to-split noise of nuisances
fitted on 1/{k} fewer rows (measured in study {slug}; Chernozhukov et al. 2018, Remark 3.1). Pass
n_folds >= 5, repeats >= 11 with n_folds >= 2, or n_folds=1 for in-sample nuisances."

**Out of scope, recorded.** Other cross-fitted TMLE-family estimators that accept `n_folds`
(C-TMLE, DR-TMLE, mediation, survival TMLE, ATMLE, dose-response, MTP point shifts). The
mechanism is generic, so Q1 (section 9) asks how far the row reaches. The SNMM is fixed by X165.

## 2. Theory

No new estimator, estimand or interval. Each estimator's interval is the influence-curve Wald
or skew-t interval of its shipped construction. With K folds each nuisance trains on n(K-1)/K
rows. The second-order remainder R2 = O_p(||g_hat - g|| ||Q_hat - Q||) (and its sequential
analogues) is o_p(n^-1/2) for any fixed K, so the asymptotics do not separate K = 2 from K = 10.
In finite samples R2 depends on the split; its split-to-split variance adds to the estimator's
variance but not to the influence-curve SE, which is computed from one curve. Write
r_K = Var_split(psi_hat) / SE^2. A Wald interval then covers about 2 Phi(1.96 / sqrt(1 + r_K)) - 1:
0.945 at r = 0.04, 0.943 at r = 0.06, 0.937 at r = 0.10. X165 measured r_2 of 0.06 to 0.09 (GLM)
and about 0.36 (spline) on SNMM laws at n = 500, and r_10 near zero.

**Linear-remainder check.** Not applicable: the row ships no new interval. A fix that refuses a
composition changes no remainder. If the pilot points instead at a variance correction (Q3), that
correction gets its own linear-remainder verdict in plan rev 2.

## 3. Code

| what | where (at `fbfcb136`) |
| --- | --- |
| `TMLE` `n_folds=10`, `repeats=1` defaults | `src/cleverly/estimators/tmle.py:1815-1817` |
| `LTMLE`, `SDR`, `IPSI` `n_folds=10` | `src/cleverly/longitudinal/estimator.py:11896`, `:12237`, `:12564`; shared `_SequentialEstimator` `:6543` |
| `BlipProjection` draws its own outer folds, `n_folds=10`, `learner_folds=5` | `src/cleverly/longitudinal/blip.py:945-946`, `:1221` |
| SNMM few-fold refusal to mirror | `src/cleverly/longitudinal/structural.py:218` (`_MIN_SINGLE_SPLIT_FOLDS = 5`), `:3118-3150`, `:3232`, `:3276` |
| Repeated key axes, structural only | `src/cleverly/_support.py:1036-1050` (`OUTER_FOLDS`, `REPEATS`, `UNITS`) |
| Repeated cross-fitting, median rule | `inference/influence.py` (`median_estimates`), `learners/crossfit.py` (`CrossFitPlan.seeds`) |

A fix, if needed, adds a shared helper (realized folds, repeats, refusal) in
`learners/crossfit.py` that the five estimators call after their folds resolve, and the SNMM
moves to it, so one floor constant serves all. Plan rev 2 cites the exact call sites once the
pilot says which estimators need it.

## 4. Tests (only if a fix ships)

- Refusal at realized folds 2, 3 and 4, including a cluster-capped split that realizes fewer folds
  than requested, in `fit` and in `refit(frozen_folds=...)`; acceptance at 5 folds, at
  `n_folds=1`, and at 2 folds with `repeats=11` where offered.
- Internal per-split refits (check_model, placebo, planned refits, refuters, learner assessment)
  of a valid fit are never tripped: one test per caller.
- Mutation control: with the refusal removed, the refusal tests fail; with the floor at 3, the
  3-fold test fails.
- Every test, doc example and study call site that uses `n_folds` 2 to 4 with one split for the
  refused estimators moves (grep list in plan rev 2).

## 5. Studies

### 5.1 Pilot P (mechanism and sizing; descriptive, gates nothing)

Runs first, from a scratch driver in `rows/X310/pilot/` at a pinned cleverly-tmle commit. It
decides which estimators carry a defect, and it gives the dispersion and discordance that size
the gated study.

| estimator | law (exact truth) | estimand read | GLM arm (correct) | adaptive arm |
| --- | --- | --- | --- | --- |
| `TMLE` | `make_binary_outcome` (logistic in W) | ATE | logistic main terms, both nuisances | spline logistic (`SplineTransformer` + `LogisticRegression`), both nuisances |
| `LTMLE` | `make_longitudinal(censoring=True)` | `ate_regimen[always vs never]` and `ey_regimen[always]` | `GLM(binomial)` main terms | spline logistic at every node |
| `SDR` | same as `LTMLE` | same | same | same |
| `IPSI` | `make_longitudinal_repeated` law with `RepeatedOutcomeLaw.tilt_counterfactual` truths (as `canonical_ipsi_repeated`) | `Incremental(2.0)` mean at the last horizon and its contrast with the natural course | quasibinomial GLM for treatment and censoring, `CellMeansBackoff` outcome (the registered configuration) | spline logistic treatment and censoring, same outcome |
| `BlipProjection` | `blip_projection_laws` law N (continuous W1, two nodes, censoring) | each reported coefficient | `GLM(binomial)` | spline logistic |

Per draw at n = 500 (and a reduced n = 2,000 rung on the adaptive arm), common random numbers
across arms:

- k10: two outer splits (fold seeds s0, s1), single-split fits;
- k5: one split (s0);
- k2: five splits (s0 to s4), single-split fits.

That is 8 fits a draw. Recorded per fit: estimate, SE, df, interval, the label the fit reports,
the realized fold count, and for the adaptive arm the held-out nuisance error against the law's
true nuisance where the law exposes it (`guide/studies.md`, "Nuisances in estimator studies").

Readings per estimator x arm x estimand (all descriptive):

1. r_2 = mean over draws of the within-draw variance of the five k2 estimates, over mean SE^2;
   r_10 from the two k10 splits ((a - b)^2 / 2). Predicted coverage from section 2.
2. Paired shipped coverage, k2 (split s0) against k10 (s0), with the discordant-pair counts and a
   paired 99% interval of the difference; the same for k5.
3. SE ratio (SD of error over RMS SE) per arm with a bootstrap 99% interval.
4. Fit failures and refusals per arm.

Size: R = 300 draws per estimator and arm at n = 500, 150 at n = 2,000. Under the X165 values
(r_2 about 0.06) a 300-draw x 5-split estimate of r_2 has a standard error near 0.006, which
separates r_2 = 0.04 from 0. The coverage readings at R = 300 are too coarse to judge (one
500-seed block can read 0.92 for an oracle, `guide/studies.md` "Sizing") and are reported only
as dispersion inputs. Cost: set by the smoke; the CPU-hours and placement go in the brief.

**Pilot flag (declared before the run):** an estimator x arm is flagged when the lower end of the
95% bootstrap interval of r_2 - r_10 exceeds 0.04 (predicted coverage below 0.945), on any read
estimand. A flag starts the defect branch of section 1 for that estimator (card to Eric, fix
arms added to the gated study). An unflagged cell still runs the gated study: the pilot cannot
certify calibration.

### 5.2 Gated study G (declared after the pilot, in plan rev 2)

A registered study, slug `two-fold-single-split` (working name), one record per estimator family
at n = 500 (a record holds one n). Cells: estimator x law x arm x estimand, arms `glm_k10`,
`glm_k2`, `adaptive_k10`, `adaptive_k2`, plus for each flagged estimator the fix arms `*_k5` and
(where a repeated route ships) `*_k2_r11`, all on the same draws.

- **G1 (calibration):** each k2 cell (and each fix-arm cell) passes the SE-ratio rule (99%
  bootstrap interval of the SE ratio inside [0.93, 1.07]) and the coverage rule of
  `guide/studies.md` "Red cells". The declared reading: a red k2 cell is a finite-sample red only
  under the guide's conditions; the conservative reading applies to the r11 arms only, as in
  X165.
- **G2 (paired non-inferiority):** the lower end of the paired 99% interval of shipped coverage,
  k2 minus k10 on the same draws, is at least -0.005 (X165's margin, D4 there).
- **Controls.** A deliberate-mutation witness per estimator that must fail: the k2 arm re-read
  with every reported SE multiplied by 0.94, so its true coverage falls by about the size of
  X165's measured gap (to about 0.94); it must fail G2, which shows G2 can see a gap of the size
  that matters (no extra fits); and the oracle-nuisance arm
  (true g and Q supplied as known mechanisms where the estimator accepts them) at k2, which has
  no split noise and must pass both gates, showing the gates can pass. Both controls are sized
  in the design test to have power at least 0.90 to show their target.
- **Sizing.** R per cell from the pilot's discordance and SE-ratio dispersion, by the arm-pooled
  predictive rule of `guide/studies.md` "Sizing", so the family-wise pass probability with no
  defect is at least 0.95, computed in the design test. The X165 analogue needed about 7,200 kept
  fits a cell for G2 at margin -0.005; plan rev 2 states the computed R and its CPU-hours.
- **Seeds:** a named seed stream per estimator and arm; controls on their own streams.

Design review (Opus, `guide/step-prompts.md` section 7) runs on plan rev 2 before any gated run.
Placement follows `guide/studies.md` "Where a study runs"; runs go to Sonnet runner threads from a
mechanical brief.

## 6. Plots and assessment

No estimator, engine, target, estimand or result class is added. Audit-only outcome: nothing
changes. If a refusal ships, it changes what `fit` accepts, so every operation that refits with
the fit's own folds or new folds is checked: `refit`, `check_model`, placebo and generated
refuters, planned refits and `planned_fits`, learner assessment, `keep_learners`, serialization
of a refused configuration, and every plot of a result (unchanged: a refused fit has no result).
The KINDS sweep (`tests/unit/_capability_sweep_support.py`) and the plot result matrix gain no
kind; their two-fold call sites migrate.

## 7. Docs

Audit-only: each estimator's method-evidence page and support limits name the measured fold
counts. With a fix: `docs/user-guide/scope-and-refusals.md` (the refusal), the
docstring examples and pages that show `n_folds=2` (`estimators/tmle.py`, `longitudinal/blip.py`,
`longitudinal/__init__.py`, `longitudinal/estimator.py`, `docs/user-guide/longitudinal*.md`,
`methods-learners.md`, `technical-reference/blip-projections.md`, the plots and separable-effects
notebooks), release notes. `python -m tests.docs_impact` lists the rest.

## 8. Order of work

1. Plan review (Opus) of this revision; remediate until clean.
2. Pilot driver in `rows/X310/pilot/`, smoked here with two draws per cell; runner brief; the
   coordinator starts a Sonnet runner.
3. Read the pilot; card to Eric if any estimator is flagged; plan rev 2 with the gated study's
   declaration and sizing.
4. Study design review (Opus), remediate until clean.
5. Declaration and design test on cleverly-tmle `claude/x310-two-fold`; fix code if needed, with
   implementation review.
6. Gated runs (runner threads), read, register, docs review, PR, merge.

Dependencies: none blocking. A refusal that moves a registered study joins the consolidated
re-run Eric set on 2026-12-20 (thread "Plan one consolidated study re-run") instead of running
on its own; the X310 study itself is new evidence, not a re-run.

## 9. Open questions (recommended answer first)

- **Q1 reach.** Recommended: the five named estimators now. If the pilot flags any of them, the
  fix goes into the shared cross-fit helper and the gated study adds one cell per other
  cross-fitted TMLE-family estimator listed in section 1, so no estimator keeps an unmeasured
  two-fold route. If none is flagged, the others stay as they are and the limits text says what
  was measured.
- **Q2 fix shape on a flag.** Recommended: X165's option B (refuse below 5 realized folds, offer
  2 folds with at least 11 repeats where the median rule exists), put to Eric on a card with the
  pilot numbers.
- **Q3 a variance correction instead of a refusal.** Recommended: no. One split's influence
  curve carries no information about the split-to-split term (X165-F10b plan section 3,
  "Rejected"); repeats are the estimator of that term.
- **Q4 reference arm.** Recommended: ten folds, the default, with five folds read beside it,
  since `canonical-ltmle-crossfit` and `longitudinal-sdr` were measured at five.

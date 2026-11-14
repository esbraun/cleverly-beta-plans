# X77 study design review: `mtp-pricing-censored` (before the first run)

Code at cleverly-tmle `9242bbc6` (branch `claude/project-thread-hkp7cr`, clean tree, no `src/` change
since `709e2207`). Plan `rows/X77/plan.md` rev 2. Scratch probes are under `/tmp/claude-0/x77/review/`
(`eif.py`, `calib.py`, `primary_probe.py` and its CSV). `pytest` on the design test, the provenance test and
the censored witnesses gives 183 passed.

## Verdict: queue after fixes

Blockers 0, should-fix 4, nit 7. The law, the truths, the sizing of the calibration cells and the necessity
pairs, and the seed streams all hold. No check can pass for the wrong reason, and nothing here forces a
rerun. The fixes are cheap and come before the declaration commit. Two of them change the declaration:
S1 wires the truth-row gate into code, and S2 extends the pair pilots. S2 brings the designed chance of a
false red from about 0.14 down to about 0.07.

## Gated cells

Pass probabilities assume a correct estimator. "Predictive" averages over the pilot's own error, and
"plug-in" uses the pilot point. The smallest cell is the smallest per-fit count the cell depends on.

| cell (count) | pass probability | control power | smallest cell |
| --- | --- | --- | --- |
| primary truth rows `censored_{ltmle,sdr}_tau3` x {`ey[natural_prices]`, `ey[price_up]`, `ate[price_up]`} (6) | each about 0.999: the coverage floor is above 0.999 at 0.95 (design test); the bias clause is above 0.9999 for a bias up to 0.05 SD; the SE screen is 0.9997 at ratio 1.05. All six together are about 0.994. The two natural-course rows are the same number (see N4) | no control. Sensitivity to a censoring factor that never reaches the weights is about zero (S3) | in-sample fit: about 98 dropouts at node 3 (121, 106 and 98 at nodes 1 to 3) out of about 2,173 at risk; about 2,075 retained units feed the node-3 outcome |
| `interval_calibration/censored_crossfit_ltmle_tau3__correctly_specified` | predictive 0.976 per arm at R = 10,800; plug-in at the pilot ratio about 1.000 | (controls below) | training fold 1,920 rows; about 79 node-3 dropouts and about 1,740 retained per training fold |
| `interval_calibration/censored_crossfit_sdr_tau3__correctly_specified` | predictive 0.975; the two arms together 0.952 (at least 0.95) | (controls below) | same |
| `..._ltmle_tau3__shrunken_se_control`, `..._sdr_tau3__shrunken_se_control` | n/a | expected SE ratio 0.714, upper 99% bound about 0.735 against the limit 0.93: power about 1.0 | derived from the positive's rows |
| `..._ltmle_tau3__noise_control`, `..._sdr_tau3__noise_control` | n/a | expected SE ratio 1.0195/sqrt(1 + (1.038/1.0379)^2) = 0.721 (SDR 0.721): power about 1.0 | derived from the positive's rows |
| `censoring_necessity/up_ltmle_tau3__learned_censoring` (positive) | plug-in 1.000; predictive 0.970 | n/a | 200-draw pilot, MC SE 0.071 SD |
| `censoring_necessity/up_sdr_tau3__learned_censoring` (positive) | plug-in 0.99997; predictive 0.945 | n/a | same |
| `censoring_necessity/up_ltmle_tau3__prior_censoring_control` | n/a | bias 0.506 own SD: plug-in 1.000, predictive 0.988; displacement 0.469 +/- 0.014 SD against 0.10 | same |
| `censoring_necessity/up_sdr_tau3__prior_censoring_control` | n/a | bias 0.741 own SD: power 1.000 either way; displacement 0.612 +/- 0.018 SD | same |

Chance of at least one false red across the gated cells:

- Plug-in: 1 - 0.952 x 0.994 = **0.054**.
- Predictive: 1 - 0.952 x 0.970 x 0.945 x 0.988 x 0.994 = **0.14**. Almost all of the gap comes from the
  pair pilots' MC SE of 0.071 (S2). With 800 pair draws per engine the predictive figure falls to about 0.07.

## Checks that pass

**Law and truth reuse.** `law.sample` draws law P's record from `seed` and the dropout from
`default_rng([seed, 770003])` (`mtp_pricing_censored_common.py:69-96`). The design test confirms that the
dropout changes no column of law P. The estimand is therefore law P's `TRUTHS[3]`. I recomputed it two
independent ways:

- Exact nested Gauss-Legendre quadrature of Definition 1 at tau = 3, with every node split at its break
  (`eif.py`, the same at K = 16 and K = 24): `ey[natural_prices]` 0.7301296, `ey[price_up]` 0.6298271,
  `ate` -0.1003025. The pinned MC truths are 0.7300634 (-1.5 MC SE), 0.6297435 (-1.8 MC SE) and -0.1003199
  (-0.9 MC SE). The largest gap, 8.4e-5, is 0.004 of the estimator's SD and 1.6% of the bias margin of
  0.0053, so it does not matter (N1).
- An IPW of `price_up` on 2 x 10^6 law P-C rows, weighted by the true policy ratio times `C_t / pi_t` at
  the observed dose: 0.62823 +/- 0.00102, within 1.6 SE. It also checks at the law level that the joint
  ratio identifies the parameter for the shifted plan.

The record treats the truth as exact. That is right here because the truth's MC SE (4.7e-5) is 7% of the
primary bias row's MC SE (6.6e-4). The design test's IPCW check uses `hypot(se, truth_se)` correctly
(`test_mtp_pricing_censored_design.py:49-65`).

**Efficiency bound and tail.** The exact EIF of law P-C, built from closed-form sequential regressions by
quadrature with the true policy ratio and the true retention, has SD 0.487 for natural prices and 1.031
for `price_up`, with kurtosis 2.43 and 36.6 on 2 x 10^4 draws. The committed `law_pc_moments.csv` reads
0.484 and 1.029, with kurtosis 2.48 and 42.8 on 10^8 draws. These agree, given how slowly a sample
kurtosis near 40 converges. The `NOISE_SD` values (1.038 and 1.053) are the 2,800-draw pilots' SD x
sqrt(2400), and they match these figures. n = 2,400 = `gated_size(1,098)` holds, and no primary row sits
below twice its tail size.

**Positivity.** Per-node retention is at least 0.587 and cumulative retention at least 0.20, far above
`g_bounds` 0.001, so the bound never binds and `pairing_columns`' unbounded retention is the weight the fit
used.

**Calibration sizing.** The fallback chain (400, then 1,200, then 2,800 draws, all at n = 2,400 on the
`diagnostic` stream, no failed fit) is as declared. I recomputed `per_arm_replicates` and got
R = 10,800, per arm (0.9763, 0.9752), and 0.952 for the two together. A bootstrap of the pilot rows gives
c = 1.039 (LTMLE) and 1.057 (SDR), both below `C_FIT` = 1.069, with estimate kurtosis 3.07 and 3.14, so the
rule is conservative. The coverage half at R = 10,800 (99% CP half-width about 0.005 around 0.949 and 0.951)
passes [0.92, 0.98] almost surely.

**Necessity controls target a term that matters.** The control changes only the censoring learner, to
`DummyClassifier(prior)`, which gives the per-node marginal retention among those at risk. The outcome
model is `WrongOutcome` on `[A_t, W1]`. It drops `L_t`, which drives the dropout
(`expit(2.8 + 0.5 W1 + 0.8 L_t - 0.6 gap)`), so only the weights can correct the dropout. The pilot
displacements of 0.47 and 0.61 SD are 33 SD (MC) above the 0.10 threshold. The positive's bias clause gates
correctly: `_displacement_verdicts` passes a positive only on `bias_equivalent`
(`property_verdicts.py:1375`). `gating_findings` treats any red outside the calibration positives as a defect
suspect (`mtp_study_tools.py:343-349`) and also requires `property_passed`, which carries the displacement
clause (`:358`).

**Seeds.** The primary uses `SeedSequence(20267701, (0, r))`; `mtp-pricing` uses 20264021. Property draws
use `stream_seed(resampling 2026770101, "property_sample", family, label, r)`, and the sibling's entropy is
2026402101. The pilots use the `"diagnostic", "pilot"` labels, which are disjoint from `"property_sample"`.
The noise uses `"efficiency_noise"`. The calibration arms and pair sets have distinct labels, so the arms
are independent. The censoring draw has its own entropy word. The design-test seeds (17, 23, 31,
2026771777) are raw integers and do not collide with SeedSequence outputs.

**Ladder.** One rung, n = 2,400. In a five-fold training fold the censoring logistic sees at least about 79
events for at most 7 main terms. QuadraticLogistic trains on a 2 x 1,920 stack. Run cost from the pilots:
calibration 10,800 x (0.59 + 1.00) s is about 4.8 CPU-h, pairs about 0.7 CPU-h, primary about
0.05 CPU-h. In total about 5.5 CPU-h, or about 1.5 h on 4 cores.

**Linear remainder.** Accepted as not of that form, so no non-H1 cell is needed.

## Findings

### S1 (should-fix; changes the declaration code). The primary truth rows' gate is not in code

The docstring says the gated verdicts are "read by code (`GATING_CELLS` and the primary truth rows)"
(`canonical_mtp_pricing_censored.py:38-40`). No constant names the truth implementation, and no test calls
`tools.gating_findings(STUDY, GATING_CELLS, truth_implementations=(...))`. `mtp-pricing`'s gate test passes
no truth implementations (`test_mtp_pricing_design.py:359`), so copying it at registration would silently
drop the truth rows from the gate. The guide requires declared gates to be read by code.

Fix: add `GATING_TRUTH = (STUDY.implementation,)` beside `GATING_CELLS`. Add a design test that asserts
`gating_findings(STUDY, GATING_CELLS, GATING_TRUTH) == []`. It returns `[]` until artifacts exist, so it
can land now.

### S2 (should-fix; changes the pilot readings in the declaration). The pair powers are plug-in at a 200-draw pilot

`PAIR_PILOT_READINGS` reports equivalence power 0.9999999 and 0.99997 at the pilot points 0.002 and 0.042
SD (`mtp_pricing_censored_properties.py:134-149`, docstring line 50 "every power is above 0.9999"). The
pilot's MC SE is 1/sqrt(200) = 0.071 SD against a pass limit of |bias| <= 0.25 - 2.576/sqrt(1000) = 0.169.
Averaged over the pilot error, the powers are 0.970 (LTMLE) and 0.945 (SDR) for the positives and 0.988 and
1.000 for the controls. They still clear the guide's 0.90. However, a red necessity positive never takes an
owner, so about a 6% chance of an SDR false red would force a fresh declaration. This finding accounts for
most of the 0.14 family figure.

Fix: extend each pair pilot to 800 draws on the same `diagnostic` stream. That is 600 more paired draws, or
about (0.84 + 1.54) x 600 / 4, roughly 6 minutes of wall time. The MC SE becomes 0.035 and the predictive
powers about 0.99 at the current points. Record the predictive power beside the plug-in in the design test.
If the extended reading moves a positive above about 0.12 SD, the declared exit (a larger n) applies now,
before the run.

### S3 (should-fix; documentation, no change to the declaration). The primary rows cannot see a censoring factor that never reaches the weights

Probe `primary_probe.py`, 160 own-seed draws at n = 2,400, primary configuration. Standardized bias with the
learned censoring factor against the per-node constant (`DummyClassifier(prior)`):

| row | learned | prior |
| --- | --- | --- |
| `ey[natural_prices]` | -0.10 | -0.07 |
| `ey[price_up]` | -0.02 | +0.03 |
| `ate` | +0.04 | +0.09 |

The MC SE is 0.079. SE ratios are 0.99, 1.04 and 1.05 (learned) against 0.97, 0.95 and 0.98 (prior), and
coverage is 0.95 to 0.98 against 0.94 to 0.96. Under dropout at random given `(H_t, A_t)`, the primary
learners' outcome regressions on the retained rows are close enough that the weights hardly matter. So a
fit that ignores informative dropout passes all six primary rows. The docstring's "a red row isolates the
censoring path" (`canonical_mtp_pricing_censored.py:23-24`, plan section 5) is true for a red row, but the
rows have almost no power against that defect.

This does not void the study. The necessity pair (S2) and the exact-law witnesses with mutations (a) to (d)
carry the claim that the factor is load-bearing. The calibration cells read an SD that the dropout inflates
by 15%: EIF SD 1.029 against 0.890 on complete law P (`law_p_moments.csv`), so an influence curve that
dropped the censoring factor would read an SE ratio of about 0.86 and fail.

Fix: say which cell carries which claim in the module docstring and the method-evidence page. The primary
rows show the estimand and the interval under dropout; the necessity pair and the witnesses show the factor
is load-bearing. Do not add a primary cell, because a misspecified primary would no longer be the
comparator's subject.

### S4 (should-fix; plan only, no change to the study). The plan has no plots-and-assessment section

The planning template now requires, for each new support-key value, an answer for every public plot and
every refutation, validation and sensitivity operation, with its capability-sweep kind and its entry in the
plot matrix (`guide/step-prompts.md` section 1 item 6, plans #618). Plan rev 2 predates the template and
has no such section. X77 adds the key censored, continuous, cross-fitted, classifier ratio. Fix-14's
coverage test (cleverly-tmle #648) will fail on it once the support rows land.

None of this touches a module in `STUDY.modules`, the estimate path in `src/`, or a seed. The run can queue
in parallel without risk of a rerun. If the sweep finds a defect in `sequential.py` or `sdr.py`, fix it
before the run (guide: run a long regeneration once, last). Fix: add plan section 6 and the sweep kind
before registration.

### Nits

- **N1.** The quadrature truths differ from `TRUTHS[3]` by -1.5 and -1.8 MC SE (same sign, through common
  random numbers). This is immaterial at 0.004 SD. Optionally pin the quadrature in the design test as a
  cross-check (`eif.py:truth`). Declaration unchanged.
- **N2.** The red-cell wording limits the SE-ratio condition to "(calibration cells)"
  (`canonical_mtp_pricing_censored.py:43`), while `gating_findings.finite_sample` also requires it for truth
  rows (`mtp_study_tools.py:337-341`). Align the text with the code, which is stricter. A bias-red primary
  row with the ratio held exact deserves a stated diagnosis: does it shrink with n? Declaration text changes.
- **N3.** The design test computes neither the calibration controls' power nor the false-red chance for the
  family, although plan T5 says "the pass probabilities and control power of section 5 computed by code".
  Add an assertion: the expected SE ratios 0.714 and 0.721 lie below 0.93 by a margin above
  2.576 x 1.069 x 0.72 / sqrt(21,600), with power about 1. Declaration unchanged.
- **N4.** The LTMLE and SDR `ey[natural_prices]` rows are the same estimate on the same draws (probe and
  smoke agree to 1e-6, as do the sibling's). Count them as one row of evidence, and say so on the page.
- **N5.** The smoke in `/tmp/claude-0/x77/smoke_out` ran at n = 2,000, before `1d26a65d`. Re-smoke the
  driver at the declared commit with at least two replicates per group before the brief (guide step 3).
- **N6.** `FIT_BYTES` says "at n = 2,000" (`mtp_pricing_censored_properties.py:408`); it should say 2,400.
  Seed 20267701 was also used as a throwaway pilot label for X11 (`test_learned_rule_contrast_design.py:497`)
  on a different law. Harmless.
- **N7 (comparator pairing).** The columns written now are enough for a later `lmtp` run:
  `ratio__<plan>__<t>` for both plans, zero after dropout; `C1` to `C3`; `fold = 0`; `L`, `A` and `Y` set
  to NaN after dropout. Because `lmtp` consumes cleverly's joint ratio, the paired rows can catch a skipped
  targeting step, a misordered node, or the wrong training or at-risk rows for the outcome regressions.
  They cannot catch a wrong retention model or a retention evaluated at the shifted dose. The witnesses
  (T3 a, b and d) and the necessity pair own those, so say so in `pending_reason` or on the page. The
  comparator change must match `lmtp`'s `trim` (default 0.999) to the precomputed ratios, as the sibling's
  adapters do.

## Declaration

Publication policy `reporting`; the red-cell reading for every cell kind is in the module docstring
(`canonical_mtp_pricing_censored.py:38-51`): truth rows, calibration positives, calibration controls,
necessity positives and controls. It is complete once S1 makes the truth-row gate code and N2 aligns the
wording.

Context only, not a new finding: plan section 7 records that Fix-9 PR 4 will regenerate this study
together with `mtp-pricing`, so this run is not the last regeneration of the classifier route.

## Disposition (row thread, 2026-11-14)

- S1 fixed: `GATING_TRUTH` and a design test calling `gating_findings(STUDY, GATING_CELLS, GATING_TRUTH)` (cleverly-tmle branch claude/project-thread-hkp7cr, declared at f860021c).
- S2 fixed: pair pilots extended to 800 paired draws: positive biases -0.027 / 0.028 SD, displacement 0.44 / 0.59 SD, every power above 0.999.
- S3 fixed: the primary module docstring says which cell carries which claim (primary rows: the recursion; necessity pairs and exact-law witnesses: the factor reaching the weights; calibration: the interval).
- S4 fixed: plan section 9 "Plots and assessment"; sweep kinds `ltmle_mtp_censored`, `sdr_mtp_censored`; plot matrix families of the same names; the Fix-15 exemptions `engine:sdr`, `family:mtp`, `method:longitudinal/sdr` removed because the kinds now cover them.
- N2 fixed (red-cell wording matches the code); N5 fixed (re-smoke at n = 2,400, primary and every property cell); N6 fixed; N7 fixed (docstring: the pending paired rows cannot catch a wrong retention model). N1, N3, N4 not taken: cross-checks with no gate effect.

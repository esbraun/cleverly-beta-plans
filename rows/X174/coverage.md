# X174 coverage

Pinned commit: cleverly-tmle `4b50873d`. Promises are in [promises.md](promises.md); probes in
[probes/](probes/) with outputs in [probes/results/](probes/results/); scale evidence in
[audit-evidence-X174.md](../X143/audit-evidence-X174.md).

## Result

No blocker or major. Two minors:

- [X174-F1](../../external-review/library-audit-2026-12-06/findings/X174-F1.md): the panel
  placebo, subset and random-common-cause tests cannot resume from a checkpoint, and
  `checkpoint=` is ignored without a warning when only those tests run.
- [X174-F2](../../external-review/library-audit-2026-12-06/findings/X174-F2.md): the
  `future_treatment` (and negative-control) z is called "standard errors from 0" but is the
  skew-t interval's inverted normal quantile, capped at 8.03 and not monotone in the effect.

## T10 checklist

| item | what was checked | outcome |
| --- | --- | --- |
| level | `future_treatment` z on a null law, 1,000 reps (p01 c); Markov placebo t on three configurations outside or beside the calibrated cells, 1,000 reps each: end-of-study in sample n=300, two folds n=1000, discrete survival in sample n=500 (p02, p06) | all within the Monte Carlo bound of 0.05 |
| power (mutation controls) | anticipation: a control that responds to the later treatment, b = 0, 0.5, 1 (p01 a); a control driven by a treatment two nodes later (p01 b); leakage: a control that is a function of the history must not fire (p01 d). The placebo's power against an estimator leak is calibrated by the registered study `refuter_calibration_longitudinal` (cells L1, S1, I1, B1 to B3, SN1) | detects anticipation (b = 0.5: 40 of 40 noise draws reject, z 3.96 to 8.03, p07); does not fire on the history function. The z itself is mislabelled: X174-F2 |
| planned = counted | pilot and R0 harness cells for placebo, future_treatment and noise-node random common cause | equal; future_treatment counts 20 of 22 planned, the 2 being the residual check's least-squares fits that the TR (`validation-methods.md:4053`) counts and the harness does not see (the X173 precedent: an upper bound, not a finding) |
| checkpoint resume | p08 (a): panel `plasmode` stopped after 1, 5 and 9 of 10 draws and resumed; read `_refute_checkpoint.py`, `refute.py:6315` | stored tests resume to an equal report; the placebo, subset and noise-node tests are not stored (documented): X174-F1 |
| refusals | p03, p03b: 14 `future_treatment` cases, panel `permute`/`draw`, point `markov`, `noise_nodes`, `future_treatment` | each refused before any refit, in `planned_refits` too, with the reason and the alternative |
| per-refit cost | pilot n = 10,000 and R0 n = 100,000 | placebo refit 0.73x (pilot) and 0.97x (R0) the fit; see the scale evidence |

## Modules

| module | how covered |
| --- | --- |
| `refute:future_treatment`, `_structural_refute.py` | probes p01, p03; full read of `_refuse_future_treatment` and `_future_history` (`refute.py:1631-1720`) |
| `_markov_placebo.py` | probes p02, p06; read |
| `_longitudinal_plasmode.py` | probe p05: truth against a brute-force forced-regimen simulation at `history_effect` 0 and 1.5, contrast sign, one `refute(plasmode)` reading; read l. 1-540 |
| `_level_placebo.py` | full read; the reference `E_W E(Y | Z = z, W)` is correct and the reading is descriptive; unit tests `tests/unit/test_learned_rule_intermediate.py:990-1183` |
| `_band_placebo.py` | read; the exact-null derivation in the module docstring checks; calibrated by `refuter_calibration_band(_properties).py` |
| `_continuous_survival_refute.py` | read; placebo null and subset fold handling correct; its calibration rerun is already tracked (`tests/canonical/reruns-pending.md:37`, Fix-21 fix 5), so not filed |
| `validation/longitudinal.py` | probe p04: `n_followed` matches a hand count at each node, score rows read the solver's norms; the unsolved-score label overlaps X182-F10 and is left there |

## C1 to C7

- C1 promises: [promises.md](promises.md), 19 promises; all hold, with P2's statistic mislabelled (X174-F2).
- Docs: the user guide's "A later treatment as a control" and the TR negative-controls section
  match the code, including the refusal table (each row reproduced in p03). The TR frames
  `future_treatment` as a check of unmeasured confounding of `A_{t+1}` and lists "no feedback
  from `A_{t+1}`" as a validity condition; p01 shows the test also fires on such feedback
  (anticipation), which is the power plan T10 asks for. Not filed: the condition is stated and
  the reading stays at `L0`.
- Witnesses: `tests/unit/test_longitudinal_negative_controls.py` holds `future_treatment`
  witnesses for an unmeasured cause of the later treatment (`|z| > 6` against a clean `|z| < 3`),
  the same mechanism as anticipation (the later treatment depends on something outside its
  history that moves with the control). No separate anticipation witness is needed; not filed.
- Tutorials: the roster assigns none to X174.
- Scale: pilot and R0 cells here; R1 (CatBoost) cells by a runner under `rows/X143/x174/brief-R1.md`
  (all pass); the default `refute`'s R1 class is unusable, about 15-23 h (section 4 usability). The library
  states the cost before running: the user guide says the defaults cost about 60 fits and shows
  `planned_refits()` (refutation.md l. 62-64, 345-360), and fewer tests, `n_replicates` or
  `sample_limit=` are the cheaper options, so even an unusable class is information for Eric, not a
  major.

## Not covered

- The band placebo on a longitudinal continuous dose was not smoked; it is covered by its
  registered calibration study.
- The base LTMLE fit's own R1 cost belongs to the LTMLE scale rows; X174 reads R1 only for the
  refit ratio, memory and the default class.
- Not filed here, handed to X137: the base LTMLE fit's peak above the input extrapolates to about
  11.2 GB at 1M x 100 on this one-hot route (1.24 GB at 100k, 3.47 GB at 300k), over the 8 GB line.
  It is the fit `refute()` receives, not the refutation, and it answers X164-F6's open question on
  LTMLE with one-hot data; X137 owns that memory (X163-F9, X164-F6). See the evidence file.
- Not filed: at 10 draws (p08 b) one panel `simulated_outcome` read se_ratio 1.578 with an
  interval [1.164, 2.139] outside the band; at 200 draws (p09) the same fit reads 1.003 inside.
  Ten draws is below the calibrated 400 and the small-draw interval level belongs to X173-F6
  (closed with its level study).

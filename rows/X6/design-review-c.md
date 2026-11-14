# X6 part (c): R1 fix check and design review of `continuous-survival-functionals`

Reviewer: adversarial statistical and code review, 2026-11-13. Code at `x6-part-c` head `7456e7da`
(R1 fix `7b36a214`, declaration `7456e7da`). Spec: plan rev 3 section 5.4 and the Rev 3 notes m3
and m4. The rules are `guide/studies.md` ("Sizing", "Red cells", "Design rules") and the checks in
`guide/step-prompts.md` section 7. The probes are in `/tmp/claude-0/x6-c-review/`
(`design_numbers.py`, `design_eif.py`, `eif_check2.py`, `mutate.py`), each a few fits or a Monte
Carlo of the law. None runs the study.

## Part 1: the R1 fix (`range_interval`)

**R1 is closed.** On the `eif_check2.py` fit the RMST level now reports `std_error` 0.0465 against
the time-unit SE of its curve, 0.0463 (before the fix: 0.185). Its interval is unchanged,
(0.783, 0.964) on range-logit, and the curves still equal my brute-force Gateaux derivative to
2.2e-15. `influence_curve` is the time-unit curve again, so `contrast()` and the reversed
differences read it directly.

**No other estimate changes.**

- With `range_interval=False`, the new `_range_scale` condition reduces to
  `bounds is None or bounds != (0.0, 1.0)`. That is exactly the old `bounds != (0.0, 1.0)`, since
  `None != (0, 1)`. So every estimate that does not opt in takes the same branch as before.
- The only caller that sets the flag is `restricted_level` in `survival/result.py`.
- `to_dict()` and `to_frame()` do not emit the new field. The cross-fitted fit without restricted
  horizons is still byte-identical to `9201b4df` on psi, curves, CIs, SEs, record, band and labels
  (check rerun at `03051857`; `7b36a214` touches only the opt-in path).
- The interval, serialization and continuous suites pass: `test_small_sample_scale`,
  `test_small_sample_reference`, `test_band_scale`, `test_contrast_conveniences`,
  `test_rule_widened_interval`, `test_serialization`, `test_inference_status_reach`,
  `test_continuous_survival*.py` and the new design test, 795 passed. Two failures are in
  `test_interval_audit.py`: the screen lacks `hazard-msm` (the registered study from #638) and has
  an extra `weighted-tmle` row. The branch touches neither the registry nor the screen, so these
  come from main, not from this row.
- The new field joins the dataclass's `_cache_token`, which changes in-memory assessment cache
  keys only. CLAUDE.md treats cache keys as not compatibility code.

**The tests can fail.** Three mutations, each run against the functionals tests:

| mutation | caught by |
| --- | --- |
| R1a: no opt-in (`range_interval=False`) | `test_a_restricted_mean_takes_the_range_logit_interval_of_its_range` |
| R1b: `_range_scale` accepts any finite bounds without the opt-in | `test_only_a_restricted_mean_opts_in_to_its_own_range` |
| R1c: curve stored on the logit scale | `test_the_engine_assembles_the_restricted_means_and_the_rmst` |

**Nit.** Code that rebuilds an estimate field by field with `make_estimate(...)`, such as the
strata embedding in `estimators/tmle.py:6458-6474`, would drop the flag. None of it lies on the
continuous-time path, so nothing changes today. A future bootstrap or stamp path (part (d)) must
carry the flag.

## Part 2: design review

### Summary per gated cell

| cell | pass probability when correct (R as declared) | control power | smallest cell |
| --- | --- | --- | --- |
| `functionals_cf_1k`, 25 primary rows | per row: coverage floor 1.0000 at 0.95, 0.9998 at 0.93, 0.976 at 0.923 (the registered study's lowest gated row); bias equivalence 1.000 at 0, 0.999 at 0.10, **0.60 at the design bias 0.15**; SE-ratio sanity 1.000 down to a ratio of 0.90. Family of 25 at (0.95, bias 0): 1.000; at (0.93, 0.05): 0.995 | none (primary rule) | n = 1,000 with 10 folds: the registered study's gated configuration, which ran 7,586 fits |
| `rmst_rd__correctly_specified` (calibration) | 0.9975 at SE ratio 1.00 (0.76 at 0.97, 0.70 at 1.03); the guide floor is 0.90 | shrunk SE (0.85): 1.000 when the positive cell's true ratio is 1.00 (0.78 at 1.05). Noise control: true ratio about 0.71 at the efficient spread, detected with probability 1.000 | n = 1,000 |
| targeting necessity (reported) | no verdict | not applicable | 1,000 of the primary draws |

### What checks out

- **Law and truths.** The RMTL and RMST closed forms are right for constant cause hazards. I
  recomputed every truth by Monte Carlo of 4 million counterfactual times per arm
  ($\mathrm{RMTL}_j = E\{(\tau - T)^+ 1\{\text{cause } j\}\}$, $\mathrm{RMST} = E \min(T, \tau)$).
  All six agree within 1 Monte Carlo SE (0.0003 to 0.0004): treated cause 1 0.52072 against
  0.52102, control RMST 1.35300 against 1.35260, and so on. The risk ratios are ratios of the
  registered study's truths. Positivity and events per fold are the registered study's, at the
  same n and folds.
- **The noise control's efficient SD.** I derived the RMST difference's efficient influence
  function independently: the true nuisances, the closed-form all-cause martingale integral with
  $R(u)/S(u) = (1 - e^{-h(\tau - u)})/h$ and $S_c(u) = e^{-0.15u}$. Its SD over 2 million
  observed draws is 2.098, against the module's 2.0945, a 0.2% difference. It only sizes the noise
  control, and the control is detected either way.
- **Controls.** Both derived controls leave the band with near certainty when the positive cell is
  calibrated. When the positive cell over-estimates its SE (ratio 1.05), the shrunk control loses
  power (0.78). But the positive cell is then red too, and the declared reading voids the run. So
  the instrument cannot pass for the wrong reason.
- **Targeting necessity.** `risks_targeted_only` patches `engine.walk` inside each task. Under
  joblib's process backend each worker runs one task at a time, and `finally` restores the walk,
  so the calibration fits that follow see the shipped walk. With $\tau = t_K$ the risk-only walk
  is the walk of a fit without `restricted_horizons=` on the same grid. The design test checks the
  recorded RMTL score against the reported curve and that the probe differs from the targeted fit.
- **Something to measure.** The bias, coverage and SE-ratio gates all bind on this law. RMTL and
  the RR differ between arms. The risks of the restricted fit differ from the registered study's,
  because the walk carries four more targets. No gate is vacuous.
- **Seeds.** `SEED` and `RESAMPLING_SEED` appear nowhere else in the repository (whole tree
  searched, not only `tests/studies/`). Calibration draws come from labelled `stream_seed` streams
  under the resampling seed, disjoint from the primary. The necessity cell reuses primary draws
  0 to 999 on purpose, as plan 5.4 asks for paired draws.
- **The band phase** is declared as a second phase, with no cell in `property_cells`, and the
  roadmap and the docs page say so. That is correct while the band thread's PR 2 is open.
- **Deferred 7.3 edits.** The `registry.py` import, the `descriptions.py` block and the
  `EXEMPT_STUDIES` entry are rightly deferred to the commit that brings the artifacts. A
  registered record without artifacts fails the fast tier, and the plan lists them as
  registration edits. `UNCOMMITTED_MODULES` and `SYNTHETIC_MODULES` are needed now, because the
  property modules are discovered by glob. Both edits game nothing: each is removed or
  superseded when rows are committed. The matching tests in `test_method_evidence.py` and
  `test_study_provenance.py`, plus the design test, pass: 509 passed, 10 skipped. The full
  `test_method_evidence.py` showed no failure through 38% before I stopped it for time.

### Findings

**D1 (blocker; changes the declaration). The declared primary R of 3,200 is below the shared
primary rule the plan names, and nothing implements the pilot that is meant to set R.**
`repeated_sizing.primary_replicates` clause (a) requires a row at the design bias of 0.15 SD to
pass the bias gate with probability at least 0.90. At this study's 0.2 margin and 99% interval,
that needs **R = 6,000**: the probability is 0.60 at 3,200 and 0.903 at 6,000. Taking the
registered study's 7,586-draw rows as a pilot proxy, the full rule gives 6,000. An 800-draw pilot
at the same coverages gives 7,200, because clause (c) prices the pilot's own error at its 80%
lower bound.

The study module, the docs page and `regenerate.py` all say that "the pilot of 800 draws sets the
count by the shared rule before the run". But `PILOT_REPLICATES` is read by nothing. There is no
pilot stream, no pilot driver and no design test that computes R. A runner given this declaration
would run 3,200, against the guide's "computed in the design test" and plan 5.4's own sizing
sentence. If that run comes back short, it must be repeated.

Fix: run the pilot on its own named stream, commit it, and set `PRIMARY_REPLICATES` from
`primary_replicates(MARGINS, covered, 800, implementations=1)`, about 6,000 to 7,200. Add a design
test that recomputes R from the committed pilot, as the registered study does, and restate the
budget. At 6.5 s per fit, 7,200 primaries is about 13 CPU-h, about 22 in all, or 33 with the 1.5
margin. That is still a cloud run, but above the 15 to 22 stated. Calibration at 3,200 already
meets its floor (0.9975) and needs no change.

**D2 (should-fix; changes the declaration text). The declared red-cell readings are looser than
`guide/studies.md`.** In `regenerate.py`, a calibration cell "red on its SE ratio while its
coverage is green" reads as finite-sample. A primary risk row at the median with "its SE ratio's
99% interval below 1" reads as the early-time finding. The guide calls a red finite-sample only
when the SE ratio's 99% interval **contains 1**, its coverage is consistent with 0.95 and the
diagnosis finds no defect. Any other red is a defect suspect. As written, an SE ratio interval of
(0.88, 0.92) with coverage inside the band could be routed to `reporting`. Fix: state the guide's
three conditions in both bullets. An SE ratio wholly below 1 is a variance defect suspect unless
Eric extends his early-time decision to the median, which needs his call before the run.

**D3 (should-fix, before the label lifts; not before the run). The study measures $\tau = t_K$
only, and m3 belongs in PR C.** $\tau = 2.32$ is the last target time, so the grid extension past
$t_K$ (fast-tier evidence only, the brute-force test) is never exercised in repeated sampling.
Plan m3 limits the RMTL/RMST support to event shares at $\tau$ from the measured 0.75 to 0.85.
That rule has to ship in PR C, in the registration commit that lifts the label, because PR C is
where the label first lifts. It does not have to land before the run: the study reads estimates
whatever their label. When it ships, also keep a restricted fit with $\tau >$ the last target
time experimental, or add a cell for it, and list "$\tau$ at the last target time" in the docs
page's limitations.

**D4 (nit).** Plan 5.4 says "no row takes the calibration rule". The declaration adds a
calibration cell on the RMST difference with the shrunk-SE and noise controls. It is the natural
host for the plan's shrunk-SE control, and it costs 3,200 fits. Record it in the plan (and name the
noise control there), so the plan and the declaration agree.

**D5 (nit).** `result_rows` labels every level's `inference_scale` "identity" although its
interval is range-logit. The evidence code reads that column only for the scale of bias and SE,
where identity is right, matching the registered study's convention. A one-line comment would stop
a reader taking it as the interval's scale.

**Budget.** The measured 6.5 s per fit (6.4 to 6.7 s, from `regenerate.py`) is plausible: the
registered fit without the horizon takes 5.8 to 5.9 s. The 15 to 22 CPU-h holds only at 3,200
primaries. After D1 it is about 22 to 33 CPU-h. Cloud.

## Verdict

**fix then run**: D1, sizing the primaries by the shared rule from a committed pilot, with a design
test and a restated budget, and D2, aligning the red-cell readings with the guide, before the run.
D3 lands in PR C's registration commit. D4 and D5 are optional.

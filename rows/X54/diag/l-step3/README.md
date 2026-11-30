# X54 (l) step-3 probes and review-5 minors (2026-11-30, cleverly-tmle main `4c88b248f`)

`probe_step3.py` (output `probe_step3.txt`) fits every composition plan 1.1 marks "probe in step 3"
at 8 clusters of 40 rows, on a continuous treatment (point) or two continuous nodes (`LTMLE`).

- **Point `Shift` and `ModifiedPolicy` (pieces form)**, in-sample and cross-fitted, classifier and
  density routes: computed, every estimate `unmeasured_estimand_plugin`, floor 40. Two notes for S-l1:
  - the package `GLM(family="binomial")` classifier is refused on this law (singular information
    matrix); a `LogisticRegression(C=1e6)` classifier computes. The S-l1 dose-law pilot must show the
    declared GLM classifier fits there, or the declaration names the classifier that does;
  - the floor reason of a plain `Shift(0.5)` reads "no study" on the classifier route and "outside
    the measured magnitudes" on the density route. S-l1's shift kinds should read one reason; check
    `point_estimand_kind` for the route branch when the shift entries land.
- A `ModifiedPolicy` with `apply=` on a continuous dose is refused (`CapabilityError`, pieces
  required). That is the package's declared contract, not a floor-family refusal.
- **`LTMLE` node `Shift`, `ModifiedPolicy`, the natural course `Shift(0.0)` as reference**, in-sample
  and 4-fold, both routes: computed, every estimate `unmeasured_estimand_plugin`, floor 40.
- **`msm=` over node policies**, in-sample and 4-fold: computed, unmeasured, floor 40.
- **Learned-rule harness and `rule_law_value`**: not probed here. They are S-l1 code (plan 3.2), and
  their pins are test 10; the S-l1 PR carries them.

No composition 1.1 lists as computed is refused, so 1.1's refused list is unchanged.

## Review 5 minors

- **m2** (point follow share with the outcome's observation indicator): in the code on main.
  `estimators/_estimand_kinds.py:_regime_shares` passes `counted=data.observed & valid` to
  `follow_share`. The test-1 witness review 5 asks for (a missing-outcome point fit whose unobserved
  rows all follow the rule, with the mutation that ignores the indicator) is not in
  `tests/unit/test_estimand_floors.py` yet; S-l1's PR adds it.
- **m1** (learned-rule truth from the refit coefficients, Monte Carlo fallback, saturated-fit
  witness) and **m3** (the `LTMLE` narrow-claim fallback): both land in code that does not exist yet
  (the S-l1 harness; the S-l2 design test). Not folded; S-l1's PR carries m1, S-l2's carries m3.

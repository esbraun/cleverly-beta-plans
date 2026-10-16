# X26 pre-queue re-review after the no-variance-correction pilot

**Verdict: GO WITH CHANGES.** D1 and D2 are required before the declaration commit. D3 is recommended. D4 is optional.

Reviewed: cleverly-tmle `claude/project-thread-c3ei6p` at f352be8e. I read the study module, `_properties.py`, the design test, the page, the fixture README, `omitted_variable.py` / `_mechanism_stack.py` refusal paths, `validation/_failures.py`, `replication._fit` and `property_failures.se_ratio_sets`. I also read the pilot `_x26/pilot/no_vc_fresh` (own.csv, summary.csv, analysis.txt, pilot.py). Checks run: the design test, `test_x26_crossfit_bias_reading.py` and `test_study_provenance.py` (125 pass, 1 fail, see Q1). I also timed a 6-draw probe on a throwaway stream (`x26_timing_probe`).

## Required and recommended changes

| id | change |
| --- | --- |
| D1 | **Declare a conservative-red reading before the run (Q2).** Rule 4 says a red positive cell is finite-sample only when its 99% SE-ratio interval contains 1 and its coverage is consistent with 0.95. Every other red is a defect suspect that "never ends as an owner row unfixed". At R = 10,000, a cell reads red on the upper side only if its point ratio is above about 1.051. That cell's interval is about [1.033, 1.07+], so it excludes 1. Its coverage is about 0.96 ± 0.0056, so it is not consistent with 0.95. **Every conservative red is a defect suspect under the current text.** That conflicts with Eric's acceptance. Add rule 8 (text below), amend rule 4 to say "except a red cell that rule 7 or rule 8 reads", and add the owner id to `CONFIGURATION["red_cell_owners"]`, the page's rule table and the owner loop of `test_the_red_cell_policy_declares_no_red_before_the_run`. The roadmap "Red-cell owners" table still lists none of the X26 ids. Add all three before the docs PR, not before the run. This is a reading rule, so declaring it from the pilot is allowed. It changes no law, learner, margin, R or cell. |
| D2 | **Make the page honest about both pilots (Q3).** See Q3 for the five specific edits. |
| D3 | **Read every package refusal key.** `parameter_rows` raises `DataError` for *any* `elements.limit_refusal`. That is correct: each package refusal is recorded per parameter. But `refusal_key` maps every key outside the three to `other`, and the page says `other` means "a failed fit". The stack has 15 more keys, such as `score_not_zero`, `singular`, `missing_arm` and `known_truncated`. A non-converged C = inf multinomial fit would publish as "a failed fit". The fix: have `refusal_key` return the text after `refused: ` when the message has that form. Then write one reading row per observed key, plus `all`. Alternatively, declare the reading's `other` as "a failed fit or another package key, named in failures.csv". The pilot saw none in 24,000 parameter fits, so this does not threaten the run. Change the docstring "for these three and for no other reason" either way. |
| D4 | Optional. (a) Put the commit the pilot ran at into the page, because the pilot directory does not record it (all files were copied at 15:24, after f352be8e at 15:14). (b) `study_mechanism_term` (the `binary_known` shrunken control) can raise `LinAlgError` from `np.linalg.solve`. The study's own code raises it, but `recordable` records it as a package failure (`other`). Wrapping it as `RuntimeError` makes it stop the run. The chance is negligible at n = 1000. |

**Proposed rule 8 (append to `RED_CELL_POLICY`; owner `X26-plugin-conservative`, or reuse `X26-plugin-finite-sample` if Eric prefers fewer ids):**

> "a red positive cell that clears both bands from below reads 'conservative' with owner X26-plugin-conservative: its 99% SE-ratio interval's lower endpoint is at least 0.93, its 99% coverage interval's lower endpoint is at least 0.92, its SE ratio is at least 1 and its coverage is at least 0.95. Rule 2's diagnosis runs first, and a mismatch is a defect. With agreement, the n = 4000 rerun of rule 3 gives the reading 'conservative, contracting' or 'conservative, not contracting at n=4000'. The plain influence variance omits the second-order variance term that the owner dropped on 2026-10-16, so the study expects this reading for cross-fitted cells. It is not a defect suspect under rule 4"

The cell can only be red on the upper side, either SE ratio above 1.07 or coverage above 0.98. The conditions cover both cases and leave every anticonservative red under rule 4.

## Q1. Defects that would waste the run

- **No run-wasting defect found.** C7 holds. `parameter_rows` reads `elements.limit_refusal` before it builds the bound. The bound's `ci_lower` and `ci_upper` refuse only on `limit_refusal`, `max_bias == 0` or a non-inferential estimate status. The study already caught the first. The other two cannot occur on these fits. Each package refusal path (`plugin_mechanism_term` → `MechanismRefusal`, `stacked.refusal`, `correction_refusal`) lands in `limit_refusal`. From there it becomes one `DataError` keyed to (scenario, parameter, replicate). Both phases book it to that parameter alone: the primary phase by its scenario name, and the property phase through `_cells_of` and `cell_parameter`. `CapabilityError` is in `FATAL`, so it stops the run, and the C7 unit test pins that. Study `RuntimeError`s (rebuild mismatch) are not recordable, so they also stop the run. The package's internal `RuntimeError` guard (`_mechanism_stack.py:745`) stops it too.
- Seeds: primary (`replicate_seed` + `SEED_OWNERS`), property (`property_sample`), pilot (`x26_pilot2_sample`) and the design test's own streams are distinct labels, and design check (i) pins it. Each key refits deterministically (`random_state=0`), so the pilot's single-fit-per-draw numbers transfer exactly.
- nu2 artifacts: `extra_artifacts`, `nu2_reading` and `account_failures` are consistent. `refused` equals the lost primary keys. Nothing gates them.
- Worst-case accounting is now benign. The largest loss is about 40 per 10,000 (multinomial cross-fit, 0.3–0.4%). S4/S5 move the SE ratio about +0.003 (SE at max) or −3 to −4% (SE at min, estimates split). Coverage moves ±0.004. Rule 7 reads any green cell turned red this way. Bound exceedance at a true rate of 0.4% is about 1e-14 (Poisson(40) > 100).
- Expected state, not a defect: `test_study_provenance.py::test_the_manifest_names_every_study_specific_module[omitted-variable-bound-plugin-se]` fails, because the study is registered and `manifest.json` does not exist yet. The fast suite is red on this branch until the run writes artifacts. Hand off only after the run.

## Q2. Predicted outcome at R = 10,000

The pilot SE-ratio SD is 0.023 per cell at R = 1,000. The 99% half-width at R = 10,000 is 0.019, so a positive passes at about 0.949–1.051 on the SE ratio and 0.926–0.974 on coverage. Pooling all cells exchangeably gives about 1 expected red. Pooling by scenario gives about 6. The truth is probably between: **expect 3 to 6 reds, almost all conservative**. The scenario means are ridge cross-fit 1.049, multinomial cross-fit 1.036, unbalanced 1.036, binary_known 1.028, binary_logistic 1.015, binary cross-fit 1.013, multinomial 0.991 and ridge 0.978.

| cells at risk | pilot SE ratio (coverage) | P(red), scenario-pooled | side |
| --- | --- | --- | --- |
| ridge cross-fit, all 6 | 1.037–1.063 (0.954–0.965) | 0.34–0.60 each | conservative |
| multinomial cross-fit ATE upper / ATT upper | 1.063 / 1.047 (0.964 / 0.967) | 0.33–0.46 / 0.23–0.30 | conservative |
| unbalanced ATC lower / upper | 1.054 / 1.045 (0.970 / 0.962) | 0.28–0.38 / 0.23–0.29 | conservative. The lower cell also has about 0.2 chance of coverage above 0.974 |
| binary_logistic lower bounds (ATE, ATT, ATC) | 1.041–1.048 | about 0.2 each | conservative |
| ridge in-sample upper bounds | 0.965–0.973 | under 0.05 (scenario mean 0.978) | anticonservative, so rule 4 reads it as a defect suspect |

- The caller's "five cross-fit-ish cells at 1.051–1.063" includes `binary_unbalanced_atc_lower` (1.054), which is **in-sample**. The cross-fit story does not explain it, so rule 8's last sentence must not claim that it does. The proposed text says "expects ... for cross-fitted cells" and does not restrict the rule to them.
- Controls: inflated ≥ 1.135 and shrunken ≤ 0.885. At R = 10,000 the edges sit near 1.115 and 0.90. A flat prior gives about 0.35 expected "control underpowered" cells in total. The highest risks are `binary_known_atc_lower` shrunken at 0.885 (about 0.09) and the four inflated controls near 1.135–1.14 (about 0.03–0.04 each). Rule 5 covers them.
- Rule 3's n = 4000 reruns: about 1 CPU-h per red parameter at 5,000 replicates (ridge cross-fit at n = 4000, extrapolated). Budget 3 to 5 CPU-h for the diagnostics.

## Q3. Is the page honest about both pilots?

No. The required edits:

1. The Pilot section says "The pilot has not run" and "declares no red cell ... before that pilot reads the design". Both are now false. Replace them with: the pilot ran with 1,000 draws per scenario on `x26_pilot2_sample` and is not committed. Give its commit, 22 refusals (all `truncation_active`, at most 0.4% per parameter), positive SE ratios 0.965–1.063, coverage 0.933–0.970, controls ≥ 1.135 and ≤ 0.885. State that the pilot changed only the reading rules (rule 8) and retuned nothing.
2. Old pilot: the page says "The owner reports that the influence variance gave SE ratios of 0.97 to 1.08". That was a same-draw recomputation without the correction on `x26_pilot_sample`, not an owner report. Attribute it that way. Its cross-fit positives read 1.067–1.078.
3. Truncation section: "At those bounds the probe refused no draw in 300 fits". The pilot refused 0.1–0.4% on the three wide-bound scenarios, and the design test predicted none. Keep the probe sentence and add the pilot rate. The Failure-accounting sentence about "at a rate of 0.05 percent" applies to the balanced law only. Add the multinomial cross-fit rate of 0.4%.
4. Limitations, run cost: "68 CPU hours ... 0.1 s in sample and 1 s cross-fitted" is from the variance-correction design. Replace it with the Q4 figure.
5. "Red-cell policy" table: add rule 8 and the rule 4 exception (D1).

The fixture README is accurate.

## Q4. CPU-h of the declared run

The pilot took 530 s wall on 4 workers, which is 2,120 core-s per 1,000 draws of the 8 scenarios. My probe matches it: the sum of one fit plus three bounds is 2.08 s per draw set. Multinomial cross-fit costs 0.90 s, binary cross-fit 0.42 s, ridge cross-fit 0.39 s, and each other scenario under 0.11 s. The study refits once per parameter key. That adds 2 × 0.196 s of fits per draw set, for about 2.5 s. **Per phase: 10,000 × 2.5 s ≈ 7.0 CPU-h. Both phases: about 14 CPU-h, or 15–17 CPU-h with driver overhead.** That is about 4 h wall on 4 cores. Multinomial cross-fit is about 40% of it. Add 3 to 5 CPU-h for the rule-3 reruns of the predicted reds. The page's 68 CPU-h was the cost with the correction.

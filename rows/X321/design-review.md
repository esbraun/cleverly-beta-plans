# Design review of ovb-limit-default-level at b96d14b5

**Verdict: queue after fixes.** There is no blocker, two should-fix findings and four nits. No law, gate, size or seed needs to change. Both should-fix items are small edits, but they must be committed before the run.

## Pass probabilities

These numbers come from my own simulation (`sim.py`, `prim.py`), not from the design test. It resamples whole draws within a study cell, so ends, strengths and levels that share draws stay dependent. Each cell's coverage is drawn from its posterior, and 20,000 draws are then simulated, 20,000 times. "Lowest pass" is the smallest probability over the gated ends, strengths and the four families. "Control power" is the smaller of the two control families. "Events" is the smallest count of events or non-events in an arm (at a level for O2 and S5; O5 reads its four dose atoms), over 40 fresh samples; S4 has a bounded outcome, so its number is the smallest arm size in a stratum.

| cell | lowest pass | where | control power | all gates of the cell | events, mean (min) |
| --- | ---: | --- | ---: | ---: | ---: |
| O1 | .998 | ey1 upper, measured, .975 | 1.000 | .998 | 291 (261) |
| O2 | 1.000 | | 1.000 | 1.000 | 184 (160) |
| O3 | 1.000 | | 1.000 | 1.000 | 352 (320) |
| O4 | 1.000 | a_w2 lower, default, .975 (.9996) | 1.000 | 1.000 | 352 (320) |
| O5 | 1.000 | | 1.000 | 1.000 | 99 (82) |
| S1 | 1.000 | | 1.000 | 1.000 | 426 (379) |
| S2 | .999 | value upper, measured, .975 | 1.000 | .999 | 426 (379) |
| S3 | 1.000 | | 1.000 | 1.000 | 426 (379) |
| S4 | 1.000 | | 1.000 | 1.000 | 164 rows (133) |
| S5 | .999 | z0 upper, measured, .975 | 1.000 | .999 | 120 (96) |
| S6 | 1.000 | | 1.000 | 1.000 | 426 (379) |
| S7 | .988 | optimal upper, measured, .975 | 1.000 | .985 | 426 (379) |

**All gated cells pass together with probability .981** (.978 if the gates are treated as independent). The primary phase, the refusal gate and the in-scope gate each contribute 1.000. The target of .90 is met.

**Without pooling:**

| source | joint probability |
| --- | ---: |
| each cell's larger single source (raw pilot for S5 and S7, carried stored draws for the rest) | .981 |
| carried stored draws only | .665 (S7 .710, S5 .945) |
| raw pilot only | about 0, because 400 draws cannot size a cell |

The target therefore rests on the extended pilot of S5 and S7, not on the pooling itself.

**Pooling and the line are sound.**
- The pilot's coverage and the carried coverage agree: the root mean square z over all reads is 1.08, the largest is 3.3, and S7 upper is 0.6 to 1.3.
- In the pilot, the line of the multiple reproduces the share actually covered to within .0025 (one draw in 400), and to within .0003 in S5 and S7. A normal limit is off by up to .015.

**False passes.** The .95 gate accepts an observed coverage from .92495 to .97735.

| gate | true coverage | probability of passing |
| --- | ---: | ---: |
| .95 | .91 | 2e-14 |
| .95 | .92 | .005 |
| .95 | .925 | .52 |
| .95 | .93 | .997 |
| .95 | .945 | 1.000, by design of the band |
| .975 | .95 | 2e-9 |
| .975 | .955 | .005 |

## Findings

### Should-fix 1: the declaration does not say that S7 and S5 upper limits are expected to fall short of .95

- **Evidence.** S7 `optimal` upper covers .9346 (measured strength) and .9369 (default) in 8,000 pilot draws. The first is 5.5 standard errors below .95. The pooled value is .933. S5 `z0` upper is about .938 at the measured strength. Both should pass, because the band starts at .92. A green result therefore supports "covers within the registered band", not "covers at .95".
- **Rule.** `guide/studies.md`, "Sizing", asks for a diagnosis and stated probabilities when a pilot predicts a real shortfall. `RED_CELL_READINGS` (`ovb_limit_default_level.py:187`) speaks only of red cells.
- **Diagnosis for S7, which I accept.** No defect is visible. At the measured strength the SE ratio of .985 lowers coverage from .950 to .947. The bias of -.075 SD lowers it to .939. The logit limit, 1.59 rather than 1.645 standard errors out where it misses, lowers it to .932. The bias is consistent with the regret of the estimated rule: the upper end targets the value of the true optimal rule, and the lower end, which targets the learned rule's value, has a bias of only -.013 SD.
- **Smallest fix.** Add a declared reading for a green cell whose 99% interval lies wholly below .95: it passes, and the evidence page and the rule's sentence give its measured coverage. Name S7 `optimal` upper and S5 `z0` upper as the expected cases, with this diagnosis and the joint probability with them (.981) and without S5 and S7 (.996).
- **Changes the declaration:** yes, its text only. No gate moves.

### Should-fix 2: the rows do not record the inference status that the plan promises

- **Evidence.** Plan section 5, "In scope", says that every draw records its estimate's inference status. `ROW_COLUMNS` (`ovb_limit_default_level_properties.py:103`) has none. Every out-of-scope pilot draw reads only `configuration` (O3 4.0%, S1 3.8%, S7 2.2%), so neither a plug-in status nor an event count below the floor can be told apart afterwards. This difference is not among the four listed.
- **Consequence.** No verdict changes. A cell that failed its in-scope share could not be diagnosed from the artifact, and the column cannot be added later without refitting.
- **Smallest fix.** Store `result[name].inference` on `Reading` and write it as one text column. Otherwise, amend the plan and say why it is not needed.
- **Changes the declaration:** yes, one more column. No gate moves.

### Nits

1. **Primary red reading.** The reading of a red primary row (`ovb_limit_default_level.py`, `"primary phase"`) withholds .95 only, but that phase reads .975 limits. Say what happens to .975 as well. This changes the declared text. The chance of the case is about zero.
2. **Controls share draws with the positive cells.** `guide/studies.md`, "Design rules", asks for distinct seeds. The controls are other levels of the same limits, their power does not depend on it, and the inflated-SE control of the learned-rule study is derived from its positive's fit in the same way. One sentence in the properties docstring would declare the exception. This changes text only.
3. **Library versions of the two runners.** The merge refuses shards whose numpy, pandas, scipy, scikit-learn or Python versions differ, because they are in the resume key. Compare `run_key` in the two `shard.json` files before the long part starts. The merge must also run at the shards' commit. This does not change the declaration.
4. **Moving the checkpoints.** The shards write 284,000 small files (120,000 and 164,000), about 4 KB each on disk. Pack each shard into one archive before moving it. This does not change the declaration.

## What was checked and holds

1. **Laws and targets.** I recomputed targets from the laws' formulas with separate code.
   - O1 `ate`, both ends and strengths, and O5 `plus1` lower agree to 1e-15.
   - S7 upper agrees to 2e-9 at the default strength.
   - S1 and S5 `z0`, both ends at the default strength, use fold rules that I refitted. They agree to 1e-6 and 2e-7, which is grid error.
2. **Controls.** The .85 control needs an observed coverage of at most .91495, and its largest expected value is .8745. The .995 control needs at least .98255, and its smallest expected value is .9902. Each has power 1.000.
3. **Checks that can fail.** The in-scope check reads the package's own causes, and O2 `cde_z1` is out of scope on all 400 pilot draws. The level check stops the harness when the package reports another level. The paired check fails when both columns hold one level; its smallest expected gain is .0189.
4. **Seeds.** No sample repeats within any law across the pilot, property and primary streams, and none repeats a draw of the two earlier studies. Stream keys are named and hashed, and both roots are nonzero and used by no other file.
5. **Declaration.** The gates, bands, sizes, `gated` policy and red readings are in the code and agree with plan section 5, apart from the findings above. The 13 `ovb_limit` rules each have at least one gated cell. A green study supports .95 for a rule at the two measured strengths, .0305 and .274. Strengths between them rest on the pointwise theory. O2 `cde_z1` supports nothing.
6. **The run.**
   - The summary of 1.84 million rows takes 2.6 s and peaks at 1.9 GB; the rule differential takes 0.9 s and finds no disagreement.
   - Holding all 240,000 property results at the merge takes 1.9 GB before the frame is built.
   - The 40-draw smoke scales to about 4.3 hours for shard 1 and 5.2 hours for shard 2 on four cores.
   - A fit that I made raise was recorded, counted in all 24 summary rows of its cell and accounted for. A refused limit writes withheld rows. A harness mismatch stops the run rather than counting as a failed fit.
   - By reading, a red primary still leaves the property artifacts: the driver writes both phases and the manifest before it raises, and the run copies them first.
7. The design test passes (31 tests, 100 s).

## Not checked

I did not run a declared shard or a full-size merge. I did not recompute targets for O2, O3, O4, S2, S3, S4 or S6 independently.

## Remediation (cleverly-tmle `3c19a0c6`)

- Should-fix 1: `EXPECTED_SHORT` and `GREEN_CELL_READING` in the study module declare the two cells, their diagnosis and how a pass
  wholly below .95 is reported.
- Should-fix 2: every row has a `status` column with the inference status of its estimate.
- Nit 1: the red reading of the primary phase now covers .975. Nit 2: the properties docstring declares the shared draws of the controls.
- Nits 3 and 4: the [runner brief](study/brief.md) fixes the library versions and packs the checkpoints.

A short repeat review of the fixes and the brief found no blocker. Its two should-fix findings were in the brief: `uv sync` gave other library
versions than the brief expected, and the last checkpoint push could miss the final `shard.json`. Both are fixed, and the
declared text now also covers a .975 cell that passes below nominal. No gate, size or seed moved.

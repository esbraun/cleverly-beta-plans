# X231 design review 2: `snmm-near-floor`

**Verdict: queue as is.** 0 blockers, 0 should-fix, 4 nits. Reviewed at cleverly-tmle `644fdf4a`
(diff `10e978b8..644fdf4a`). All probes drew from `SMOKE_SEED`: 60 kept fits in each of the 24 band cells,
and 3 in every cell through `generate_property_artifacts(budget=3)`. The 31 design tests pass.

## Earlier findings

| finding | state | evidence |
| --- | --- | --- |
| S1 band sizing | **resolved** | `BALANCED_KEPT = 40_000` reaches both GLM cells and no spline cell. The design test multiplies the coverage and SE-ratio passes of all 22 gated targets: 0.99998 (the misses sum to 2.4e-5, so shared draws do not matter). `balanced` at n = 2,000 passes with 0.907 at 10,000 fits by the test's spread of 0.8 (0.966 by its own spread), and above 0.9999 at 40,000. It must read 0.940 or more; 0.961 is projected |
| S1 docstring numbers | **resolved** | 3,840 smoke fits, widening 1.03 against 1.08, ratios 0.975 and 0.961 and the joint 0.98 agree with `joint.txt` and the pickles. The 0.98 is the product of the 12 band predictives, `balanced` at 40,000 and the rest at 10,000 (0.980) |
| S2 pairing | **resolved** | 720 of 720 paired replicates kept the same attempt with the same information; the estimates correlate at 0.81 to 0.996. `fit_attempts` is written, so a later pair in which one arm refused can be found |
| S2 learner error | **resolved** | see "Treatment error" below |
| N1 truth of the first blip | **resolved** in substance | see nit 2 |
| N2 Monte Carlo errors | **resolved** | every share has its `se_`, with the right denominator: draws for `outside`, kept fits for `warned`, fitted attempts for the rest |
| N3 levels in the bands | **resolved** | plan section 5 says a band reports its target alone |
| N4 checkpoint files | open, for the runner brief | the property phase now has 438,800 kept fits, one checkpoint each |

## Checks of the touched code

- **`treatment_law`: no finding.** All six formulas match the draw functions (`snmm_cell_floor.py:499-551`).
  In `three_level` the logits are c, L2/2 and 0 for levels 0, 1 and 2, and the columns kept are levels 1 and 2.
  `balanced` uses the fixed -0.7 and not its `c`, which counts rows.
- **Treatment error: no finding.** `class_probabilities[-1]` is the last node (A2), with one column per
  non-reference level and level 0 the reference (`structural.py:1138-1142`). I recomputed the error from
  separately written formulas on one kept draw of each of the 12 bands and both arms: equal in every one.
  The complement probability, as a control, reads 0.35 to 0.77 against 0.016 to 0.060. The mean fitted share is
  within 0.002 of the observed share at every level.
- **Size of the learner error.** Over all rows the GLM reads 0.019 to 0.059 and the spline 0.032 to 0.094; the
  spline is larger in all 12 bands. In `three_level` the thin cell is every row, so `thin_rmse` equals `treatment_rmse`.
- **Seeds: no finding.** 19 GLM codes are distinct, each spline band has its GLM partner's code, and the root
  separates a smoke from the run.
- **Attempts: no finding.** The probe's band replicates needed at most 8 attempts of 400, and no in-band fit was refused in either arm.
- **Gate logic: no finding.** The control gate needs its interval outside the band, wholly below 0.95 and
  under the shipped coverage, so neither over-coverage nor a small sample passes it. The refusals gate
  counts unclassified attempts. NaN side columns occur only where they are declared and reach no gate.
- **Publication: no finding.** A large row file is compacted and then split into parts by the driver.
- **Anything that forces a repeat run: none found.** The side columns are written per fit, and every gate is
  computed from the rows alone.

## New findings

All are nits. None changes a cell, size, seed, law or gate. Nits 1 to 3 edit the declaration's text only;
nit 4 edits the design test.

1. **Wrong mean in a comment** (`snmm_near_floor.py:125`). It says K has mean 0.5 at n = 2,000. K counts rows with
   A1 = 1 at the rare level, so its mean is 2,000 x 0.000514 = 1.03. The code and `in_class` (0.00068) are right.
   *Fix:* "1.03".
2. **The `r04b` contrast is left out of the truth note** (docstring, "Truths"). The conditioning also moves the
   regimen contrast by -0.003, about 4% of its SD (review 1, N1). It has no coverage gate, but the primary phase
   reads its bias, where the shift is about 1.8 Monte Carlo errors at 2,000 fits against a margin of 11.
   *Fix:* name the contrast beside the first blip.
3. **What the 0.98 averages over** (docstring, "Size"). It averages the bands' SE ratios only. If the pilots'
   coverage errors are averaged in too, the product is about 0.90, and nearly all the extra loss is `dense`, whose
   pilot has 4,000 fits. This is the pilot's imprecision: at its pilot values, and at nominal values, `dense`
   passes with probability above 0.999, so its size stands. *Fix:* write "once the error of the bands'
   projected SE ratios is averaged in". The `PROJECTED` comment should also say that `dense` `second` takes nominal
   values, because the pilot did not tabulate it.
4. **The design test's joint leaves out the control and primary gates.** `guide/studies.md`, "Sizing", asks for all
   gated cells. The omission cannot change the answer: the controls miss with probability about 1e-8 each at a
   coverage of 0.937, and a primary misses its 0.90 coverage floor with about 2e-5 at 0.94, so all 16 together miss
   with under 4e-4. *Fix (optional):* multiply them in.

## Not checked

The whole driver at the declared size, and the accounting with a recorded property failure (as in review 1).
The projected ratio of 0.961 was not measured again: the direct five-fold estimate stays 0.970, 99% interval
[0.929, 1.019], on 1,620 fits, which agrees with it.

Scripts: `/tmp/x231-review2/pfun.py` and `prun.py` (paired bands), `e2e.py` (joint pass and the budget run).

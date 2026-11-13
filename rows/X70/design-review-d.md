# Design review: `hazard-msm` (X70 part (d))

Reviewed 2026-11-13 against the uncommitted working tree of cleverly-tmle (branch
`claude/project-thread-tkiwcw`), plan X70 rev 2.4, `guide/studies.md`,
`docs/development/method-benchmarking.md` and `testing-strategy.md`. The design test passes
(36 passed, 2 skipped for the missing calibration pilot, 14 s on 4 workers). No declared run or
full suite was run.

## Answers to the brief

**1. Truths and bounds.** Independent and correct. `exact_beta` (`hazard_msm_law.py:480-512`) is
its own Newton solve on the law's cell risks. The design test checks it against `scipy.root`
(`test_hazard_msm_study_design.py:90-108`) and against an exact-sample fit at 1e-8 (`:276-285`).
`efficiency_sd` (`law.py:527-580`) enumerates $M^{-1}\sum_c\varphi[D^{(1)}_c+\Psi_c-m]$, including
the $\Psi-m$ term that the empirical-$W$ projection needs. The design test checks it against an
independently written hazard form at every support point (`test:177-230`), against the
between-plus-within split (`:232-250`), and against a fit at n = 40,000 (`:264-269`). I
spot-checked the mechanism (0.154 to 0.76 at $W_1=0$, 0.45 at $W_1=1$; overlap 0.055 to 0.875,
0.206) and the dropout coding in `cell_curve` (`law.py:349-361`). The coding matches the
converter, because the exact-sample fit recovers the truth.

**2. Controls.** Each control fails for the reason it targets, and none is degenerate except the
root-n rung (finding 6). Shrunken SE: a factor of 0.70 (`properties.py:128`) puts the ratio at
0.70, which leaves [0.93, 1.07] with probability above 0.999 (`test:401-409`). Noise: one bound
unit of noise gives an efficiency ratio of about 1.41 against the band's upper edge of 1.10
(`test:410-414`). Both-wrong: the exact gap is -2.10 efficiency SEs, checked at 1.0 and 1.5 times
the spread (`test:287-299`). Wrong learner: the plug-in bias is +5.90 SE (`test:311-318`). The
committed pilot reproduces 5.89, with a plug-in SD of 0.60 times the bound and a targeted bias
of 0.005 SD, so the untargeted arm misses for certain. The pointwise joint control is not
degenerate: from the exact IC correlation I compute a joint pointwise coverage of 0.84 against a
pass requirement of upper bound < 0.95. Power is about 1, which makes the power cell trivial but
legitimate.

**3. Two-law split.** It is described honestly as a split, but the acceptance it claims is met
only nominally (finding 2).

**4. Sizes and seeds.** Calibration at 4,000 is computed by the arm-pooled rule over 13 arms at a
pilot ratio of one (`test:416-428`). Primary 1,600 is unverified until the pilot lands (finding
4). The DR, necessity, ladder and power counts are shown sufficient for their controls only
(finding 5). Seed streams are distinct across primaries, property streams, pilots and every other
registered record (`test:598-622`). Each DR configuration, the necessity pair, each ladder rung,
power and overlap has its own stream. The derived calibration controls and the pointwise joint
control reuse the calibration draws by the shared-harness design.

**5. Red-cell reading.** It is declared before any run (`regenerate.py:9-41`), and code reads
every gate (`properties.py:803-816`; pilot floor `test:554-556`). The calibration reading departs
from the guide (finding 1).

**6. Runner path.** Mechanical once the constants are set. The declared run checkpoints per
replicate (`replication.py:12-14`). The pilot does not (finding 11). Timings from 2 fits per fit
set on one core: calibration 0.67, 0.33 and 0.67 s; DR 0.36, 0.22, 0.99 and 1.59 s; necessity
1.47 s; ladder 0.30, 0.39 and 1.13 s; power 0.46 s; difference 0.72 s.

| phase | core-hours |
| --- | --- |
| calibration pilot, 3 × 8,000 fits | 3.7 |
| property families | 4.1 |
| primary, 2 × 1,600 fits | about 0.5 |
| total | about 8.5 |

On 4 cores that is roughly 2.5 to 3 hours of wall time, well inside the plan's 15 core-hours.

**7. Things that can fail or pass for the wrong reason.** See findings 2, 4 and 7.

## Findings

### 1. Major: the calibration red-cell reading is looser than the guide and plan §5

`regenerate.py:26-29` reads a calibration cell that is red on its SE ratio as finite-sample when
"coverage is green and its efficiency ratios sit inside the band". The guide and plan §5 require
more: the 99% interval of the SE ratio must contain 1, coverage must be consistent with 0.95, and
the diagnosis must find no defect. Both efficiency ratios in [0.90, 1.10] admit an SE ratio
anywhere from about 0.82 to 1.22, so under this text a cell reading SE ratio [0.88, 0.92] could
go to `reporting`.

**Fix:** state the guide's three conditions verbatim. Any other red calibration row is a defect
suspect that blocks the PR.

### 2. Major: "fits differ" is met in name only, and the text claims more

The committed overlap pilot gives paired ratios of 0.028, 0.077, 0.035 and 0.054, and 0 of 200
curves decrease. Two fits whose paired difference has an SD of 5 to 8% of an efficiency SE share
over 99% of their variance. That gap sits below anything a gated cell resolves (bias margin
0.25 SD, SE band ±7%), and the overlap rows carry no verdict. The gated evidence would therefore
pass unchanged if the hazard path silently returned the iterated-mean answer, which is what the
roadmap clause guards against. Two further points weaken the floor:

- The 0.05 floor is read on the largest of four ratios (`properties.py:133-135`, `test:554-556`).
  That reading was chosen in rev 2.3 after the declared law failed it.
- `hazard-msm.md:49-51` and `canonical_hazard_msm.py:19-26` say the overlap law "meets that
  requirement".

**Fix:** add a configuration where the two fits differ at first order and both are consistent.
Fit the iterated-mean working model on the `mechanism_correct` draws (DR and necessity), with a
regression misspecified the same way (W1 only, `QuasiBinomialGLM` on a W1 column), and report the
paired ratio there. Both fits are consistent through the correct g and G, but their estimates
differ by O(1) SE, and that is where the hazard clever covariate does work. The cost is about 2.4k
iterated fits, under 0.5 core-hours.

Also read the 0.05 floor on `a_W1`, the gated coefficient, as well as the largest ratio. It
passes today at 0.054. Reword both texts to give the ratios and to say the efficient fits
separate by 3 to 8% of an SE. Then have the roadmap owner accept this reading in X70's
acceptance, or record it as a deviation.

### 3. Minor: two sizing tests contradict each other once the pilot lands

`test:416-428` asserts that R at a pilot ratio of one equals `CALIBRATION_REPLICATES`, and
`test:437-448` asserts that R from the pilot equals it. If the pilot moves R, the two tests cannot
both pass. Separately, `replicates_from_pilot` drops arms that fall outside the screen, and
`test:447` checks only `suspect`.

**Fix:** skip the ratio-one test when the calibration pilot rows exist. Also assert
`all(reading["screened"])`.

### 4. Minor: the primary count is a copied placeholder, and the declared run can go ahead without the pilot

`PRIMARY_REPLICATES = 1_600` (`canonical_hazard_msm.py:72`) equals the sibling
(`canonical_point_survival_hazard.py:89`), and its test skips while the pilot is missing
(`test:450-490`).

**Fix:** the brief sequences the work as follows: pilot by label, commit `pilot.csv.gz`, the row
thread sets R and the primary count, a declaration commit with no skipped design tests, then the
declared run. The runner never does all of this in one brief.

### 5. Minor: positive-arm pass probabilities are not computed

DR 1,200, necessity 1,200, ladder 800 and power 800 are checked only for control discrimination
and power. A positive `bias_equivalent` at R = 1,200 needs a true |bias| below about 0.17 SD,
and at R = 800 below about 0.15 SD.

**Fix:** compute these from the calibration pilot's standardized biases and the wrong-learner
pilot (targeted bias 0.005, SD 1.10 × bound), assert a pass probability of at least 0.90, and
size each count to the smallest multiple of 400 that reaches it.

### 6. Minor: the n = 1,000 "control" rung cannot fail

`clause-binding-reasons.csv` (new row) records that the rung carries no claim at R = 800, yet
`properties.py:30` and the evidence page call it the ladder's control.

**Fix:** describe it as a rate rung with no claim.

### 7. Minor: the cross-cause clever covariate is exercised only with correct hazards

The competing-risk clever covariate is exercised only where the point estimate is insensitive to
it. With correct hazards, a wrong cross-cause term moves only the IC, and the 0.90 to 1.10
efficiency band would let an error of a few percent through. The exact-law witness
`test_hazard_msm.py:241-248` covers the bias.

**Fix:** optionally, add a `competing` `mechanism_correct` cell on a death coefficient, or cite
the witness in the evidence page.

### 8. Minor: the both-wrong reading has no outcome

`regenerate.py:21-23` says a both-wrong control that does not clear the margin "is read against
its exact-law gap" but does not say what follows.

**Fix:** declare it an instrument failure that voids the family's verdict and blocks the PR.

### 9. Minor: the shortfall is attributed to the wrong coefficient, and the page omits the pilot values

The texts attribute the overlap SE shortfall to "the arm coefficient" (`hazard-msm.md:140-142`,
`properties.py:50-51`, `canonical:24-26`). The committed pilot reads 0.92 for the intercept and
1.00 for the arm, on 200 draws. Plan §5 also asks the declaration to state the pilot values, and
the page does not.

**Fix:** cite the measured ratios by coefficient, with the draw count.

### 10. Nit: the shrunken-SE factor differs from the plan

`SHRUNKEN_SE_FACTOR = 0.70` is the sibling's value; plan §5 says 0.8. Power is computed, so the
value is fine.

**Fix:** amend the plan text.

### 11. Nit: the pilot writes only at the end

The pilot writes `pilot.csv.gz` only when the whole run finishes (`pilot.py:175-181`), with no
checkpoints.

**Fix:** have the brief run one `--labels calibration_<fit>` per invocation (about 0.4 h wall
each on 4 cores) and commit after each.

## Verdict

**Fix then run.** Findings 1 and 2 must be fixed before the declaration commit. Findings 3 to 5
must be fixed before the declared run, and the calibration pilot can run now, on its own seeds.

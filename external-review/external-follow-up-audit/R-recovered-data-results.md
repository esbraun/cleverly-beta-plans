# R · Recovered learner, data and band checks

**The nine earlier defects did not recur in the comparisons below. Two
positive controls failed.** The clustered indexed pipeline crashed on
`reference="ctl"` (EFA-003). Passing the correct cluster codes restored
the single-family band, but the repeated helper narrowed it on duplicate
inputs (EFA-045). Both failures are additional examples of existing
findings. I recommend no new ID. Selecting by index did not restore a
working fit on the original clustered, string-labelled design.

## Receipts and scope

This covers slots through bands only, the first 11 recovered files at
plans deposit `bf36ad5847a350fc34f2d6d13aa6e9c30ec43a7c`.
The [worker record](runs/wave-odds-a.txt) pins execution to plans
`8b1c4b0689abb9cf54583c1a2bf90366612942a1` and cleverly-tmle
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Debian 12 x86-64, eight CPUs,
31 GiB reported, no swap, Python 3.13.18, cleverly 0.2.11, NumPy 2.5.4,
SciPy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1 and psutil 7.2.2. All six
thread limits one. This is a reading of fixed inputs and source, with no
new execution, timing comparison or empirical coverage claim.

The [odds brief](briefs/R-odds.md) includes the
[recovered list](briefs/R-recovered.md) under this combined worker command.

```bash
bash briefs/short.sh odds-a 8b1c4b0689abb9cf54583c1a2bf90366612942a1 odds-plus
```

The [dispatcher](probes/R/recovered.sh) retrieves one historical file per
case plus the X147 helper. The [driver](probes/R/recovered.py) verifies
their Git blob IDs before selecting source lines. Every printed blob and
range matches the [inventory](R-recovered.md) and driver. X146 inputs
come from plans `81584c74933`, X149 from `0a412a3dced`, and X147 from the
execution pin with the archived blobs. The earlier
[primary data](runs/evidence/primary-data.jsonl) used the same library pin
on [a separate worker](runs/wave-evidence.txt). Its [reconstructions](R-primary-results.md)
supply comparisons intentionally omitted from the recovered list.
Neither the X157 packet nor the remaining four recovered parts is assessed here.

All 11 status files and GNU time exits were zero. All 11 stderr files were
empty. The .jsonl suffix denotes historical text with caught exceptions,
including the two failed controls. The original reach, levels, atoms, shift
and fitted band setup suppress warnings. The extra band calls capture
warning classes and printed none. The slots, labels, nan, att and ids
checks printed no warnings. The three roles warnings are reported below.

| Receipt | Wall seconds / cap | GNU max RSS KiB | Historical case |
| --- | ---: | ---: | --- |
| [slots](runs/R-recovered/slots.jsonl) | 5.93 / 180 | 306192 | X146 p01, six paired-slot calls |
| [labels](runs/R-recovered/labels.jsonl) | 5.44 / 120 | 260464 | X146 p04, two targets and 0/1 control |
| [nan](runs/R-recovered/nan.jsonl) | 9.51 / 120 | 260340 | X146 p07, two corrupted designs and two screen controls |
| [reach](runs/R-recovered/reach.jsonl) | 6.10 / 180 | 302028 | X146 p09, three treatment codings |
| [levels](runs/R-recovered/levels.jsonl) | 7.04 / 180 | 300204 | X146 p12, direct class lookup only |
| [atoms](runs/R-recovered/atoms.jsonl) | 5.50 / 240 | 288840 | X146 p13, two atom fits, mixed dose and two class pairs |
| [shift](runs/R-recovered/shift.jsonl) | 66.15 / 540 | 306392 | X146 p14, two public fits |
| [roles](runs/R-recovered/roles.jsonl) | 5.92 / 120 | 303320 | X147 p09, twin columns and duplicate stratum |
| [att](runs/R-recovered/att.jsonl) | 5.36 / 240 | 263660 | X147 p11, ATT listing and two fit requests |
| [ids](runs/R-recovered/ids.jsonl) | 5.81 / 120 | 303296 | X147 p19, clean strings and three missing-ID cases |
| [bands](runs/R-recovered/bands.jsonl) | 5.53 / 240 | 274304 | X149 p03, cluster block and added controls |

## Regression of earlier fixes

| Earlier ID | Still reproduces? | Close variant fails? | EFA ID |
| --- | --- | --- | --- |
| [X146-F1](../library-audit-2026-12-06/findings/X146-F1.md) | No raw selector error. The three by-name calls give the required configuration refusal. | Yes. Clustered indices with a text reference fail during variance calculation. Plain and weighted indices work. | EFA-003 |
| [X146-F2](../library-audit-2026-12-06/findings/X146-F2.md) | No. Classes 1 and 2 and their probabilities follow the 0/1 reference. Text targets refuse by name. | No swapped probabilities on alternate labels or treatment recoding. | — |
| [X146-F3](../library-audit-2026-12-06/findings/X146-F3.md) | No. GLM and screening identify all contaminated columns. | No with an isolated NaN or infinity. Clean controls fit. | — |
| [X146-F8](../library-audit-2026-12-06/findings/X146-F8.md) | No. High-atom probabilities track the high class and the weighted g-formula agrees across learners. | No on mixed doses, alternate class pairs or the public shift checks. | — |
| [X146-F9](../library-audit-2026-12-06/findings/X146-F9.md) | No in the primary p12 reconstruction. The untasked learner matches explicit classification and remains unset. | No with positive weights for all levels or complemented outcomes. | — |
| [X147-F1](../library-audit-2026-12-06/findings/X147-F1.md) | No. Both the duplicate and the retained column give W1 in the mechanism. | No for partial duplication or the duplicate stratum. | — |
| [X147-F2](../library-audit-2026-12-06/findings/X147-F2.md) | No. Listed targets agree between automatic and explicit selection. | No. Inconsistent selection refuses. ATT is unavailable and both calls explain why. | — |
| [X147-F3](../library-audit-2026-12-06/findings/X147-F3.md) | No. Missing numeric IDs refuse. | No with nullable integers, strings, arrays or the longitudinal container. | — |
| [X149-F1](../library-audit-2026-12-06/findings/X149-F1.md) | No. Omitted codes refuse. Correct codes reproduce the original fitted critical value exactly in simultaneous_bands. | Yes. The duplicate-family median differs even with valid codes. | EFA-045 |

## X146 · Learners, labels and declared dose atoms

**F1.** The original n=1,500 seed-0 frame uses ctl/trt, a categorical
region, three folds and fit seed 3. Both learners receive the same selector
style. In plain, weighted and clustered designs, name selection stops at the
outcome learner with MethodConfigurationError naming W1, W2, the transformer
and the unnamed, already encoded matrix. This matches
`docs/technical-reference/nuisance-learners.md:23–34`. The earlier primary
calls isolate each slot, including GridSearchCV. All twelve name-based
calls refuse and all six index calls fit there, with numeric treatment and
no explicit text reference. The primary pipeline section recorded a
WeightingWarning without message detail.

The original index controls gave psi / SE 0.1627 / 0.0227 supported and
0.1670 / 0.0244 experimental on plain and weighted designs respectively.
The cluster control instead raised `ValueError: could not convert string
to float: 'ctl'`. At `src/cleverly/estimators/tmle.py:8965,10692–10715`,
cluster centring converts the original reference before checking for ATT
or ATC. The original explicitly asks for ATE. This matches
[EFA-003](../external-follow-up-audit-findings.md#efa-003-clustered-point-fits-can-crash-or-change-intervals-when-arm-labels-change).
The selector refusal is observable on the clustered input, but that pair
cannot demonstrate a successful indexed alternative.

**F2.** In p04 (600 rows, seed 0), text labels give DataError with numeric
encoding advice. Numeric labels preserve classes [1, 2]. The first two
probability pairs [0.493, 0.507] and [0.497, 0.503] match the 0/1 control
at printed precision. Mean column 1 is 0.475 against class-2 share 0.475
and control 0.475014. Reversal would give 0.524986. Primary checks on
1/2, 1/3 and 0/2 found zero maximum gaps in coefficients, cross-validated
risks and probabilities versus 0/1, but 0.966757 after swapping columns.
The pin encodes the larger class as 1 and retains the pair for reporting
(`learners/super_learner.py:342–363,692–698` under `src/cleverly/`).

The separate p09 spy saw only (0, 1) targets for every learner call.
ATEs were 0.152927826 with 0/1 and 1/2 treatment and 0.152931559 with 2/1,
all supported. Reversal differs by about 0.00000373. This is consistent
with the probe's allowance for changed stratified folds. It establishes
the learner input coding, without exact invariance under reversal.

**F3.** On p07's seed-0, 2,000-row input with 1% NaN contamination, GLM
names columns 0–3 and screen_by_outcome names 0–9 in DataError messages.
The clean screen retains predictors 0 and 1. The 80 × 200 screen keeps
four. Primary isolated NaN and infinity cases each identify column 2 in
both functions. Clean designs return masks. These are direct learner
checks (`learners/glm.py:212,594–607`, `learners/screeners.py:478–481`).

**F8.** In p13, n=4,000, seed 0, 0.7345 of doses equal 5. The mean true
probability is 0.730437. Logistic regression and a classification Super
Learner both return mean masses [0.266, 0.734] for (0, 5), with correlation
+0.991 against the true high-atom probability. The old swap gave −0.991.
With off-atom rows the means [0.192, 0.527] track shares [0.192, 0.528].
For seed 3 both [1, 2] and [0, 2] return [0.221, 0.779] with class-2
share 0.779. Primary alternate high atom 1 and 5 checks give opposite
signs for low and high masses. When no row lies off an atom the classifier
drops class 0 (`estimators/_nuisance.py:2904–2927`). The binary shortcut
applies only to [0, 1], and other pairs use the fitted classes
(`learners/_fitting.py:803–827`).

The two p14 fits use seed 0 and Shift(1, cap=1) with atoms (0, 1).
Logistic treatment learning gave 0.714128 / SE 0.008915 [0.696340, 0.731276].
Default treatment learning gave 0.714114 / 0.008919 [0.696317, 0.731270].
Both read experimental with T22 nearest, differing on splitting and density
options. The primary shifts used another outcome law and printed DataWarning.
The archived p14 script suppresses warnings and the separate million-draw
truth illustration was omitted. Its discarded comment suggesting a target
near 0.5 conflicts with its actual logistic mean at A=1, expit(1 + 0.5 W).
The class and mass checks above carry the ordering verdict. Plausible shift
means alone would not expose the historical swap.

**F8 and F9.** The recovered [p12 source](../library-audit-2026-12-06/evidence/X166/X146-F9-repro.py)
direct check is unweighted and therefore retains classes [0, 1, 2].
Column 1 averages 0.249899. Looking up class 2 via classes_ gives 0.740979
against 0.740960 observed. The original fixed column-1 print cannot test
the class-2 probability on this input.

The primary driver separately reconstructed the four p12 g-formula fits
(n=4,000, data seed 0, category seed 1, 50 internal draws, fit seed 0).
Zero weight on the first 40 rows removes class 0 from fitting. Always-treated
means were 0.687364 for GLM and 0.687378 for logistic regression, close to
both ensembles instead of the old swapped 0.393. Each pair below agreed
through printed precision. The user's untasked template retained task=None,
consistent with cloning in `longitudinal/gformula.py:986–996`.

| Primary p12 input | Explicit and untasked always / never | Contrast |
| --- | --- | ---: |
| Zero weight on level 0 | 0.687269 / 0.677537 | 0.009732 |
| All weights positive | 0.681559 / 0.675620 | 0.005939 |
| Original weights, complemented outcome | 0.312731 / 0.322463 | −0.009732 |

## X147 · Design roles, collaborative selection and missing IDs

**F1.** In [p09](../library-audit-2026-12-06/evidence/X147/probes/p09_dropped_roles.py),
declaring K or its retained twin W1 gives adjustment (W1, W2) and mechanism
(W1). Each DataWarning names dropped K. Using S2 as a stratum despite its
duplication of S warns about S2, then reports overall ATE 0.092033 and
stratum estimates 0.083642 and 0.101183. The primary p10 reconstruction
of the 20,000-row law used a prior-only outcome learner. W1 and K each
gave 0.079240 / SE 0.014365, versus 0.371503 for the empty declaration.
Adding W2 gave 0.078875 for either twin versus 0.371010 for W2 alone.
These six fits all reported DataWarning and supported. The full mechanism
is stored as None when the chosen columns span the retained adjustment
(`data/causal_data.py:3232–3274`). The comparison tests retention of
information. The auxiliary p10 truth simulation was omitted.

**F2.** The [p11](../library-audit-2026-12-06/evidence/X147/probes/p11_ctmle_default.py)
ATT check completes the earlier comparisons. ATT is unavailable. Automatic
and explicit att selection both raise CapabilityError explaining that no
collaborative score is evidenced and pointing to TMLE. The original listed
targets are the positive controls. In the primary reconstruction automatic
and explicit selection gave matching exact plans of 275 fits each and the
same RR 1.180303, OR 1.458572 and means 0.514503 and 0.607269. Requesting
each mean alone also agreed. Explicitly selecting ATE for each of those
five requests gives MethodConfigurationError in planning and fitting.
This agrees with `study.py:7995–8007,9338–9352` and
`estimators/ctmle.py:4598–4607`. No ATT plan was measured.

**F3.** In [p19](../library-audit-2026-12-06/evidence/X147/probes/p19_clusters_levels.py),
600 rows with 60 string IDs give ATE 0.087384 experimental. One float NaN
and one nullable integer pd.NA each give DataError naming c and one missing
or non-finite value. The string case inserts None wherever the row index is
divisible by 60, ten rows. Its DataError names c and missing nonnumeric
values without a count (`data/validate.py:752–770`,
`data/causal_data.py:3129–3155`). In primary p20 both clean numeric types
gave 200 clusters on 2,000 rows. Both refused 20 and 600 missing IDs with
the right counts. The p25 array and longitudinal containers refused five
and ten missing IDs respectively. Their clean counterparts produced 20
clusters and a longitudinal container.

## X149-F1 · Clustered multiplier bands

The original seed-11 p03 cluster block fits in sample with 60 clusters of
40 observations. It reads ATE, ATT, ATC, both arm means, RR and OR from
the fitted band. The additional helper calls use the same family and seed 0.

| Call | Expected | Observed |
| --- | --- | --- |
| Fitted band | finite | 2.339944536170399 |
| simultaneous_bands without codes | named refusal | CapabilityError naming 60 clusters and missing codes |
| simultaneous_bands with original codes | fitted critical value | 2.339944536170399, difference 0 |
| median_bands without codes | named refusal | CapabilityError naming missing codes |
| median_bands with 30 codes | named refusal | CapabilityError naming 30 versus 60 |
| median_bands with two copies and 60 codes | fitted critical value | **2.253430292230821, failed equality** |
| Deliberate per-row multiplier calculation | smaller critical value | 1.959963984540054 |

The mutation bypasses the family guard and uses reported SEs. It reaches
the pointwise normal floor (`inference/multiplier.py:736–755`). It shows
sensitivity to the inappropriate per-row calculation, without isolating a
single changed arithmetic operation. The 10,000 Mammen draws are internal
to each fixed-seed band. No empirical coverage inference follows.

The initial primary comparison stopped on the driver's TMLEResultSet
attribute error. The [corrected reconstruction](runs/evidence/bands-only.jsonl)
used a different seed-149 cross-fitted family, extracted the single result
and restricted to band members. Both helpers refused missing codes, 30
codes and one code per row. The correct direct value 2.2841219753813253
matched the fit and the duplicate median again differed at 2.201462496962051.
The guard checks counts. It cannot validate membership or every finer
partition (`inference/multiplier.py:295–318`,
`docs/technical-reference/inference.md:1381–1386`).

The duplicate-input failures on both datasets match
[EFA-045](../external-follow-up-audit-findings.md#efa-045-duplicating-a-leverage-corrected-family-narrows-the-direct-helpers-band).
The single call uses the curve's critical-value SE and the repeated path
uses the reported SE (`inference/multiplier.py:937,1295–1315,1686–1703`).
The [independent leverage control](runs/R-verify/repeat-band.jsonl#L1-L3)
restores equality when the leverage correction is removed on the seed-149
family. The seed-11 receipt does not print leverage factors. It supplies
a second example of the discrepancy, without separately identifying its
cause. This is a direct helper check on duplicate inputs. It does not test
a repeated fitted band or EFA-046's t-reference label.

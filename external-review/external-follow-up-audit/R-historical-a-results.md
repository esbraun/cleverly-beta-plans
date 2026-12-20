# R · Historical fixed inputs, workers A and B

**All 12 A parts and three B parts completed.** Eight historical defects did not
recur on the inputs examined. For X156-F8 all three non-shift maps now lose
support on the principal route. The learned-density row still labels −0.5
and +3 supported beyond the registered shifts, with positivity warnings.
All 21 controls outside the principal settings read experimental. One refusal gives a
misleading explanation with a consequential next step (R-125 below).
This reading of receipts and pinned code provides no new coverage, timing
comparison or study result.

The [brief](briefs/historical.md), [review](reviews/historical-remediation.md)
and worker records [A](runs/wave-historical-a.txt) and [B](runs/wave-historical-b.txt) specify plans
`67c7414a7e3162917920186228e28b691654cf0f` and library
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Debian 12 x86-64, eight CPUs,
31 GiB reported, no swap, Python 3.13.18, cleverly 0.2.11, NumPy 2.5.4,
SciPy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1, psutil 7.2.2. All six
thread limits one. The [dispatcher](briefs/historical.sh) checks the X151
blobs and the X152 files against their archived tree at
`e2b419737f913130ea5f384d7ad322b08d76e279`. The policy driver reconstructs
the historical requests. The workers ran these commands separately from the audit directory.

```bash
bash briefs/short.sh historical-a 67c7414a7e3162917920186228e28b691654cf0f f2,f11,f12,p07,p07v,p09,p09v,p16,p16v,quick,map,shift
bash briefs/short.sh historical-b 67c7414a7e3162917920186228e28b691654cf0f bins20,insample,classifier
```

All 12 A [records](runs/R-fixed/) through `9032b671a9b` and all three B
records through `788145a6ace` have zero status and GNU time exit with empty stderr. The .jsonl files contain
plain text, including caught errors. The original X151 and X152 scripts
suppress warnings. The additional X151 and X152 checks printed empty warning
lists. The policy warnings are specified below. The coordinator verified
all 13 A and four B deposits including the worker records and reported no surviving
Python process.

| Part | Wall seconds / cap | GNU max RSS KiB | Receipt |
| --- | ---: | ---: | --- |
| [f2](runs/R-fixed/f2.jsonl) | 5.96 / 480 | 275940 | Seven original cases, one terminating refusal, 21 additional cases |
| [f11](runs/R-fixed/f11.jsonl) | 253.49 / 480 | 366104 | Eight pairs and two JK1 failure records |
| [f12](runs/R-fixed/f12.jsonl) | 6.85 / 480 | 344672 | Three original calls and eight classifications |
| [p07](runs/R-fixed/p07.jsonl) / [p07v](runs/R-fixed/p07v.jsonl) | 5.64, 5.67 / 360 each | 301372, 302512 | Two means each |
| [p09](runs/R-fixed/p09.jsonl) / [p09v](runs/R-fixed/p09v.jsonl) | 5.73, 5.72 / 360 each | 303412, 302448 | Six requests each |
| [p16](runs/R-fixed/p16.jsonl) / [p16v](runs/R-fixed/p16v.jsonl) | 5.26, 5.36 / 360 each | 267888, 268632 | Six requests each |
| [quick](runs/R-fixed/quick.jsonl) | 5.76 / 420 | 270356 | Four contrasts and five classifier triplets |
| [map](runs/R-fixed/map.jsonl) | 315.82 / 1800 | 401492 | Five principal calls and three +0.5 controls |
| [shift](runs/R-fixed/shift.jsonl) | 152.35 / 1800 | 359264 | Two principal calls and three three-fold variants |
| [bins20](runs/R-fixed/bins20.jsonl) | 134.07 / 1800 | 328964 | B, six 20-bin cross-fits |
| [insample](runs/R-fixed/insample.jsonl) | 48.91 / 1800 | 400736 | B, six in-sample density fits |
| [classifier](runs/R-fixed/classifier.jsonl) | 17.51 / 1800 | 298788 | B, six classifier-ratio cross-fits |

## Regression of earlier fixes

| Earlier ID | Still reproduces? | Close variant fails? | Candidate |
| --- | --- | --- | --- |
| [X151-F2](../library-audit-2026-12-06/findings/X151-F2.md) | No. BRR and JK1 swaps refuse in both directions. | The tested mismatches refuse at 16 and 32 PSUs. The JK1-as-Fay explanation is wrong. Adding the requested df admits the wrong scale in the resolver by inspection. | R-125 |
| [X151-F11](../library-audit-2026-12-06/findings/X151-F11.md) | No. All four retention pairs agree, including JK1 refits. | No at the second seed. See also [estimated sampling and 16 PSUs](R-continuation.md). | — |
| [X151-F12](../library-audit-2026-12-06/findings/X151-F12.md) | No. Both varying columns lose the row and name user weighting. | No across splitting and rescaling. Both controls lack that option. | — |
| [X152-F1](../library-audit-2026-12-06/findings/X152-F1.md) | No. The sample mean needs zero observed learner calls. | No with unequal weights under both splitting choices. | — |
| [X152-F2](../library-audit-2026-12-06/findings/X152-F2.md) | No. At 15% nominal missingness raw 1 on 1/2 gives the original low-level effect. | No wrong level on 4/7 or reversed strings. Reversed fits differ slightly. | — |
| [X152-F4](../library-audit-2026-12-06/findings/X152-F4.md) | No. Six named refusals without the pre-fix patch. | No with an empty arm within a stratum or zero-weight respondents. | — |
| [X156-F1](../library-audit-2026-12-06/findings/X156-F1.md) | No. Single shift with or without explicit reference refuses at construction. | No with a single scale policy. The comparison fits. | — |
| [X156-F6](../library-audit-2026-12-06/findings/X156-F6.md) | No. The bounded outcome with a classifier refuses even with a constant ratio learner. | No with a pipeline. All five binary controls fit. | — |
| [X156-F8](../library-audit-2026-12-06/findings/X156-F8.md) | No for Scale, Piecewise or the declared doubling map. All three lose support for the map reason. | The original −0.5 and added +3 keep support with positivity warnings. The row states its measured grid. All 21 controls read experimental. | Related to EFA-033 |

## X151 · Sampling and replicates

The [driver](probes/R/replicate_variants.py) runs the originals before the
additional checks. The original [F2 script](../../rows/X151/probes/p09_replicate_type_mismatch.py)
uses seed 4, n=1,600, fit seed 0. The two cross-fitted panels share declared
bounds (−7.0227635964, 7.7697890877) within each panel for this fixed input.
The in-sample calls use the helper default. All eight positives gave finite
positive SEs. Below, S means supported on the matching T59 linearized row
and E means experimental.

| PSUs and splitting | BRR SE / df | JK1 SE / df |
| --- | --- | --- |
| 32 in sample, original precision | 0.0524 / 16 S | 0.0578 / 31 E |
| 32 cross-fitted | 0.05220867 / 16 S | 0.05785999 / 31 S |
| 16 in sample | 0.05064369 / 8 E | 0.05182873 / 15 E |
| 16 cross-fitted | 0.05089201 / 8 E | 0.05168159 / 15 S |

The 16-PSU BRR calls read below the 15-df floor. T59 has no in-sample
linearized JK1 row (`src/cleverly/_support_rows.py:4644–4656`). In every
panel BRR as JK1 deletes 16 or eight groups in column b0. JK1 as BRR with
and without strata deletes group 0 in only one column. BRR as JKn fails
the stratum deletion rule and JK1 as Fay at rho 0.5 gets the adjusted-weight
message for j0. All 20 returned CapabilityError, none an SE. The 15 additional
mismatches explicitly recorded `invalid_declaration` and their own signatures
(`data/replicates.py:149–202,650–695` under `src/cleverly/`).
The original final JK1-as-BRR block stopped at its first refusal, before
printing a split result. Its cross-fitted outcome comes from the separate
caught call. The historically too-small 0.0104 and too-large 0.2917 did
not reappear.

[F11](../../rows/X151/review-probes/keep.py) used 1,600 rows in each design.
Within every cell of this table the discarded and kept variants give
identical printed psi and SE. Both extra kept JK1 records show
`ReplicateVariance` with `failures=()`. No KeepingError or withheld SE.
The two-phase and case-control passes use `engine_fit` and replicate refits
use `not_kept("replicate refit")` (`estimators/two_phase.py:1226`,
`estimators/tmle.py:5326`). Only split fits change the outer folds.
The in-sample two-phase fit also changes slightly across seeds. Its default
phase-one learner receives a seed (`estimators/tmle.py:1566–1573`,
`estimators/two_phase.py:1335–1341`). The within-seed comparisons isolate
retention.

| Route | Seed 0 psi / SE | Seed 95304 psi / SE |
| --- | --- | --- |
| Two-phase in sample | 0.16336197 / 0.03183613 | 0.16341047 / 0.03183063 |
| Two-phase cross-fitted | 0.15673833 / 0.03259972 | 0.16100285 / 0.03247951 |
| Case-control cross-fitted | 0.19823527 / 0.02053265 | 0.19933145 / 0.02055404 |
| 32-PSU JK1 refit | 0.16589369 / 0.01989188 | 0.16589369 / 0.01989188 |

[F12](../../rows/X151/review-probes/tpw.py) used 1,200 rows, seed 3 and fit
seed 0. All eight keys passed the two-phase and declared-sampling checks.
Every label was experimental. The in-sample plain and constant-2 controls
retain row `T-two-phase-tmle.case-cohort.declared` with about 91 effective
rows below 160. The variable weights (1–2 and 7.3–14.6 on selected rows)
lose that row, name the `user_weights='non_constant'` mismatch and also
have about 71 effective rows. Cross-fitted controls differ on splitting.
The varying cross-fitted fits name T02.binary as nearest with weighting,
sampling and user-weight differences. Only the four varying calls have the
user-weight option (`_support.py:2301–2310`). These distinctions establish
the weight check despite the other reasons for an experimental label.

| Splitting | Plain = constant psi / SE | Integer = rescaled psi / SE |
| --- | --- | --- |
| In sample | 0.20843025 / 0.05096495 | 0.20511499 / 0.05324897 |
| Cross-fitted | 0.21087902 / 0.05240061 | 0.20777391 / 0.05510444 |

All four pairs match through printed precision. The original integer and
scaled calls match their in-sample entries. Duplication gave 0.21983644 /
0.04076233, experimental with the two-phase row. The distinction from
duplication is documented in `docs/technical-reference/point-treatment-tmle.md:784–787`.


### R-125: The Fay refusal tells users their unadjusted jackknife weights were adjusted

- **Severity:** S3
- **Confidence:** confirmed for the message
- **Lens:** seam
- **Area:** DATA
- **Component:** ReplicateDesign, Fay declaration with a mismatched multiplier pattern
- **Location:** `src/cleverly/data/replicates.py:177–182,498–555,908–916` (`"were adjusted within the replicate"`, `adjusted = bool(np.any(low == high))`)

**What is wrong.** The historical JK1-as-Fay case correctly stops, but gives
a false explanation. Its j0 column deletes one PSU, multiplying every other
weight by 32/31. There was no calibration, post-stratification or nonresponse
adjustment. The message asserts one occurred and points to PSU and df inputs
without asking the analyst to check the replicate type or rho.

**Why it is wrong.** A positive-weight row in unadjusted Fay at rho 0.5
has factor 0.5 or 1.5. The check detects a row matching neither factor or
both under the rounding tolerance. This does not identify the construction.
Exact zero deletion on a positive weight is impossible with strictly positive
Fay multipliers and strictly positive adjustment factors. Arbitrary nonnegative
adjustments could mimic the columns. For any initial positive Fay factor m,
multiplication by 0 on the deleted PSU and (32/31)/m elsewhere produces the
observed factors. This algebra establishes ambiguity only. It does not show
such adjustments are a legitimate agency procedure or preserve Fay variance.
The historical generator establishes the actual provenance here.

The [guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/data-design.md#replicate-weight-designs)
at lines 656–668 explicitly puts type and df on the agency documentation,
warns a wrong type gives a wrong interval and specifies BRR and JK1 pattern
checks. The [refusal table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/scope-and-refusals.md#L176)
specifies refusal for adjusted Fay without id and df. The message itself
says to use df from the agency's documentation. Supplying valid metadata for
genuine adjusted Fay is intentional (`tests/unit/test_replicate_weights.py:728–735`).
The defect is claiming to know a cause the code cannot distinguish. A
deliberately wrong type with added df is outside the guide's instructions.

**Reproduction.** The [original script](../../rows/X151/probes/p09_replicate_type_mismatch.py)
runs under the wave command above. Its key lines, after the seed-4 frame setup,
are below. The existing helper uses cluster="psu", weights="w" and calls
the in-sample ATE with outcome_by_arm=True.

```python
psu = np.arange(1600) % 32
f["psu"], f["st"] = psu, psu // 2
jk1 = {f"j{g}": f["w"].to_numpy() * np.where(psu == g, 0.0, 32/31)
       for g in range(32)}
f = pd.concat([f, pd.DataFrame(jk1)], axis=1)
print(fit(jk1, type="JK1"))
print(fit(jk1, type="Fay", rho=0.5, strata="st"))
```

Observed in [f2](runs/R-fixed/f2.jsonl) a valid JK1 SE of 0.0578 and a Fay
CapabilityError stating “The Fay replicate weights of column j0 were
adjusted within the replicate”. In all three additional panels it continues
“Pass id= with the PSU or variance pseudo-PSU, and degf= from the agency's
documentation.” Expected a conditional explanation of the mismatch.

**Impact.** The suggested metadata can suppress the refusal while leaving the
type wrong. An exact follow-up for independent challenge, **unrun in this
receipt**, changes only the Fay call to
`fit(jk1, type="Fay", rho=0.5, strata="st", degf=16)`. The PSU is already
present. With both fields the adjusted branch leaves the indicator unset and
skips the deletion checks (`data/replicates.py:903–937`). The assigned df is
16, capped by the live group count minus one (`:1021–1034`). For the same
in-sample curve, the replicate totals, full-sample centering and rscales
agree. Only the variance scale changes from 31/32 to 4/32
(`data/replicates.py:352–357,809–818`, `inference/replicate.py:303–336`,
[variance operator](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#replicate-weights)).
The implied SE ratio is 2/√31, or about 0.0208 against 0.0578. This is an
arithmetic consequence of a wrong declaration. No returned label or SE for
the added-df call is claimed from this worker.

**Suggested fix.** Name the incompatible or ambiguous multipliers and ask the
user to check type, rho and column convention first. Request PSU and agency
df only if the agency confirms adjusted Fay.

**Related.** X151-F2. Its BRR and JK1 swaps now refuse correctly.

## X152 · Complete outcomes, held levels and missing arms

The [additional checks](probes/R/extension_variants.py) import the archived
law. Each original was read with its actual print precision and warning policy.

**F1.** The seed-1 complete-outcome sample of 20,000 now plans zero fits
and zero candidates on the original default request. Both split choices
counted zero HistGradientBoostingClassifier fits and returned only ey_obs,
0.489250 against mean(Y) 0.489250. The same counter in the old finding
recorded 20 and two calls. With weights 1 + I(w0 > 0), both plans and actual
counts are zero. Both estimates 0.5390274898000135 differ from the direct
weighted mean by 1.11 × 10⁻¹⁶. The uneven weights change the target, so the
unweighted shortcut would fail. This checks the fit count and point value,
without timing the original large CatBoost run.

**F2.** With n=4,000, seed 31 and missingness mask seed 5, the two sample
targets are 0.1429 and 0.0381. The comparison is between matched fits.
All successful cases in the following table read supported.

| Values corresponding to original 0 and 1 | Original 0 psi [CI] | Original 1 psi [CI] |
| --- | --- | --- |
| 0/1 | 0.1212 [0.0637, 0.1779] | 0.0543 [0.0039, 0.1048] |
| 1/2 | 0.1212 [0.0637, 0.1779] | raw 2 absent from archived loop |
| 4/7 | 0.12120770 [0.06369973, 0.17786653] | 0.05434799 [0.00393080, 0.10483242] |
| yes/no, opposite sort order | 0.12117085 [0.06367072, 0.17782243] | 0.05435524 [0.00393168, 0.10484622] |

The reversed level-1 psi rounds to 0.0544, and the level-0 upper limit to
0.1778. Exact equality fails. Versus 4/7, absolute point differences are
0.00003685 and 0.00000725, far below the between-level difference 0.06686.
Reversing the order presents 1−Z to logistic fits. The pin's pre-existing
`tests/unit/test_intermediate_levels.py:82–95` makes this distinction and
allows 0.001 on reversed-order psi. The original 0/1 prints only four
decimals. The receipt supports correct level matching, with no claim of
exact invariance or new tolerance. Raw 1 on 1/2 reports code 0.0, as specified
in `docs/technical-reference/point-treatment-tmle.md:293–299` and
`data/causal_data.py:1360–1403`. Raw 0 on 1/2, 4/7 or yes/no and both
numeric requests on a/b each raise DataError naming the actual levels.
The original archived loop tries only raw 0 and 1 for every coding.

**F4.** On the seed-52 sample of 1,500 rows without the pre-fix monkeypatch,
NaturalCourseMean, PopulationAttributableRisk(reference=0) and ATE each
refuse both in sample and cross-fitted. The 714 positive-weight arm-0 rows
have no observed outcome. The original checks the full message for that
reason and absence of a cross_fit=False remedy before printing its shortened
version. It recorded zero failures. Restoring the original response mask
gives ATE 0.14348435 experimental and 0.14122562 supported respectively.
Both targeted changes then raise DataError in both splitting choices.
Stratum S=0 has 437 positive-weight arm-0 rows and no observed outcome there.
Zeroing the weights of arm-0 respondents leaves 158 positive-weight arm-0
rows with no observed outcome. These exercise the preflight in
`estimators/tmle.py:7546–7552`.

## X156 · Policy requests and classifier checks

[Quick](probes/R/primary_policy.py) reconstructs [p02 C01 and C02](../library-audit-2026-12-06/evidence/X182/X156-repros/p02_refusals.py)
and [the two F6 requests](../library-audit-2026-12-06/evidence/X182/X156-F6/)
with a counting logistic fit in place of the historical logging. It does
not replay unrelated p02 requests or the F6 prediction spies.

**F1.** At n=1,500, seed 3, singleton +0.5 with default and explicit
reference and singleton Scale(1.2) all raise CapabilityError with zero
counted fits and no warnings. Construction requires two policies and names
both adding the comparison and requesting the single mean
(`study.py:3750–3759,3792–3801`). This precedes identify, plan, and
estimation. Adding Shift(0) gives 30 counted fits and a nonempty contrast,
0.04790570 / SE 0.00595048, experimental. The positivity warning reports
0.7% above the observed dose range.

**F6.** For Y′=0.3+0.4Y and q_bounds=(0.3,0.7), both the logistic classifier
and its PolynomialFeatures pipeline refuse in all five comparisons.
All ten CapabilityErrors name the classifier, Gaussian outcome, need for
a mean regression and alternatives. All ten have zero counted logistic
fits and no warnings. The prior-only DummyClassifier itself is uncounted.
The check occurs in `estimators/tmle.py:4234` via
`learners/_fitting.py:125–162`. Every binary control fits, reads experimental
and emits the indicated uncapped-shift PositivityWarning. T22 differs on
density learner and classifier ratio, also splitting for cross-fits.

| Seed, n and split | Ratio learner | Binary psi / SE | Logistic fits | Above observed doses |
| --- | --- | --- | ---: | ---: |
| 21, 1,500 in sample | Logistic | 0.04344119 / 0.00641652 | 3 | 0.1% |
| 21, 1,500 cross-fitted | Logistic | 0.04322649 / 0.00647405 | 30 | 0.1% |
| 1, 4,000 cross-fitted | Prior only | 0.04738950 / 0.00017291 | 10 | 0.2% |
| 2, 4,000 cross-fitted | Prior only | 0.04394678 / 0.00016026 | 10 | 0.1% |
| 3, 4,000 cross-fitted | Prior only | 0.04201797 / 0.00014259 | 10 | 0.1% |

Multiplying the last three points by 0.4 gives 0.0190, 0.0176 and 0.0168
at historical precision. The deliberately misspecified constant ratio
produces very small reported SEs. Those controls test whether a binary
outcome can still fit. They provide no evidence of interval calibration.

## X156-F8 · Learned density and shift magnitude

The [driver](probes/R/primary_policy.py) reconstructed all 28 original
[p08](../library-audit-2026-12-06/evidence/X182/X156-repros/p08_supported_labels.py)
cells, ten from A and 18 from B. A added three three-fold variants.
All 31 calls returned means and SEs. All 28 p08 means
agree at [historical precision](../library-audit-2026-12-06/evidence/X182/X156-repros/out/p08.txt).
The driver sets the booster seed to 4 explicitly. Each call estimates a
single policy mean on 3,000 rows. The displayed counts of zero logistic
fits concern the quick probe's counter, which neither the quadratic
regression nor the histogram booster uses.

In the A table, S means supported on `T-point-shift-learned-density`.
E with row means experimental with that row retained. E alone means
experimental with no matching row. Unless specified, all calls record
cross-fitting, 40 bins, learned density and the density ratio route.
Warnings are PositivityWarning excerpts about assigned doses outside the
observed range. The driver truncates each warning message to 80 characters.

| Part and policy | Actual folds | Result | Mean / SE | Warning |
| --- | ---: | --- | --- | --- |
| map +0.5 | 10 | S | 0.28366331 / 0.03359667 | 0.1% above |
| shift +0.5 capped at 1.5 | 10 | S | 0.22087368 / 0.03244234 | none |
| shift +1 | 10 | S | 0.53823197 / 0.03463746 | 0.2% above |
| map −0.5 | 10 | S | −0.11297400 / 0.03163985 | 0.4% below |
| map Scale(1.2) | 10 | E with row | 0.10698394 / 0.03376350 | 0.5% below, 0.2% above |
| map Piecewise | 10 | E with row | 0.17184893 / 0.03252940 | 0.1% uncapped |
| map declared doubling | 10 | E with row | 0.33988413 / 0.03918976 | 6.4% below, 2.8% above |
| map +0.5, 20 bins | 10 | E | 0.28366331 / 0.03359667 | 0.1% above |
| map +0.5, in sample | 1 | E | 0.28366331 / 0.03359667 | 0.1% above |
| map +0.5, classifier ratio | 10 | E | 0.28366331 / 0.03359667 | 0.1% above |
| shift +0.5 | 3 | S | 0.28366331 / 0.03359667 | 0.1% above |
| shift −0.5 | 3 | S | −0.11297400 / 0.03163985 | 0.4% below |
| shift +3 | 3 | S | 1.92503578 / 0.03881543 | 13.5% above |

**Original failure.** Each non-shift had been supported. Scale now names
the unmeasured Jacobian, Piecewise the routing and Jacobian, and double
the declared pieces, inverses and derivatives. The fit-wide downgrade
matches `src/cleverly/_support_rows.py:3281–3308` and
`docs/technical-reference/point-treatment-tmle.md:3062–3070`. The three
positive shift controls all retain support. The nearby sentence at
`point-treatment-tmle.md:3210–3212` saying the row ignores policy kind is
stale, as [D already noted](D-reconciliation.md#L53).

**B supplement.** The table gives the mean / SE for each call to eight
decimal places. All 18 returned
experimental with no matched row. Each policy had the same warning excerpts
across the three B routes and the principal A call. The driver records
distinct excerpts, so this comparison cannot count repeated warnings.

| Original p08 policy | 20 bins, 10 folds | In sample, 1 fold | Classifier ratio, 10 folds | Positivity warnings per route |
| --- | --- | --- | --- | --- |
| +0.5 capped at 1.5 | 0.22087368 / 0.03244234 | 0.22087368 / 0.03244234 | 0.22087368 / 0.03244234 | none |
| +1 uncapped | 0.53823197 / 0.03463746 | 0.53823197 / 0.03463746 | 0.53823197 / 0.03463746 | 0.2% above |
| −0.5 uncapped | −0.11297400 / 0.03163985 | −0.11297400 / 0.03163985 | −0.11297400 / 0.03163985 | 0.4% below |
| Scale(1.2) | 0.10698394 / 0.03376350 | 0.10698394 / 0.03376350 | 0.10698394 / 0.03376350 | 0.5% below, 0.2% above |
| Piecewise (+0.5 below zero, ×1.1 otherwise) | 0.17184893 / 0.03252940 | 0.17184893 / 0.03252940 | 0.17184893 / 0.03252940 | 0.1% uncapped, excerpt truncated |
| Declared doubling | 0.33988413 / 0.03918976 | 0.33988413 / 0.03918976 | 0.33988413 / 0.03918976 | 6.4% below, 2.8% above |

**Settings controls.** Together with A's three uncapped +0.5 controls,
each route has seven experimental calls. Within each route all seven have
the same splitting, option differences and reason.

* The 20-bin cross-fits record ten folds, ratio=density, a learned density
  and density_bins=20. They name the bin difference from
  T-point-shift-learned-density.
* The in-sample fits record cross_fit=False and one fold. They were passed
  40 bins. Their saved options show ratio=density and adaptive learner
  family without bin count. The nearest row is T-point-mtp-tuning and the
  reason names the adaptive family and tuned cap as differences. The fixed
  1.5 cap does not set tuned_cap. The separate study did measure an
  in-sample learned arm. Its +1 contrast failed, so that arm does not
  license a row (`docs/technical-reference/method-evidence/point-shift-learned-density.md:93–104`).
* The classifier cross-fits record ten folds and ratio=classifier with
  no density learner or bin option. Their reasons name all three differences
  from T-point-shift-learned-density.

These settings fail to match a row before the policy-map check matters
(`src/cleverly/_support.py:2251–2283,3445–3463`). Only the principal
non-shift fits isolate the map check. Across the historical grid the only
label changes are the three principal non-shifts. The principal −0.5
already read supported in p08. The three-fold +0.5, −0.5 and +3 are
additional cases. Overall, the 28 p08 calls yield four supported and 24
experimental results. The three added calls are all supported.

**Numerical limit.** All 18 B estimates and SEs agree with A's respective
principal calls at the precision shown, with small last-place differences
in the logs. This agreement cannot establish equality of the estimators.
Both the archived script and this reconstruction restart the seed-8
generator for the outcome noise. That draw is exactly W1, the first standard normal vector drawn
by the frame generator. Thus Y = 0.4 A + 0.075 A² + 1.5 W1 is in the
quadratic learner's span. The fixture can reveal label changes while giving
little information about how the fitted ratio affects the numbers.

**Evidence boundary.** The [registered grid](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/point-shift-learned-density.md#L19-L25)
uses three folds, 40 bins, the law's bounds, +0.5 capped at **5**, +0.5
uncapped and +1 uncapped, alongside the natural course. See
`tests/studies/_point_shift_learned_density_law.py:68–88,112–114,159–174`
and `tests/canonical/point_shift_learned_density/properties.csv:2–10`.
The 19,600-draw calibration positives and their noise and shrunken-SE controls
refer to those three contrasts. The principal p08 path has ten folds,
a different law, bounds padded from the observed sample and cap **1.5**
for its capped shift. It tests the selector, without recreating any study cell.

**Close variant.** With the same three folds and uncapped map, −0.5 and +3
both receive the same support reason as +0.5, including the rate condition.
The warning for +3 explicitly flags extrapolation for 13.5% of the sample.
Neither that warning nor the support reason describes the tested shift
range. The row's own limits do state the positive settings and three folds
(`_support_rows.py:719–747`). The selector groups the shifts together
(`_support.py:4319–4320`). Keep this as related scope evidence for
[EFA-033](../external-follow-up-audit-findings.md#efa-033-t21-presents-a-larger-capped-dose-shift-as-checked-by-the-smaller-shift-study).
That finding concerns T21 with known density and no stated shift sizes.
EFA-035 concerns the omitted bin count on the in-sample known-density
T21 route. Here the in-sample adaptive fits also omit bin count but all
are experimental. The cross-fitted learned-density row explicitly keys
40 bins and every 20-bin control loses it. I recommend no additional
finding for the learned-density cases. No coverage or wrong-number conclusion follows from these inputs.

## Coordinator decision on learned shifts

The [independent challenge](reviews/R-learned-density-scope.md) and
[second review](reviews/R-learned-shift-adjudication.md) supersede the
earlier recommendation to treat this as background. The listed positive
shifts omit the numeric cap and the shared rule accepts any cap.
Include both rows under EFA-033 and X216. Keep the 40-bin controls
separate from EFA-035. No coverage conclusion follows.

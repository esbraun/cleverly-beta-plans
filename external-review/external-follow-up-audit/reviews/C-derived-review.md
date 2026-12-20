# Independent review of point contrasts and band exports

Library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. The independent probe, release criteria and initial assessment preceded my reading of the C auditor's analysis. I reviewed the independent GCP packet first and then compared [the C report](../C-contrast-results.md). The [worker environment](../runs/wave-derived-review.txt) records plans commit `d39911d5f5c526d6ae8e4cd163270ec8a75b5501`. The coordinator deposited [16 records](../runs/C-derived-review/probe.jsonl) in `426fb078ef7`, status 0, empty stderr. One sample, no coverage study. [Frozen brief](../briefs/C-derived-review.md) and [probe](../probes/C/derived_review.py).

**Release C-112 as S1 and C-113 as S3, both confirmed.** The gate for each finding passed. The auxiliary raw SE comparison failed and is reported below with the documented reason. The reproduction checks the same two failure mechanisms on T01.binary with different inputs and functions from the auditor's T02.binary examples.

## Point contrast

**C-112 confirmed under audit §§3.3 and 9.** The claim concerns evidence for the interval. No claim of numerical error, bias or undercoverage follows.

An analyst can use `CounterfactualMean()` to estimate two marginal event probabilities and ask how treatment changes the chance of at least one event in two independent draws from each intervention distribution. Write a for the treated risk and b for the untreated risk. The functional is

```text
[1 − (1 − a)²] − [1 − (1 − b)²] = (a − b)(2 − a − b).
```

This uses no joint distribution of two potential outcomes in one person. Both derivatives are ordinary and nonzero in the interior. The inputs (.4, .2) and (.7, .5) both have difference .2 but give .28 and .16. The inputs (.4, .2) and (.6, .3) have the same risk ratio 2 but give .28 and .33. The first two examples also illustrate why borrowing an ATE interval as a change of units would fail. The gradient (2−2a, −2+2b) generally differs from the ATE direction, and the interval construction can differ too.

**Most plausible defense.** The public guide explicitly offers a smooth function and an interval without refitting (`docs/user-guide/inference.md:273–293`). The guide's rule for ratios and derived estimates (`docs/user-guide/reading-output.md:289–295`) says “only when” the `derived` kind is present and the inputs are supported. That is a real restriction. An implementation applying those two tests can meet this sentence literally. However, the label answers whether a simulation checked coverage of this kind of interval, including the question and a value computed from other estimates (`reading-output.md:230–242,257–266`). And the point-row builder justifies the kind specifically because a difference or ratio of arm means **is** the measured P1 or P2 target (`src/cleverly/_support_rows.py:178–180,210–212,9219–9220`). The pair functional is neither. Even if the team intentionally treats every smooth function as one kind, that reading fails the audit's express estimand-specific standard.

**Scope checks.** The technical reference separates post-fit functionals from registry targets (`docs/technical-reference/evidence.md:660–671`). The point ratio instrument checks identity with registered RR and OR. The transform check covers arithmetic and expressly excludes user-transform coverage. The latter row concerns the optional monotone map. This probe supplies no such map, so that exclusion is context rather than a direct prohibition. `docs/technical-reference/inference.md:1227–1259` gives a calculation, and `method-evidence/how-to-read.md:5–18` distinguishes calculation checks from repeated-sampling properties. I found no extension covering arbitrary point functions in scope-and-refusals, hard-stop-review, natural-extension-verdicts or run-time-and-memory.

**Trace the actual studies.** `src/cleverly/_support_rows.py:339–355,3101,3492–3501` puts three citations behind T01.binary.

| Citation | What to compare against the independent CSV inventory |
| --- | --- |
| canonical-tmle | `docs/technical-reference/method-evidence/canonical-point-treatment-tmle.md:13–30,35–55,98–117` names binary ey1, ey0, ate, att, atc, ey_obs, par, paf, rr and or. The property table adds robustness and rate checks. |
| full-refit-bootstrap-and-derived-contrasts | The same-named method page at lines 3–6, 32–41 and 77 gives a point ATE bootstrap cell. Its derived ratios and restricted means are longitudinal. |
| band-t-reference | The same-named method page at lines 16–30 and 54 measures joint coverage of ten ordinary binary targets and controls. `tests/canonical/band_t_reference/properties.csv:50` records `ordinary_binary__t_band`. A band is disabled in the contrast reproduction. |

**Location.** `src/cleverly/estimators/base.py:1133–1153` passes the user function to `smooth_contrast`. At `src/cleverly/inference/results.py:807,891`, support is computed by `combine_support((estimates[key].support for key in chosen), kind=support_kind)`. The function influences the value and curve, but the support decision sees just the input records and a kind. `src/cleverly/_support.py:288–310,322–325` can return the same record when that kind is present. The bounded-difference recognition in `inference/results.py:904–927` affects interval construction without reclassifying a general function. Prefer identifying measured contrasts structurally and making an arbitrary callable experimental with a concrete reason. A user-chosen name or numerical match at one fitted point does not identify a function.

**Prior work.** X162-F1 addressed rowless mediation estimates, and its point of repair is visible at `src/cleverly/estimators/mediation.py:515–528`. Here the row is named and has the kind. X148-F8 and X149-F4 concern malformed callbacks. X182-F2 concerns stale citation names. CDR-008 concerns lost support on transformed repeated longitudinal contrasts. None supplies the present point check.

### Independent point results

[Records 1–5](../runs/C-derived-review/probe.jsonl#L1-L5) enumerate the committed cells and summary targets. They agree with the three rows above. The PAF uses the natural-course mean (`src/cleverly/targets/builtin.py:665–685`). None of the binary targets, property checks, longitudinal ratios, point bootstrap or joint band cells measures the pair contrast.

[Records 6–12](../runs/C-derived-review/probe.jsonl#L6-L12) show arm means 0.5469406161 and 0.3905729936, both supported on T01.binary. Subtraction and native division matched exactly at 0.1563676225 and 1.4003544154. The distinct pair contrast 0.16613847079874425 agreed with the product expression within 1e−10. The two equal-difference witnesses gave 0.28 and 0.16 to rounding. The ordinary difference used MOVER, the ratio used log limits, and the pair used identity limits [0.103036110, 0.229240832]. The pair's support record was identical to the difference's, including the affirmative reason “Row T01.binary covers this configuration.” Only the ordinary learner-rate condition followed. The estimate dictionary said `supported`, with no experimental marker in the display and no warnings. This satisfies the support gate with simultaneous inference off.

### Failed SE diagnostic and resolution

**The raw check failed.** The gradient projection of the public covariance gave L = 0.032087624879563396, while the pair report gave 0.032093006883799034. The relative gap of about 1.68e−4 exceeds the frozen 1e−6 tolerance. This is an incorrect equality to expect from this diagnostic. The technical reference explicitly distinguishes the two calculations (`docs/technical-reference/inference.md:359–365`). The broad quadratic-form sentence in `src/cleverly/inference/results.py:811–816` needs that qualification.

The public covariance scales each row and column by the square root of its own variance multiplier (`inference/results.py:666–691`). The contrast first projects the uncorrected curves, then uses the factor associated with the smaller arm count for the entire variance (`inference/results.py:846–860,895–898`, `inference/influence.py:3003–3034,3084–3092`). Here the treated count 380.541 is smaller than 424.908. The recorded pair multiplier equals the treated multiplier.

The packet is sufficient to check this explanation without a new fit. Let s₁ and s₀ denote the public arm SEs, m₁ = 1.0052556704811908 and m₀ = 1.0047068975797118 their multipliers. Define

```text
A = [(2−2a)s₁]²       B = [(2−2b)s₀]²       t = √(m₁/m₀).
```

The signed cross term in L² is L²−A−B. Replacing the second arm's factor by the shared m₁ multiplies its variance term by t² and the cross term by t. Thus the predicted variance is

```text
A + t²B + t(L²−A−B) = L² + (t−1)(L²−A+t B).
```

Outward bounds from records 6, 7 and 11 give 0.0002730 < t−1 < 0.0002732, 0.0004330 < A < 0.0004333, 0.0006680 < B < 0.0006686 and 0.0010295 < L² < 0.0010298. The predicted increment and the observed squared-SE increment both lie between 3.45e−7 and 3.46e−7. Their difference is below 1e−9 in variance, hence below 4.9e−7 in relative SE after dividing by the sum of the SEs and the reported SE. This accounts for the discrepancy within the original tolerance. The failed raw comparison remains a failure. The calculation reconciles two documented outputs and supplies no calibration evidence.

## Exporting simultaneous bands

**C-113 confirmed as a separate S3 presentation issue.** The support decision for the band is distinct by design (`docs/user-guide/inference.md:265–271`, `src/cleverly/_support.py:4762–4814`). The short summary has its own experimental note (`src/cleverly/estimators/_point_summary.py:487–492`). The frame builds point rows using `estimate.to_dict()` and adds `simultaneous_lower` and `simultaneous_upper` alone (`src/cleverly/estimators/base.py:1516–1532`). The ordinary `support` column belongs to the parameter (`src/cleverly/inference/influence.py:2718–2724`). Bootstrap status, when present, has its own key at line 2789.

[Records 13–16](../runs/C-derived-review/probe.jsonl#L13-L16) use separate fits without any contrast call. Changing only the multiplier, with logit scale and t reference held fixed, changed the live label from supported (Mammen) to experimental (Rademacher). The short summary explicitly marked the latter experimental. The point estimates and point intervals stayed identical and supported. Both frames had the same 15 columns, empty attributes, no captured warnings and exact agreement with the respective four stored endpoints by name. For example, the treated band's exported limits changed from [0.495124524, 0.597759078] to [0.494735294, 0.598133410]. Neither export carried the band status.

The guide locates band support on `result.simultaneous.support` and promises a row label on frames (`reading-output.md:273–282`). This refutes treating the frame as an explicit false supported label on the band. A recipient of the frame alone gets the endpoints and loses the caveat, a seam under audit §5. Add a separate band support field and reason when limits are exported. X148-F2 concerned dose-response row support and X158-F4 concerned the dose-response short summary. Neither addressed point frame band metadata.

## Comparison after independent adjudication

The [auditor's T02.binary records](../runs/C/contrast-review.jsonl#L2-L10) support the same dispositions. The reciprocal of the measured risk-difference interval would extend above 10, while the reciprocal contrast ends at 8.810241. Mapping the RR upper limit 1.818520 through 1−1/RR gives less than 0.451, while the excess fraction ends at 0.458556. The identity intervals therefore cannot inherit coverage by simply mapping the measured confidence sets. The cited stacked and default-band studies give no matching interval for either. My pair example also rules out dependence solely on the difference or solely on RR. The auditor's cap control withdrew the positive label. Its contrast calls were outside the warning capture, so preserve that qualification. My in-sample fit captured the contrast calls. I did not rerun the exact T02 cell.

For C-113, changing band scale in the original and multiplier in the independent run produced the same loss at the same point export code. Retain one finding for this root. EFA-022 has a separate dose exporter, C-111 loses longitudinal endpoints and EFA-046 concerns the underlying band classification. EFA-042 addresses lower-level mediation helpers. None duplicates these point findings. I found no basis to extend either disposition to all estimators, all backends or interval coverage.

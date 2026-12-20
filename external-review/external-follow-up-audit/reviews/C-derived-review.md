# Independent review of point contrasts and band exports

Library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Fresh review from the audit brief, pinned source, documentation and previous audits. I did not read the C auditor's analysis. The coordinator owns GCP execution, retrieval and Git. The decisions below are conditional on the independent records specified in [the brief](../briefs/C-derived-review.md). There is no local or simulated coverage result here.

## Point contrast

**I could not refute the support-scope defect by inspection.** Recommend S1 under audit §§3.3 and 9 if the controls pass. The claim concerns evidence for the interval. No claim of numerical error, bias or undercoverage follows.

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

**Release test.** Use [the independent probe](../probes/C/derived_review.py) and the brief's fixed numerical and evidence checks. Compare against actual CSV target definitions, including the PAF and ratio cells, and read all warnings. A refusal, experimental label, applicable warning or evidence licensing this target defeats the unqualified S1. Missing prerequisites are inconclusive. Limit the example to the observed route.

## Exporting simultaneous bands

**A separate presentation issue, S3 if reproduced.** The support decision for the band is distinct by design (`docs/user-guide/inference.md:265–271`, `src/cleverly/_support.py:4762–4814`). The short summary has its own experimental note (`src/cleverly/estimators/_point_summary.py:487–492`). The frame builds point rows using `estimate.to_dict()` and adds `simultaneous_lower` and `simultaneous_upper` alone (`src/cleverly/estimators/base.py:1516–1532`). The ordinary `support` column belongs to the parameter (`src/cleverly/inference/influence.py:2718–2724`). Bootstrap status, when present, has its own key at line 2789.

The guide locates band support on `result.simultaneous.support` and promises a row label on frames (`reading-output.md:273–282`). This refutes treating the frame as an explicit false supported label on the band. It leaves a seam under audit §5 if a recipient of the frame alone gets the endpoints and loses an experimental caveat that was present in the live result. Test without calling `contrast` at all, change only the multiplier, and require the two statuses and matching limits specified in the brief. If the exported data carries an unambiguous band status, drop this issue. Otherwise add a separate band support field and reason when limits are exported. X148-F2 concerned dose-response row support and X158-F4 concerned the dose-response short summary. Neither addressed point frame band metadata.

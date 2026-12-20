# Fixed public examples | independent preflight

**GO** for one execution of [the brief](../briefs/R-serious-witness.md) at plans `52d0a6942a98dc0c4026ae4349c29050788779e2` and library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Static source and receipt review only. No fits or worker launch.

## Input and target checks

I checked the [printed calls](../../external-follow-up-audit-findings.md), [probe](../probes/R/serious_witness.py), pinned structural result interface and helper sources. All three compressed SHA-256 values match CASES. Each chunk starts at zero with the named cell, library pin and matching helper blob (sn_correct `0a3bfca99829`, plus_pilot `b27d5319cbf4`). I read the first attempts directly.

| Finding | Fixed input | Archive check |
| --- | --- | --- |
| EFA-048 | tail, 73165000 and 74165000 | Four rows, counts 549/461/6/984. Both printed blip intervals round as declared and cover 2 and .7 respectively. |
| EFA-054 | w250, stage 1 block 0 index 0, fit 1992944537 | Lower endpoint .26458727 exceeds .25. |
| EFA-055 | sites26, stage 1 block 3 index 0, fit 3603094041 | Interval [−.03475764, .11256359] includes .06. Responsive sites 4, 5 and 9 (zero-based) contribute 91 of 1092 patients, giving .60 × 91/1092 = .05 in this draw. The population target remains .60 × .10. |

The five-fold GLMs and both point calls match the examples. Point pairing bytes follow plus_main.design in order, including types and site IDs in the clustered case. The digest checks pairing only. The fixed generator, seeds, shape, treatment count and numerical comparisons provide additional checks.

## Acceptance and operation

The probe requires unique named export rows, all four tail names and exactly ate for each point fit. Both surfaces compare estimate, SE and endpoints to the same archived values at absolute and relative 1e−10. The estimate also checks issuance, row, reason, inference and label. The export checks label and the site limits string. The .01 endpoint perturbation exceeds tolerance throughout. Experimental and withheld mutations differ from every accepted baseline. An unchanged baseline must also pass, so unrelated mismatches cannot rescue the controls.

Both empty summaries and the planted ridge export caution challenge the display checks. Prior [display receipts](../runs/E-plus-display/display.jsonl) support those phrases and the semicolon join, on a different draw. Read the returned summaries and frames for additional qualifications as planned. Phrase checks alone cannot establish their absence.

From a fresh clean audit checkout, `bash briefs/short.sh serious-witness "$AUDIT_SHA"` passes the full plans SHA through isolated Python with explicit helper paths. The [wrapper](../briefs/short.sh) pins source, locked dev dependencies and single-thread settings, guards memory, limits the probe to 300 seconds and saves the environment and replay files before checking status, stderr and line count. Require three ordered matched records with all controls rejected. Preserve failures and interruptions without retry. These observations address reproducibility and disclosure only. Leave coverage decisions to the original studies and recounts.

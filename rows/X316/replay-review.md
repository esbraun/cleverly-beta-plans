Merge after fixes. 0 blockers, 0 majors, 1 minor, 0 nits.

# X316 historical replay implementation review

2026-12-24. Static review under guide/step-prompts §5. Plans `ca69a76d4ad5`,
[width plan](width-plan.md) §§3–5, 7–8, [review](width-review.md) and
[incident](early-fit.md). Library `db5a9683934...5d31df34b74` including
`91c81f569f3` and `5d31df34b74`, the latest replay edits through `90b8de50d69`.
S means tests/studies, U tests/unit and L src/cleverly/longitudinal. No
Python, tests, fits, workers, docs checks or studies. This checks the two
replay files. It does not establish a runtime pass or authorize smoke,
recount, registration or a label change.

## Verified, no finding

- S/curve_levels_replay.py:74–151,407–478,485–507,706–723.
  S/point_survival_properties.py:78–89,143–149,277–314,320–340,353–354,
  470–473,514–533,578–585 gives one positive per original interval calibration
  key, indices 0 through 1599, n = 2000. Index 0 uses the labelled
  property_sample stream under 2026106001 per S/evidence/seeds.py:76–80,
  independent of either G17 root. The owner draws the wide frame and fits all
  three plans with both nuisances correct, no simultaneous band, one fold.
  The base and head use identical fitting arithmetic. Only the study learner
  declaration changes here. No learner-class credit or altered study input.
- Checked the top-level manifest slug and both hashes, CSV verdict and loss
  fields, and the 12 field names in the committed Parquet footer against
  S/evidence/properties.py:522–563. The capture checks both confidence bits
  exactly, truth, estimate and SE within 1e-9 times max(1, absolute reference),
  and every original ID. Pairing also checks exact numerical views including
  IC digests, warnings, inputs and retained node arrays. Any drift stops.
- Lines 154–273. For arm 2 at visit two a retained first-visit survivor
  observed now enters even if Y2 = 1. That event contributes one and removes
  the person at three. A survivor reads targeted Q3 for horizon three and
  zero carry for horizon two. This matches L/data.py:4938–4966 and
  L/sequential.py:4095–4189,5076–5090,5255–5269,5656–5659. Only all zero or
  all one skips a fit. Empty masks fail. Unit weights, Kish rows and four
  times the smaller fractional event count match L/_node_widths.py:153–160,
  218–238,422–476. The catalog requires exactly both units per active node,
  7, 15, 23 on base and 7, 15, 31 on head. Neither missing nor extra reads
  get past the checks.
- Lines 276–474,563–593. L/estimator.py:5456–5559,6122–6169,8639–8673,
  10566–10582 and L/_target_descriptors.py:247–301 give nine risks and six
  differences on each of report and repeat, two components per difference,
  no projection. The scored difference has plan order 2, 0, cause index zero
  and visit three. All ratios enter reads, only excess ratios enter the
  overlay. Live answers and support are recomputed. S/curve_levels_recount.py:
  262–393 checks Wald/Wald scope, recorded reasons and open reads separately.
- Lines 510–560,595–809. Boot supplies /run/study-ready. Use a clean pushed
  checkout per pin with its own locked .venv, origin refs containing each pin,
  all five thread caps at one and the absolute head script under -I from
  each side. Include tests/canonical/point_survival/** on both trees. The
  lean checkout here omits the Parquet file, present in both Git trees.
  Use one writable filesystem for output and its parent for hard links.
  Both smoke parts must reach each shard first. Index 1 goes to shard two
  with seven shards. A prefix ending there resumes at 8. Bad stamps, failed
  blocks, holes, duplicates, extra parts and smoke drift stop. Exclusive
  publication and re-verification cover the merge and ordered projection.
  No participant arrays, cloud settings or VM metadata are copied into
  structured fields. Review free text before any checkpoint push.
- U/test_curve_levels_replay.py:15–220 uses synthetic inputs only, with
  controls for mask and target changes, width, identity, altered records,
  failure, provenance, incomplete parts and independent smoke. No worker
  or real owner path. No shared exemptions, plots, public API or docs edits.

## Finding

1. **Minor. S/curve_levels_replay.py:421–428,480–481,769–775.** If a fit
   warns and raises, or a later capture assertion fails, the recorded warnings
   are discarded on unwind. The durable failure keeps just the exception
   class. This stops the census correctly but loses the warning witness
   required by §3, even from stderr since record=True intercepts it. Keep
   the warning list available to the failure writer and record category
   and a sanitized message or digest, with a stage identifier. Apply the
   same sanitation before publishing successful free-text warning fields.
   Exercise a synthetic warning followed by a failure without dispatch.
   S/curve_levels_pilot.py:124–167 already retains caught warnings on failure
   and also carries free text for operator review.

## Remediation

| Finding | Decision | Library change |
| --- | --- | --- |
| 1. Warning records on failure | Adopted | Library `4332c5dfc772`, S/curve_levels_replay.py:408–470,819–820. Each draw, fit and capture stage retains emitted warning categories, counts and SHA-256 message digests even when it raises. A returned fit's own warnings use the same encoding. The checkpoint stores the failure stage and exception class and re-raises. Paired comparisons retain both warning lists. U/test_curve_levels_replay.py:226ff exercises success, a warning before failure and failure during later capture through the checkpoint writer alone. |

Ruff and the whitespace check passed. No Python, test, fit or study ran.
The revised driver changes the declaration digest. Freeze its reviewed pin
before the separate design review and smoke.

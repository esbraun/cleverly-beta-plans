# Fix-7 plan review 3 (rev 3)

**Verdict: amend then implement.**

Plans commit read: `7f2e971` (`rows/Fix-7/plan.md` rev 3; diff against rev 2 at `bf35166`). Code:
cleverly-tmle `305c37c`. Scope: the remediation table of plan review 2 and the text those edits
touched. Unchanged sections were not re-reviewed.

Counts: **0 blockers, 2 major, 4 minor, 3 nits.**

Commands ran from `/home/user/cleverly-tmle` with `PYTHONPATH=. .venv/bin/python`. Scratch was in
`/tmp/claude-0/fix7-review3/` and was deleted after the review. The essential lines are given with
each finding.

## Previous findings

| # | review-2 finding | rev-3 fix | verdict |
| --- | --- | --- | --- |
| 1 | Part E cannot "set `comparison` to the pairing study"; dependants missing | other route: keep `pending_reference="drtmle"` and `PAIRED_ELSEWHERE`, rewrite the module comment | **route correct, incomplete**. `navigation.py:51-54` already records that `adaptive-iptw` "keeps `pending_reference="drtmle"` by the decision recorded in" the study module, so the module comment (`canonical_adaptive_iptw.py:60-64`) is the side that is wrong. Keeping the record keeps the pending-comparators row "ran in the adaptive-iptw-pairing study" (`navigation.py:189-196`), the test `test_method_evidence.py:4450-4462`, and the `drtmle` `failure_bound`. What is left out: `PENDING_REASON` and two other stale texts are written again into the new manifest (new finding 3) |
| 2 | `R_CAL` sized without the second clause | both clauses; prefix-conditional per-cell floor 0.90 sets `R_CAL` from 3,600; diagnosis above 6,000 | **partly**. The procedure follows `guide/studies.md:136-139` in substance. By the helper's model it sets `R_CAL` = **4,400**. As written it cannot be re-run after the regeneration, and the model is not fixed (new findings 2 and 4). The diagnosis trigger is not the guide's (new finding 5) |
| 3 | `refuter-sampled` SE-ratio interval excludes 1, no reading | reading table by direction, sampled row read with I2-F | **partly**. The "below 1" and "contains 1" rows are sound. The "above 1" row has no outcome that fails, and it reads I2-F the wrong way (new finding 1). The 0.99 clause is ambiguous and almost never reachable (new finding 6) |
| 4 | bias family 0.962, not 0.977 | 0.962 quoted | fixed. The `R_LADDER` row still quotes the 80-row 0.977, which is true as labelled (nit 9) |
| 5 | `ate__rate` 0.121 | 0.121, prefix 600 | fixed. (600 × 0.1553 + 600 × 0.0863) / 1,200 = 0.121 |
| 6 | smallest-R tests and `R_RAISED` | tests replaced by family-wise ones, per-row floors kept, `R_RAISED = {}` | fixed. Named in section 3 and as gate rewrites in the PR body |
| 7 | two-look bound only in Part E | stated in Parts B and D | fixed |
| 8 | S1 band reading had no consequence | "under-resolved", no consequence | fixed |
| 9 | Part D 0.91 conditional | 0.911 conditional, 0.873 unconditional | fixed |
| 10 | "15 red cells" | 14 re-declared, 15 regenerated | fixed |
| 11 | Part B mutation at 1,200 | unconditional `p_1200` = 0.719 | fixed |

## R_CAL by both clauses, computed

The model: a prefix of 2,000 draws at the committed reading `(r_p, c_p)` of each of the 31 cells,
taken as the truth (the plug-in). The fresh `m = R - 2,000` draws are centred on it. The combined
SE ratio has SD `(m/R) · r_p · sqrt(1/(2(m-1)) + SE_NOISE²/m)`, and its 99% half width is
`z · r_p · sqrt(1/(2(R-1)) + SE_NOISE²/R)`. This is the spread of `calibration_pass_probability`
(`canonical_full_refit_bootstrap.py:123-175`), with `SE_NOISE = 0.03`
(`test_adaptive_iptw_study_design.py:85`). Coverage is treated the same way. The band row uses
`se_band=(0, 10)` and `se_noise=0`, as `expected_chance_reds` does (`:764-772`).

```
linear  3600 min 0.859 below0.90 1 | 4000 min 0.898 below0.90 1 | 4400 min 0.926 below0.90 0  -> R_CAL 4400
log     3600 min 0.837 below0.90 1 | 4000 min 0.880 below0.90 1 | 4400 min 0.911 below0.90 0  -> R_CAL 4400
prefix bootstrap half width × sqrt(2000/R):  4000 min 0.912 below0.90 0                       -> R_CAL 4000
conditional at 3600 / 4000 / 4400 (linear):
  ey0__known_clustered                 SE CI [0.990, 1.072]  0.859 0.898 0.926
  ey_s__one_step_known_regimes         SE CI [0.932, 1.011]  0.905 0.933 0.953
  ey_s__known_regimes                  SE CI [0.933, 1.013]  0.936 0.957 0.971
  the four ate/or known-arms cells                           0.962 to 0.968 at 3600
no committed calibration cell has an SE interval that excludes 1, or a coverage interval that excludes 0.95
at-target family: 0.977 at 3600, 0.998 at 4400; expected plug-in chance reds 0.58 at 3600, 0.26 at 4400
```

Given their prefixes, the six cells that are green today are all at 0.90 or more at 3,600. The
clustered cell alone holds the second clause up. Its prefix interval contains 1, so this is no
confirmed departure, and extending it is the guide's remedy. `R_CAL` = 4,400 (4,000 under the
bootstrap-width variant), well below the plan's 6,000 diagnosis threshold. Because
`PRIMARY_REPLICATES = R_CAL`, the primary rows and the calibration scenes rise by 22% over 3,600.

## New findings

### 1. Major: the "entirely above 1" reading cannot fail, and it reads the sampled row's I2-F evidence backwards

Evidence:

- In Part D's table, an interval entirely above 1 is "not a defect by itself ... published as
  conservative". Its only route to a defect suspect is "a coverage above 0.99". New finding 6
  shows that route is almost never reached inside the truth gate's SE screen. So no upward
  outcome on any of the six rows is ever diagnosed, and the owner-close condition reads only
  "no row's SE-ratio interval lies below 1".
- For `refuter-sampled`'s `gaussian/ate`, the plan says that an interval above 1 "reads as
  conservative and confirmed by I2-F". The I2-F trials read an SE ratio of 1.015 with coverage
  0.950 (`docs/roadmap.md:626`). That is evidence of calibration, not of conservativeness: on 1,000
  trials their 99% interval is about 0.958 to 1.075. They can confirm a primary reading only where
  the two agree. The 200-draw prefix (1.066 to 1.373) already lies above 1.015, the I2-F value.
- The model of review 2 (log ratio, prefix 200 at 1.197, 800 fresh draws, 99% half width
  `2.576/sqrt(2000)`):

  ```
  true 1.000: centre 1.037  P(lo > 1) 0.140  P(lo > 1.015) 0.034  P(lo > I2-F upper 1.075) 0.000
  true 1.015: centre 1.049  P(lo > 1) 0.313  P(lo > 1.015) 0.109  P(lo > I2-F upper 1.075) 0.000
  true 1.050: centre 1.078  P(lo > 1) 0.808  P(lo > 1.015) 0.550  P(lo > I2-F upper 1.075) 0.003
  ```

  An interval above 1 is a likely outcome (0.14 to 0.31). A real disagreement with I2-F is the
  outcome that should be diagnosed, and the declaration has no reading for it.
- T1 is a correctly specified fit. Its influence-curve SE has no theoretical reason to be
  conservative, unlike the union-model family that `property_verdicts.py:140-150` exempts.

Remediation: declare the sampled row's upward reading against I2-F's interval. If the 1,000-draw
interval overlaps I2-F's 99% interval (or contains 1.015), the row is consistent with I2-F. It is
published as a prefix excursion, with no consequence. If the two intervals are disjoint, the same
configuration disagrees across seeds, and the row is a defect suspect diagnosed before the owner
closes. For the four rows with no independent evidence, state the upward outcome that is
diagnosed, for example an interval entirely above 1.07. Or say explicitly that no upward outcome
is diagnosed and why. Drop "confirmed by I2-F".

### 2. Major: the second-clause design test reads a prefix that the regeneration overwrites

Evidence: the plan has "the design test computes each cell's plug-in pass probability conditional
on its 2,000-draw prefix and takes `R_CAL` as the smallest multiple of 400 ... at which every cell
is at 0.90 or more". The only source of the prefix readings is the committed
`tests/canonical/adaptive_iptw/properties.csv` (`replicates` 2,000). Part E regenerates that file
at `R_CAL` draws. After the merge, the test would read a 4,400-draw "prefix" at R = 4,400, where
`m = 0` and the conditional probability is undefined (the model divides by `m - 1`). Under a
different reading, the test would recompute a different `R_CAL` from the new artifact. Either way,
the gate fails or changes meaning after the run. Part B avoids the same trap by freezing a constant
(`test_rm18_fixed_weights_diagnostic.py:36-46` pattern).

Remediation: freeze the 31 pilot readings in the design test as a constant: cell, `se_ratio`,
`coverage`, the prefix count 2,000, and the source commit of the run that wrote them. Assert
`R_CAL` from that constant. Also assert that the regenerated artifact's first 2,000 draws per cell
reproduce it, or cite the seeds argument (`replicate_seed` depends on the index only).

### 3. Minor: the kept pending record publishes a reason that is now false

Evidence: `PENDING_REASON` (`canonical_adaptive_iptw.py:66-73`) says the pairing runners "have
not run" and that the pairing "change clears pending_reference and comparison". The module comment
keeps it only "because the band-rerun manifest freezes that declaration". Part E rewrites that
manifest, so the reason for keeping it lapses. `manifest.py:428` writes `comparator.reason` from
the record, and `manifest.py:479` checks it. Two other texts are stale in the same way: the
configuration string `"reference": "none yet; the drtmle 538a3a2 pairing runs in
adaptive-iptw-pairing"` (`:1109`) and the README's "Until then `pending_reason` records that the
declared reference sources are a placeholder" (`tests/canonical/adaptive_iptw/README.md:66-68`).
Rev 3 "leaves the record ... unchanged", so the regeneration publishes these false statements
afresh.

Remediation: in Part E, rewrite `PENDING_REASON` to say that the `drtmle` comparison ran in
`adaptive-iptw-pairing`, and that this record keeps it pending so the navigation table points
there. Rewrite the `:1109` string and the README sentence the same way. The new module comment
should not repeat the manifest-freeze rationale. Optionally, add the `PAIRED_ELSEWHERE` exception to
the `pending_reference` comment at `registry.py:185-191`, whose last sentence ("moves this name to
`reference`") the record now departs from.

### 4. Minor: the prefix-conditional model is not fixed, and it moves R_CAL by 400

Evidence: under the helper's spread, the linear and log forms both give 4,400. Scaling the
committed bootstrap half width by `sqrt(2000/R)` gives 4,000 (see the computation above). The plan
names no form. `R_CAL` is result-determining, and the plan says so.

Remediation: declare the model the design test uses. The helper's spread on the linear scale, with
the band row on coverage only, matches `calibration_pass_probability` and the rest of the test.
Quote the result, 4,400, in section 5 and in the `R_CAL` row instead of "3,600 or more". Update the
budget (calibration scenes and primaries +22%), "the primary truth rows rise to 3,600"
(plan line 304) and the README's count.

### 5. Minor: the diagnosis trigger is the 6,000 threshold, not a confirmed departure

Evidence: `guide/studies.md:138-139` says "diagnose a confirmed departure before the declaration".
Rev 3 diagnoses only "if that exceeds 6,000". A cell whose 2,000-draw interval excluded 1 but
which the plug-in could size below 6,000 would be sized past, not diagnosed. No committed cell is
in that state today (0 of 30 SE intervals exclude 1), so the outcome does not change.

Remediation: diagnose before the declaration any cell whose prefix SE-ratio interval excludes 1, or
whose coverage interval excludes 0.95. Keep 6,000 as a cost cap, not as the trigger.

### 6. Minor: "a coverage above 0.99" is ambiguous and almost never reachable

Evidence: the repo's flag is `over_covered = coverage.low > over_coverage_ceiling` (0.99), on the
interval's lower limit (`performance.py:225`), and it is "reported rather than failed"
(`property_verdicts.py:146-147`). The plan does not say whether it means the point estimate or the
lower limit. Under normality, a nominal 95% interval covers 99% only at an SE ratio of
2.576/1.96 = 1.31. That is outside the truth gate's SE screen [0.80, 1.20], where coverage is at
most about 0.981. So the clause can fire only on a row that the gate already fails.

Remediation: name the quantity (`over_covered`, or the point estimate). Say that the SE screen
governs inside the gate and that this clause is a backstop, or replace it with the upward trigger of
finding 1.

### 7. Nit: the readings-table row for the six green cells uses the unconditional figure

The row is headed "whose plug-in pass probability is below 0.90 at 3,600". Given their prefixes,
none of the six is below 0.90 (minimum 0.905). Name the six cells instead. The clustered cell's
"about 0.74" is likewise unconditional. Given its prefix, it is 0.86 at 3,600 and 0.93 at 4,400.

### 8. Nit: "rise to 3,600 too"

Plan line 304 and the README note still say 3,600. With `R_CAL` set by the rule, they should say
`R_CAL` (4,400 by finding 4).

### 9. Nit: the `R_LADDER` row

Review 2 asked for 0.962 in the `R_LADDER` row. The row keeps the 80-row 0.977, which is correct as
labelled. The 0.962 is in the paragraph below. Add it to the row, or leave the row as it is.

## Remediation (plan rev 4)

| finding | outcome | section changed | note |
| --- | --- | --- | --- |
| Part D "entirely above 1" cannot fail | adopted | Part D table | with independent evidence: overlap with its 99% interval, disjoint is a defect suspect; without: whole interval above 1.07 is a defect suspect |
| sampled row read against I2-F backwards | adopted | Part D | read against the I2-F trials' 99% SE-ratio interval |
| second-clause test reads an overwritten prefix | adopted | Part E | 31 pilot readings frozen as a constant table |
| R_CAL model not fixed | adopted | Part E | helper spread with `SE_NOISE`; `R_CAL` = 4,400 |
| diagnosis trigger | adopted | Part E | triggered by a confirmed departure (2,000-draw interval excludes 1); none |
| stale `PENDING_REASON`, `:1109`, README | adopted | Part E comparator | rewritten |
| nits | adopted where they touch the text | | |

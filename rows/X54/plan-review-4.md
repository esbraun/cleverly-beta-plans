# X54 (j) and (k) plan review, rev 2.2

**Verdict: amend then implement.** Rev 2.2 adds the named function review 3 asked for,
`arm_mean_floor`, and its floor rule and tests are right. But the plan still sends S-k and S-k2
through `declared_route` (5.2, "Anchor and above"), and `arm_mean_floor` as specified returns a
floor and a route string, not owners. On the expected outcome, a floor raised above the default,
the reds between the default and $F_m$ are left unowned by the only owners loop the plan names.
The post-run test ("every red is owned, any other red raises") then fails on the outcome the plan
predicts. The remediation review 3 proposed included "Reds below that floor are held under
`X54-estimand-floor`" as part of the new mode, and rev 2.2 did not carry that sentence into 3.2.

Counts: 0 blocker, 1 major, 2 minor, 1 nit.

Reviewer: plan-review subagent, 2026-11-28. This is a narrow repeat review of plan rev 2.2,
section 10 "Rev 2.2", and the text it touched (1.2 item 4, 3.1, 3.2, 4, 5.2, 5.4, 5.5). Code is
cleverly-tmle `141ae71b5` on `claude/project-thread-9wjk78`. Unchanged sections were not
re-reviewed.

## Review-3 findings

| review-3 finding | resolved? | note |
| --- | --- | --- |
| major 1: no named code raises $F_m$ above the default | partly | `arm_mean_floor(verdicts, *, anchor, contrast_floor, ladder)` is named (3.2), with the rule "smallest ladder count above the highest red from which every count passes" and the four constructed cases (15, 30, 40, 8). The anchor-cap mutation fails the 15 case, and the post-run test compares the map with this function. That closes the floor value. The owners of the reds below a raised floor, and the conflict with `declared_route`'s route for the same family, are still open (major 1 below) |
| m1: `clause_one_laws` on `count_passes` | yes, with one leftover | 3.2 moves the split to `declared_route` and `arm_mean_floor`, names both clauses and the "fewer than two shown draws" condition, and tests an ATE-law control with fewer than two shown draws. The columns exist on the summary rows (`paired_se_ratio_ci_upper` on the control, `se_ratio_ci_upper` on the shown-only positive, `shown_draws`). But 5.2 still opens "The verdict composition is a keyword of `few_cluster_floor.count_passes` and `declared_route`", and `arm_mean_floor`'s named first argument is `verdicts`, the folded booleans (m1 below) |
| m2: clause-1 reds on ATE laws unheld above the floor | yes in the text | 5.5 now holds a control red whose only failing condition is clause 1 on an ATE law at every count, and a test pins the owners loop. Today's loop (`few_cluster_floor.py:1834-1846`) sends every red at `count >= anchor` to the chance branch, so the change must go in whichever loop major 1 settles on |
| m3: `point_floor_family` needed whenever $F < 10$ | yes | 1.2 item 4 and 3.1 now list it as required when $F < 10$. 4 has the fit test at `(0.05, 0.95)` against `(0.01, 0.99)` and `"auto"` with a mutation that ignores the bound. `point_floor_family` (`_inference_status.py:244-282`) takes no bound today, so this is new work, as stated |
| N1: name `FEW_CLUSTER_THRESHOLD` | yes | 3.2, 5.2 and 5.4 name it (`_inference_status.py:113`, value 40) as the map value when 39 is red |
| N2: S-k re-projection rule | yes | 5.2: the smoke and pilot re-measure per family, and a projection above 100 CPU-h returns to this thread. "About 12" for the other point families is unchanged, but the rule now catches it |
| N3: "one floor no longer locks a family" | yes | 5.2 reads "the controls no longer force the floor to the default" |

The checks below found nothing:

- **`arm_mean_floor`'s rule.** "Smallest ladder count $F$, at least the contrast floor, from which
  every count passes" already implies the above-the-red clause, and the four test cases are
  consistent with it. A red at 39 returning 40 gives `ARM_MEAN_INTERVAL_FLOORS[f] = 40`, and
  `estimand_interval_floor` and `unmeasured_estimand_status(floor=)` then label every arm mean
  below the t threshold, as 5.4 says.
- **5.4's rows.** The "red at or above the default" row for S-k now ships $F_m$ above the default
  or 40, which matches 3.2. The S-j "support withdrawn" row is untouched and still applies to S-j
  only.
- **Budget and placement.** No rev 2.2 change moves 5.6: 25 + 80 + 10 = 115 CPU-h, and the
  re-projection thresholds (31, 100) are 1.25 times the declared figures.

## New findings

### 1 (major): S-k's raised floor has no owners, and two named functions give it two routes

Evidence. 5.2 ("Anchor and above") still says "`declared_route` runs with `redeclaration=False`
and `counterparts={}`" for the arm-mean cells, and the next sentence hands the floor to
`arm_mean_floor`. On the expected outcome these two disagree.

- `declared_route` (`tests/studies/few_cluster_floor.py:1782-1849`) sets `floor = anchor` for
  any red at or above the anchor not in `counterparts`. With `counterparts={}` that is every such
  red. Its route reads `redeclaration: {counts}` (renamed `support withdrawn: {counts}` by the
  new mode). `arm_mean_floor` returns `raised: {F}` with $F$ above the anchor for the same
  verdicts.
- The only owners loop the plan names is `declared_route`'s (1834-1846). A red at
  `count >= anchor` goes to the chance branch, and with `counterparts={}` its owner is `None`.
  Take reds at 10 and 20 on `ey1` for in-sample TMLE, with 30 and 39 passing. `arm_mean_floor`
  returns 30, and 5.5 says reds "below each family's arm-mean floor" are held by
  `X54-estimand-floor`. But the loop leaves the 10 and 20 rows unowned, and `red_owners`
  (1626-1661) raises on them. 3.2 specifies `arm_mean_floor`'s return as a floor and a route
  string only, so no named code assigns those owners.
- The loop also hard-codes the S-a owner and family prefix (`RED_OWNER = "X54-cluster-floor"`,
  1193; `FAMILY = "few_cluster_reference"`, 72). 5.5 wants `X54-estimand-floor` for S-k and S-k2.

Rev 2.1 made the raised floor the expected outcome (5.2 "Prediction", 9.3), so this is the main
path. The likely failure is not a gate that passes wrongly but a post-run test that cannot pass
on the predicted result. Or an implementer works around it by holding the reds through
`REDECLARED_REDS`, which is the wrong owner and reading.

Fix. In 3.2, have `arm_mean_floor` return a `Route` (family, floor, route, owners) and take the
rows, not the booleans, plus `owner=` (the study's `RED_OWNER`) and `clause_one_laws`. Its owners
loop holds every red below $F$ under the four readings (`red_reading` for a positive,
`CONTROL_READING` for a control). It holds the clause-1-only ATE-law control red at every count
under `control unpowered by law`, and leaves every other red at or above $F$ as `None`. In 5.2,
replace "`declared_route` runs with `redeclaration=False` and `counterparts={}`" with "S-k and
S-k2 read their routes from `arm_mean_floor`, which never reads chance". `redeclaration=False`
then serves S-j only. Extend the constructed-summary test: with reds at 10 and 20 and $F = 30$,
both rows are owned by `X54-estimand-floor`, and a red at 30 is `None`. Add a mutation that holds
reds only below the anchor, which leaves the 20 row unowned and fails.

### m1 (minor): `arm_mean_floor`'s signature and 5.2's first sentence contradict the clause split

3.2 declares `arm_mean_floor(verdicts, *, ...)` and says the clause split "lives in
`declared_route` and `arm_mean_floor` ... from the rows they recompute each control's verdict".
A function that receives `verdicts` (one boolean per cell, as `count_passes` does) cannot
recompute a clause. 5.2's "Laws per cell" bullet still opens "The verdict composition is a
keyword of `few_cluster_floor.count_passes` and `declared_route`" before correcting itself to
`declared_route` and `arm_mean_floor`. Fix: give `arm_mean_floor` the `cells` mapping of
`declared_route` (this is part of major 1's fix), and delete "`few_cluster_floor.count_passes`
and" from 5.2.

### m2 (minor): the "defect diagnosed" branch has no input

3.2 says of `arm_mean_floor`: "A red with a defect diagnosed still goes to diagnosis (5.4, last
row)". The function is pure over the summary rows and has no `diagnoses` argument, so it cannot
take that branch. Under 5.4 the branch is a human step before registration (fix, redeclare,
rerun). Fix: say that `arm_mean_floor` is run on registered rows only after the diagnosis of
every red at or above the default is recorded. A recorded defect blocks registration of the
affected cells instead of feeding the function. Alternatively, add `diagnoses=` and route a red
with a recorded defect to `defect: {counts}` with owner `None`.

### N1 (nit): 10's "Rev 2.2" row for major 1 omits the owners

Once major 1 is fixed, the remediation row should name the owners loop and the `declared_route`
sentence it replaces in 5.2, so a later reader can see why S-k no longer uses the
`redeclaration=False` mode.

**Overall: 1 major finding (0 blockers).**

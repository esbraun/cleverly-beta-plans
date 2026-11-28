# X54 (j) and (k) plan review, rev 2.1

**Verdict: amend then implement.** The rev 2.1 fixes hold in the text they touched, and the
committed code matches 1.2 item 3 and 3.1. One gap remains, and it is a gap in code the plan does
not name. Rev 2.1 now expects an arm-mean floor above the default, but `family_floor` and
`declared_route` cannot produce a floor above the anchor. With `counterparts={}` (the m1 fix),
every red at or above the anchor routes to `redeclaration` or `support withdrawn` with the floor
held at the anchor. The above-default $F_m$ that 5.2 and 5.4 ship has no code path.

Counts: 0 blocker, 1 major, 3 minor, 3 nit.

Reviewer: plan-review subagent, 2026-11-28. This is a narrow repeat review of plan rev 2.1,
section 10 "Rev 2.1", and the text it touched (1.1, 1.2 items 3-4, 3.1, 5.2, 5.4, 5.5, 5.6, 9.3).
Code is cleverly-tmle `141ae71b5` on `claude/project-thread-9wjk78`. Unchanged sections were not
re-reviewed.

## Review-2 findings

| review-2 finding | fix holds? | note |
| --- | --- | --- |
| major 1: clause 2 dropped on the ATE laws | yes in the text | 5.2 gates clause 2 on all four laws and clause 1 on the arm-mean laws, and names two mutations. Where the keyword goes does not work as written (m1 below) |
| major 2: positives at G1's threshold, ladder top, primary | partly | Ladders to 30 and 39, the primary rule with its fallback, the $F_m$ prediction, 9.3 and the budget all hold. The above-default floor they plan for cannot be computed by the named code (major 1 below) |
| m1: committed counterpart has two readings | yes for the chance reading | `counterparts={}` removes the chance reading. Combined with the current `declared_route`, it also sends every red at or above the anchor to the redeclaration branch (major 1) |
| m2: per-law verdict composition not named | partly | `clause_one_laws` is named and tested, but it is placed on `count_passes` too, which sees only booleans (m1 below) |
| m3: "every bound"; transfer consequence | yes for the transfer row; see m3 below for item 4 | 5.4 now returns the family's entry to the default, which needs no mechanism-keyed floor. Item 4's pass branch now needs an unconditional `point_floor_family` change that 3.1 and 4 do not list |
| m4: 1.1 numbers | yes | `plan.md:46` reads 472.6, 131.4, 11,377, 1.31, 1.22, 5.42, 1.16 |
| N1: S-a primary text names 20 | yes | 5.5: "the reading stands, with the floor's value updated in its text" |
| N2: map shape and early start | yes | see "Committed code" below |

The checks below found nothing:

- **Primary rule (5.2).** It is declared, it reads only pilot pass probabilities, and it has a
  fallback. On the review-2 probe, `equal10_arms` `ey1` reads 0.925, 0.938 and 0.933 at J10,
  J20 and J30. `g1_pass_probability` at R = 1,000 gives 0.531 at 0.925 and 0.959 at 0.938, so the
  rule will most likely pick J20, and the fallback (ATE at J10, about 0.946, 0.998) is safe.
- **9.3** now says the expected outcome is an above-default floor for the in-sample families.
- **5.4 transfer row.** Returning the whole family entry to the default is conservative, and it
  needs no new package key.
- **5.6.** 25 + 80 + 10 = 115 CPU-h, and three shards of about 7 h on 4 cores (about 84 CPU-h)
  match the declared 80. See N2 for the per-family split.

## Committed code against 1.2 item 3 and 3.1 (`git show 141ae71b5`)

There is no finding. The commit adds `ARM_MEAN_INTERVAL_FLOORS: Mapping[str, int]` (empty) and
`ARM_MEAN_POINT_ESTIMANDS`. It also adds `estimand_interval_floor(family, *, arm_mean,
longitudinal)`, and `floor_table()` prints an arm-mean clause only where the floor differs from
the default. `unmeasured_estimand_status` takes `floor=`, which defaults to the default floor, so
nothing moves while the map is empty.

`tmle.py` gives each name its own status: the ATE keeps the fit status, `ey0` and `ey1` read
the arm-mean floor through `point_fit_floor_family`, and every other name reads the default.
This covers the pooled and fold-evaluated reports and DR-TMLE, which shares the path.
`longitudinal/estimator.py` gives the static always and never levels (`_static_arm`) the
arm-mean status only when `measured and not data.reports_curve and policy is None`. The
`_refit_bound` replay passes the same family, so the replay still matches the fit. The law
keyword `latent` (default 0.6) is threaded through `informative_mean`, `draw_informative`,
`size_means` and `informative_truth`, as 3.2 says. The 1.2 item 3 sentence "an arm mean below its
floor takes `few_cluster_estimand_plugin`" holds only at or above the contrast floor. Below it the
fit status (`few_cluster_plugin`) stands. That is unchanged behaviour, and 5.2 says so ("never
below the family's contrast floor").

## New findings

### 1 (major): the named code cannot produce the above-default $F_m$ that 5.2 and 5.4 ship

Evidence. `few_cluster_floor.family_floor` (`tests/studies/few_cluster_floor.py:603-617`) starts
at `anchor`, lowers the floor only through counts `<= anchor`, and its docstring says "counts
above the anchor ... never raise a floor". Take a red at 10 with 15 to 39 passing. The loop
breaks at 10 and returns 10, not 15. `declared_route` (1782-1846) then takes every red at
`count >= anchor` whose cell is not in `counterparts` as `uncompared`. It sets
`floor = anchor` and the route to `redeclaration: {counts}`, which 3.2's `redeclaration=False`
mode renames `support withdrawn: {counts}`. The owners loop leaves every red at or above the
anchor unheld. Under 5.2 S-k passes `counterparts={}`, so every arm-mean red at the default goes
down this branch.

5.2 says the opposite: "$F_m$ is set above the default to the smallest count above the red from
which every count passes, and `ARM_MEAN_INTERVAL_FLOORS` ships it". 5.4 ships
`ARM_MEAN_INTERVAL_FLOORS[f] = F_m` above the default. 3.2 names only `redeclaration=False` and
`clause_one_laws`. Since rev 2.1 makes the above-default floor the expected outcome, this is the
main path.

The risk is a post-run gate that passes for the wrong reason. Suppose the implementer wires 4's
post-run test ("`declared_outcome` ... equals the shipped `ARM_MEAN_INTERVAL_FLOORS`") to the
route's floor. The route returns the default, and the declared consequence for a floor equal to
the default is "no entry". The test then agrees with a map that shows an arm mean unlabelled at
a count where it measured red. The `support withdrawn` route string would not change what the
map holds.

Remediation. In 3.2, name a third mode, for example `declared_route(..., raise_above_anchor=True)`
or a separate `arm_mean_floor(passes, *, anchor, contrast_floor, top)`. In that mode a red at or
above the anchor with no defect diagnosed sets the floor to the smallest ladder count above the
highest red from which every count passes. A red at the top count (39) sets
`FEW_CLUSTER_THRESHOLD` (see N1). Reds below that floor are held under `X54-estimand-floor`, and
the route reads `raised: {F_m}`. A red with a defect diagnosed still goes to diagnosis (5.4, last
row).

Test it on a constructed summary with three cases: a red at 10 only gives 15, a red at 10 and 20
gives 30, and a red at 39 gives 40. Add a mutation that restores `family_floor`'s anchor cap, so
the 15 case returns 10 and the test fails. State in 4 that the post-run test compares the map
with this function's output. S-a and S-b keep the current behaviour (default off).

### m1 (minor): `clause_one_laws` cannot live on `count_passes`, and the split must keep the third control condition

5.2 makes `clause_one_laws` "a keyword of `few_cluster_floor.count_passes` and `declared_route`".
`count_passes` (620-641) receives `verdicts: Mapping[(configuration, law, count), bool]`. By the
time it runs, the control's two clauses are folded into one boolean
(`positive["passed"] and control["passed"]`, 1808-1811), so it cannot regate one clause by law.
The split belongs in `declared_route`, which holds the rows. It needs the control row's
`paired_se_ratio_ci_upper` for clause 1 and the positive's shown-only SE-ratio upper end for
clause 2. It also needs the "fewer than two shown draws" condition that `CONTROL_READING`
(1200-1203) folds into the control's `passed`. A recomputed ATE-law verdict that drops clause 1
must keep that third condition. Put the keyword on `declared_route` (and the new mode of major 1)
only. Have the constructed-summary test include an ATE-law control with fewer than two shown
draws, which must still turn the count red.

### m2 (minor): 5.5 leaves the expected clause-1 reds on the ATE laws unheld at and above the floor

5.5 scopes `X54-estimand-floor` to "the cells of the two studies below each family's arm-mean
floor", adds `control unpowered by law` for clause 1 on an ATE law, and ends "A red at or above
the floor is not held". On `equal10` the `ey0` ratio reads 0.89 to 0.91 at every count to J30
(review 2), so its clause-1 control red appears at every count, above the floor included. Under
5.5's last sentence and the owners loop (`count >= floor` gives `None`), those rows are unowned.
The post-run test in 4 ("any other red raises") then fails on a red the plan expects. State that
`control unpowered by law` holds a clause-1-only control red on an ATE law at every count, and
test that the owners loop assigns it above the floor.

### m3 (minor): item 4's pass branch now needs the `point_floor_family` change unconditionally, and 3.1 and 4 do not list it

Rev 2.1's item 4 says an estimated stacked fit "with a bound narrower than 0.01 keeps 10" even
when the fixed-bounds arm passes. Before, `point_floor_family` took the resolved bound
specification only on the red branch. It now takes it whenever $F < 10$. 3.1 does not mention
`point_floor_family` (`_inference_status.py:224-265` in 1.2, now 252-282 after the commit), and
4 has no test of it. Add the change to 3.1 as work that is required when $F < 10$. In 4, add a
fit test: an estimated stacked fit at `g_bounds=(0.05, 0.95)` and $F \le J < 10$ reads the
stacked floor 10, while one at `(0.01, 0.99)` or `"auto"` reads $F$. Add a mutation that ignores
the bound.

### N1 (nit): name `FEW_CLUSTER_THRESHOLD` and the map value for "labelled below 40"

Review 2 asked that 40 be named as `FEW_CLUSTER_THRESHOLD` (`_inference_status.py:113`). 5.2
and 5.4 still say "labelled below 40" without the name or the entry value. With the committed
reader, labelling below 40 requires `ARM_MEAN_INTERVAL_FLOORS[f] = FEW_CLUSTER_THRESHOLD`. Say so
in 5.4.

### N2 (nit): the "other point families about 12 CPU-h" line is thin, and S-k has no re-projection rule

At S-j's measured 0.03 CPU-s per stacked fit, S-k's stacked cells alone come to about 8 CPU-h:
13 counts, 8 law-configurations plus 4 d5 configurations, 6,000 draws. That is before the larger
J30 and J39 fits. In-sample and fold-evaluated add about 2 to 3 CPU-h. "About 12" is plausible,
but the 80 declared is only about 5 above the component sum. Give S-k the rule S-j has: the smoke
re-measures, and a projection above 1.25 times the declared figure returns to this thread.

### N3 (nit): the last sentence of 5.2's "Floor per family" bullet

"With a control on each arm's law (above), one floor no longer locks a family at the default"
is still there beside the new Prediction bullet, which expects a floor above the default. It is
true of the control's power, not of the outcome. Reword it: "the controls no longer force the
floor to the default".

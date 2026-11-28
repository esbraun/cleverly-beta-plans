# X54 (j) and (k) plan review, rev 2.3

**Verdict: implement, with the minor fixes below folded in.** Rev 2.3 resolves review 4's major.
`arm_mean_floor` now takes the summary rows, returns a full `Route` with its own owners loop
under `owner=`, and S-k and S-k2 no longer call `declared_route`. That closes the unowned-red
path on the predicted raised floor. Review 4's m1 and m2 are resolved. One owners test that
3.2 names cannot be constructed, because no red other than a clause-1-only ATE-law control can
sit at or above the $F$ the function itself returns. Two small inputs of the owners loop, the
arm key and the ledger prefix, are left unstated.

Counts: 0 blocker, 0 major, 3 minor, 1 nit.

Reviewer: plan-review subagent, 2026-11-28. This is a narrow repeat review of plan rev 2.3,
section 10 "Rev 2.3", and the text it touched (3.2 `arm_mean_floor` bullet and the clause-split
bullet; 5.2 "Laws per cell" and "Anchor and above"), read against 5.4 and 5.5. Code is
cleverly-tmle `141ae71b5` on `claude/project-thread-9wjk78`. Unchanged sections were not
re-reviewed.

## Review-4 findings

| review-4 finding | resolved? | note |
| --- | --- | --- |
| major 1: S-k's raised floor has no owners; two routes for one family | yes, with one leftover | 3.2: `arm_mean_floor(cells, *, family, anchor, contrast_floor, ladder, owner, clause_one_laws) -> Route`. The owners loop holds reds below $F$ under `owner` with `red_reading` / `CONTROL_READING`, holds the clause-1-only ATE-law control red at every count, and leaves the rest `None`. 5.2 "Anchor and above" now reads "S-k and S-k2 read their routes and owners from `arm_mean_floor` ... which never reads chance", and `redeclaration=False` serves S-j only. The below-anchor mutation fails as intended: with point anchor 10, a loop holding only `count < 10` leaves the 20 row (and the 10 row) unowned, and `red_owners` (`few_cluster_floor.py:1626-1661`) raises. `Route` (1732-1759) has the four named fields, and `red_owners` consumes it unchanged. The leftover is the hard-coded `FAMILY` prefix that review 4's third bullet also named (m3 below) |
| m1: `verdicts` argument and 5.2's `count_passes` sentence | yes | `arm_mean_floor` takes `cells`. 5.2's "Laws per cell" now names `declared_route` and `arm_mean_floor` only. The clause-split bullet names the columns the rows carry (`paired_se_ratio_ci_upper`, shown-only `se_ratio_ci_upper`, shown draws) and keeps the two-shown-draws condition on every law |
| m2: "defect diagnosed" branch has no input | yes | 3.2: the function runs on registered rows only after every red at or above the default has a recorded diagnosis, and a recorded defect blocks registration of the affected cells. This matches 5.4's last row ("fix it, redeclare the affected cells, rerun them only") |
| N1: 10's row omits the owners | yes | The Rev 2.3 row names the owners loop and the replaced 5.2 sentence |

The checks below found nothing:

- **Floor cases and the anchor-cap mutation.** Under `family_floor`'s rule (603-617) with
  anchor 10, a red at 10 only gives 10, so the mutation fails the "15" case as stated. The
  "10 and 20 give 30" and "39 gives 40" cases follow from the rule in 3.2.
- **`red_reading` inputs.** It reads `requested_draws`, `replicates`, `withheld_draws` and the
  shown and SE-ratio intervals (1767-1779). S-k's positives are built from `arm_row`, which
  writes them.
- **5.4 and 5.5.** The "red at or above the default, no defect found" row ships $F_m$ above the
  default or 40, which is what `arm_mean_floor` returns. 5.5's `X54-estimand-floor` scope and
  `control unpowered by law` reading match the loop in 3.2. No rev 2.3 text conflicts with
  either section.

## New findings

### m1 (minor): the owners case "a red placed at 30 is `None`" cannot be built

3.2's owners test reads: "with reds at 10 and 20 and $F = 30$, both rows are owned by
`X54-estimand-floor` and a red placed at 30 is `None`". `arm_mean_floor` computes $F$ itself, as
the smallest count above the highest failing count. A red positive at 30, or a control red on
clause 2, on the two-shown-draws condition, or on clause 1 on an arm-mean law, makes count 30
fail. $F$ then becomes 39 (or 40), and the 30 row is below $F$ and owned. The only red that can
sit at or above the returned $F$ is a control whose sole failure is clause 1 on a law outside
`clause_one_laws`, and that one is held under `control unpowered by law`, not `None`. So the
`None` branch of the loop is unreachable on any input, the stated case contradicts the floor
rule, and 5.5's "Any other red at or above the floor is not held" never applies to S-k or S-k2.

This weakens no gate, because the human diagnosis step of 3.2 and 5.4 is the real guard against a
defect red at or above the default. But an implementer will meet the contradiction in the first
test. Fix: drop the `None` case. Replace it with "a clause-1-only control red on an ATE law at
30 is held under `control unpowered by law`", with a mutation that sends it to `None`. Say in
3.2 that every other red is below $F$ by construction. Alternatively, keep a `None` branch only
for a red at or above the default whose cell is missing from the recorded diagnoses, which gives
the m2 precondition a check.

### m2 (minor): the `cells` key holds one pair per `(configuration, law, count)`, but S-k has two arms

3.2 says `arm_mean_floor` takes "the `cells` mapping `declared_route` takes", keyed
`(configuration, law, count)` to one `(positive, control)` pair (1782-1786). An S-k point cell
has two gated arms, `ey0` and `ey1`, each with its positive and control, and 5.2's "Floor per
family" reads both arms into one $F_m$. With the key as stated, the second arm overwrites the
first. Fix: key `cells` by `(configuration, estimand, law, count)`, or fold the estimand into
the configuration string, and state which. `count_passes` (620-641) then needs every
`(configuration, estimand)` at every count. Add a constructed case where only `ey0` is red, so
that a key that drops the estimand fails.

### m3 (minor): the ledger prefix of an owner's name is not an input

`declared_route` names each red `f"{FAMILY}/{row['cell']}"` with
`FAMILY = "few_cluster_reference"` (72, 1834-1840). Review 4's major named this together with
`RED_OWNER`. Rev 2.3 adds `owner=` but leaves the prefix out, and `family=` is the floor family
(`Route.family`, for example `tmle_in_sample`), not the property-cell family of the study
record. If S-k's `StudyRecord` publishes its cells under another family key, the owners names
will not match the ledger's red rows. Fix: add a `prefix=` (or `cell_family=`) argument set from
the study module's family constant, or state that S-k and S-k2 publish under `floor.FAMILY`, as
`few_cluster_floor_tmle.py:104` does.

### N1 (nit): the recorded diagnoses have no named home

3.2's precondition ("after the diagnosis of every red at or above the default is recorded") names
no structure for the record. S-a uses `NO_DEFECT_DIAGNOSES`. Name the S-k equivalent so that the
post-run test can assert the precondition before it compares `ARM_MEAN_INTERVAL_FLOORS` with the
function.

Outside scope, not counted: the last bullet of 5.5 can require $F_m$ above 10 for in-sample
`LTMLE` (S-a's primary not reproduced) when `arm_mean_floor` returns 10 or less. The post-run
test compares the map with the function's output alone. One sentence saying which of the two
governs, and how the test reads the override, would keep that test passable on that branch.

**Overall: No blocker or major findings (3 minor, 1 nit).**

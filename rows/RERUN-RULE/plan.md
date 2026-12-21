# When a registered study reruns

Rev 1, 2026-12-21. Owner: thread "Tighten when studies get rerun". Asked by Eric 2026-12-21
20:48Z: "we only want to rerun studies if we have strong reason to believe the previous
successful run is false or a change can fix a study. we dont rerun just if a change might move
it." And 20:49Z: the change cascades across cleverly-tmle and the plans repo, and shows in how
studies are registered and flagged.

## 1. The problem

Every rule today keys a rerun to whether a change *can move* a study's records:

- cleverly-tmle `CLAUDE.md` ("Regenerate only the studies whose results a result-determining change
  can move"), `testing-strategy.md` ("Choose affected studies": an estimand, variance, targeting
  ... path means "regenerate every registered row that evaluates the path"), `contributing.md`,
  `method-benchmarking.md` ("What makes a study stale", "A rerun that follows the code"),
  `pull-requests.md` (an implementation PR names every study on the changed path);
- plans `guide/science.md` ("Defects found along the way"), `guide/step-prompts.md` (remediation:
  "When the fix moves a registered study's results, regenerate that study");
- the consolidated re-run (`rows/X151/fixes/regen/screen/plan.md`), where Eric chose a replay check
  on 2026-12-20: any byte that differs at K = 2 sends a study to the run. The dry pass sends 126 of
  204 studies, about 1,700 to 2,100 core-h before the audit rows add theirs;
- cleverly-tmle #1232 (open), which marks 62 records **Rerun pending** because the shipped interval
  shape changed after they ran.

Examples of what "can move" catches: `clustered-cross-fitted-ltmle` reruns because a standard error
went from 0.040561 to 0.040641 (0.2%); `few-cluster-adaptive-learners` (376 core-h) reruns though it
is `reporting` and licenses no support row or label; about 57 passing longitudinal studies rerun
because their Wald intervals are now formed on the logit scale.

## 2. The rule

A registered study keeps its result until there is a reason to rerun it. There are two reasons,
and only two:

1. **Fix.** A change is meant to fix the study: it targets a red cell, a row in the red-cell owners
   table, a failed comparator agreement, or a withheld or experimental label that the rerun's
   evidence would lift. The rerun shows whether the fix worked.
2. **Invalidated.** There is strong reason to believe a passing verdict is false for the code that
   ships now. Strong reason is one of:
   - a defect in what the study measured that its verdict could depend on: a wrong truth (beyond
     Monte Carlo error), a wrong comparator or reference, a seed collision, a cell that measured the
     wrong thing, a variance or influence-curve error in the gated path;
   - a change to the gated estimator whose effect on the gated statistic at the study's n is
     first-order (comparable to the verdict's margin), argued from theory;
   - a probe (below) that projects a failed verdict.

"The change can move it" is not a reason. These never cause a rerun on their own: seeding and
solver order, refactors, library-version float drift, a new warning or status column, a change of
interval shape that is asymptotically equivalent (range-logit, MOVER, skew-t in place of Wald) on
a verdict that passed with margin, a truth recomputed within its Monte Carlo error, a performance
change, and anything in a study that licenses no label (a `reporting` study is read as dated
information).

**A refusal or withheld inference is not a rerun either.** When the library now refuses a fit or
withholds an interval the study measured, the claim follows the code: the support row drops what
the library no longer ships. No compute is spent measuring a route that no longer exists.

**The probe**, when theory does not settle it: fit the gated cell paired at the old and new code on
the study's own law, n and seeds, at most about 2 core-h (a few hundred replicates). Add the paired
shift to the committed statistic. Rerun when the projected value fails the study's declared
reading, or when the shift is significant and larger than half the committed distance to the
reading's edge. Otherwise the result stands. The probe and its reading go in the PR body.

**Who decides.** The row that makes the change classifies each registered study on its changed path
as *rerun* (with its reason), *stands* (with the judgement: theory, probe, or no label), or
*unaffected*. Its implementation review checks every classification and may ask for a probe. When
nobody has evidence either way, the result stands: Eric's compromise is that a possible move alone
does not buy compute.

## 3. How a study is flagged

Two flags, each with its own ledger. `tests/canonical/reruns-pending.md` keeps the `rerun pending`
rows as today; a new `tests/canonical/recorded-before.md` (checked by
`tests/unit/test_recorded_before.py`) holds the `stands` rows. Two files, not one renamed one, so
open PRs that touch the pending ledger (#1232) do not conflict.

| status | meaning | what a reader sees |
| --- | --- | --- |
| `rerun pending` | a rerun reason holds (fix or invalidated) and an owner is named | as today: a **Rerun pending.** note on the method-evidence section, the grid row's limits, every citing page, and the limits of each label the study licenses (`RERUNS_PENDING`) |
| `stands` | a later change can move the record, but no reason to rerun holds | a one-line **Recorded before** *change*. note on the method-evidence section naming the change, what it can move, and why the verdict stands. Labels, verdicts and the grid row are unchanged |

Both rows pin the manifest's sha256 and drop out when a regeneration writes a new manifest. A
`stands` row names no owner and no fix, and never by itself puts a study in a run. A study is never
in both ledgers: a rerun reason moves it to the pending ledger. A refit test of a listed study asks
`is_dated` (true for either ledger) and expects the refit to differ.

Draft: cleverly-tmle branch `claude/project-thread-s7rizi` (ledger, gate test with a checked
witness both ways, dev docs, `CLAUDE.md`, `provenance-revisions.md`); plans branch of the same name
(`guide/studies.md` "When a study reruns", `science.md`, `step-prompts.md`, `decisions.md`).

## 4. How a study is registered

- A rerun's declaration commit and its registration PR name the reason: *fix* (the red cell, owner
  row, comparator check or label it targets) or *invalidated* (the defect, theory or probe). The
  method-evidence page's run line says the same in one sentence.
- An implementation PR's "Studies" section lists the studies on the changed path in the three
  classes above, with the judgement for each *stands* row, instead of "every study that evaluates
  the changed path" with a regeneration command each.
- A row may still merge code before its rerun, as today, with a `rerun pending` row and an owner.

## 5. What it does to current work

Numbers are a first pass from `rows/X151/fixes/regen/inventory.md` and `screen/plan.md`; step R3
confirms each study.

| set | today | under the rule |
| --- | --- | --- |
| X151 F5/F1 fix targets (the `MUST` red keys: few-cluster-point-estimands, few-cluster-arm-means, floor and fold studies, case-control, adaptive-iptw-pairing, ...) | rerun, about 1,260 core-h | rerun (fix) |
| main's ledger rows: two-phase-tmle, clustered-few-cluster-tmle | rerun | likely rerun (invalidated: the leverage correction is first-order at few clusters); confirm |
| few-cluster-adaptive-learners | rerun, 376 core-h | stands: `reporting`, licenses no label |
| OVB studies, riesz-weak-overlap, riesz-point ("unconditional") | rerun | stands unless theory or a probe says otherwise (the OVB replay was equal) |
| the other X151 directories (about 60, about 390 core-h, e.g. the 0.2% SE move above) | rerun | stands, unless a study's margin is thin enough that a probe projects a fail |
| #1232's 62 records: 58 interval-shape | Rerun pending | stands, except a coverage verdict inside about 1 point of its floor, which gets a probe |
| #1232: long-horizon ltmle/sdr/categorical, learner-assessment-longitudinal (now withheld), structural-nested-mean (now refused) | Rerun pending | no rerun; their support rows drop the withheld or refused claims |
| #1232: shift-policies, point-shift-learned-density (truth moved) | Rerun pending | rerun only if the truth moved by more than its Monte Carlo error |
| audit rows X184-X309, class M and C | join the run when their fix lands | each row classifies its studies under the rule in its own PR |
| the replay screen at C, `hunks` audit, A/A replay | gate of the run | dropped; the run list is the rerun-pending rows |

Expected: the consolidated run falls from 126 studies to roughly 20-30, and from about 2,000 core-h
plus the longitudinal set to about 1,300-1,500 core-h, almost all of it the few-cluster fix targets
Eric already chose constants for. The final replay and its audit go away.

## 6. Steps

| # | step | repo |
| --- | --- | --- |
| R1 | this plan; Eric's decision card | plans |
| R2 | cleverly-tmle PR: the `recorded-before.md` ledger, its gate test and `is_dated`; reword `CLAUDE.md`, `testing-strategy.md` ("Choose affected studies", "Targeted reruns" intro), `method-benchmarking.md` ("What makes a study stale", "A rerun that follows the code"), `contributing.md`, `pull-requests.md` (the three classes) | cleverly-tmle |
| R3 | classify the 126 + 62 studies under the rule (theory first, probes only where margins are thin); hand the list to the consolidated re-run thread and to #1232's thread, which rewrites #1232 as `stands` rows | plans, then cleverly-tmle via #1232 |
| R4 | plans PR: `guide/studies.md` (new section "When a study reruns", and "Be choosy about reruns" folded in), `guide/science.md` ("Defects found along the way"), `guide/step-prompts.md` (remediation and design-review prompts), `guide/decisions.md` (this decision), the consolidated plan's scope, `audit-map.md` classes | plans |
| R5 | project instructions: the coordinator replaces the "Studies" sentence below once Eric approves | project settings |

Proposed project-instructions text, added to "Studies" after "Seeding-only changes never trigger
study reruns.":

> Rerun a registered study only for one of two reasons: a change is meant to fix it (a red cell,
> owner row, failed comparator check, or a label the rerun would lift), or there is strong reason to
> believe its passing result is false for the shipped code (a defect in what it measured, a
> first-order change argued from theory, or a cheap paired probe that projects a fail). A change that
> merely can move a study's numbers is not a reason: record it as a "Recorded before" note and keep
> the result. When in doubt, the result stands.

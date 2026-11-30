# X130 plan review 22 (rev 28)

**Verdict: revise, minor findings only.** No blockers and no majors, so once the findings below
are fixed the loop ends without another review (`guide/process.md`, "Repeating a review"). Rev 28
fixes all six findings of review 21 in substance. The continuous-dose refusal is correct in code.
The vector-treatment test that failed in CI now passes, and the new unit test pins the scalar
case. The plan only partly records the refusal: section 6's capability table still marks
`learners` and the ladder "supported" on every `point` TMLE fit, and section 1's Part B paragraph
does not say that Part B takes those tools over. A few Part A passages outside the places
review 21 named still describe the withdrawn plasmode or the refusal path that rev 28 replaced.

I read rev 28 (`b379f87b`) and `git diff HEAD~1`, review 21 and its remediation table, and
`guide/process.md` ("Repeating a review", "Revising a plan"). For Part A's coherence I re-read
these parts of the plan: sections 1, 2.3, 2.6, 3, 4 (tests 13 to 20), 5 (the rev 27/28 notes, the
entry rules, True status, cells 2 and 3, the budget), 6, 7 and 8. The cleverly-tmle change was
uncommitted when I started, and the coordinator then committed it as `7985d4f7` with the same six
files and content. I read it there.

Reviewer: Opus plan review, 2026-11-30.

Counts: **0 blockers, 0 majors, 2 minors, 3 nits.**

## Review 21's findings

| finding | rev 28 | fixed in substance |
| --- | --- | --- |
| M1 (P-slow's direct simulation never ran; it needs `n = 4000`) | The governing paragraph, section 5's note and the budget now name P-slow's direct simulation on L1 at both `n` as Part A's. "Served cell 1 only" no longer covers `n = 4000`. The budget has a new row of 4,000 fits and about 1 CPU-h. | yes. The totals hold: 196,000 + 4,000 + 1,350 is about 201,000 fits, and 25 + 1 + under 1 is about 26 CPU-h. |
| m1 (cell-1-only text inside Part A sections) | 2.6 now has Part A's signature, checks and plot. The first refusal bullet names only `learners()` and the tuple, refused by `_refuse_learner_tools`. Tests 17 and 19 are marked. The True status bullets are listed as A3's record, entry rules are given in one line each, and the heading is renamed. | yes for every passage named. 2.6 matches `_learner_assessment.py` (`estimand=`, no `n_replicates` or `learned_law`). Similar passages that review 21 did not name are left (m2 below). |
| m2 (Franklin orphaned) | The entry is restored in `docs/references.md:2422` and names `plasmode` only. Section 7 says so. | yes. The citation at `validation-methods.md:3506` resolves again. |
| m3 (review 20's N4 row) | The row now says "deferred" and names the cell 1 functions. | yes |
| N1 (the `n = 4000` fail) | Seed 302, rough generator, +0.38 (0.28 to 0.48), right sign | yes. This matches review 21's +0.379 (0.277, 0.481). |
| N2 (population path; base refits) | The population path is "planned and never written". A budget row adds about 1,350 base refits. | yes |

## The continuous-dose refusal

What holds:

- **Code.** `learner_tools_refusal` (`_learner_refusals.py`) checks `data.has_arms` on the point
  family after the non-TMLE redirect and the later-part gaps. `has_arms` is
  `treatment_kind == "discrete"` (`causal_data.py:1214-1222`), which is false both for a dose and
  for a vector with a continuous component. A categorical or all-discrete treatment still runs.
- **One function answers every surface.** `learners()` (`_learner_assessment.py:1214-1218`), the
  tuple `subset_fraction` (`refute.py:1131-1141`, a request rule that runs before the family
  rules) and the capability row (`assessment.py:1418-1433`) all call it, so a row and a raise
  cannot disagree. The new test pins all three on `KINDS["shift"]`.
- **The CI failure.** `test_h1_every_reader_of_a_vector_result_equals_its_scalar_reading` calls
  `diagnostics.learners()` with no arguments on the vector fit and on its scalar reading (a
  continuous dose). Before this change both returned assessments, and those assessments drew
  different share subsamples, which gave "(84,) numbers against (76,)". Now both raise
  `CapabilityError`, which satisfies line 764 (`issubclass(value, CapabilityError)`) and line 765
  (both error). The capability rows of the two fits carry the same text, because the family string
  is the same. I ran the test: 2 passed in 4.5 s. It is also a fast nonzero witness for the vector
  branch, since removing the guard makes it fail again ("returns on the vector only" / refuses the
  scalar only).
- **Docs.** `scope-and-refusals.md`, `nuisance-learners.md` and `methods-learners.md` state the
  refusal. Plan section 1 states it, with the text the code emits.

What is missing is m1 below.

## m1 (minor). Section 6, section 1's Part B paragraph and the roadmap's Part A row do not carry the dose refusal

Location: section 6's table, row "`point`: `TMLE`, presets, `CTMLE`, `DRTMLE`"; section 1, "Part
B, continuous treatments, observation processes and clusters"; cleverly-tmle `docs/roadmap.md:1525`.

- Section 6 is the plan's per-method capability answer. It says `learners` is "supported (Part A;
  tests 14 to 16)" and the ladder is "supported (test 13)" on every point TMLE fit. The only cell
  that refuses "continuous dose ... until Part B" is in the `learned_plasmode` column, which is A3's
  record. A reader of section 6 cannot learn that both Part A tools refuse a dose.
- Section 1's Part B paragraph lists only the learned-law pieces and the two density checks. Since
  rev 28 Part B must also run drift, the gap, the swaps, calibration and the ladder on a dose fit,
  and remove the refusal. "Parts B, C and D drop their learned-law pieces until A3 lands, and keep
  the other tools" assumes Part B has other tools without naming them. With A3's learned law
  withdrawn, those tools are most of Part B's dose work. Part B's plan revision needs this scope
  written down.
- `roadmap.md:1525` says Part A covers "point-treatment TMLE fits", and row (B) says "the tools for
  a continuous treatment". That is consistent, but row (A) would read correctly with "of a binary
  or categorical treatment", as `nuisance-learners.md` and `methods-learners.md` now say.

Fix: in section 6, say "binary or categorical arms" in the `learners` and ladder cells of the
point TMLE row, and add "continuous dose, alone or in a vector: refused `IMPLEMENTATION_GAP` X130
until Part B (test 17)". In section 1's Part B paragraph, add "and runs `learners()` and the ladder
on a dose fit, which Part A refuses". Make the one-phrase edit to the roadmap row in the
implementation.

## m2 (minor). Part A passages outside review 21's list still describe the withdrawn plasmode or the old refusal path

These passages are in Part A's own sections and carry no A3 marker:

- **Section 2.3** (drift, "What it reads and what it cannot"). The quoted reading still says "the
  learned plasmode and the swaps are the checks for that". The code prints "the swaps are the ..."
  (`_learner_assessment.py:82`). The plan quotes a sentence that a user can no longer see.
- **Section 3's table.**
  - The `refute.py` row puts the tuple's non-TMLE refusal in "eligibility next to
    `_validate_plasmode_eligibility`". Section 1 (rev 28) and the code (`refute.py:1131`, rule
    `learner_tools` at `:1952`) place it in `_refuse_learner_tools`.
  - The `assessment.py` row describes the `learners` row as carrying only the non-TMLE redirect.
  - The table has no row for `_learner_refusals.py`, the module that now holds every refusal of
    the learner tools, dose included, or for `_subsample_ladder.py`.
  - The `tests/docs_map.py` row says "the two new modules". `docs_map.py:596-598` lists three.
  - The rev 27 note marks the withdrawn modules' rows as a block. The `refute.py` row, however,
    mixes A3's parts with Part A's (the tuple `subset_fraction` and `_subset_record`), so the
    blanket note cannot tell which half is Part A's.

Fix: change 2.3's quote to the shipped sentence. In section 3, split the `refute.py` row into
Part A's ladder and `_refuse_learner_tools` and an A3's-record line for `learned_plasmode`. Add
rows for `_learner_refusals.py` (the one refusal function, with the dose rule) and
`_subsample_ladder.py`. Make the `docs_map` row say three modules.

## N1 (nit). "Clear at both `n`" contradicts Part A's one-line entry rules

True status still opens with "A pipeline enters the study only when its status is clear at both
`n`", and the bullet "`n` in {1000, 4000}" is unmarked. Rev 28's entry rules read P-ok, P-ins and
P-mis at `n = 1000` only. P-par has a direct simulation at `n = 1000` only, and its entry line,
"its bullet below", points to a bullet that gives no entry rule. Say that for Part A "both `n`"
applies to P-slow's entry (i) only, mark the `n` bullet to match, and give P-par a one-line rule
(for example "reference for cell 2; its SE ratio is printed, no entry rule").

## N2 (nit). Section 7 assigns [10] to A3

"Sources [1] to [6] and [9] to [10] are A3's record". [10] (Gneiting, Balabdaoui and Raftery: the
probability integral transform) is Part B's calibration source, as section 1 and the source table
say. It is not the learned plasmode's. Write "[9] are A3's record; [10] is Part B's".

## N3 (nit). The refusal list in section 1 interleaves Part A and A3

The dose bullet (Part A) sits between two A3 bullets. The LTMLE/Part D bullet (Part A) is followed
by four bullets that are A3's record: the two smoothing bullets, `LearnedLaw(effect=...)` and the
generator bullet. Only a lead-in sentence that names "the bullets on `learned_plasmode` and
`LearnedLaw`" marks them, and the smoothing and generator bullets name neither. Either move the A3
bullets under one "(A3's record)" sub-list, or prefix each one as the third is prefixed.

The refusal text "refuses a continuous-treatment fit: the learner tools for continuous-treatment
are Part B of X130" also reads awkwardly, because `_gap` uses its family argument as a noun.
Passing "continuous-dose" as the label would not help. A label such as "continuous treatment"
(no hyphen), or a dedicated sentence, reads better. Change the plan's quoted text with it.

## Not reopened

The withdrawal, `L = 0.8` and drift as a reading if P-slow does not qualify are taken as decided.

## Commands

```
cd /home/user/cleverly-beta-plans
git log --oneline -3; git diff HEAD~1 -- rows/X130/plan.md rows/X130/plan-review-20.md rows/X130/progress.md
sed -n 40,80p rows/X130/plan.md; sed -n 95,260p rows/X130/plan.md; sed -n 600,615p rows/X130/plan.md
sed -n 727,776p rows/X130/plan.md; sed -n 872,935p rows/X130/plan.md; sed -n 990,1110p rows/X130/plan.md
sed -n 1325,1465p rows/X130/plan.md
cd /home/user/cleverly-tmle
git show 7985d4f7          # identical to the working-tree diff first reviewed
grep -n "def has_arms" -A10 src/cleverly/data/causal_data.py
grep -rn "learner_tools_refusal\|_refuse_learner_tools" src --include=*.py
sed -n 1418,1433p src/cleverly/assessment.py; sed -n 1125,1141p src/cleverly/validation/refute.py
grep -n "converges to the wrong" src/cleverly/validation/_learner_assessment.py
sed -n 735,775p tests/unit/test_point_vector_treatment.py; sed -n 519,544p tests/unit/test_point_vector_treatment.py
grep -n "_learner_refusals\|_subsample_ladder\|_learner_assessment" tests/docs_map.py
grep -rn Franklin docs --include=*.md; sed -n 1517,1532p docs/roadmap.md
source .venv/bin/activate
pytest -q -n auto --dist loadgroup tests/unit/test_learner_assessment.py tests/unit/test_refusal_test_names.py   # 36 passed
pytest -q -n 2 tests/unit/test_point_vector_treatment.py -k test_h1_every_reader_of_a_vector_result_equals_its_scalar_reading   # 2 passed, 4.5 s
pytest -q -n auto --dist loadgroup tests/unit/test_capability_row_sweep.py tests/unit/test_mtp_route_operations.py -k "learners or shift or dose or mtp"   # stopped unfinished after about 10 min, no output; the coordinator reports the contract and learner suites passing (3708) at 7985d4f7
```

## Remediation (rev 29)

| finding | action |
| --- | --- |
| m1 | Adopted. Section 6 splits the point TMLE row into arm-coded (supported) and continuous-dose (refused until Part B) rows; section 1's Part B says it lifts the dose refusal; the roadmap's Part A row says "binary or categorical treatment" (cleverly-tmle 39738939). |
| m2 | Adopted. Section 2.3's quoted sentence matches the shipped one (the swaps only); section 3's `refute.py` row states Part A's ladder and request rule and marks the plasmode parts as A3's record; `_learner_refusals.py` and `_subsample_ladder.py` gain rows. |
| N1 | Adopted. True status says Part A's entry rules govern at `n = 1000`, with P-slow alone at `n = 4000`; P-par's entry rule is stated. |
| N2 | Adopted. Section 7 calls [10] Part B's. |
| N3 | Adopted. Part A's refusal bullets come first, then A3's record; the refusal text reads "refuses a fit with a continuous dose: the learner tools for a continuous dose are Part B of X130" in the code (39738939) and the plan. |

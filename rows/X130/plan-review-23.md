# X130 plan review 23 (rev 29)

**Verdict: revise, minor findings only.** No blockers and no majors, so once m1 and N1 are fixed
the loop ends without another review (`guide/process.md`, "Repeating a review"). Rev 29 fixes
all five findings of review 22 in substance. The code change (cleverly-tmle `39738939`) emits the
text the plan quotes. Two lines of section 3 that review 22's m2 named are still stale, and the
pointer rev 29 added under True status names the wrong place.

I read rev 29 (`271f4cff`) and `git diff HEAD~1`, review 22 and its remediation table, and
`guide/process.md` ("Repeating a review", "Revising a plan"). For Part A end to end I read the
governing paragraph, section 1 (What ships, What is refused), section 2.3's quote, section 3,
section 5's rev 27 note, entry rules and True status, section 6's table, and sections 7 to 9.
In cleverly-tmle I read `git show 39738939` and `_learner_refusals.py`, and ran the learner
assessment unit tests.

Reviewer: Opus plan review, 2026-11-30.

Counts: **0 blockers, 0 majors, 1 minor, 3 nits.**

## Review 22's findings

| finding | rev 29 | fixed in substance |
| --- | --- | --- |
| m1 (dose refusal missing from section 6, section 1's Part B, the roadmap) | Section 6 splits the point TMLE row into an arm-coded row and a continuous-dose row. Section 1's Part B paragraph says Part B lifts the refusal. `roadmap.md:1525` says "of a binary or categorical treatment" (`39738939`). | yes. The dose row refuses `learners` and the ladder until Part B and keeps the scalar `subset`, which matches `learner_tools_refusal` and the request rule. |
| m2 (stale plasmode and refusal-path passages) | 2.3's quote matches `_learner_assessment.py:82`. Section 3 splits the `refute.py` row into Part A's half and A3's record, and adds rows for `_learner_refusals.py` and `_subsample_ladder.py`. | partly. The `docs_map.py` row and the `assessment.py` row are unchanged (m1 below). |
| N1 ("clear at both `n`") | True status gains a parenthetical: Part A's entry rules govern at `n = 1000`, and P-slow alone reads `n = 4000`. P-par gets an entry rule in the entry list and in its bullet. | yes. The parenthetical points to the wrong place (N1 below). P-par's rule ("inside its band, as for P-ok") fits phase 0's SE ratio of 1.048 and the `R = 2000` at `n = 1000` that section 5 already states. |
| N2 ([10] assigned to A3) | Section 7: "[9] are A3's record, and [10] is Part B's". | yes |
| N3 (refusal bullets interleaved; awkward text) | The two Part A bullets now come before the lead-in, and every bullet after the lead-in is A3's. `_gap` takes a `subject`, and the code emits "<what> refuses a fit with a continuous dose: the learner tools for a continuous dose are Part B of X130." | yes. The plan quotes the same text. No test or doc quoted the old text (grep in `src`, `tests`, `docs`), and `test_learner_assessment.py` passes (34). |

## m1 (minor). Section 3 still has two stale rows from review 22's m2

Location: section 3's table, rows `tests/docs_map.py` and `src/cleverly/assessment.py:542`.

- The `docs_map.py` row still reads "the two new modules join the validation area". Review 22's
  fix asked for "three modules", and `docs_map.py:596-598` lists `_learner_assessment.py`,
  `_learner_refusals.py` and `_subsample_ladder.py`. The remediation table does not mention this
  part of the fix.
- The `assessment.py` row still ends "the `refute` interpretation text names the new test". The
  new test is `learned_plasmode`, which is A3's record. The rev 27 note above the table does not
  list `assessment.py`, so a reader takes this clause as Part A's. The row also gives the
  `learners` capability row only the non-TMLE `API_REDIRECTION`. The row resolves through
  `learner_tools_refusal`, which also gives the later parts' gaps and the dose gap. The new
  `_learner_refusals.py` row says this, but the two rows disagree.

Fix: write "the three new modules (`_learner_assessment.py`, `_learner_refusals.py`,
`_subsample_ladder.py`)". In the `assessment.py` row, say that the `learners` row takes its record
from `learner_tools_refusal`, and mark the interpretation-text clause as A3's record or delete it.

## N1 (nit). The True status pointer names the wrong place

The parenthetical says "the entry rules after the 'Laws and pipelines' note govern". The entry
rules ("Part A's pipeline entry rules, one line each") come after section 5's rev 27 note and
before the `### Laws and pipelines` heading. Write "the entry rules under section 5's rev 27 note"
or "Part A's pipeline entry rules above". This needs a change, because the pointer as written
sends a reader to the wrong place.

## N2 (nit, no change needed). Leftover redundancy in the reordered lists

- In section 6's arm-coded row, the `learned_plasmode` cell still lists "continuous dose ...
  refused until Part B". The row now covers binary and categorical treatments only. The column is
  A3's record, so this is harmless.
- In "What is refused", every bullet after the lead-in is now A3's, so the "(A3's record.)" prefix
  on the structure bullet is redundant. The lead-in names only "the bullets on `learned_plasmode`
  and `LearnedLaw`", but its position now makes the scope clear.

## N3 (nit, no change needed). History parentheticals

Rev 29 adds "(rev 29: the learned plasmode left the sentence with the tool)" in 2.3, "(rev 29)" in
section 3, and "(Rev 29: ...)" under True status. "Revising a plan" keeps history in git, but the
plan already uses rev tags this way throughout, and these tags state current facts. Leave them,
or drop the 2.3 one at the next revision.

## Not reopened

The withdrawal of the learned plasmode from Part A, the continuous-dose refusal until Part B,
`L = 0.8`, and drift as a reading if P-slow does not qualify are taken as decided.

## Commands

```
cd /home/user/cleverly-beta-plans
git log --oneline -3; git diff HEAD~1 --stat
git diff HEAD~1 -- rows/X130/plan.md rows/X130/progress.md
sed -n 20,80p guide/process.md; cat rows/X130/plan-review-22.md
sed -n 180,245p rows/X130/plan.md; sed -n 750,800p rows/X130/plan.md; sed -n 880,905p rows/X130/plan.md
grep -n "^#" rows/X130/plan.md; grep -n "P-par" rows/X130/plan.md
sed -n 925,940p rows/X130/plan.md; sed -n 1100,1112p rows/X130/plan.md; sed -n 1285,1310p rows/X130/plan.md
sed -n 121,140p rows/X130/plan.md; sed -n 747,753p rows/X130/plan.md; sed -n 1445,1472p rows/X130/plan.md
sed -n 28,75p rows/X130/plan.md
grep -n "continuous-treatment\|both \`n\`\|n\` in {1000\|two new modules\|learned plasmode and the swaps" rows/X130/plan.md
grep -n -i "learned.plasmode\|learned law\|LearnedLaw" rows/X130/plan.md
cd /home/user/cleverly-tmle
git show 39738939 --stat; git show 39738939; git log --oneline -3
sed -n 60,130p src/cleverly/validation/_learner_refusals.py
grep -rn "continuous-treatment\|continuous dose are Part\|continuous-dose" src tests docs --include=*.py --include=*.md --include=*.ipynb
grep -rn "Part B of X130\|continuous dose" tests/unit/*.py
grep -rn "refuses a fit\|learner tools for" docs src --include=*.md --include=*.py
grep -n "_learner_refusals\|_subsample_ladder\|_learner_assessment" tests/docs_map.py
source .venv/bin/activate
pytest -q -n auto --dist loadgroup tests/unit/test_learner_assessment.py   # 34 passed, 22.6 s
```

## Remediation (rev 30)

| finding | action |
| --- | --- |
| m1 | Adopted. Section 3's `docs_map.py` row names the three new modules and the training-share module; the `assessment.py` row says the `learners` row resolves through `learner_tools_refusal` (all three refusals) and marks the `learned_plasmode` interpretation text as A3's record. |
| N1 | Adopted. The pointer names the rev 27 note at the head of section 5, before "Laws and pipelines". |
| N2, N3 | No change, as the review says. |

The review loop ends here: review 23 required no further review after m1 and N1.

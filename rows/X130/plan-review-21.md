# X130 plan review 21 (rev 27)

**Verdict: revise.** No blockers. There is 1 major, 3 minors and 2 nits. Rev 27 withdraws the
learned plasmode cleanly. The code removal (cleverly-tmle `4959e7ad`) matches what Part A now
ships, and the three-place band reading, the subset ladder and the subsample check's refused path
all survive with their tests. The pilot table is right to the second decimal. The budget's
arithmetic holds. The one substantive gap is P-slow. Cell 3 needs P-slow's direct simulation at
both `n`. Phase 0 never ran it, yet rev 27 says phase 0 covered what cells 2 and 3 read, puts
`n = 4000` in A3's record and drops the budget line that paid for that simulation.

I read rev 27 (`25ba7000`) and `git diff HEAD~1` (plan, review 20's remediation table,
`decisions.md`, `progress.md`), review 20, and `guide/process.md` ("Repeating a review",
"Revising a plan"). I re-read sections 1 to 9 of the plan wherever Part A still depends on them.
The other inputs:

- the cleverly-tmle diff `283903c6..4959e7ad` (33 files) and the tree at `89226074`;
- `/mnt/project-files/x130/l2-pmis-pilot/` (`run.py`, `n1000.jsonl`, `n4000.jsonl`);
- the listing of `/mnt/project-files/x130/phase0/out-L1/` and its `summary.txt`;
- the study code in cleverly-tmle `tests/studies/_learner_assessment_*.py`, which is untracked.

Reviewer: Opus plan review, 2026-11-30.

Counts: **0 blockers, 1 major, 3 minors, 2 nits.**

## Checks that hold

| claim (rev 27) | data | holds |
| --- | --- | --- |
| Pilot mean readings at `n = 1000`: smooth -0.07 / 1.02 / 0.947, rough -0.02 / 1.04 / 0.952 | -0.0720 / 1.0228 / 0.9469; -0.0189 / 1.0405 / 0.9516 (8 samples) | yes |
| at `n = 4000`: smooth -0.04 / 0.99 / 0.943, rough +0.20 / 1.04 / 0.949 | -0.0360 / 0.9912 / 0.9431; +0.2035 / 1.0443 / 0.9487 (4 samples) | yes |
| P-mis truth: +0.68 SD and coverage 0.872 at 1000, +1.19 SD at 4000 | phase 0, as review 20 checked | yes |
| The one confident fail at `n = 1000` is a negative bias | seed 307, smooth bias -0.306 (-0.408, -0.205) | yes (see N1 for the `n = 4000` one) |
| Budget: 68,000 + 8,000 + 120,000 = 196,000 fits; 10 + 1 + 14 = 25 CPU-h | the row counts match cells 2 and 3: (200 + 200 + 50) x 80 + 400 x 80; 400 x 20; (200 + 200 + 100) x 2 x 120 | yes, apart from M1 |
| Part A ships the ladder and `learners()` with calibration, gap, drift, swaps and the opt-in subsample check | `ALL_CHECKS = (*DEFAULT_CHECKS, "subsample")`; `refute` rejects `learned_plasmode` (gone from `_KNOWN_TESTS`) | yes |
| Removed: `LearnedLaw`, `Generator`, `FrozenLearnedLaw`, `LawTruth`, `RealismTest`, the test, the check | no reference left in `src/`, `tests/unit/` or `docs/` (built `_build/` aside); `__init__`, `object-index.rst`, `docs_map.py`, `_planned_refits`, `_refute_checkpoint`, `_interpretation` and `vocabulary` are all cleaned | yes |
| Kept: three-place band reading, ladder, refused subsample path | `_band_place` and `_band_sentence` in `refute.py:4211-4230`; `test_a_refused_subsample_check_reads_refused_and_runs_nothing`, `test_the_ladder_is_refused_on_later_part_families`, the ladder tests and the drift-only plot test are present | yes |
| `band_readings` loses `truth_in_coverage`, `BandReading` loses `label` | only the learned plasmode used them | yes |
| Docs carry no learned plasmode; `nuisance-learners.md` and the roadmap name A3 | `nuisance-learners.md:342-344`, `roadmap.md:163, 1527-1529` | yes |
| Review 20's table: m1 to m4, N1 to N3 and N5 concern cell 1, L2 or the L2 search only | m1 is control (a) and P-ok's retuning for cell 1's fidelity rule; m2 is (a'); m3 is P-mem; m4 is the L1 pilot paragraph; N1 to N3 and N5 are pilot wording, `O = 80` and the screen | yes |

At `89226074`, the four test modules of the changed code pass (188 tests). A second run, of
`test_planned_refits`, `test_assessment_contract` and `test_band_placebo`, hit its 900 s timeout
and gave no result (see Commands).

## M1 (major). P-slow's direct simulation was never run, and it needs `n = 4000`, which rev 27 assigns to A3

Location: the rev 27 paragraph ("Phase 0's direct simulations, which cells 2 and 3 read, have
run"); section 5's rev 27 note ("Law L2, `n = 4000`, ... are A3's record"); the budget ("Phase 0's
direct simulations have run and are read, not rerun").

Phase 0 ran P-ok, P-mis, P-ins and P-mem at both `n` and P-par at 1000. `out-L1/` holds no P-slow
file. Cell 3 rests on P-slow's direct simulation, which does three jobs there:

- It supplies cell 3's 200 data sets ("200 of the direct-simulation data sets of P-ok and of
  P-slow").
- It feeds entry (i) under True status: the bias interval at `n = 1000` must lie outside the band,
  and the effect-scale bias must fall "from `n = 1000` to `n = 4000` with a 95% interval above 0".
  That is an `n = 4000` run on L1, and rev 27 has `n = 4000` leaving Part A.
- It sets P-slow's SE condition (the point SE ratio at 1000).

Rev 26's budget paid for these in its "direct simulations: 5 pipelines x 4 law-and-`n` cells x
2000" line, which is P-slow's 2 x 2000 fits on L1. Rev 27 deletes that line as phase 0's, so the
P-slow run now has no budget line and no place in Part A's stated scope. The cost is small, since
P-slow is a `k`-nearest-neighbour pipeline. The problem is coherence. A declaration written from
rev 27 would either skip entry (i) or run an `n = 4000` simulation that the plan calls A3's. The
retune footnote does not help either: it covers reruns after the first run, not the first run.

This is not a request to reopen drift-as-reading. Entry (i) still decides whether P-slow's rules
are read or the fallback applies, and the `Delta` slope rule runs on P-slow's tuning set either
way.

Fix:

- Say that phase 0 covered every pipeline except P-slow.
- State that Part A's study keeps L1 at `n = 4000` for P-slow's direct simulation only, for entry
  (i).
- Add a budget row: P-slow's direct simulation on L1, 2000 at each `n`, about 4,000 fits.
- Correct "served cell 1 only" for `n = 4000`.

## m1 (minor). Cell-1-only text inside sections Part A still uses is not marked

The blanket notes ("tests 1 to 12", "the text below keeps them as they stood") leave several
passages that read as Part A's design but describe the withdrawn tool:

- **Section 2.6.** The signature still has `learned_law=None`. `checks=("plasmode", "subsample")`
  is still described with "800 refits for the plasmode", and `plot()` still draws "the plasmode
  readings". The code has none of this. 2.6 is Part A's spec and carries no A3 marker.
- **Section 1, "What is refused".** The first bullet, which is Part A's, still refuses
  `learned_plasmode` and places the check "beside `_validate_plasmode_eligibility`".
- **Section 4.** Test 17 still pins "the list of targets refused under smoothing". Test 19 still
  looks for the `learned_plasmode` row. Both fall outside the "tests 1 to 12" marker.
- **Section 5, True status.** The "Expected readings from the direct simulation" bullet
  (`band_readings` at the stopping `V_T`, `p_hat_ok`) and the P-mis and P-ins entry rule ("5% lower
  bound of the fail probability at least 0.95") are cell 1's machinery. Control (a), (a') and the
  P-ok retuning paragraph are too. Only P-mem is named among them. A declaration copying "True
  status" for Part A cannot tell which entry rules apply to P-ins in cell 2 and P-mis in cell 3.
  The answer is presumably "P-ok's bands, and failing their band" for those two.
- The heading still reads "Laws and pipelines (Part A)".

Fix: edit 2.6, the first refusal bullet and tests 17 and 19 to Part A's current API. Mark the
cell-1-only True status bullets as A3's record, and state each Part A pipeline's entry rule in one
line.

## m2 (minor). Removing Franklin et al. (2014) orphans the existing `plasmode`'s citation

Location: section 7 ("`references.md` keeps [7] (Politis and Romano) only"); cleverly-tmle
`4959e7ad`, `docs/references.md`.

The removed entry says "It is the design of `plasmode` and the scope sentence of
`learned_plasmode`". `docs/technical-reference/validation-methods.md:3505` still reads "The
plasmode follows Franklin et al. (2014)", and that tool is not withdrawn. The entry came in with
this branch, so main had the same orphan before it. Removing the entry undoes a fix to a tool that
is not withdrawn. Fix: keep the Franklin entry with only its `plasmode` clause, and say so in
section 7.

## m3 (minor). Review 20's table calls N4 "adopted", but nothing has changed yet

The study code (`tests/studies/_learner_assessment_rules.py`) still defines and exports
`witness()` (`:275`, `:296`). `_learner_assessment_cells.py` still has `plasmode_sample`. The
files are untracked in cleverly-tmle, so review 20's "its copy on the branch" was a working-tree
copy. The table should say "deferred to the cells 2 and 3 rewrite", as the plan's paragraph does.
It should also name the remaining cell 1 functions (`plasmode_sample`, `fidelity`, `q_delta`,
`false_alarm_cap`, `agreement_floor`, `nominal_control`, `control_b_readable`) as leaving with
`witness()`. The other rows of the table are honest. Each finding called moot concerns cell 1, L2
or the L2 search only.

## N1 (nit). The pilot paragraph omits the `n = 4000` confident fail

It gives the `n = 1000` fail's wrong sign but not the other one. Seed 302 at `n = 4000` failed
confidently through the rough generator's bias, +0.379 (0.277, 0.481), which has the right sign.
With the rough mean of +0.20, this is the pilot's only sign of detection. A3 starts from this
record, so the paragraph should carry it: "the `n = 4000` fail (rough generator, +0.38) has the
right sign".

## N2 (nit). Small inaccuracies in the rev 27 code note and the budget

- Section 3's rev 27 note lists "`_point_generated.py`'s population path" as implemented and
  removed. `_point_generated.py` is unchanged between the merge base `e138ed38` and `283903c6`, so
  that path was never written there.
- The budget counts only refits. Cells 2 and 3 refit each data set's base pipeline as well
  (`drift_sample` and `subsample_sample` call `laws.fit`), about 1,350 fits. That is negligible,
  but "read, not rerun" suggests the fits are reused.

## Commands

```
cd /home/user/cleverly-beta-plans
git log --oneline -3; git diff HEAD~1 -- rows/X130/plan.md rows/X130/plan-review-20.md guide/decisions.md rows/X130/progress.md
sed -n 114,243p rows/X130/plan.md; sed -n 716,861p rows/X130/plan.md; sed -n 861,1084p rows/X130/plan.md; sed -n 1255,1330p rows/X130/plan.md
cd /home/user/cleverly-tmle
git diff --stat 283903c6 4959e7ad
git diff 283903c6 4959e7ad -- src/cleverly/validation/{refute,_readings,_learner_refusals,_refute_summary,_planned_refits,_interpretation}.py src/cleverly/assessment.py tests/unit/test_learner_assessment.py tests/unit/test_generated_outcome_refutation.py tests/docs_map.py docs/
grep -rn -i "learned_plasmode\|LearnedLaw\|FrozenLearnedLaw\|RealismTest\|LawTruth\|learned plasmode\|truth_in_coverage" src tests/unit docs
grep -n "_band_place\|_band_sentence" src/cleverly/validation/refute.py
git diff --stat e138ed38 283903c6 -- src/cleverly/validation/_point_generated.py
git show 283903c6:docs/technical-reference/validation-methods.md | grep -n Franklin; grep -rn Franklin docs --include=*.md
grep -n "witness\|def " tests/studies/_learner_assessment_rules.py tests/studies/_learner_assessment_cells.py
source .venv/bin/activate
pytest -q -n auto --dist loadgroup tests/unit/test_learner_assessment.py tests/unit/test_generated_outcome_refutation.py tests/unit/test_refusal_test_names.py tests/unit/test_assessment_cache_budget.py   # 188 passed
pytest -q -n auto --dist loadgroup tests/unit/test_planned_refits.py tests/unit/test_assessment_contract.py tests/unit/test_band_placebo.py   # stopped by a 900 s timeout, no result
ls /mnt/project-files/x130/phase0/out-L1/          # no P-slow file
# pilot: mean of each reading's point value per n and generator, and each confident fail's readings
python3 -I -c '...' over /mnt/project-files/x130/l2-pmis-pilot/n1000.jsonl and n4000.jsonl
```

## Remediation (rev 28)

| finding | action |
| --- | --- |
| M1 | Adopted. Part A's study now includes P-slow's direct simulation on L1 at `n = 1000` and `n = 4000` (entry (i) and cell 3's data sets); phase 0 is said to cover every pipeline but P-slow; the budget gains its row (4,000 fits). `n = 4000` stays in Part A for P-slow only. |
| m1 | Adopted. Section 2.6 states Part A's signature, checks and plot; the first refusal bullet names only `learners()` and the tuple `subset_fraction`, refused by `_refuse_learner_tools`; tests 17 and 19 mark their plasmode parts as A3's record; the cell-1 bullets under True status are listed as A3's record, and each Part A pipeline's entry rule is stated in one line. The heading reads "Part A, with A3's record". |
| m2 | Adopted. The Franklin et al. (2014) entry is restored in cleverly-tmle `docs/references.md`, naming `plasmode` only; section 7 says so. |
| m3 | Adopted. Review 20's N4 row now says "deferred to the cells 2 and 3 rewrite" and names the cell 1 functions that leave with `witness()`. |
| N1 | Adopted. The rev 27 paragraph gives the `n = 4000` confident fail (rough, +0.38, right sign). |
| N2 | Adopted. The population path is called planned and never written; the budget adds the cells' base refits. |

Also in rev 28, from PR #950's CI: `learners()` and the ladder refuse a continuous dose (alone or in a vector treatment) with the X130 gap until Part B, as section 1 already scoped Part A to arm-coded treatments. The refusal is stated in section 1.

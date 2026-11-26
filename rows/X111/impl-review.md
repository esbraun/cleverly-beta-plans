# X111 implementation review, parts (a) and (b)

Reviewed:

- Part (a): `/home/user/wt-x111`, `claude/x111-a` at `ee043e73b` (base `8394abfb0`). It changes
  `docs/user-guide/data-design.md` and `docs/technical-reference/point-treatment-tmle.md`.
- Part (b): `/home/user/wt-x111-b`, `claude/x111-b` at `f48ca9d0c` (base `eb46f0800`). It changes
  `docs/user-guide/estimands.md`.

Inputs: `plan.md` rev 1, `plan-review.md`, `CLAUDE.md`, `docs/development/writing-for-readers.md`.
Probes ran with `PYTHONPATH=<worktree>/src /home/user/cleverly-tmle/.venv/bin/python`, logistic or
linear learners, each under 30 s. Scripts are in the session scratchpad (`x111i/`). Neither branch
was edited.

## Verdicts

| part | verdict | major | minor | nit |
| --- | --- | --- | --- | --- |
| (a) | approve with changes | 0 | 1 | 4 |
| (b) | approve with changes | 1 | 1 | 3 |

Totals: 0 blocker, 1 major, 2 minor, 7 nit.

## Checks run

| check | (a) | (b) |
| --- | --- | --- |
| `test_documentation_runtime.py -k data-design` / `-k estimands` | 1 passed, 0.7 s | 2 passed, 4.5 s (baseline 3.1 s) |
| `test_documentation_links.py`, `_prose.py`, `_examples.py`, `_settings.py` | pass | pass |
| `python -m tests.prose` | no gated finding on a changed page, no stale ledger row | same |
| `ruff format --check` on the changed pages | already formatted | already formatted |
| `sphinx-build -W --keep-going -b html docs` | clean, 2 min 25 s | clean |
| Files changed | the two planned pages only | the one planned page only |

No new fence prints anything, so no output is compared and no prose decimal narrates one. Every new
fence runs in the page namespace at the shrunk n = 200 with explicit learners.

## Claims checked, no finding

Part (a):

- Fold evaluation with strata (UG-08): matches `point-treatment-tmle.md:557-582`, the targets, the
  `repeats=1` supported row, the experimental regime means, `repeats > 1` and band, and the
  `targeting_scheme="fold"` refusal. Owner linked.
- `weights_estimated=True`: probe gives identical estimates and intervals with and without it; the
  full summary's Weights line reads "sampling_weight, estimated; effective sample size 552". The
  experimental clause links the inference status table (`inference.md:317`). m9's wording is in.
- `outcome_family`: `"auto"` follows `validate.infer_family`; a declared `"gaussian"` on a 0/1
  outcome refuses cross-fitting without `q_bounds` (probe, M1 sentence present); a declared
  `"binomial"` on 0/2 raises `family='binomial' requires a 0/1 outcome` (m7 wording, no universal).
- `treatment_adjustment`: the full summary lists the restriction as the fifth item under
  Assumptions (m2), and its pinned text matches m3's two legs and the "omit it from adjustment"
  advice. `treatment_probabilities=` beside it raises R-h4; `IncrementalMean` and
  `IncrementalEffect` both raise R-h3 at `estimate`. The link names "the rows on
  `treatment_adjustment=`" in place of the R-h codes (n1).
- Vector treatments: `["A", "coupon"]` fits `ATE` (tuple-level keys) and `CounterfactualMean`;
  22 tuples refuse at the 20-level limit; `["A", "dose"]` with `continuous_treatment` refuses `ATE`
  with the message naming `ModifiedTreatmentPolicy` and `ModifiedTreatmentPolicyEffect`, and a
  `JointPolicy` plan fits. `dose_atoms={"dose": (0.0,)}` builds and a bare tuple refuses, so the
  "mapping" sentence holds. M3, m4, n5 are in; the section is `##` after "Continuous treatment".
- Single-dose declarations: `MSMProjection(MSM.linear(doses=...))` refuses under both
  `treatment_support=` and `dose_atoms=` (M4); the linked refusal table row is
  `msm-projections.md:270`.
- C-TMLE with a missing treatment: in sample, `strategy="oat"` gives `ate` with no interval
  (`.ci` raises), with and without a missing outcome; cross-fitted it refuses. M2 and m8 are in.
- Technical reference (decision 1, m2, m10): the vector row and the "message names" sentence now
  match both messages (`study.py:5722`, `causal_data.py:_vector_refusal`); "first item" is gone and
  no other page repeats it.

Part (b):

- `RegimeMean` / `RegimeContrast` reference: the first regimen by default (`study.py:2710`).
- "about 25 times" removed; no other page carries the number.
- Stacked label sentence: matches `_support_rows.py` T42 rows (rows, known weight, clustered);
  folded into an existing sentence, paragraph at six sentences (m1).
- `dose_atoms=` and `ratio=` / `density_bins=`: both are `ModelSpec` rows in `settings.md`, and the
  density fence below passes them as keywords.
- Randomized policy: keys `ey_policy[natural course]` and `ey_policy[raise a random quarter by
  0.5]`; `ModifiedTreatmentPolicyEffect` defaults to the first policy (`study.py:3288`).
- `IncrementalMean` keys `ey_ipsi[natural course]`, `[odds x2]`, `[odds x0.5]`.
- MSM fences: `msm[(intercept)]`, `msm[a]`, `msm[W1]`, `msm[a:W1]`, and the dose pair. M6 and m6
  are in.
- CDE: the contrast list matches `ControlledDirectEffect.__post_init__`; the conditions match
  `technical-reference/conditional-effects.md:149-153` with n4's "under either treatment" (m5
  link). The page footer survives (m11). The fence builds its own study.
- n3: the opening now names `quick`.

## The two departures

1. **Dropped "Without cross-fitting the result reads `experimental`" (M5).** Correct. Probe on
   `make_cde(n=1000, seed=2)`: in sample, `ate` reads experimental ("Nearest row: T01.continuous
   ..., differing on missing"); cross-fitted with `q_bounds=(-30, 30)`, it also reads experimental
   ("Nearest row: T02.continuous ..., differing on missing"). The only marginal CDE row, T30
   (`_support_rows.py:1837-1847`), is a binary outcome with a missing outcome. The sentence would
   have implied cross-fitting earns `supported` here, which is false. The user-guide sentence that
   M5 quoted (`conditional-effects.md`, "Hold a later variable fixed") is about the
   `ConditionalContrast` projection, not this fit.
2. **Capped randomized raise.** Justified and described. At n = 200 the uncapped map raises
   `PositivityWarning: ... 1.0% of rows are assigned a dose above the largest one observed
   (4.61)`; the capped one does not. The capped map equals `Shift(0.5, cap=4.0)` on the "raise"
   branch (a dose at or above 3.5 is held), so "held at their own dose where the raise would pass
   4.0, as with the capped shifts above" is accurate. The estimate is unchanged at two decimals
   (0.475 both ways).

## Major

### B-M1. "pass `Targeting(q_bounds=...)`" fails when the reader adapts the keyword fence

- Location: `estimands.md`, sentence after the CDE fence: "With a known range, pass
  `Targeting(q_bounds=(lower, upper))` and keep the default cross-fitting."
- Evidence: the fence passes settings as keywords to `estimate`. The natural adaptation,
  `cde_study.estimate(..., targeting=Targeting(q_bounds=(-30.0, 30.0)))`, raises
  `ValueError: targeting must be 'iterative' or 'one_step'; got Targeting(...)`, because the
  `targeting` keyword is the algorithm (`settings.md`, `algorithm` row). `q_bounds=(-30.0, 30.0)`
  as a keyword fits, and so does `method=TMLEMethod(..., targeting=Targeting(q_bounds=...))`.
- Fix: "With a known range, pass `q_bounds=(lower, upper)` and keep the default cross-fitting."

## Minor

### A-m1. The C-TMLE paragraph separates the DR-TMLE text from its fence

- Location: `data-design.md:259-265`, inserted between the paragraph about in-sample `TMLE` and
  `DRTMLE` fits and the fence that fits `DRTMLEMethod`.
- Evidence: the fence now follows a paragraph about `CollaborativeTMLEMethod`, so a reader looks
  for C-TMLE in it and finds DR-TMLE.
- Fix: move the paragraph after the fence (after `effect = missing_study.estimate(...)`).

### B-m1. The continuous-randomizer clause and owner link from the plan are missing

- Location: `estimands.md`, the "A randomized policy draws ..." paragraph.
- Evidence: plan UG-12 edit 2 asked for one clause saying a continuous randomizer refuses (X64,
  `policy.py:744-752`), with a link to point-treatment TMLE, section "Modified treatment policies"
  (which owns the branch mixture, `point-treatment-tmle.md:2763`). The paragraph has neither, and
  the plan review did not drop it.
- Fix: append "A randomizer must have finitely many values, so draw a continuous one on a grid
  ([point-treatment TMLE](../technical-reference/point-treatment-tmle.md), section "Modified
  treatment policies")." The paragraph stays at five sentences.

## Nit

- A-n1. Unwrapped lines: `data-design.md:61` (116 chars, the UG-09 reflow), and
  `point-treatment-tmle.md:1092` (short) and the "message names" line near `:2935` (144 chars).
  Reflow to 100.
- A-n2. One page, two names for fold evaluation: `data-design.md:58` "A fit that averages one
  estimate per cross-fitting fold" and `:70` "Scoring each fold on its own rows". Use one
  description, or start `:70` with "That fit also fits strata".
- A-n3. `data-design.md:83` "as the first section says": the first section calls it "the
  outcome's known support". Write "as the opening section says" or reuse "known support"; either
  way one term.
- A-n4. "Collaborative TMLE" is still not glossed in plain words on the page (plan UG-17 edit 6;
  M2 replaced the wrong gloss but added no right one). Optional: "collaborative TMLE (a TMLE that
  builds its treatment model step by step from the outcome model)".
- B-n1. MSM dose reading: "the best straight line through the mean outcome between doses 1 and 3".
  The fit evaluates the curve only at the grid doses with trapezoid weights
  (`msm-projections.md:48`), so with three points it is the weighted line through the means at 1, 2
  and 3 with the ends counted half. Accept as a plain reading, or write "through the mean outcomes
  at the doses 1, 2 and 3".
- B-n2. "as in the example below" (the `ratio=` sentence) narrates the page. Drop it; the fence
  follows two paragraphs later and shows itself.
- B-n3. Observation, not this row's change: the `Shift(0.0, cap=None)` row raises a `UserWarning`
  ("the policy changes no row's dose ... it estimates the natural course") in the new fence, as in
  the page's earlier ones. Readers see it on every such fit. Candidate for X124 (warn only when a
  non-identity policy moves nothing).

## Plan-review findings

| finding | handled | where |
| --- | --- | --- |
| M1 | yes | `data-design.md` `outcome_family` bullet |
| M2 | yes (gloss dropped; see A-n4) | `data-design.md:259-265` |
| M3 | yes | "Several treatment columns" |
| M4 | yes | end of "Continuous treatment" |
| M5 | first sentence yes; label sentence dropped, correctly (departure 1); wording of the form fails (B-M1) | after the CDE fence |
| M6 | yes | MSM reading |
| m1 | yes | stacked paragraph |
| m2 | yes, both pages | `data-design.md`, `point-treatment-tmle.md:1092` |
| m3 | yes | `treatment_adjustment` paragraph |
| m4 | yes | `##` section, mapping example |
| m5 | yes | CDE conditions link |
| m6 | yes | MSM paragraph |
| m7 | yes | "checks that the recorded outcomes are 0 or 1" |
| m8 | yes | inference status table link |
| m9 | yes | weights bullet |
| m10 | page edits yes; the `study.py:536-538` docstring note to X124 is not visible on either branch | confirm it was sent |
| m11 | yes | footer kept |
| m12 | yes | UG-08 paragraph |
| n1 | yes | |
| n2 | n/a | |
| n3 | yes | page opening |
| n4 | yes | CDE paragraph |
| n5 | yes | vector paragraph |
| n6 | partly; no new reader sentence exceeds 30 words except the splitter's merges at code-span sentence starts | |
| n7 | X124 note; not visible on either branch | confirm it was sent |

## Writing rules

- Paragraphs: every new or changed paragraph has at most six sentences (weights bullet 6,
  `treatment_adjustment` 6, stacked 6, density 6; the rest 3 to 5). `tests.prose` reports none.
- Long sentences: none new above 30 words. The advisory hits at `estimands.md:627` (61 w) and
  `:700` (42 w) are the splitter merging sentences that start with a code span; the real sentences
  are short.
- Library vocabulary: no "nuisance", "targeting", "identify" or "estimand" in new reader prose;
  "the correction step" is glossed at first use on `data-design.md`. Remaining tokens: A-n4.
- Tells: the plan's "The table names each class." is removed. B-n2 is the one narration left.
  No em dash, bold lead-in or stacked caveat in the diff.

## Scope

Part (a) touches only the planned bullets and sections of `data-design.md` and the two planned
sentences of `point-treatment-tmle.md` (decision 1, m2, m10). Part (b) touches only the planned
sections of `estimands.md`. Neither changes `tests/prose-report.md`, which is consistent with no
retained finding on the changed pages.

# X5 implementation review 9: the review-8 fixes (cleverly-tmle 7d7265dcc)

Scope: `git diff 6f159e40e..7d7265dcc` on `claude/project-thread-6opwy9` (one commit, 14 files),
checked against [impl-review-8](impl-review-8.md), the repo's `CLAUDE.md`,
`.claude/rules/{documentation,docstrings}.md` and the draft PR body. This is a narrow review of
that commit, not of the whole branch.

**Verdict: open the PR.** Every review-8 finding is fixed. The commit adds no blocker and no
major. One new minor (m5, the coverage range in the user-guide `h` sentence) and four nits
remain. All can go in a follow-up commit before the PR opens, and none of them changes a
verdict, a gate or an artefact.

## Checks run here (at 7d7265dcc, repo `.venv`)

- `ruff check src tests`, `ruff format --check .` (2,878 files) and
  `mypy src/cleverly/estimators/mediation.py`: pass.
- `pytest -n 4 tests/unit/test_mediation*.py tests/unit/test_support_rows.py
  tests/unit/test_docs_map.py tests/e2e/test_mediation.py`: 857 passed.
- The `mediation.py` doctest: passes. `python -m tests.prose`: exit 0, no new mediation finding.
- `python -m tests.docs_impact --worktree --body-file <draft body>`: PASS.
- `nox -s docs -R`: build succeeded.
- A by-hand fit through `CausalStudy`: `InterventionalMediation(scale="ratio")` gives the three
  blocks and `ide_rr`, `iie_rr` and `ite_rr` all `supported`. `NaturalMediation(scale="ratio")`
  gives the blocks `supported` and `nde_rr`, `nie_rr` and `nte_rr` `experimental`, with the reason
  "No registered study measures natural mediation effects on the ratio scale: the study's
  natural-effect law has no ratio calibration row."

## Review-8 findings

| finding | status | evidence |
| --- | --- | --- |
| M1 author order | fixed | All six places now read Hejazi, Rudolph, van der Laan and Díaz (2023): `references.md:2972`, `technical-reference/mediation.md:22`, `natural-extension-verdicts.md:83`, `hard-stop-review.md:144`, `roadmap.md:769-770` and `study.py:7589`. `grep "Hejazi, van der"` finds only Hejazi, van der Laan, Janes, Gilbert and Benkeser (2021), which is a different paper. The plans repo's `sources.md:14` and `sources-published.md:11` were corrected too (6205f8bd, f2f8b202). |
| M2 g + b on law S | fixed | `mediation-effects.md:76` gives g + b its own status: no gated control on S, and the reading `S_g2+b1` resolves the iie bias at −0.37 own SD with its 99% interval outside the margin. Both numbers match `properties.csv`: standardized bias −0.369, CI (−0.0092, −0.0067) against a margin of 0.0054. The limits table (`:513-514`) now splits g + q and q + p ("no visible failure") from g + b ("visible on S in a reading only, gated on S0"). The lead-in at `:68` now reads "no gated control on a law", which is true of all three rows. |
| M3 wrong `h` in the user guide | fixed, but see m5 | `user-guide/mediation.md:119-123` adds the sentence. The range it quotes is too narrow. |
| m1 natural ratios | fixed (code change, checked below) | `MEDIATION_MEASURED_SCALES`, `mediation_support(scale=)` and the two tests. The label is now consistent on all five pages. |
| m2 continuous outcome, calibration only | fixed | `user-guide/mediation.md:107-108`. |
| m3 truth binding | fixed | Checked below. |
| m4 evidence-page intro | fixed | `mediation-effects.md:7-8`. |
| n1 long lines | fixed for the four lines named. The commit adds two new ones (n4). |
| n2 X130 follow-up | not for this PR | Still owned by the X130 thread. |
| n3 PR body | fixed | The Docs list names `study.py`, and the Checks section cites the review-8 runs. |

### m1: the support-label change

- **Correctness.** `MEDIATION_MEASURED_SCALES` (`mediation.py:104-107`) sets `interventional` to
  `{difference, ratio}` and `natural` to `{difference}`. This matches the committed run: law S
  has gated calibration rows for `S_ide_rr`, `S_iie_rr` and `S_ite_rr`, each correctly specified
  and with its noise and shrunken-SE controls, plus n = 8,000 readings, while S0 has no `_rr`
  row. No interventional ratio is labelled wrongly. The fit confirms all three read `supported`.
- **Callers.** `mediation_support` has one production caller, `MediationTMLE._result`
  (`mediation.py:942-951`). That caller evaluates it twice, once at `"difference"` for the
  blocks and the difference-scale contrasts and once at `self.scale` for the ratio contrasts. A
  ratio estimate keeps the label that `ratio_contrast` derives from the blocks through
  `combine_support`, unless the two supports differ, in which case `replace` sets the effect
  support. `mediation_support_report` in `_mediation_assessment.py` has a similar name but is
  the positivity report and is unrelated. The tests call the function directly
  (`test_mediation_refusals.py:189-231`). The default `scale="difference"` keeps the existing
  call sites and the doctest correct.
- **Interactions.** A natural continuous ratio fit gets both reasons ("of a continuous outcome
  yet" and "on the ratio scale"). An in-sample or three-arm natural ratio gets its own reason
  plus the scale reason. In every case `effect_support != support`, so the effects get the
  longer reason. That is correct.
- **Refusal text.** The text names the missing row, and both tests pin it. It is phrased for the
  only reachable case. See n2.
- **Pages.** All of these say the natural ratios read `experimental` and the interventional
  ratios read `supported`: `technical-reference/mediation.md:17-18` and `:235-246`,
  `user-guide/mediation.md:104-113`, `evidence.md:579`, `natural-extension-verdicts.md:82` (av)
  and `mediation-effects.md:517`. `user-guide/mediation.md:79` offers the ratio scale for the
  interventional effects only. `capabilities.md` and `scope-and-refusals.md` make no
  scale-specific claim. The module docstring (`mediation.py:36-39`) and the `mediation_support`
  docstring are updated, and the new parameter is documented.
- **Test coverage gap (not a finding).** No test fits an interventional ratio and asserts that
  its `_rr` rows read `supported`. Only the function-level assertion at
  `test_mediation_refusals.py:229-232` covers it. My by-hand fit shows the label is right today.
  An end-to-end assertion would catch a future `combine_support` change. This is optional.

### m3: the truth binding

`tests/unit/test_mediation_static_design.py:1594-1672` now reads `property-replicates.parquet`
(1,008,000 rows, no NaN truth). It groups the rows by `(property, cell)`, requires one
bit-identical truth per cell, and binds that truth to the quadrature at `rel_tol=1e-12,
abs_tol=1e-15`, the shared tolerances. Ratios are bound on the log scale. There are two mutation
controls, each at 1e-9 relative. The first moves one row and must split its cell, so it is
caught by the unique-truth check. The second moves a whole cell and must be caught against the
law, with a guard that the shift is more than 10 times the absolute floor. Both are three orders
above the tolerance.

The summary's truths are no longer bound directly. I checked that each of the 271 summary rows
with a truth equals its replicate truth exactly (maximum difference 0.0). The 6 `root_n_rate` SD
and SE rows have no truth. The docstring's statement that the shared verdict test recomputes the
summary from the rows stands. This is as strong as the shared test.

## Findings

### Minor

**m5. The user guide's coverage range for a wrong `h` is narrower than the run, and it is wrong
for law S0.** `docs/user-guide/mediation.md:119-123` says that with a wrong
`mediated_treatment_learner` "the 95% interval covered only 68% to 73% of the time". With `h`
alone wrong, the run gives `S_h1__iie` 0.732 and `S0_h1__nie` 0.808. The 0.677 and 0.708 figures
come from cells with a second model wrong too (`S_h1+r1`, `S_q1+h1`). Other `h` cells cover 0.782
(`S_h1+p1`) and 0.892 (`S_g1+h1`). The S0 SE ratio is 0.68, not "about half". The sentence
follows straight after the hardest-law sentence, so a reader may take it to apply to every law.
Fix: name the law and the single-model case, for example: "With a wrong model of the treatment
given the mediators (`mediated_treatment_learner`), the estimate of the indirect effect stayed
close to the truth, but its reported standard error fell to between half and two-thirds of its
real spread, and the 95% interval covered 73% to 81% of the time (as little as 68% with a second
model also wrong)."

### Nit

**n1. The code comment is wrong in one reachable case.** `src/cleverly/estimators/mediation.py:978`
says "The blocks are measured; the ratio of the natural effects is not." For a natural ratio fit
of a continuous outcome, or an in-sample or three-arm one, the blocks are not measured either.
Fix: "The effects' scale adds a reason the blocks do not have."

**n2. The scale reason is fixed text.** `mediation.py:182-186` always says "the study's
natural-effect law has no ratio calibration row", whatever the `functional` and `scale`.
`mediation_support` is public, so a call with an unknown functional, or with
`scale="difference"` on a functional missing from the map, would give a reason that does not
fit. The only path reachable through the API is the natural ratio, so this does not mislead
today. Fix: either check `scale` against `{"difference", "ratio"}` and keep the text, or word it
from the arguments ("... on the {scale} scale has no calibration row").

**n3. The summary note is generic.** On a natural ratio fit, note [1] of `summary()` reads "No
validation study covers this kind of fit, so cleverly marks nde_rr, nie_rr, nte_rr
experimental". This is the library-wide wording from `_summary/vocabulary.py`, and the full
reason is correct. It is a little broad here because the study covers the blocks of the same
fit. No change is needed in this PR.

**n4. The commit adds two lines over 100 characters.** `docs/roadmap.md:770` (107) and
`docs/technical-reference/mediation.md:245` (161; the rewrap left the old sentence joined onto
the new one). Fix: rewrap both.

## PR body

The body matches the branch. The Support bullet describes `MEDIATION_MEASURED_SCALES` and the
natural-ratio label and names the two tests that pin it. The Method-evidence bullet states the
replicate-row binding, the shared tolerances and the two 1e-9 controls. The Docs list names
`study.py`. The Checks section adds the review-8 runs and a post-fix test list. The three
waivers still hold, and `docs_impact` passes with them. Two small edits: rewrap the line that
ends "pin the ratio label. `EXEMPT_STUDIES` carries `mediation-static`, which", and rewrap the
`study.py` line in the Docs list (both are over 100 characters). Markdown renders them anyway.
If m5 changes the user-guide sentence, the body needs no change.

## Disposition

Fix m5 and n4, and optionally n1 and n2, in one small docs-and-comment commit. Rerun
`python -m tests.prose`, `nox -s docs`, and the mediation docs-runtime case for the user guide,
then open the PR. Nothing here needs a study rerun or another review round.

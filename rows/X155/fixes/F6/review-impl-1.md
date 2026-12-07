# X155-F6 implementation review 1

Commit `8dba6ae8` on `claude/x155-minors` (worktree /home/user/wt-min). Reviewed read-only.

## Verdict: merge after fixes

The point path is right: one warning per fit, recorded in `fit_warnings` and printed by
`summary()`, with no effect on estimates. The tests fail when the calls are removed. One
medium finding needs a fix first. The regimen path warns once per regimen *per repeat*, while
the point path and the shipped longitudinal truncation warning each warn once per fit. Neither
path names the draw, so a repeated fit shows the same member and stage more than once.

## What was checked

- Placement, point. `RieszTMLE._fit_single` (src/cleverly/riesz/engine.py:548-556) wraps
  `TMLE._fit_single`. MAR and MTP point fits come through it as well, because they build their
  records in the same `_stage_fits`. Retargeting (`_retarget_detailed`), `_planned_fit_single` /
  `_planned_refit`, `RieszResult.from_fit` and load do not call `_fit_single`, so none of them
  warns. `refit()` (tmle.py:3446) does call it, so refutation and assessment refits re-warn.
  The shipped propensity warning (tmle.py:7209) behaves the same way. Bootstrap and jackknife
  replicates run under `_suppressed()` (tmle.py:4638, 4724; bootstrap.py:884), and the new
  warning goes through `_warnings.warn`, so they stay silent. Parity holds, and I see no
  spam that the shipped route does not already have.
- Analytic fits. `warn_extreme_tails` filters on `record.representer == "direct"`
  (diagnostics.py:134). An analytic fit keeps the shipped truncation warning.
- Recording. `TMLE.fit` is `@records_fit` (tmle.py:2181), and the warning fires inside it.
  Probe: `fit_warnings == ['PositivityWarning']`, and `summary()` contains "extreme tails".
  That also covers the summary line the finding's disposition asked for.
- Existing tests and docs. No test in tests/ runs a *direct* Riesz fit under
  `simplefilter("error")`, `pytest.warns`, `recwarn`, or a count of all warnings.
  test_riesz_targeting.py:251-262 counts warnings on analytic fits only. pyproject turns only
  `RuntimeWarning` into an error. The tutorial notebooks under docs/examples mention
  `riesz_tmle` only in the method listing and run no Riesz fit. The executed example in
  docs/technical-reference/riesz-tmle.md:20-37 (a direct fit with moderate overlap) still prints
  `direct 1 innermost_first` and raises no PositivityWarning.
  `tests/unit/test_documentation_prose.py`: 25 passed.
- Tests: `-k extreme_tails` in test_riesz_direct.py and test_riesz_longitudinal.py gave 3
  passed (36 s). Mutation: with both `warn_extreme_tails` calls patched to no-ops, the `k=4`
  case and the regimen test fail, and the quiet `k=1.5` case passes, as it should.

## Findings

1. **Medium: the regimen path warns per repeat, with no draw named.**
   src/cleverly/riesz/longitudinal.py:690 (`warn_extreme_tails(records)` inside
   `fit_regimen_riesz`). `_recursion` calls `fit_regimen_riesz` per regimen and per horizon
   (longitudinal.py:1074-1076), and the shipped engine calls `_recursion` once per draw
   (longitudinal/estimator.py:9317). Probe: `_panel_study(600, 4)` with
   `TAIL_ESS_SHARE=1.01`, `repeats=3`, two regimens gave **6** PositivityWarnings. Each one says
   "member 'always' at stage 0" with nothing to tell the repeats apart. This contradicts the
   commit message's "once per regimen". It also differs from the shipped LTMLE
   `_warn_on_truncation`, which runs once over all repeats (estimator.py:7444).
   Fix: drop the call from `fit_regimen_riesz` and call `warn_extreme_tails` once in
   `RieszLTMLE._fit_preflighted` (longitudinal.py:~1100). That method already gathers
   `regimen_fits` over `result.repeats`, so one call can pass all their stage records. Then
   update the regimen test to expect one warning that names both regimens.
   Per-regimen warnings are reasonable in themselves. One warning per fit that lists the
   regimens is better and matches the point path.
2. **Low: a repeated point fit lists the same member and stage several times with no draw
   index.** diagnostics.py:141-146. Probe, `repeats=3`, `k=4`: one warning listing
   "member '0' at stage 0 ...; member '1' at stage 0 ...; member '0' at stage 0 ..." six times.
   Fix: add the draw ("draw 2 of 3") when there is more than one draw, or report each
   (member, stage) once with the worst draw. This also serves finding 1's single call.
3. **Low: the message attributes every flag to "weak overlap between the compared groups".**
   diagnostics.py:150-151. Under MAR the representer carries `1(C=1)/pi`, so the tail can come
   from missingness. Under an MTP it is a density ratio, so there are no "groups". A cell of
   fewer than 20 rows always meets the leverage bound (Tails docstring, diagnostics.py:63-64).
   An all-zero representer gives `Tails(0, 0, 0, 0, True)` (diagnostics.py:101-102), which
   would print "Kish share 0.00, leverage 0.00" as weak overlap. Suggested wording: "...have
   extreme tails: the estimate leans on few rows, the usual sign of weak overlap (or, with a
   missing outcome, of rows rarely observed)". The rest is accurate. The thresholds match
   `TAIL_ESS_SHARE = 0.1` and `TAIL_LEVERAGE = 0.05`. `representer_frame()` exists.
   `method='tmle'` is available on every design that riesz_tmle fits. `plotting.overlap`
   exists and draws point, MTP and regimen fits. It promises nothing the library lacks.
4. **Low: no negative witness for the analytic filter.** test_riesz_direct.py:926. Removing
   `record.representer == "direct"` from diagnostics.py:134 would fail no test. Analytic
   records carry the same `diagnostics.tails` (engine.py:146), and the flag fires under severe
   overlap. Add an analytic fit (explicit `propensity_learner`) on the `k=4` law that asserts
   no message containing "extreme tails". The shipped truncation warning may still fire there.
5. **Nit: `stacklevel=2` points into library code** (engine.py:553 and longitudinal.py:690).
   The shipped warning uses 3 for the same reason. This is harmless, because the recorder and
   the summary carry the message. Either drop the parameter or use the level that reaches
   `estimate`.
6. **Nit: taxonomy.** The `PositivityWarning` docstring (src/cleverly/exceptions.py:228-234)
   says "Estimated treatment (or missingness) probabilities are near 0 or 1", but a direct fit
   estimates none. Still, it is the right class: it is the category users already filter for
   overlap, and `_summary/vocabulary.py:526` maps it to the positivity note. Add one sentence
   to the docstring ("or a direct Riesz representer's learned weights meet the extreme-tail
   flag"), and the taxonomy stays true.
7. **Nit: docs.** riesz-tmle.md:238-242 is accurate. After finding 1, it should say "once per
   fit". docs/user-guide/assessment.md:748-755 tells the reader that the overlap checks refuse
   on a direct fit but does not mention this warning. One plain sentence there would help. This
   is optional, and docs_impact will decide at PR time. The prose ledger test passes.
   `warn_extreme_tails` docstring: numpydoc form OK; the `(X155-F6)` tag in the summary line and
   the test docstrings is an audit id in library text; other code in the tree does the same
   (e.g. "X39" in exceptions.py), so acceptable.

## Rules

CLAUDE.md: there is no compatibility code. The change moves no result, so "study moved: none"
is right and no regeneration is needed. Docstrings follow numpydoc. One rule is not satisfied:
"a nonzero witness or deliberate-mutation control" covers the positive side, but the analytic
guard has no witness (finding 4).

## Author response (X155)

- Regimen warns per regimen per repeat: fixed; one call in `RieszLTMLE._fit_preflighted` over
  every repeat and regimen, naming the draw when there are several (point path too).
- Wording ("compared groups"): broadened to weak overlap of the treatment, regimen or policy, a
  rare observed state, or a cell with few rows; the `method='tmle'` pointer is for a binary
  treatment.
- No analytic-quiet test: added to the point test (analytic on the k = 4 law adds no tails warning).
- Nits: `stacklevel=3` at both calls; `PositivityWarning` docstring and
  `docs/user-guide/assessment.md` mention the direct warning.

# X322 implementation review 1

**Verdict: merge after fixes.** Branch `claude/project-thread-dp3vk8` at `e653d3e5`, against plan rev 5.1.

Blocker 0, major 3, minor 4, nit 2.

I found no fit outside its study on weights, target or a listed setting that still gets a verdict. The one exception is
the level of an E-value limit, which X321 owns (m1). The majors are two false doc claims and settings texts that no test protects.

## Verified, no finding

- **Study cells keep their record.** Fresh draws of O1 to O5 and E3 (40 each), E4 (20), the six tilt scenarios (12 each),
  T1, T2, C1, D1, D2 (8 each), PJ1 (15), LJ1 (8), SH1, SH2 (6 each) and the continuous-time size cell (10). Each cell kept
  one target text and one procedure text, and none read `looser targeting`. The learned-rule, reassignment and other
  longitudinal cells were checked only through the one draw each that the new tests fit.
- **Tests.** The four new modules: 479 passed. Eleven edited or dependent registry and summary modules: 723 passed. `ruff check`
  and `mypy src/cleverly/validation` are clean. I did not run `nox -s docs` or the fast suite.
- **Mutation controls that do fail.** Not comparing `terms`; giving an unexplained held row the banded text; dropping the
  point propensity-bound text.
- **Rows.** The scope of every row in `VERDICT_EVIDENCE` was printed and matches plan item 9.
- **Check 9.** Records really move for `penalty`, `selection_folds`, `selection_inner_folds`, `reduction`, `hazard_pooling`,
  `norm`, `step_size`, `tilt`, `tol`, `restricted_horizons` and `cross_fit` (probe, not a committed test). `alpha_sig` is the one mislabelled entry (m1).
  Path `regimens`: on CF1, two rule regimens with the same cap left every p-value unchanged.
- **Shared tests.** `StubResult` gains only the records of a default fit. The reassignment study declares the values its fits
  record. No threshold or floor moved. The edited assertions follow the text change, and the replaced `own > panel` witness has a valid successor.
- **Docs impact** passes with the PR body. The three waivers are true.
- **Items 11 and 12**, constant weights, `SurvivalDRTMLE(guard=())`, and compatibility rules: no finding.

## Major

**M1. The docs say that a policy's name does not matter. On PJ1, O3 and O5 it does.**
`docs/technical-reference/method-evidence/ovb-limit-coverage.md:208` ("The measured one is inside under any name") and its table at `:145-147`;
`refuter-calibration-band.md:151` ("so its name does not matter"); `validation-methods.md:5528` ("under any name"); the PR body ("Its name no longer matters").
- Input: O3's own fit with the same (0.3, 0.7) regime named `flip`. It reads `L0`: "This fit differs on estimand kind 'ey_regime[flip]'".
  PJ1's own +0.5 policy named `raise` reads `L0` on `estimand kind 'ate_policy[raise vs natural course]'`.
- Cause: `estimand_kinds` of these rows still holds the reported name (`_interpretation.py`, `_SG_OVB_CELLS`, `_BAND_CELLS`). Only LJ1 records a stem.
- Smallest fix: say that the row needs both the measured target and the study's name (`coin` and `always`, `+1`, `up`), and that a
  renamed policy prints no verdict. Keep "any name" for LJ1 only. Correct the PR body. Making the name truly irrelevant would mean
  scoping these rows by stem, which the plan does not include.

**M2. Three passages still say that the split count of S3 is not keyed. This change keyed it.**
`method-evidence/learned-rule-ovb-limits.md:347-348` ("Three axes stay unkeyed ... the split count") and `:432` ("covers any `repeats` though S3
measured five ... the row's sentence says the count was not measured"); `validation-methods.md:2024`.
- State: the row now holds `cross_fitting={"folds=10,repeats=5"}`, and its sentence says "the mean over five splits". A `repeats=3` fit loses its limit.
- Smallest fix: name two unkeyed axes, and replace the `:432` limitation with "only `repeats=5` is covered". The lost verdict
  belongs in the PR body's list of what users see change.

**M3. The texts of eleven settings can be dropped or made wrong, and the X322 tests still pass.**
`src/cleverly/validation/_fit_record.py` `continuous_survival_settings` and `_selection_settings`; `tests/unit/test_verdict_setting_homes.py` (`SURVIVAL`, `COLLABORATIVE`, `DOUBLY_ROBUST`).
- Mutation: remove the texts for `norm`, `step_size`, `tilt`, `restricted_horizons`, `loss`, `penalty`, `selection_folds`, `selection_inner_folds`,
  `selection_estimand` and `selection_split`, and print a bivariate `DRTMLE` as univariate. The four new modules and the continuous-survival registry test: 508 passed.
  A search of `tests/unit` finds no other test that reads these texts.
- These settings move the statistic: `tilt="factual"` by 0.25 SE, `selection_inner_folds=3` by 0.31 SE (n = 500), and `reduction="bivariate"` changes
  the SE by 24% (n = 500). They are gaps G8, G11 and G12 of the plan, so a regression would bring the borrowed verdict back unseen.
- Cause: an `axis` entry without a witness is checked only for naming some scope field, so the PR body's claim that the list proves each home is too strong.
- Smallest fix: add witnesses to these entries. `W("CS", norm="euclidean")`, `step_size=0.05`, `tilt="factual"`, `restricted_horizons=(1.12,)`, `tol=0.5`;
  `W("C1", 500, penalty=False)`, `selection_folds=3`, `selection_inner_folds=3`, a `loss` and a `selection_split`; `W("D2", reduction="bivariate")`. `selection_estimand` needs a second requested estimand. Then require a witness of every `procedures` entry, or list the exceptions with the test that covers each.

## Minor

**m1. `alpha_sig` has a false home.** `test_verdict_setting_homes.py`: `POINT["alpha_sig"] = axis("levels")` and the `LONGITUDINAL` reason "no longitudinal
reading is of an interval".
- Input: E3 refitted with `alpha_sig=0.4`. The limit moves from 2.478 to 2.740, and the reading stays `L2` with a sentence about measured coverage.
  No `evalue_limit` row restricts `levels`. The E4 row reads an interval of an `LTMLE` fit, so the longitudinal reason is false as well.
- X321 item 1 adds `levels` to these rows, so the behaviour is out of scope here.
- Fix: state both entries as an open gap owned by X321, and qualify the matching claim in `validation-methods.md:5495-5503`.

**m2. The scope text of the limits in `validation-methods.md` was not updated, though plan section 7 asks for it.** `:1983-1998` still covers "a regime mean or
contrast", "an MSM coefficient" and "a shift mean or contrast", with no word on weights, the measured target, bounds or the density route.
`:3490-3503` (the `stratum` E-value row) and `:3677-3686` (marginal) omit the weights and settings too. Fix: name the measured target and "unweighted rows,
default settings", or link the study page for them.

**m3. The PR body says that the containment check "runs at import".** `check_scope_containment` has no caller in `src/`; only the registry tests and study
code call it, and it cannot read a coverage row. Fix: say that the registry tests and `test_verdict_settings.py` enforce the axes.

**m4. A sentence edited here has a wrong number.** `ovb-limit-coverage.md:152` gives a smallest event count of 350 for O3 and O4. The rows hold 325, as
`validation-methods.md:1989-1990` says. The error predates the branch. Fix: 325.

## Nit

- n1. `validation-methods.md:5495`: "A target that `cleverly` cannot describe, such as a function of your own". PJ1's own policy is a `ModifiedPolicy`
  built from user functions, and it is described. Say "such as a rule that moves only some rows".
- n2. `docs/user-guide/refutation.md`, the new `DRTMLE` sentence names the shuffled treatment only. The default `DRTMLE` loses the
  negative-control verdict too. The new paragraph also breaks after "A study whose".

## Remediation

All fixed in the commit "Fix the review's findings on policy names, split counts and setting witnesses".

| finding | status | what changed |
| --- | --- | --- |
| M1 | fixed | The pages and the PR body say that PJ1, O3 and O5 also need the study's name; LJ1 alone takes any name |
| M2 | fixed | Two unkeyed axes; `repeats=5` only; the lost verdict is in the PR body |
| M3 | fixed | 13 witnesses added. A `procedures` entry without one must be in `RECORDED_ELSEWHERE`, which names the module that holds its fit |
| m1 | fixed | New kind `gap`, for `alpha_sig` alone, pinned by `test_the_level_gap_is_open`. The gap also covers the `level=` of `ovb_limit` and `msm_bound_limit`. X321 closes it and then edits that test |
| m2 | fixed | The three scope passages name the measured target, weights and settings |
| m3 | fixed | PR body corrected |
| m4 | fixed | 325 |
| n1, n2 | fixed | wording |

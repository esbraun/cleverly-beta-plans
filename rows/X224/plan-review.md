# X224 plan rev 1: review 1

**Verdict: amend then implement.** Plans commit read: `fbb18158` (`rows/X224/plan.md` rev 1). The
brief named plans main `92e91465`, which does not resolve in this clone; `origin/main` here is
`dad9ab36`. Code read at cleverly-tmle `4940e26b`.

Counts: **0 blockers, 1 major, 5 minors, 1 nit.**

The defect, the scope, the theory and the label changes are right. The amendments are to the tests,
the reason texts and one wrong sentence of the plan. None needs a new study.

## Verified plan claims

| claim (plan section) | verdict |
| --- | --- |
| The natural and interventional no-Z fits agree bit for bit; ratios read `experimental` and `supported` (0) | verified on the 400-row sweep frame, not on the S0 seed (check A). Estimate, SE, interval and influence curve are equal for all six estimates |
| Second configuration: a continuous outcome with no Z reads `supported` as interventional, `experimental` as natural (0) | verified (check A), blocks and differences |
| `MEDIATION_MEASURED` :121, `MEDIATION_MEASURED_SCALES` :132, `mediation_support` :200, `ratio` :584-608, `_result` :1411-1440 (3) | verified |
| Without Z the two functionals are one computation (1) | verified. `fit` (:1135-1175) reads `functional` only to branch to the incremental fit. `_mediation_nuisance.py` and `_mediation_targeting.py` never read it: both branch on `data.confounder`. `functional` then sets only names (:1337), the support (:1428) and the stored field. The refusal at :975 is the one other static read |
| `labels` gives ratio labels to law S only, `mediation_static.py:517-525` (0, 1) | verified |
| The evidence table of section 1 | verified (check B): 27 gated positive calibration cells, all passing. S: 3 blocks, 3 effects, 3 ratios. Sv, S0 and S_cont: 3 blocks, 3 effects each. Only S0 has `has_z=False`; only S_cont is continuous (`_mediation_static_law.py:189-199`) |
| `mediation-incremental` ran S and S0 (1) | verified (check B): 11 cells on each law, 22 of 22 passing, no ratio |
| `ratio_contrast` changes through `Support.derives` (1) | verified: `results.py:1698-1702` passes `quantity="risk ratio"` |
| `smooth_contrast` changes through `Support.derives` (1) | **false**, finding 2 |
| No other code reads the tables (3, 6) | verified by grep. `mediation_support` has one library caller, `_result`. Summary, `to_frame`, assessment and plots read each estimate's label |
| Roadmap X5 (b), `docs/roadmap.md:794` (7) | verified |
| No learner enters the label (2) | verified. The new key reads the design's confounder only |

## Checks run

A. `.venv/bin/python /tmp/x224-review/fit.py` (deleted): `_capability_sweep_support._mediation_frame(confounder=False)`,
n = 400, two folds, `random_state=0`, through `CausalStudy`. Output, condensed:

```text
binary, ratio:       6 pairs, psi/SE/ci/influence curve equal: all True
                     ide_rr|nde_rr, iie_rr|nie_rr, ite_rr|nte_rr: supported | experimental; blocks supported | supported
binary, difference:  6 pairs equal; all supported | supported
continuous, diff.:   6 pairs equal; all supported | experimental
interventional, both binary scales: result.ratio supported, ratio_contrast supported,
                     smooth_contrast (ratio) experimental, smooth_contrast (difference) experimental
save and load:       labels as saved; result.ratio as before the save
```

B. `python3 -I /tmp/x224-review/b.py` (deleted) on the two `properties.csv` files, counting
`interval_calibration` cells that end in `__correctly_specified`:

```text
mediation_static 27, passed True: 27
mediation_incremental 22, passed True: 22
```

C. `.venv/bin/python /tmp/x224-review/mut.py` (deleted): a no-Z interventional fit whose blocks have
`derives=()`, as section 3 leaves them, passed to today's `result.ratio()`, which ignores the
confounder and so stands for the `confounder=True` mutation of `ratio`:

```text
experimental | This estimate's inputs name no registered support row, so their record does not establish that a study measured this derived quantity. | ()
```

## Findings

### 1. Major: the mutation of `ratio` survives the tests as planned

Section 4 says that forcing `confounder=True` in `MediationResult.ratio` must fail a test. Its
tests of `result.ratio()` on a no-Z fit assert the label only. Check C shows the label stays
`experimental` under that mutation, because the blocks no longer carry `derives` and
`combine_support` downgrades the ratio by itself. What the mutation breaks is the reason, which
falls back to `NO_ROW_DERIVED_REASON`, and the evidence, which becomes `()` instead of `("X5",)`.
The scope asks to align result reasons, so this is part of the acceptance.

Fix: on the no-Z interventional fit, assert for `result.ratio()` that the reason holds the new
"without a mediator-outcome confounder" ratio sentence once, that `NO_ROW_DERIVED_REASON` is absent
and that the evidence is `("X5",)`. The simplest place is a no-Z interventional case in
`TestMediationDerived.test_a_ratio_helper_agrees_with_the_result`
(`tests/unit/test_support_reason_text.py:311-341`), which already checks all three. The third
mutation, unconditional `derives`, is caught only by `ratio_contrast`, so keep that assertion.

### 2. Minor: `smooth_contrast` does not change

Section 1, item 2 lists `smooth_contrast` among the labels that go from `supported` to
`experimental`. It passes no `quantity` (`inference/results.py:906`), so it already reads
`experimental` on every mediation fit, a difference that equals a reported effect included (check A,
and `docs/technical-reference/mediation.md:389-393`). Section 4's "the differences stay `supported`,
and `ratio_contrast` and `smooth_contrast` agree" can be read as asking for a `supported`
`smooth_contrast` difference, which would fail or invite a wrong widening.

Fix: drop `smooth_contrast` from item 2. In section 4 say it reads `experimental` before and after.

### 3. Minor: the scale sentence is false where no law of the design exists, and can repeat

For an unmeasured configuration on the ratio scale the plan gives both sentences. The second says
"the study's laws of that design have no ratio calibration row". No law has a continuous outcome
and no Z, so there "the study's laws of that design" names nothing. The plan also leaves two points
of `ratio` open. `_unmeasured` already joins the blocks' own reasons, so a shared helper that
returns both sentences would print the configuration sentence twice. And the current
continuous-outcome branch (:601-607) is neither kept nor removed.

Fix: word the scale sentence without presupposing a law, for example "no registered law of that
design has a {scale} calibration row". Have `ratio` add only the scale sentence. State that the
continuous branch goes, or stays.

### 4. Minor: existing assertions that the change breaks or empties are not listed

- `tests/unit/test_mediation_refusals.py:284` asserts `("natural", "continuous") not in
  MEDIATION_MEASURED`. With three-part keys it passes for any table, so it must become
  `("natural", False, "continuous")`.
- `tests/unit/test_mediation_refusals.py:303` and `tests/unit/test_mediation_result.py:143` pin "no
  natural-effect law has a ratio calibration row", which the new wording removes.
- `tests/unit/test_support_reason_text.py:320` pins "ratio calibration row". Keep that phrase.
- The doctest of `mediation_support` (:259-263) needs `confounder=`.

Fix: name these in section 4.

### 5. Minor: the tie from table to study needs its mapping stated

The study fits S0 as `natural` only (`_mediation_static_law.py:970`), so the entry
interventional/no Z/binary comes from the shared computation and not from a declared interventional
law. A tie on `has_z` and `continuous` alone does not say which functional a law licenses. An
implementer could exempt that entry, and the exemption is the entry this row is about.

Fix: state the rule in the test: a law with Z licenses `interventional`; a law without Z licenses
`natural` and `interventional`, because the fits are equal, and the bit-equality test is cited as
the ground. Also tie the incremental entries to `mediation_incremental.LAWS` and `has_z`: it costs
one more loop and covers the whole table.

### 6. Minor: documentation details to settle now

The page list covers every statement I found that becomes false. Three entries are vague:

- `method-evidence/mediation-effects.md` is conditional ("if a statement there ..."). Its Limits row
  on "a binary treatment, a binary $Z$ ..." lists the experimental configurations and omits both new
  ones. Make the edit unconditional.
- `docs/technical-reference/mediation.md:17` covers a binary $Z$ only, so the kept no-Z blocks and
  differences have no status row. Add one that cites law S0 and the shared computation. In the table
  at :378-383, split the interventional rows by $Z$. Line 376 names `MEDIATION_MEASURED_SCALES`,
  which the plan removes.
- `docs/technical-reference/evidence.md:663-666`: the interventional rows cite S, Sv and S-cont. Add
  S0 for no-Z blocks and differences, and the two gaps under "not covered".

### 7. Nit: loaded results

A result saved before the fix keeps its old labels, and `ratio_contrast` on it reads the old
`derives`. The compatibility rule in `CLAUDE.md` allows this and the version warning covers it. One
sentence in section 6 would record that it was considered.

## Checks with no finding

- Theory (check 2 of the brief): no finding.
- Evidence table (3): no finding.
- Label routes (4): fit estimates, `ratio`, `contrast`, both helpers, `CausalStudy`, summary, frame,
  assessment, plots and reload. After the change no route leaves an unearned `supported` on the two
  configurations, and no measured label is lost.
- Nuisance standard (7): no finding.
- No new calibration study: I found nothing against that decision.

## Remediation (plan rev 2)

| finding | adopted | section changed |
| --- | --- | --- |
| 1 | yes | 4: the no-Z case of `TestMediationDerived` checks the reason and the evidence |
| 2 | yes | 1 and 4 |
| 3 | yes | 3: the scale sentence names outcome and design and presupposes no law; `ratio` adds it alone; the continuous branch goes |
| 4 | yes | 4 |
| 5 | yes | 4: the licensing rule is stated and the incremental entries are tied |
| 6 | yes | 7 |
| 7 | yes | 6 |

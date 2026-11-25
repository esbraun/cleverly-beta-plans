# X123 part (f) implementation review

**Verdict: merge after fixes.** Counts: blocker 0, major 0, minor 3, nit 3.

Reviewed: worktree `/home/user/wt-x123-f`, branch `claude/x123-f` at `11b4e53` ("Refuse a known
trial probability on TrialWithExternalData"), diffed against `origin/claude/x124-b` (`ee18a95`).
Plan: `plan-f.md` rev 2. `cleverly.__file__` resolved to the worktree's `src/`.

The implementation does what the plan asks. The field, the refusal record, the table entry, the
docstring, four docs places and the tests all match plan sections 1, 3, 4 and 7. Nothing outside the
plan changed. The refusal text matches the plan's text word for word. The X124 role-check change
(`_trial_role_declared`) is needed and right. The old truthiness check let `0`, `{}` and `False`
through silently, and it raised a bare `ValueError` for an array. It has two small edge cases
(finding 1).

## Verified

| claim | how checked | result |
| --- | --- | --- |
| field `treatment_probabilities: Any = field(default=None, kw_only=True)` after X124's roles | `study.py:1077` | yes. Same `Any`/`None` as `PointTreatment` (`study.py:637`) |
| record is `implementation_gap`, F40, with the plan's text and alternative | `study.py:957-975` vs plan section 1 | identical |
| one ordered table drives the checks and the test | X124's `TRIAL_ROLE_REFUSALS` (plan's `_TRIAL_REFUSE_ONLY_FIELDS`) gains the sixth entry; defaults come from `dataclasses.fields` and not from the table | equivalent to the plan's design. The plan's open question 2 is answered by PR B |
| refused before any data is read and before `tuple(self.adjustment)` | `study.py:1080-1084`; probe | yes |
| every non-`None` form refused: mapping, pairs, `0.5`, `0`, `False`, `{}`, ndarray, `pd.Series` | probe script | all `CapabilityError` with the F40 record |
| X124 roles under the new check | probe | `weights=""`, `cluster=""`, `intermediate=""` are now refused (the old check accepted them silently). `strata=[]`, `np.array([])` and `pd.Index([])` are still accepted. `strata="W"` is refused |
| `PointTreatment` has the role, so the alternative points to a real field | `test_every_refused_role_is_a_point_treatment_role` | passes |
| the mutation test the adaptive-tmle.md sentence cites exists and does what the sentence says | `test_atmle_exact.py:539-555` | yes. It puts `g(a \| S=1, W)` in place of the pooled `g` in `C`, slope in (0.85, 1.15) |
| the UG trial-alone sentence has a source | `point-treatment-tmle.md:1272` (interval not conservative under cross-fit or fixed parametric `Q`), `:1299-1300` (ATE bound unchanged) | yes, except for the complete-data condition (finding 2) |
| F40 row and summary row 220 carry the `efficiency` kind | `roadmap.md:220`, `:2684` | yes |
| refusal tables split with X124 | `adaptive-tmle.md:347-348`, `scope-and-refusals.md:312-313` | yes. adaptive-tmle.md's row still said "not accepted by the design" on PR B, and this part corrects it to `implementation_gap`, F40, as the code does |
| prose ledger | `python -m tests.prose` exits 0. One new `accepted:` row (`631717bfd014`) for the split "What the method refuses" paragraph. The split was needed to stay within six sentences, and the link to scope-and-refusals sits in the next paragraph | judged; no stale row |
| docs build with `-W` | `sphinx-build -W --keep-going -b html docs <scratch>` | `build succeeded`, rc 0 |
| targeted tests | `pytest -n 4` over `test_atmle_refusals`, `test_refusal_codes`, `test_refusal_test_names`, `test_refusals`, `test_refusal_paths`, `test_refusal_round_trips`, `test_documentation_api`, `test_documentation_links`, `test_documentation_prose`, `test_sweep_coverage`, `test_causal_study` | 5978 passed |
| plots and assessment | the refusal fires at construction, so no result reaches a plot, refutation, validation or sensitivity call. No `KINDS` entry, no plot-matrix entry. The diff adds no exemption | no finding |
| Python 3.11-3.13 | `field(kw_only=True)` and `dataclasses.fields` in `__post_init__` work on 3.10 and later. No version branch | no finding |
| compatibility code | none | no finding |

Mutation controls (each applied to a copy of `study.py`, then restored and checked by sha256):

| mutation | result |
| --- | --- |
| M1: the old `if getattr(self, role):` check | 3 failed (`zero`, `empty-mapping`, `array`) |
| M2: `return value != default` in the sequence branch | **0 failed** (finding 1b) |
| M3: refuse-only loop moved after the adjustment checks | 1 failed (`test_the_refused_roles_are_checked_first_and_in_table_order`) |
| M4: `reversed(TRIAL_ROLE_REFUSALS)` | 1 failed (same test) |

## Check results

1. Plan conformance: no finding. Every item in sections 1, 3, 4 and 7 is built. The only deviation
   is that defaults are read from `dataclasses.fields`, not stored in the table, which has the
   same effect.
2. Correctness: findings 1a and 1b, both edge cases of X124's role check. The new field's path is
   correct for every form tried.
3. Tests: finding 1b. W-f1, W-f2 and W-f3 are present and fail under M1, M3 and M4. W-f4 relies
   on `test_refusal_codes.py`, which passes.
4. Docs claims: findings 2 and 3, nit 4.
5. Project rules: no finding. Numpydoc `name : None` form, prose ledger judged, docs build clean.
6. Pattern: `drtmle.py:910` and `tmle.py:3305` also refuse keywords by truthiness
   (`if getattr(self, keyword, None):`). Those attributes are estimator axes that are normalised
   to `None` or a tuple before this point, so the silent-falsy hole does not reach them from a user
   value. Not a defect in this row.
7. Plots and assessment: no finding.

## Findings

### 1a. minor: `strata=None` and a non-iterable `strata` now raise a bare `TypeError`

`src/cleverly/study.py:988`. Input: `TrialWithExternalData(..., strata=None)` or `strata=3`.
On PR B, `strata=None` was accepted as "no strata" and `strata=3` got the typed F40 refusal. Now
both raise `TypeError: 'NoneType' object is not iterable` (or `'int' object ...`) from
`tuple(value)`. `PointTreatment(strata=None)` also raises a bare `TypeError`, so `None` is
consistent with the sibling. `strata=3` losing its typed refusal is a small regression.

Smallest fix: in `_trial_role_declared`, treat `None` as the default for the sequence role, and a
non-iterable as declared. For example, `if value is None: return False`, then
`try: return tuple(value) != tuple(default)` with `except TypeError: return True`. Alternatively,
keep the bare `TypeError` for `None`, which matches `PointTreatment`, and only make `strata=3`
refuse.

### 1b. minor: no witness that an empty `strata` is accepted (mutation M2 survives)

`tests/unit/test_atmle_refusals.py:171-215`. Input: `strata=[]`. If the sequence branch compares
`value != default` without `tuple(...)`, `[] != ()` is true, and a user's empty list is refused.
No test fails (M2: 80 passed). Plan section 3 names this case ("`[]` counts as the default").

Smallest fix: in `test_an_explicit_none_probability_is_the_default_design`, or in a new small
test, assert that `_design(strata=[])` and `_design(strata=np.array([], dtype=str))` construct
and compare equal to `_design()`. Also add `weights=""` to a refusal test, so the
empty-string behaviour of the None-default roles is pinned.

### 2. minor: the UG trial-alone sentence drops the complete-data condition

`docs/user-guide/trial-with-external-data.md:142-145`. "Its interval then needs no model of who got
treated, as long as the outcome model is fitted on other rows than it predicts (cross-fitting) or is
a fixed formula." The owning row (`point-treatment-tmle.md:1272`) states the property "on complete
data with no `intermediate=`". The same page offers `missingness=` for missing outcomes (line 153).
With missing outcomes, the trial-alone interval still needs a model of which outcomes were
recorded. The sentence is true as worded, but a reader could take it as "the interval needs no
nuisance model".

Smallest fix: add the condition in plain words, for example "as long as no outcome is missing and
the outcome model is ...".

### 3. nit: "when the bias is nonzero, D_w is not orthogonal" is stated as always true

`docs/technical-reference/adaptive-tmle.md:272-274`, the F40 row at `roadmap.md:2684`, and the
record's "if the external rows are biased" (`study.py:966`). The review's projection is
`πe(1−e)[(1−Π(W,1))τ_S(W,1)/g + (1−Π(W,0))τ_S(W,0)/(1−g)]`. With external rows in both arms, the
two terms can cancel for a nonzero bias. The formula also assumes working models that contain
`τ_A` and `τ_S`. The direction of the claim (no gain at zero bias, a gain in general otherwise) is
right.

Smallest fix: "When the external rows' bias is nonzero, $D_w$ is in general not orthogonal ...".
The refusal text can stay as it is, since "a smaller influence function exists ... if the external
rows are biased" is a "can", not a magnitude.

### 4. nit: "the narrowest possible interval"

`docs/user-guide/trial-with-external-data.md:144-145`. The sentence stands for "the efficiency
bound of the ATE is unchanged" (`point-treatment-tmle.md:1299-1300`), and that is accurate for the
`ATE()` the example fits. Optional: "the best precision any method can reach for this effect does
not improve", which is closer to the source and does not read as a claim about the reported
interval. A known-mechanism interval can be wider than one with a well-specified fitted mechanism
(row 1273).

### 5. nit: defaults read from `dataclasses.fields` assume a plain `default`

`src/cleverly/study.py:1080`. If a future refused role used `default_factory`, `item.default` is
`MISSING` and every construction would fail with `TypeError`. That failure is loud and immediate,
so this is optional. Storing the default in the table, as plan section 3 drew it, would remove the
assumption.

### 6. nit: `test_an_unsupported_role_is_refused_with_its_record` passes the string `"W"` for `treatment_probabilities`

`tests/unit/test_atmle_refusals.py:128`. This is harmless, because the dedicated form test covers
the realistic shapes. A mapping value would make the generic test read naturally.

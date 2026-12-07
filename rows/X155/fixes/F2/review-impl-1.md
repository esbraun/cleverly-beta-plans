# X155-F2 implementation review 1

Reviewer: fresh subagent. Code under review: `claude/x155-f2` HEAD `25ed5d19` in `/home/user/wt-f2`
(on top of PR #1035, X155-F1, not re-reviewed). Read and run only; nothing modified there.

## Verdict: merge after fixes

The fix closes the finding for the dictionaries the finding and the review exercised (a declared
`Tensor`, a declared `Sieve` over a tensor) in point and regimen paths, in plan and fit, before
any learner, with plan == fit. Both new tests fail without the fix (mutation control below). One
should-fix remains: two declared composites (`Interactions`, and `Additive` over a `Tensor`) still
die with a bare `MemoryError`, now *inside the size guard*, because their `n_terms` enumerates
names. The commit and docs claim the limit "holds for every dictionary", so either close that
(preferred, small) or scope the claim and file it.

## What was checked

- Paths. `fit_dictionary` is called only from `direct.plan_dictionaries` (`direct.py:233`) and
  `longitudinal._stage_dictionaries` (`longitudinal.py:265`). Point, MAR and MTP/dose fits reach
  `plan_dictionaries` in `engine._nuisances` (`engine.py:308`) before `_fit_nuisances`, and plans
  in `_plan_extras` (`engine.py:426`). Regimens (and the nested recursion, which runs through the
  regimen representer; `nested.py` builds no dictionary) reach `plan_regimen_dictionaries` from
  `_preflight` (`longitudinal.py:990`) for fit and plan alike. All guarded.
- Size counted = size built. `StageDictionary.n_columns = 1 + basis.n_terms`
  (`dictionary.py:321`); `evaluate` for a declared dictionary is `[1, basis.evaluate(frame)]`
  and the cell indicator multiplies, never widens (`direct.py:374`). `UserBasis.evaluate` raises
  unless the returned shape is `(n, n_terms)` (`bases.py:1570`), so declared terms = columns. A
  user `Sieve` of kind `sieve` is sized on `_grown(basis, size_at(n_train))`, the uncapped member
  actually evaluated; a `fixed` one on `at(n_train)`. Each fold is checked at its own training
  size. Saturated `Tensor` of `Indicators` with levels counts levels (minus reference) per factor,
  as evaluated.
- Registered use (question 2). Studies use `DICTIONARIES` = default, `MAIN_TERMS`,
  `REV1_ADDITIVE` (`tests/studies/riesz_study_tools.py:209`), all tiny `UserBasis`;
  `_riesz_kinds.py` uses a saturated 2x2 tensor and `Additive` of two cosines; the capability
  sweep reuses those; no docs page or notebook declares a dictionary. Nothing registered
  approaches 4,096, so nothing newly refuses. "study moved: none" holds.
- Refusal vs memory guard (question 3). Right call. The 4,096 limit is documented as the
  solver's limit (TR `riesz-tmle.md:157`), not a byte budget; CNS's `p <= C n^C` allows wider
  dictionaries, so the gap is an implementation gap, and `IMPLEMENTATION_GAP` + R2 (roadmap R2
  lists "sieves beyond 4,096 columns") is the right record. Byte-based guarding at large n stays
  with X141 as the finding says. The record is well-formed (reason, condition, alternative,
  roadmap) and the alternative no longer sends a declared-dictionary user back to
  `DirectRiesz(dictionary=...)` in a loop.
- Tests. `tests/unit/test_riesz_direct.py`, `test_riesz_longitudinal.py`,
  `test_riesz_refusals.py` filtered on oversized/wide/refus/limit/dictionary: 221 passed (23 s).
  `test_documentation_prose.py`: 25 passed.
- Mutation control. In a scratch copy with the guard put back to `fitted.default and refusal is
  not None` in both `direct.py` and `longitudinal.py`, both new tests fail: the point test with
  "a learner ran before the dictionary refusal", the regimen test with "DID NOT RAISE". Plan ==
  fit refusal equality is asserted in both new tests.
- Probe. `p02_user_dictionary_size.py` (n = 600, 8 covariates) on the branch: `tensor` and `sieve`
  now refuse in 0.0 s at 0.23 GB in both `planned_fits` and `estimate`, with the declared text.

## Findings

### F2-I1 (should-fix, moderate): `Interactions` and `Additive`-over-`Tensor` still crash in the guard

`bases.py:1162-1164` (`Additive.n_terms`) and `bases.py:1399-1401` (`Interactions.n_terms`) are
`len(self.terms)`, and `Additive.terms` calls `_block_terms(b)`, which names a `Tensor`
component's terms (`bases.py:1261`). So F1's count-without-naming covers a top-level `Tensor`
only. Probe variants (same p02 data, n = 600, 8 covariates, `prlimit --as=6e9`):

| declared dictionary | `planned_fits` | `estimate` |
| --- | --- | --- |
| `Interactions(Additive(8 x Cosine(10)), 8)` | bare `MemoryError`, 5.7 s, 4.2 GB | bare `MemoryError`, 4.9 s, 4.2 GB |
| `Additive(Tensor(8 x Cosine(10)))` | bare `MemoryError`, 10.0 s, 4.2 GB | bare `MemoryError`, 9.8 s, 4.2 GB |

Standalone, `Interactions(Additive(7 x Cosine(10)), 7).n_terms` takes 3.5 s and 2.5 GB just to
return 19,487,171. This is not a regression (the old code also evaluated `fitted.n_columns` for a
declared dictionary before the `default` gate), but it is the finding's defect on a documented
option, and it contradicts the commit message, the TR sentence (`riesz-tmle.md:165`), the
capabilities sentence and the `DirectRiesz` docstring (`representers.py:89-91`), which all say any
declared dictionary above 4,096 is refused. Fix: give `Additive.n_terms` and
`Interactions.n_terms` closed-form counts (sum of block sizes plus the shared intercept; plus,
per interaction group, the product of block sizes), with block size = `n_terms` minus one when
the component leads with the intercept (a `Tensor` leads with it iff both factors do), and a
witness like the existing `Tensor.terms` monkeypatch test for each. Alternative if deferred:
narrow the claims to "a dictionary whose size can be counted" and file the rest under X141/F1
follow-up; I recommend fixing, it is a few lines.

### F2-I2 (minor): stale "default" wording in docstrings the change makes false

- `src/cleverly/riesz/engine.py:295-296` (`_nuisances`): "so an oversized default refuses (R-D4)".
- `src/cleverly/riesz/engine.py:417-418` (`_plan_extras`): "An oversized default dictionary
  refuses here (R-D4)".
- `src/cleverly/riesz/longitudinal.py:935-937` and `:957` (`_preflight`): "a direct representer
  whose default dictionary at some node exceeds ..." and "R-D4 on an oversized default
  dictionary".

Each should drop "default" (or say "default or declared"), as the commit did in `direct.py` and
`plan_regimen_dictionaries`.

### F2-I3 (minor): new point test's docstring is wrong and promises an unchecked boundary

`tests/unit/test_riesz_direct.py:928`: "A tensor of two 70-term cosine bases has 4,901 columns."
`Cosine([...], 70)` has 71 terms with its intercept, so the tensor has 5,041 and the dictionary
5,042 (checked). `:930-931`: "One column fewer than the limit still fits." Nothing in the test
checks it. Correct the number and either add the boundary (e.g. `dictionary_size_refusal(...,
4096, default=False) is None`, `4097` refused) or drop the sentence.

### F2-I4 (minor): the declared record is not pinned in the refusal-record test

`tests/unit/test_riesz_refusals.py:910-917` pins the default R-D4 record by reason, roadmap and a
condition phrase at the 4,096/4,097 boundary, which is the module's stated convention (module
docstring, lines 5-7). The declared variant has no such pin: the point test checks roadmap and
"declared dictionary" but not `RefusalReason.IMPLEMENTATION_GAP`, and no test checks its boundary.
Add the `default=False` case to that test (this also covers F2-I3's boundary).

### F2-I5 (nit): two texts, two number formats; hard-coded limit in the alternative

`src/cleverly/riesz/_refusals.py:306-310` formats columns as `4,097` and writes the limit
literally ("at most 4,096 columns") in the alternative; the default text at `:316` writes `4097`.
Use `{DICTIONARY_LIMIT:,}` in the alternative, and consider one format for both (the default's
pin at `test_riesz_refusals.py:917` expects `4097`, so changing it means updating that pin).

## Docs (question 5)

`riesz-tmle.md:165-166`, the new SR row (`scope-and-refusals.md:1100`), `capabilities.md:165-168`
and the `DirectRiesz` docstring are accurate for every countable dictionary, short, and within
`.claude/rules/documentation.md` (reader page states behaviour, links the owning SR page; no
copied case list). They overclaim only through F2-I1. The prose ledger test passes.

## Author response

All five findings are fixed in d0a5a8c3 on `claude/x155-f2`.

- F2-I1: `Additive.n_terms` and `Interactions.n_terms` now count in closed form (`math.prod` over
  block sizes) without naming terms, so a wide `Interactions` or `Additive`-over-`Tensor`
  dictionary refuses in 0.0 s. `test_bases` pins that the count equals the named count on small
  shapes and that wide shapes count without naming.
- F2-I2: the docstrings that said "default" now describe both texts (including engine `_nuisances`).
- F2-I3: the point test's docstring is corrected and the 4,096/4,097 boundary is tested.
- F2-I4: `test_riesz_refusals` pins the declared record (reason, roadmap, phrase) at the boundary.
- F2-I5: the alternative uses `{DICTIONARY_LIMIT:,}`; both texts print the column count the same
  way, so the default pin is unchanged.

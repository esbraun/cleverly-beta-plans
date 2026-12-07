# X155-F4 implementation review 1 (branch `claude/x155-f4`, 1dba3ef5 over origin/main bcf54f01)

Verdict: **merge after fixes** (the source fix is correct and complete; the fixes asked are one
missing regimen witness and two small doc accuracies, none blocking on its own).

Method: read the diff and every consumer of the key; ran the new and neighbouring tests on a
scratch export of the branch (`test_riesz_direct.py`, `test_riesz_longitudinal.py`,
`test_riesz_support.py`: 147 passed); ran the branch tests against origin/main `src`
(6 failed, 1 passed: the four off-default point params, the point label test and the regimen
test fail; the studied-defaults param passes, as it should); ran one mutation (below). Note: the
shared checkout at /home/user/cleverly-tmle was moved to `claude/x155-f5` by another session
during this review, so all runs used `git archive` exports, not the working tree.

## What checks out

- Single path. Both keys go through `support_options`: point via `point_key`
  (`_support.py:1834`), regimen via `longitudinal_key` (`_support.py:2150`), and the point
  preflight (`engine.py:270`). `classify`, planned fits, `available_methods` and the capability
  sweep all reach the key through these; persistence stores the fitted label and does not rebuild
  the key. No other site builds a Riesz key.
- No consumer compares the *key* values: `tuning == "appendix"` at `engine.py:427`,
  `longitudinal.py:325/1029`, `direct.py:483` and `_refusals.py:559` all read
  `strategy.tuning` (the real setting), which is right; `diagnostics.py:360` and `report.py:165`
  display `representer.tuning`. `direct_conditions(kind=...)` now receives `declared_sieve`,
  which matches none of its branches, so no wrong text is added.
- No registered arm moves: every study builds `DirectRiesz()` or
  `DirectRiesz(dictionary=<None|UserBasis>, tuning=...)` (`riesz_study_tools.py:293`,
  `riesz_regimen.py:332`); the canonical manifests record `dictionary: default` for D-sieve and
  D-appendix, and `UserBasis` dictionaries classify `fixed`, never `sieve`. D-appendix keys
  `appendix` before and after. The studied-defaults param still reads `RZ01`.
- Other dataclass fields: `target` admits only `"stage"`; `c3`/`max_iter` are refused beside
  `tuning="theorem"` (`representers.py:149`) and appendix keys are experimental anyway, so
  returning `self.tuning` for appendix is fine.
- Comparison robustness: `penalty` must be `"cv"` or an `int`/`float` (np.float64 passes and
  compares `!= "cv"` as True); `np.float64(0.1) == 0.1`; `inner_folds` must be a builtin `int`.
  Any float not bit-equal to 0.1 (e.g. `0.3 - 0.2`) keys `user`, which errs toward experimental.
  An explicit `DirectRiesz(penalty="cv", c2=0.1, inner_folds=5)` keys `theorem`, correctly.
- No compat shim, no allow-list or shared test edited; `RIESZ_OPTION_VALUES` extended in place.
- Mutations: `support_tuning` returning `self.tuning` fails the point params and the regimen
  test; `support_dictionary` ignoring `self.dictionary` fails the point `declared sieve` param;
  reverting either call site in `engine.py` fails the point tests.

## Findings

1. **major** `tests/unit/test_riesz_longitudinal.py:461` - the regimen dictionary route has no
   witness. Mutation run: reverting `longitudinal.py:855-857` to
   `kinds.add(dictionary_kind(strategy.dictionary, names, continuous))` (the pre-fix line) leaves
   `test_riesz_longitudinal.py` and `test_riesz_support.py` green (56 passed), although a user
   `Sieve` of kind `sieve` on a regimen fit then reads `RZ05` again, the exact blocker the
   finding names ("on point and regimen keys", "label witnesses for each setting"). Fix: add a
   regimen fit (or a `classify` on a shallow copy, as the point test does) with a declared
   cosine-tensor `Sieve` that `dictionary_kind` reads `sieve` at every node, asserting key
   `dictionary == "declared_sieve"` and no `RZ05` row. Cheap option: parametrize
   `test_a_hand_set_regimen_tuning_reads_experimental` over `penalty=0.5` and that sieve.

2. **minor** `docs/technical-reference/riesz-tmle.md:171` - the dictionary-kind table still
   says a user `Sieve` of kind `sieve` gets interval "shown", without the "experimental" the
   other non-default rows carry, while the new paragraph at :294 says it reads experimental.
   Fix: in the `sieve` row write "shown; a user `Sieve` keys `declared_sieve` and reads
   experimental", or split the row.

3. **minor** `src/cleverly/riesz/engine.py:276` / `_refusals.py:510` - the label of a `user` /
   `declared_sieve` fit explains itself only as "Nearest row: RZ01 (riesz-point), differing on
   options (tuning='user')" (observed on a probe fit). `user` is not a value a reader passed, so
   the reason names a key token rather than what is missing. CLAUDE.md asks to explain what is
   missing. Fix: pass the key values to `direct_conditions` (`kind=options["dictionary"],
   tuning=options["tuning"]`) and add one text each, e.g. "no registered study ran a hand-set
   penalty, c2 or inner_folds; every direct arm chose the penalty by five-fold cross-validation
   at c2=0.1." and "no registered study ran a user-declared sieve; the direct arms used the
   default sieve." (the `saturated` branch is the precedent). Optional if X182 owns the label
   wording, but then say so in the PR body.

4. **nit** `src/cleverly/riesz/longitudinal.py:860-866` - the new `kind != "sieve"` skip is
   unreachable: with `dictionary=None` every node is `sieve` (one kind), and with a user
   dictionary `support_dictionary` has already mapped `sieve` to `declared_sieve`, so a mixed set
   never holds `sieve`. (The pre-fix code could pick `sieve` for a mixed `{sieve, fixed}` user
   sieve; the mapping, not the skip, closes that.) Either drop the clause or keep it and say in
   the comment it is a guard, so a reader does not hunt for the case it handles.

5. **nit** `docs/user-guide/capabilities.md:168`, `riesz-tmle.md:294` - "set by hand" is
   slightly wrong: `DirectRiesz(penalty="cv", c2=0.1, inner_folds=5)` written out by hand keys
   `theorem` and reads supported. Say "changed from their defaults" (user guide) / "set to any
   other value" (reference). The user-guide paragraph stays at three sentences and the new
   sentence is 24 words; `tests.prose` reports nothing new.

6. **nit** `tests/unit/test_riesz_support.py:169-178` - the "row covers only its configuration"
   parametrize could gain `("tuning", "user")` and `("dictionary", "declared_sieve")`; cheap,
   and it pins RZ05 against the new values without a fit.

## Author response (X155)

- Major (no regimen declared-sieve witness): fixed. `test_a_declared_regimen_sieve_keys_apart_from_the_default`
  fails with the regimen `support_dictionary` call reverted.
- Minor (kind table): fixed; the `sieve` row says a user `Sieve` reads experimental.
- Minor (no `direct_conditions` text): accepted as is. An unmatched key already reads "No
  registered study covers this configuration. Nearest row: RZ01 (riesz-point), differing on
  options (tuning='user')", which names what is missing; the regimen route has no condition
  list, so a point-only condition would make the two routes' texts differ, and the synthetic
  covering-piece rows in the MTP label tests key on `penalty=0.5`.
- Nit (dead `kind != "sieve"` skip): removed.
- Nit ("set by hand"): reworded to "changed from its/their defaults" in code, docs and tests.
- Nit (support parametrize): added `declared_sieve` and `user`.

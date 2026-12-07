# X155-F4 implementation review 2 (narrow; branch `claude/x155-f4`, HEAD bb25eca4 over origin/main)

Verdict: **merge** (the nits below are optional and can be folded in without another review).

Method: read `git show HEAD` and the whole diff against origin/main. Ran
`test_riesz_longitudinal.py`, `test_riesz_support.py` and `test_riesz_direct.py` on the worktree
(150 passed). Ran `ruff check src tests` (clean) and `ruff format --check .` (clean). Ran
`tests.prose --path` on both touched pages; it reports only sentences that predate this change.
Ran `tests.docs_impact --base origin/main --body-file pr-body.md`, which PASSes. Ran one mutation
on a `git archive` export (below).

## Review-1 findings

1. **major, regimen witness**: fixed. `test_a_declared_regimen_sieve_keys_apart_from_the_default`
   (`tests/unit/test_riesz_longitudinal.py:473`). Mutation: I reverted
   `longitudinal.py:855-857` to `kinds.add(dictionary_kind(strategy.dictionary, names, continuous))`
   and the test fails with `assert 'sieve' == 'declared_sieve'` (`:486`). The test checks only the
   key, not the label. With the new `("dictionary", "declared_sieve")` parametrize in
   `test_riesz_support.py:175`, which shows RZ05 does not cover that value, this is sufficient.
2. **minor, kind table**: fixed (`docs/technical-reference/riesz-tmle.md:172`). The text reads
   "shown; experimental for a user `Sieve`, which no study ran".
3. **minor, no `direct_conditions` text**: the answer is acceptable. The CLAUDE.md rule
   ("Refuse unsupported but well-posed compositions explicitly and explain what is missing")
   covers refusals. These fits run and read experimental; they do not refuse. Their reason
   already says "No registered study covers this configuration" and names the differing option.
   The page at `riesz-tmle.md:294-297` defines both `user` and `declared_sieve`, so a reader can
   look up what the token means. The author's consistency argument checks out:
   `direct_conditions` is called only from the point preflight (`engine.py:274`), and the regimen
   route has no condition list, so a point-only text would make the two routes explain the same
   gap differently. The MTP argument also checks out. The synthetic covering-piece row
   (`test_riesz_direct.py:1231-1253`, predating this branch) fits at `penalty=0.5` and asserts
   `supported`, so a new `tuning == "user"` condition would flip it to experimental and need a
   test rework. That is a cost, not a principled bar. Together with the consistency point it is
   a fair reason to leave the wording to the label work. Nothing is silently approximated: the
   label errs toward experimental.
4. **nit, dead `kind != "sieve"` skip**: removed (`longitudinal.py:861`), and nothing is lost.
   `dictionary_kind(None, ...)` returns `"sieve"` unconditionally (`dictionary.py:239-240`), so
   the default dictionary yields the one-element set `{"sieve"}` and takes the `len(kinds) == 1`
   branch. For any user dictionary, `support_dictionary` maps `sieve` to `declared_sieve` before
   the set is built. So `"sieve"` never appears in a mixed set, and the `next(...)` branch can
   never pick it. The remaining expression is the same one as on origin/main.
5. **nit, "set by hand"**: fixed in code, docs, docstrings and test names.
6. **nit, support parametrize**: fixed (`test_riesz_support.py:175,177`).

## New findings

1. **nit** `docs/technical-reference/riesz-tmle.md:295-296`: the rewording reads as a garden
   path: "a theorem tuning with any of them changed from its default keys as `user`" can be
   misread as "its default keys". It also left line 296 at 109 characters, where the paragraph
   was wrapped at 100. Suggest: "a theorem tuning that changes any of them keys as `user`", then
   rewrap.
2. **nit** `docs/user-guide/capabilities.md:168` (111 characters) and
   `tests/unit/test_riesz_direct.py:1004` (106 characters, a docstring that ruff does not flag):
   the review-1 rewording left both lines unwrapped. This is cosmetic only, and no check fails
   on it.

## PR body

The body is accurate against the final diff:

- The test names match.
- The removed skip is absent from the net diff, so the body rightly does not mention it.
- The regimen witness claim ("Fails with the regimen call reverted") is confirmed by the mutation
  above.
- The docs paragraph matches the new wording.
- The four waivers are the ones `docs_impact` asks for.
- `study moved: none` holds: only the label changes; estimates are untouched.

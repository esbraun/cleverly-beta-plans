<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_01SGEzGjUnRawkmyRzYxJfL9?thread=cmsg_01SGEzGjUnRawkmyRzYxJfL9Hs55xxY3KP5x6KBykpW2pw)_

## What this changes

Fix-3 PR 3 registers the `asymmetric-wald` study and moves two classes of interval to the
constructions it measured:

- **A bounded difference of two binary-outcome means of one fit** (an ATE, a stratum effect, a
  regimen or policy contrast) forms its interval by correlated MOVER on the two means'
  range-logit intervals, with the correlation `(s_1^2 + s_0^2 - s_d^2) / (2 s_1 s_0)`. The
  estimate records its two means as `components` only when its estimate and curve are their
  difference (`with_components`); otherwise it keeps its own scale.
- **An unclustered continuous-outcome target** takes the skew-widened t: the hull of the t
  interval at `max(df, 5)` and its Cornish-Fisher correction by the curve's acceleration, so it
  contains the normal interval on every sample. This includes a working-model coefficient, its
  level means and an effect-curve row of a continuous outcome.

Every other estimate keeps its interval: bounded means keep PR 2's logit interval, and clustered
estimates, ratios, binary-outcome coefficients and bands are unchanged. `wald_test` inverts the
shipped interval, so `p < alpha` agrees with the interval excluding the null (a `nan` null gives
a `nan` test). Summaries show a df column only under a t reference or a skew-t estimate below 250
df, and `to_frame()` and `to_dict()` carry a skew-t estimate's `effective_df`. The two red-cell owners
`F3-difference-near-bound` and `F3-skewed-continuous` close; the small-sample-wald cells they
owned measured the replaced interval and move to `F3-normal-reference`.

Read first: `docs/technical-reference/inference.md` (section "Small-sample scale"), then
`src/cleverly/inference/influence.py` (`with_components`, `_wald_interval`, `wald_test`) and
`docs/technical-reference/method-evidence/asymmetric-wald-intervals.md`.

## Evidence

**Study: `asymmetric-wald`, registered as run** (declared run at `dc33a79`, policy
`reporting`): 1 of 1 primary rows and 12 of 12 gated cells pass (nine held-out cells of five new
laws and three owner cells; coverage legs on 2,000 fits and a one-sided tail clause on 4,000), no
falsifier fired, and both mutation witnesses fail their tail clause as they must. Its nine
(property, clause) pairs are bound in `tests/canonical/clause-bindings.csv`. The owner cells'
light-side tail clause needed a new composed kind, `affine+affine+se/<f>`, in
`tests/studies/evidence/property_failures.py`.

**Screen of every registered study** (`tests/studies/evidence/asymmetric_audit.py`,
`tests/canonical/asymmetric-audit-screen.csv`; counts at the first screen, before main's later studies merged):

| class | what the screen does | result |
| --- | --- | --- |
| paired differences (717 groups) | recomputed exactly under MOVER from committed arm and difference rows | 577 groups move some replicate's coverage (at most 0.0195); **no verdict flips**; 65 groups are outside MOVER's scope |
| unpaired differences (381 groups, 55 studies) | no arms recorded, so not recomputable | need plan 9.8 refits |
| continuous targets | no committed row holds the df or acceleration, so a widening screen at factors 1.02 to 1.25 over a superset that includes binary outcomes | 24 studies neutral; 123 read `refits` (smallest moving factor: 10 at 1.02, 7 at 1.05, 21 at 1.10, 85 at 1.25) |

No study is moved by the exact MOVER recomputation. The other 134 studies (123 with a widening
flip, and every study with an unpaired difference, since MOVER can narrow a side and no widening
bounds it) are settled by the plan 9.8 refit audit (`tests/studies/evidence/asymmetric_refit.py`):
a scope refit of replicate 0 of every property cell and primary scenario names which groups take
MOVER or the skew-widened t at head, with a replay check of each estimate and standard error
against its committed row, and 20 refits of each such group bound each side's half-width in both
directions; each committed verdict is re-judged at the four corners of that bound by the study's
own rule. `test_no_study_awaits_its_refits` fails while any study reads `refits`.

**Refit audit outcome** (run branch `fix3-refit-audit`, local queue, merged here): the screen now
lists 161 studies, 154 `neutral` and 7 `current`, and none reads `refits` or `moved`. 138 studies
took a scope refit; 25 had a group whose R_a bound reached a verdict and were settled by exact
refits of every affected replicate (`settle.csv`, judged by each study's own rule). Five studies
moved at the bound and were regenerated in full under the shipped intervals (declared runs on the
run branch): `ctmle-derivative`, `weighted-ltmle`, `refuter-calibration-band`, `cde-tmle` and
`hazard-time-varying-multinode`. Their verdict changes:

- `ctmle-derivative`: the `binary_declared_pair/ate` truth cell goes red (coverage 741/800,
  lower limit 0.8992; R passes at 742, SE ratio 0.93 for both). New red-cell owner
  `ctmle-derivative-coverage-draws`; support row `C10.in_sample` stays supported with a stated
  limit (`LIMIT_OWNERS`), since the owner records a finite-sample effect and no defect.
- `weighted-ltmle`: the `static__sharp_null` type-I cell turns green (0.0994) and leaves
  `RM18-ordinary-weighted`.
- `refuter-calibration-band`, `cde-tmle`, `hazard-time-varying-multinode`: coverage numbers
  move, no gated verdict changes (the band row stays red on its bias leg).

The settled power cell of `score-assessment` stays neutral. The four sensitivity-bound studies
(`marginal-bound-limit-coverage`, `omitted-variable-bound-plugin-se`, `omitted-variable-bound-se`,
`ovb-limit-coverage`) were refit through their own harnesses and are neutral; the plugin study's
209 refit refusals are the same 209 `truncation_active` property failures its committed run
records. Record files over 50 MB are committed gzip-compressed (`COMPRESS_BYTES`).

**Main's new studies.** Main's v0.2.5 screened and audited the DR-TMLE fold-wise studies for
the logit interval; this branch merges it. The asymmetric screen covers them too
(all three neutral after the refit audit).

**Tutorials re-executed:** 19 notebooks that print a difference of two proportions or a
continuous-outcome estimate. Limits moved by a few units in the last printed decimal. The prose
and the semantic callbacks follow, and the slow refit tier passes. `conditional-effects`,
`dose-response` and TWINS print no moved number and are unchanged.

**Shared tests.** Tests that pinned a PR 2 identity or normal interval now read the shipped one:
the golden continuous copy in `test_support_label.py` keeps its estimate and standard error as
the witness and re-reads its interval as the skew-widened t of those numbers (which must contain
the golden normal interval), and the shared OAT replay checks a difference's limits against MOVER
on the committed rows. One contract test changed meaning: the summary width test now lets a
table pass 78 characters only when its unbreakable cells do. The in-sample SNMM fixture (all rows
experimental, long coefficient names, a df column) cannot fit, and the renderer already prints
such a table wider.

**Byte-identical:** every committed study artifact except the five regenerated studies. The interval-audit screen rows of the
existing studies keep their dispositions; three reasons now point at `asymmetric_audit` for
their difference cells.

Test runs, local (the whole fast tier is left to CI):

```text
earlier head e179a9e6: tests/unit without test_method_evidence.py, 38053 passed; the four
  failures it found are fixed (one was environment-only package metadata)
after the regenerations (c65b21ea): test_method_evidence.py 10031 passed, 1323 skipped; the one
  provenance failure is fixed; documentation, red-cell, support and capability tests 8115 passed
after the run-branch merge (85f58b3a): tests/unit/test_asymmetric_audit.py passes, including
  test_no_study_awaits_its_refits
```

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy src` passes (the test modules are not mypy-clean on main and were not gated)
- [ ] `pytest -q -n auto --dist loadgroup` passes: the whole unit tier ran (results above); the
  failures it found are fixed and their files rerun, but the whole tier was not rerun on the head
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md` (the ledger did not change)
- [ ] `nox -s docs` passes: ran on an earlier head; left to the CI docs job for this head
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass: not run
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings (five declared runs; two stale `tmle_cde` provenance revisions removed)
- [x] `docs/roadmap.md` is updated: the two closed F3 owner rows leave it, F41 states that a bounded difference has no interval when either mean is withheld, and Fixes row 2 keeps `X8-drtmle-small-stratum`

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_015s36CpECLP3etbrSG5eGXG

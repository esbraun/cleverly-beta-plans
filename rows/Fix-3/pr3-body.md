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
`tests/canonical/asymmetric-audit-screen.csv`, 149 rows):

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

**Refit audit outcome:** <to fill from the runner's report: scope totals and replay, scale
counts, dispositions (neutral / moved), and the targeted reruns listed for any moved study>.

**Main's new studies.** Main's v0.2.5 screened and audited the DR-TMLE fold-wise studies for
the logit interval; this branch merges it. The asymmetric screen covers them too
(`stratified-drtmle-foldwise` reads `refits`, the other two neutral).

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

**Byte-identical:** every committed study artifact. The interval-audit screen rows of the
existing studies keep their dispositions; three reasons now point at `asymmetric_audit` for
their difference cells.

Test runs (two workers, one BLAS thread):

```text
tests/unit without test_method_evidence.py, at e179a9e6:
  38053 passed, 4 failed, 12 skipped, 1 xfailed (1:07:24)
  - 2 x test_ctmle_oat_per_arm_parametric_extensions_study_design: the band evidence read
    wald_test of a withheld estimate; fixed in b04e7d83, the file passes
  - test_documentation_api ParameterEstimate example: interval_scale now 'skew_t'; fixed in
    b04e7d83, passes
  - test_package_metadata: the shared venv's installed metadata says 0.2.4 against the
    merged 0.2.5 source; environment, not this branch
tests/unit/test_method_evidence.py, before e179a9e6:
  9312 passed, 1 failed, 1192 skipped (1:13:47)
  - the asymmetric-wald page quoted 6 of its 25 declared margins; fixed in 8ccef270, and
    the asymmetric parametrizations pass (58 passed, 12 skipped)
```

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy src` passes (the test modules are not mypy-clean on main and were not gated)
- [ ] `pytest -q -n auto --dist loadgroup` passes: the whole unit tier ran (results above); the
  failures it found are fixed and their files rerun, but the whole tier was not rerun on the head
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md` (the ledger did not change)
- [x] `nox -s docs` passes, if a document or a docstring changed (`sphinx-build -W --keep-going`)
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass: not run
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings (no study was regenerated)
- [x] `docs/roadmap.md` is updated: the two closed F3 owner rows leave it, F41 states that a bounded difference has no interval when either mean is withheld, and Fixes row 2 keeps `X8-drtmle-small-stratum`

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_015s36CpECLP3etbrSG5eGXG

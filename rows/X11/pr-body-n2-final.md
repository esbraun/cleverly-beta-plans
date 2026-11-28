<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqCgia7Y3wny5shHjyvr3WED)_

Row X11 (n2), PR 1 of 3: the point bound of a learned-rule value in every setting.

## What this changes

Claim: with every fold rule of every split held fixed, each report of a learned-rule fit is a
linear functional of the outcome regression, so the omitted-variable point bound of
Chernozhukov, Cinelli, Newey, Sharma and Syrgkanis (Theorem 2) applies with the representer of
that functional. This PR ships the point bound in every setting the fit admits, and the
asymmetric bound of the value of the optimal rule in the same settings and beside known regimes.
Limits (PR 2) and the benchmark (PR 3) keep their refusals.

Read first: `src/cleverly/sensitivity/_rule_bound.py`, then the learned-rule branches of
`_elements_for` and `_split_mean_elements` in `src/cleverly/sensitivity/omitted_variable.py`, then
`tests/unit/test_learned_rule_bound_settings.py`.

| setting | representer |
| --- | --- |
| stacked report | $\sum_v (W_v/W) 1\{a = d_v\} / g$ |
| `repeats` above 1 | $\bar g^\star / g$, $\bar g^\star = R^{-1}\sum_r g^\star_r$, one draw centred at the reported mean |
| `strata=` | $1\{S = s\} g^\star / (g\, p_s)$ for a stratum, unrestricted for the marginal value |
| three or more arms | $g^\star$ averages the one-hot fold rules over every arm |
| `intermediate=` | $1\{Z = z\} g^\star_z(A \mid W) / (g\, q(z \mid A, W))$ |
| contrast with a known regime $K$ | $(g^\star - K)/g$, reversed: its negative |
| contrast with the natural course | $g^\star/g - 1$, $m(O, f) = \sum_a g^\star f(a, W) - f(A, W)$ |

The optimal value's upper side reads, at each row, the largest second moment over regimes at a
vertex (`vertex_moments`). `nu2_estimator="doubly_robust"` with a known treatment mechanism and no
intermediate reads the doubly robust $\nu^2$ of the known vertex regime, which is exact; with an
estimated mechanism it refuses with `OPTIMAL_RULE_DOUBLY_ROBUST_NU2` (new F27 row).

Behaviour changes beyond the removed refusals:

- The DR $\nu^2$ zero check admits $\nu^2 = 0$ when the representer is identically zero (a
  stratum contrast whose rule equals the comparator there).
- A split-mean learned-rule fit combines its splits as one draw for every parameter it reports,
  known-regime values included, and its feature is `split_mean` in place of `repeats`.
- The natural-course contrast's $m(O, \alpha)$ is no longer negated for the reversed order.

## Evidence

No registered study evaluates the point bound (the `ovb_limit` rows license limits, which stay
refused), so no study is regenerated. The fits' estimates are unchanged.

Witnesses (CLAUDE.md "exact-law checks are blind"): each setting has an exact-law check of
Theorem 2 with a mutated weight that misses the long-minus-short difference, and a fit check on
rows where $g^\star$ is not one-hot (W1-W6, W14). The optimal value's vertex scale is checked by
hand in each setting, with the natural-course scale one below the value's (W15, W9), and the known
mechanism DR estimate against a hand-built vertex regime (W11).

## Shared tests edited

`tests/unit/_capability_sweep_support.py` gains kinds
`learned_rule+stacked`, `+repeats`, `+strata`, `+arms3`, `optimal_rule+repeats`, `+stacked`,
`+arms3`; `learned_rule+level`, `optimal_rule+strata`, `+known_regimes`, `+intermediate` and
`optimal_rule_contrast_study` now must answer the plug-in bound rows. M1 and M8 name the new
kinds; M2 and M3 name the two `repeats` kinds, whose truncation and refute rows decline over
several splits. The pins of the removed refusals in the learned-rule test files now assert that
the bound runs.

## Docs

Updated: `user-guide/learned-rules.md`, `point-treatment-tmle.md`, `validation-methods.md`, `scope-and-refusals.md`, `evidence.md`, `hard-stop-review.md`, the method-evidence pages `learned-rule-stacked.md` and `learned-rule-intermediate.md`, `roadmap.md`, `development/example-notebooks.md`, and the markdown of `examples/treatment-rules.ipynb` (no code cell changed). Each other page `docs_impact` lists is waived below.

## Checks

- `ruff format --check .`, `ruff check .`: clean. `mypy`: no issues in 283 source files.
- Before the merge of main: targeted pytest 8504 passed and 2755 passed, 1 skipped; the sweep on the learned and optimal kinds 345 passed; `pytest -q tests/unit/test_documentation_runtime.py -k treatment-rules -m slow` 1 passed; `nox -s docs` succeeded; `python -m tests.prose` left no unjudged finding.
- After merging main (#884, which edited the same doc rows and sweep kinds; the conflicts were resolved by keeping both changes): the optimal, compositions, intermediate, learned-rule bound, simulated-confounding, summary-coverage, docs-map and capability-predicate files 1286 passed; the sweep on the learned and optimal kinds 390 passed. The fast suite was not run in the cloud; CI runs it.
- `python -m tests.docs_impact --worktree --body-file` on this body: PASS.

Docs-waiver: docs/technical-reference/index.md: it quotes neither support sentence that changed
Docs-waiver: docs/user-guide/estimands.md: it names no omitted-variable bound of a rule
Docs-waiver: docs/user-guide/policies.md: it names no omitted-variable bound of a rule
Docs-waiver: docs/user-guide/sensitivity.md: the guide states no learned-rule setting and stays true
Docs-waiver: nu2_upper_estimator: a field of the bound and its elements, documented in their docstrings; the summary prints the estimator it names

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4Xubybzoynh4Wv4fyR

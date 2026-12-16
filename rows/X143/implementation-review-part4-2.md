# X143 part 4: implementation review 2

Branch `claude/x143-part4`, head `6cd7bfbf`. Round 1 reviewed head `221d28a5`; this round reviews
`git diff 221d28a5..6cd7bfbf`.

## Verdict: APPROVE

0 blockers, 0 majors, 0 minors, 3 nits. All 12 round-1 findings are closed, and the fixes added
no defect.

## Checks run

* **Targeted tests.** Run with `-n 4` on the four `test_omitted_variable_plugin_*` modules,
  `test_ctmle_logistic_plugin.py`, `test_plugin_stack_engine.py`, `test_plugin_stack_scale.py`,
  `test_x26_red_cells_reading.py` and `test_x26_crossfit_bias_reading.py`: **794 passed**.
* **Linters.** `ruff check .` and `ruff format --check .` are clean, and so is
  `MYPYPATH=src mypy src/cleverly/sensitivity`.
* **Mutations.** I ran them in a detached scratch worktree, now removed, against
  `test_plugin_stack_scale.py`. The three mutations that passed every test in round 1 now fail
  (C, V, W). I added six new mutations that act only after the first row block. All nine fail:

  | mutation | tests failing |
  | --- | --- |
  | C: score of the first block only | 52 |
  | V: `_row_blocks` loses the `lo` offset | 50 |
  | W: later blocks read the first block's design | 54 |
  | B: gather branch, first block only | 2 (`test_the_information_reads_any_row_order[block-7/64]`) |
  | X: `test_forms` (engine, `_second_order`) reads the first block only | 36 |
  | Y: `_TermRows._own_pass` reads the first block only | 4 (cell fits at block 64) |
  | Z: `_representer_gradient` drops the carried sum | 42, including both `test_the_gradient_is_the_one_pass_sum` cases |
  | Z2: `_representer_gradient` drops one row per later block | 42, including both gradient cases |
  | Z3: pass 2 indexes the shared probabilities without the block offset (`_second_order._g`) | 49 |
  | Z4: `LogisticStack.information` reads the first block only | 53 |

## Round-1 findings

| finding | status | evidence |
| --- | --- | --- |
| M1 split table row | closed | Line 2388 holds `$\nu^2$` on one line. Every table row in lines 2377 to 2390 has 3 pipes, and the docs diff holds no control character |
| M2 no multi-block witness | closed | See below |
| m1 replay zero rule | closed, rule sound | See below |
| m2 overclaims | closed | The page says "400 of the study's 80,000 fits", "no fit refuses on either path, so the witness does not exercise the refusal texts", and "near $\kappa = 10^{10}$, above which both refuse `singular`". The new paragraph split keeps each paragraph within the prose limit |
| m3 PR body | closed | `impl/draft-body.md` follows the template and names the file to read first. It states the contract and its zero rule, and gives "study moved: none" with each study on the path and its regeneration command. It also lists the tests, the shared-test edits, the deviations, the waiver and the checks with their counts |
| m4 exact-equality gradient | closed | `assert_allclose` with atol 1e-13 x max. Z and Z2 still fail both gradient cases |
| n1 frozen header | closed | Both headers name 5535a74b and 284e64dd |
| n2 `above` on the Cholesky route | closed | A comment explains it |
| n3 gather branch | closed | Covered against the frozen dense information at blocks None, 7 and 64; B fails it |
| n4 probabilities from the stack | closed | A comment in `_engine` records it |
| n5 `term_rows` | closed | `getattr(self.engine, "term_rows", None)` |
| n6 `FoldDesign.__array__`, `_FoldStack` | closed | The copy semantics are commented, and every field is documented under Parameters |

### M2: the multi-block parametrization reaches both modules

The `block` fixture patches `rows_per_block` in `_mechanism_stack` and `_second_order`. A grep of
both modules finds every block size derived through that one function at call time, with no
default bound at import:

* `information`, `_probabilities_and_score`, `_design_rank` and `_representer_gradient`;
* `_TermRows._own_pass`, the `block=` that `_engine` passes, and `PluginStack.__init__`.

`_design_rank` uses max(block, 2d). At d = 3 that gives blocks of 7 and 64 rows, so it splits
too.

The parametrization covers every `TestTheWholePath` case and the three route tests of
`TestTheStacks`. The mutation table proves that it splits:

* the `_stacks` passes (C, V, W, Z4);
* the gradient (Z, Z2);
* the term's own pass (Y);
* the engine's test-row forms (X) and pass 2 (Z3).

`TestTheMultiBlockControl` asserts two things on the wiring fits. Mutation C is invisible at the
default block. At 64 rows it refuses `score_not_zero` where the frozen path corrects. This also
proves that `sensitivity_elements` caches nothing across the parametrization.

### m1: the rounding-zero rule cannot hide a real deviation

The rule is used in `run.py` and in `assert_same_path`. When the frozen correction is at or below
16 eps x nu2 (about 3.6e-15 nu2), the head's correction must be below the same line. Otherwise the
correction is compared at its own magnitude.

* The floor is one-sided on the frozen value. A head that zeroes a real correction is compared at
  its own magnitude and fails.
* A head whose correction is nonzero where main's is a rounding zero fails the second condition.
* The only difference the rule can hide is one below about 3.6e-15 nu2 in absolute value. That is
  negligible against `nu2`, the quantity the correction adjusts, which is itself held to 1e-10.
* On the fitted scenarios, a real correction is more than 10^11 times that line: round 1 measured
  nu2/|correction| at most 203.
* The rerun reads 50 zeros, all of them `binary_known` ATE. The worst deviation is 3.7e-13 at its
  own magnitude.
* `rows.csv` records `correction_own` and `rounding_zero`, and the docstring records the departure
  from the first declaration.
* The new known-mechanism whole-path case asserts that the ATE correction is a rounding zero and
  that the ATT and ATC corrections are not. This keeps the rule from absorbing a real correction.

### m4: the 1e-13 gradient tolerance still fails on a real change

A lost row or a lost carried sum fails both gradient cases (mutations Z and Z2). The tolerance
admits only a change in summation order.

## Nits

* **n1.** `assert_same_path` calls `_rounding_zero(head)` when the frozen correction is a rounding
  zero. If the head's correction were `None` there, the test would raise `TypeError` rather than
  fail its assertion. It still fails, just less clearly.
* **n2.** `test_the_information_reads_any_row_order` borrows `GRADIENT_RTOL`. A name such as
  `ORDER_RTOL` would fit both uses.
* **n3.** The PR body says that `x26_crossfit_bias` and `x26_red_cells` were not rerun. The plan
  calls them standing replay witnesses that must pass unchanged, while the PR offers only their
  reading tests, which pass (included above). This is acceptable because their tolerances (1e-9)
  are looser than the contract. Whoever merges should know that the contract rests on the replay
  witness and the unit tests rather than on these two.

## Not reviewed

The full fast suite and the section 5 gate, as instructed.

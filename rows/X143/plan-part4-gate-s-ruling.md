# X143 part 4, gate cell S: ruling on the "none edited" clause

## Verdict

**APPROVE the amendment.** Gate cell S's clause "with none edited" is a drafting error. Section 4
of the same plan requires the edits it forbids. Section 4 says:

* "W10 moves to the oracle";
* "`_parts` and M13-M17 are rewritten against" the block operator.

Amend S to read: "every test passes; the only edits are section 4's, each confirmed by the
implementation review not to weaken a check."

None of the 67 failures loses a value assertion. Every value assertion that main's version
makes survives in the head's version at the same tolerance and floor. I found no assertion that
was dropped or loosened.

## How this was checked

I ran no tests, because a timing run was in progress. The ruling rests on three sources:

* `gateS_main_modules.out` on branch `claude/x143-part4-plan`;
* `git diff 284e64dd..479592f3` of the four modules;
* my two implementation reviews, which ran the same modules.

Only two of the four modules changed between main and 479592f3:

* `test_omitted_variable_plugin_second_order.py`: 50 lines;
* `test_omitted_variable_plugin_limits.py`: 62 lines, all of them additions.

`_refusals.py` and `_design.py` are byte-identical to main. Every diff line that touches an
assertion, a tolerance or a floor was checked. The only such line is the M16 entry of `TEETH`,
whose floor of 0.5 is unchanged. Only its "measured" comment moved.

## The 67 failures

### W10: 64 tests

These are `TestTheClosedForms` × 16 stacks: `test_the_information_is_the_summed_jacobian`,
`test_the_jacobian_vector_product`, `test_the_rows_are_complex_analytic` and
`test_the_second_directional_derivative`.

* **Why main's module fails.** It calls `stack.rows`, `jvp`, `second_directional` and
  `information()` on the shipped `PluginStack`, and the head removed those methods. That is an
  API seam.
* **What the head changed.** Only `_random_stack(..., engine=frozen.PluginStack)` and annotations.
  The test bodies, `STEP` and `CLOSED_RTOL` are unchanged. `frozen.PluginStack` is main's class
  byte for byte: I diffed it against `284e64dd` in review 1, and only the header and imports
  differ.
* **Result.** Each W10 assertion therefore runs main's code on main's inputs at main's tolerance.
  No assertion is lost.
* **Coverage of the shipped engine.** Main's W10 also covered the shipped engine, which is now new
  code. That coverage moves to W10b in `test_plugin_stack_engine.py`. W10b compares the block
  engine with the frozen engine on the same 16 W10 stacks, with and without clusters, at block
  sizes 1, 7 and n, within 1e-11 relative. It compares:
  * the point, every root coordinate, the curve and V_kk;
  * the block pieces: J_k, rho_k, a, and the first-order and curvature vectors.

  This closes the chain from the shipped engine to the central differences: 1e-11 relative, which
  is tighter than `CLOSED_RTOL`, followed by `CLOSED_RTOL` itself.

### `_parts`: 1 test

This is `TestTheExactLawBias::test_every_in_sample_term_is_of_order_one`.

* **Why main's module fails.** `_parts` indexes `q[nu, nu]`, and `q` is now an operator. That is
  an API seam.
* **What the head changed.** It reads the same scalar as `(q @ e_nu)[nu]`. Both are Q_{nu nu} =
  1/W. `D beta` is still `(q @ bracket_theta)[nu]`.
* **Result.** The assertion `min(|parts|) > 4.0` is unchanged, and it runs on the shipped engine.

### M16: 2 tests

These are `test_the_mutation_fails_its_witness[M16-model-based-variance]` and
`test_the_model_based_variance_holds_without_weights`.

* **Why main's module fails.** The mutation replaced `_sandwich(q, meat, layout)` with a function
  that returned a dense V. The hook's signature and return type changed, so this is a mutation
  seam.
* **What the head changed.** The replacement wraps the shipped `_sandwich` and sets the scale to
  one, so V_kk = factor factor' = M_k. Main set V's theta block to Q's theta block, M_k - Pi_k.
  The two are the same mutation here:
  * W12b is in sample and full rank, so Pi = 0;
  * the cross-fold blocks that main zeroed are never read by the block engine;
  * V_kp and V_pp are untouched in both.
* **Result.** The floor (0.5) and the control assertion (W12a < `LIMIT_RTOL` = 1e-3) are
  unchanged. The measured value moves from 0.541 to 0.600, so the margin over the floor grows.
  The cause, which review 1 confirmed: the mutated V is indefinite, and main's eigen cutoff
  dropped its negative directions while the exact trace keeps them. An unmutated V is PSD, so
  real inputs cannot show the difference.

### The limits module

`test_omitted_variable_plugin_limits.py` passes unedited against the head: 0 of the 67 failures
are in it. Its only change is the theta-edit control that the plan asks for (R3-m2), which is an
addition.

## Recommended wording for section 5, row S

> S suite | the four plug-in test modules | head | every test passes; the only edits are those
> section 4 requires (W10 on the frozen oracle, `_parts` and M16 against the block operator, the
> added theta-edit control), each confirmed by the implementation review to keep every value
> assertion of main's version at the same tolerance and floor. Main's unedited modules against
> the head: 437 passed, 67 failed, all API or hook seams (`gateS_main_modules.out`)

# X136 plan review 6: section 12.1 (B2a, mediation design buffer)

Reviewed: `plan.md` section 12.1 (rev 7) against cleverly-tmle main `5535a74b`. Experiments:
`/tmp/x136-review6/` (scratch). `proto.py` monkeypatches `fit_fold`'s no-confounder path and
`target_static` with an `_ArmDesign`. `probe2.py`/`probe3.py` are `/tmp/x136c/medprobe.py` plus a
digest of the influence curves and `to_frame()`. `dbg2.py` runs main's and the prototype's
`target_static` on the same nuisance.

**Verdict: amend then implement.** The memory win is real. The prototype cuts the peak from
3.64 to 2.58 designs, and the result is bit-identical to main at 20k and 100k. But the buffer as
specified (C-ordered) is **not** exact, the confounder path is under-specified, the 2.0-design
expectation and the 2.5 test bound are wrong, and hard-coded golden digests of fitted outputs
break the version-floating rule.

## 1. Blocker: the buffer's layout is not `np.column_stack`'s

The plan allocates "one C-ordered buffer". Since B1, `CausalData.covariates` is
Fortran-ordered, and `np.column_stack` follows numpy's concatenate order rule. On main:

```
cov F, med C
[A|W] F (strides (8, 160000) at 20k)     [A|M|W] C     mw C     [A|Z|M|W] C
```

So the `[A|W]` designs (`target_static` :549/:555, `q`, `u`, `predict_u`,
`fit_incremental_pseudo`) are F, while the designs with mediators are C. With a C buffer for
`[A|W]`, `tobytes()` is equal but the predictions are not:

- `predict_mean` gives different last bits in 1.7% of `v_observed` rows (max 1.1e-16);
- the influence curves move up to 7.1e-15;
- `psi` and `v_target` are equal, and so are the fitted coefficients;
- the result digest changes (main `77499b6f…`, C buffer `7c063462…`).

The L0 learner reads `X[:, :5]`, a strided slice whose matmul rounding depends on the layout.

**Amend:**
- Allocate the buffer as `arm_design(data, codes0, *blocks)`, one `np.column_stack`, so it
  inherits whatever order main produces on every path (frame, `from_arrays`, `subset`). `at()`
  then only writes the leading columns. With that, the prototype reproduces main's digest at 20k
  (`77499b6f…`) and at 100k (`7a091768…`).
- Change "C-ordered" in the plan text.
- The equality test compares `strides` and `flags`, not only bytes, at every site.
- Add a deliberate C-order control that the equality test must catch.

## 2. Major: the confounder path needs a second writable column and a stated lifetime

With a confounder, `b` is predicted at `[a | z | M | W]` for every arm *and* level
(`_mediation_nuisance.py:296-304`), so `at(codes)` alone cannot express it. The block sets also
differ:

| buffer | used by |
| --- | --- |
| `[A|W]` | `q`, `u`, `predict_u` |
| `[A|M|W]` | `r`, and `b` without a confounder |
| `[A|Z|M|W]` | `b` with a confounder |

The plan's "r and b at `[A | (Z) | M | W]`" blurs this.

**Amend:**
- Give `at(codes, z=None)` (or `at(codes, *leading)`) a write for the column after the
  treatment block.
- One buffer per block set, each built only after the previous one is released (`del`), so at
  most one buffer plus one gather is alive. Keeping three `_ArmDesign`s alive through the fold
  would be worse than main.
- Add a mutation witness that skips the `z` write.

## 3. Major: the expected peak is about 2.6 designs, not 2.0, and the 2.5 test bound fails

The prototype (natural, five mediators, L0, 10 folds, p = 100) reads:

| n | main | buffer |
| ---: | ---: | ---: |
| 20k | 3.64 | 2.59 |
| 30k | 3.64 | 2.58 |
| 100k | 3.63 | 2.58 |

The snapshot at the peak holds the buffer (1.00), the training gather (0.90), the nuisance kept
for the result (retained 0.50-0.54: `views`, `oof`) and `du` (0.08). "One buffer, one training
gather, the learner" omits the kept nuisance, which the 3.6 baseline already includes.

- **Extrapolation:** 2.58 x 2.85 GB = about 7.35 GB at 1M x 100. That passes, with a margin of
  about 8%, not the plan's implied 2.0 designs. The plan's "5.7 + 1.4 = 7.1 GB" lands about
  right, but restate it as about 2.6 designs.
- **Test bound:** "under 2.5 designs on a 20,000-row fit" fails on an exact implementation
  (2.59). Use about 2.85 with p fixed at 100: the ratio depends on p, since main reads 6.2
  designs at p = 20.
- **Incremental:** main peaks at 3.33 at 20k, in `fit_fold` (`mw` + observed + arm design).
  With only `fit_fold` patched it reads 2.50, and the peak moves to `fit_incremental_pseudo`
  (:445 observed + :457 per-arm design). So that site is load-bearing for the incremental cell.
  Expect about 2.4 once it is covered.

## 4. Major: hard-coded golden digests of fitted outputs break the version-floating rule

CLAUDE.md: "A test must tolerate rounding changes from library versions and fail only on a real
change." B1's golden digests hashed bytes, which is version-free. These would hash
learner/BLAS output, which moves with numpy, scikit-learn, OpenBLAS and each CI interpreter.

**Amend:** compute the reference in the same session. Run the fit once with `_ArmDesign`
monkeypatched to a stand-in that returns a fresh `arm_design(...)` per `at()` call (main's
behaviour). Run it again with the real buffer, and `assert_array_equal`:

- `to_frame()`, influence curves, per-fold `views`, `du`, `v_target`, `v_observed`, and the
  `folds_v` and `FoldModels` predictions;
- natural, interventional (with a confounder), incremental, three-arm, cross-fitted and
  in-sample fits.

This stays exact and version-proof. The mutation controls (skip the indicator write, skip the
`z` write, C-order buffer) must each fail it. Use a learner that reads column 0 and the layout
(an L0-like slice). A learner that ignores the treatment column is blind to the indicator
mutation.

## 5. Major: the acceptance run is not stated

X162-F2's pass line is the n ladder's 1M x 100 linear extrapolation at or under 8 GB, with R0
and R1 rerun (`audit-evidence-X162.md`, last line). Section 12.1 gives no rerun.

**Amend:** add to the PR body:
- the n ladder (10k, 30k, 100k, 300k, natural, multi) with its kB-per-row slope;
- R0 and R1. R1 is CatBoost, about 8 min warm x 4, so about 30 min;
- the three other R0 cells (binary, interventional, incremental), which are cheap.

The extrapolation is by the finding's own definition (L0 ladder). Note that R1 still carries
CatBoost's 3.5 extra designs, so expect about 6 designs there, which is under the 8-design line.

## 6. Minor: existing source-mutation anchors must survive verbatim

`mutate` requires each anchor to occur exactly once (`tests/unit/_source_mutation.py:45-46`).
These anchors fall in the edited functions:

- `fit_fold`: `"_fit(learners.pseudo, design, target, weights, train)"`
  (`test_mediation_crossfit.py:128-139`);
- `target_static`:
  - `test_mediation_crossfit.py:151` (`target = _pseudo_outcome(fold_tilted, …)`);
  - `test_mediation_crossfit.py:194` (`    view = nuisance.oof\n`);
  - `test_mediation_exact.py:148`, `:267` (`* nuisance.oof_du[:, k]\n                * (z_obs`);
  - `test_mediation_exact.py:312`.

**Amend:** "existing mediation tests run unchanged" holds only if the new code keeps these
strings. For example, keep a local `design = aw.at(treatment)` for `u`'s fit. Otherwise update
the anchors in the same change. `tests/studies/_mediation_static_law.py:45,1099` imports
`arm_design`, another reason it stays.

## 7. Minor: aliasing is safe today; state the contract

Checked:
- `_fit` and `target_static` gather `design[rows]`, an integer fancy index, so always a copy,
  including the in-sample `arange(n)`.
- `owned()` passes a writable buffer through (`_fitting.py:594-605`), so no fitted model can
  hold the buffer.
- An AST scan of every `predict*`, `transform` and `decision*` method under `learners/` finds no
  `self.` assignment and no write to `X`.
- Nothing memoizes by array identity. The screener caches by `rows.tobytes()`, and torch's
  weakref map keys parameter tensors.

Two residual hazards:

1. `predict_mean` returns `np.asarray(...).reshape(-1)` uncopied. A learner whose `predict`
   returns a view of `X` would alias the buffer. The only uncopied store is
   `observed_predictions.append(...)` (`_mediation_targeting.py:575`); every other site clips,
   `column_stack`s or assigns.
2. A user pipeline that writes its predict input in place (`StandardScaler(copy=False)`) would
   now corrupt later predictions in `fit_fold`, `predict_u` and the incremental fit. Main already
   has this exposure across folds in `target_static`.

**Amend:**
- Copy the observed prediction (n floats).
- Write the contract in `_ArmDesign`'s docstring: a learner neither keeps nor writes its predict
  input; the buffer is not thread-safe.
- Note that it relies on mediation refusing `n_jobs` (`methods.py` refusal). If A2/B2 ever lift
  that refusal, each job needs its own buffer.

## 8. Nit: docs and scope

No page states mediation memory. `run-time-and-memory.md` has no mediation line, and the
`methods.py` "no memory guard" text is unchanged. So `docs_impact` waives with that reason; say
so in 12.1.

`del mw` after `h` is right (`mw` is C, `[M|W]`; a view of the `[A|M|W]` buffer would change the
layout, so do not try it). The kept per-fold `views`/`oof` (about 0.5 designs, also part of the
saved size) are the remaining lever if a later ladder lands above 8 GB. They are not needed for
this pass line.

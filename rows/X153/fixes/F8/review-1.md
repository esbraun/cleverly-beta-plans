# X153-F8 plan review 1 (fresh Opus medium reviewer, 2026-12-15): rework (small)

Folded into plan rev 2:
1. Nothing reads an analysis candidate's `submodel` after the path is built (final nuisance reads
   propensity, targeted, covariates; `final_step` reads `start.targeted`, `n_steps`;
   `_warn_on_unordered_candidates` reads scalars; `CTMLESelection` scalars). `_Selector.score` is dead.
2. The patience path builds the analysis path through `iter_path`; slim it there too.
3. Under patience all fold selectors live at once; fold branches can pop accepted keys too.
4. Gate on whole-process peak RSS above the input at R0, not path bytes.
5. Simpler and bigger saving: `target()` returns `self.apply(initial, submodel, epsilon)` and
   `apply` does not solve, so store epsilon and the initial-fit index and rebuild the selected
   candidate's targeted fit exactly; the path then holds only propensities shared with the cache.
Size confirmed at n 20k: propensity 2, submodel 6, targeted 3 n-vectors per candidate.

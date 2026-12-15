# X153-F8 fix plan: a selector path keeps only the arrays it can still need

Finding: [X153-F8](../../../../external-review/library-audit-2026-12-06/findings/X153-F8.md).
Branch: cleverly-tmle `claude/x153-f2-f8` (with F2).

## Measured

At R0 the analysis path holds 356 `_Candidate`s, 3,132,805,696 bytes
(`R0-ordered-instrumented-branches.jsonl`), about 11 n-vectors each: propensity (n x 2),
submodel (clever covariates and their arm maps, about 6), targeted fit (3). With X153-F1 merged
the fold paths are read one candidate at a time, so the analysis path is what is left.

## Change

After `_forward_path` and `_discrete_path` yield a candidate into the analysis path
(`build_path(train=None, "full")`), keep its `targeted` fit and scalars, and drop its
`submodel`, which `Submodel` rebuilds exactly from the propensity: `self.submodel(propensity)`
is a pure function of the propensity array and the data, with no fit. The propensity itself is
the accepted set's cache entry, which X153-F1 keeps, so the candidate's `propensity` field
shares that array and costs nothing extra.

Concretely: `_Candidate.submodel` becomes `Submodel | None`. The analysis branch stores
`replace(candidate, submodel=None)` once the candidate has been scored and yielded, and
`_Selector.materialize(candidate)` rebuilds the submodel for the readers that need it after
the path is built: the final nuisance (`chosen`), lasso's `final_step` (its start candidate),
and `score()` when a penalty is read on held-out rows. Fold branches keep the submodel (their
candidates are scored at once and dropped).

Expected: about 5 n-vectors a candidate, 1.4 GB at R0 instead of 3.1 GB, under the 3 GB line.

Exactness: the rebuilt submodel is built by the same call on the same array; the test compares
it array by array with the one the search used, and the record, estimate and counts bitwise.

## Open points for the plan review

- Is every reader of `candidate.submodel` on the analysis path covered (grep shows `score`,
  `cross_validate` and `_cross_validate_patient` (fold candidates only), `final_step`, the final
  nuisance)? Patience keeps every fold branch alive at once: its fold candidates are read once
  and dropped, so no change there.
- Should the targeted fit also be rebuilt lazily (3 more n-vectors)? It depends on the base fit
  chain (`stepped` retargets), so rebuilding it would repeat solves and change `target_solves`;
  the plan keeps it.

## Tests

- after a greedy, ordered and discrete fit, every analysis-path candidate but the materialized
  one holds `submodel=None`;
- the materialized submodel equals the search's, array by array (captured by a spy);
- estimate, record and work counts bitwise equal to the F1 branch's on the cache-retention
  fixture, for greedy, ordered, discrete, lasso and a penalized fit;
- the instrumented R0 ordered cell after the change: path bytes under 1.6 GB.

Study moved: none.

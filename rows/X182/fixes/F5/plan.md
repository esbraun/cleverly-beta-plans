# X182-F5 fix plan: a narrow `g_bounds` on an estimated mechanism reads experimental

Finding: [X182-F5](../../../../external-review/library-audit-2026-12-06/findings/X182-F5.md)
(blocker). Base: cleverly-tmle `7fec4e78`. Branch: `claude/project-thread-luuit9`.

## The rule

A fit reads experimental, for every kind (point included), when all of these hold:

1. It truncates an **estimated** mechanism: on a point fit, the treatment mechanism is not
   declared (`divides_by_declaration(data)` is false); on a longitudinal fit, at least one
   treatment or censoring node that `g_bounds` applies to is not declared known. A direct Riesz
   fit reads no mechanism and is exempt; an analytic Riesz fit is not.
2. `g_bounds` is not `"auto"`. `"auto"` (`5 / (sqrt(n) log n)` on the mean family) is what the
   studies ran when they record no bound, so it stays covered at every n.
3. The fixed bound, resolved to `(lower, upper)` as `resolve_g_bounds` does, is narrower than the
   bound the matched row's studies ran: `lower > studied_lower` or `upper < studied_upper`.
   `studied` is `STUDIED_G_BOUNDS[row.id]` when the row's evidence ran a fixed bound narrower than
   the default threshold (T02, T03, T04, T05, T08, C01, C03, C04, C09, C10, D02, D12 at
   `(0.025, 0.975)`, read from their manifests), and the default threshold otherwise:
   `(0.01, 0.99)` on a point fit (the threshold `measured_truncation` already applies), and
   `(0.01, 1.0)` on a longitudinal fit, whose default upper bound is 1 and whose default lower
   bound 0.01 does not bind on the registered longitudinal laws (findings review). A fit with no
   matched row is already experimental and gets no extra sentence.

The condition is a group-A condition (a `Refusal` record with code `inference_gap`), added after
the row match in `classify` and `classify_longitudinal_fit`, so the fit keeps its row id, the
reason names the row, the bound and the studied bound, and `Classification.label` and
`support_for` need no change. Reason text, one sentence each: "The treatment mechanism is
truncated at g_bounds=(l, u), narrower than the (l0, u0) that row R's studies ran. A bound inside
the range of the true propensity leaves a first-order remainder that the interval does not
include, and the estimate is no longer doubly robust. Keep g_bounds='auto', or report the
truncation with diagnostics.support()." No roadmap id: the gap closes only with a study of a
narrow bound, which nobody has asked for.

## Code

- `src/cleverly/_support.py`: `truncation_condition(estimator, data, row, *, longitudinal)`
  returning the `Refusal` or `None`; called from `classify` (point, after `classify_key`, also on
  the analytic-Riesz twin path) and from the longitudinal classifier. The existing
  `UNMEASURED_TRUNCATION` qualifier and the few-cluster floor logic are left as they are.
- `src/cleverly/_support_rows.py`: `g_bounds` leaves `OPTION_ALLOWLIST`; new
  `STUDIED_G_BOUNDS: Mapping[str, tuple[float, float]]` with a comment that a test reads it
  against the manifests; the allowlist comment says that `g_bounds` stays out of the key and is
  read by the truncation condition instead.
- Every estimator that classifies through these two functions gets the rule; the classifier reads
  `estimator.g_bounds` (default `"auto"` when absent) and the declarations.

## Tests (targeted)

- New `tests/unit/test_truncation_label.py`:
  - point TMLE in sample and cross-fitted, `g_bounds=0.3` and `(0.05, 0.95)`: experimental with
    the row id and the sentence; `(0.01, 0.99)`, a float 0.01 and `"auto"`: supported;
  - T02 cross-fitted at `(0.025, 0.975)`: supported; at `(0.03, 0.97)`: experimental;
  - declared mechanism (`treatment_probabilities=`) at `(0.1, 0.9)`: supported (T31);
  - direct Riesz with `g_bounds=0.3`: unaffected; analytic Riesz: experimental;
  - LTMLE in sample at `(0.05, 1.0)`: experimental; at the default `(0.01, 1.0)`: supported;
  - deliberate mutation: with the condition function patched to return `None`, the 0.3 fit reads
    supported (shows the test can fail).
- `STUDIED_G_BOUNDS` against the manifests: for every row, the narrowest fixed `g_bounds` its
  evidence manifests record (estimated mechanism only) equals the mapping entry, or is at least
  as wide as the default threshold when the row has no entry.
- Update `test_support_rows.py::test_the_allowlist_holds_the_declared_options` (drop
  `g_bounds`) and run the support, refusal-path and label test modules that set `g_bounds`
  (grep list in the PR body), fixing any test that asserted `supported` for a narrow bound on an
  estimated mechanism.

## Docs

- `docs/technical-reference/point-treatment-tmle.md:795` and
  `docs/user-guide/methods-learners.md:1132`: say that a fixed bound narrower than the studied one
  makes the estimate experimental and why (remainder term, double robustness), linking the support
  label section; the support-label owning page lists the condition. `python -m tests.docs_impact`
  decides the rest.

## Not in scope

Structural positivity violations at the default bound (X163-F4: warning and diagnostics, no
label change). No study runs or reruns: the change moves labels only.

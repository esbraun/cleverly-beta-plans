# X182-F5 fix plan: a narrow `g_bounds` on an estimated mechanism reads experimental

Rev 2 (plan review 1 remediated: [review-1.md](review-1.md)). Finding:
[X182-F5](../../../../external-review/library-audit-2026-12-06/findings/X182-F5.md) (blocker).
Base: cleverly-tmle `7fec4e78`. Branch: `claude/project-thread-luuit9` in both repositories.

## The rule

A fit reads experimental, for every kind including the point (with a misspecified outcome
regression a binding fixed bound makes the estimate inconsistent), when all of these hold:

1. **Its estimate divides by an estimated probability that `g_bounds` bounds.** Exempt, because
   `g_bounds` does not reach the estimate: a declared treatment mechanism on a point fit
   (`divides_by_declaration`); a direct Riesz representer, point or longitudinal; a point policy or
   MTP fit whose clever covariate reads no bounded probability
   (`PolicySet.reads_bounded_probability()` false); `SequentialGComputation` and
   `ParametricGFormula` (the bound moves diagnostics only); an IPSI fit whose bounded product of
   non-tilt factors is empty; a longitudinal fit whose every treatment and censoring factor is
   declared known. On a longitudinal fit the bound is on the cumulative product, so the rule is per
   fit: any estimated factor in the product, censoring included, triggers it.
2. **The fixed bound is narrower than every covered bound.** The resolved pair (point:
   `resolve_g_bounds(spec, n_bounds, for_att=...)`; longitudinal: `resolve_cumulative_g_bounds`,
   where a scalar means `(lower, 1.0)`) is covered when it is at least as wide as either
   - the bound the matched row's studies ran: `STUDIED_G_BOUNDS[row.id]`, else the default
     threshold `(0.01, 0.99)` on a point fit (the one `measured_truncation` applies) and
     `(0.01, 1.0)` on a longitudinal fit (`DEFAULT_LTMLE_G_BOUNDS`; no longitudinal study ran a
     bound narrower than 0.01), or
   - `"auto"` resolved at this fit (`5 / (sqrt(n) log n)` on the mean family, 0.025 on ATT and
     ATC). At a given n a bound at least as wide as the default truncates a subset of the rows the
     default truncates, and the studies that record no bound ran `"auto"`.
   `"auto"` itself is therefore always covered. A fit with no matched row is already experimental
   and gets no extra sentence.

## Mechanism

A group-A condition: a `Refusal` with code `inference_gap`, added after the row match. The fit
keeps its row id; `Classification.label` and `support_for` need no change.

- `TRUNCATION_TAG` names the condition (its `roadmap` field, so `record_fit` and the support
  measurement render a stable tag rather than `None`; `test_group_a_experimental_fits.py` is
  checked for a rule that every condition names a roadmap item, and the tag is added to whatever
  list it reads).
- **One source of truth (review B1).** `classify` (point), `classify_longitudinal_fit` and
  `classify_blip_fit` take the effective pair explicitly (`g_bounds=None` reads the estimator's),
  drop any incoming condition carrying `TRUNCATION_TAG`, then add a fresh one when the rule holds.
  So `config.support_conditions`, passed back by the band (`base.py:1836`), derived estimates
  (`sensitivity/_derived.py:58`), omitted-variable bounds (`omitted_variable.py:1498`), two-phase
  (`two_phase.py:1733`, `:2001`) and the positivity sweep (`positivity.py:1740`), never doubles the
  sentence, and `TMLE.retarget` passes the pair it targets (`g_bounds_conditional` or `g_bounds`
  when given, else the estimator's) so the positivity sweep labels each swept row by its own bound.
- **Text** (review m1): `support_for` prints `condition.condition` only, and
  `plain_support_reason` strips row ids, so the whole message sits in `condition`, worded without
  depending on the row id: "The treatment mechanism is truncated at g_bounds=(l, u), narrower than
  the (l0, u0) its matched study ran and than the default at this sample size. A bound inside the
  range of the true propensity leaves a first-order remainder the interval does not include, and
  the estimate is no longer doubly robust. Keep g_bounds='auto', or a bound at least as wide, and
  report the share truncated with diagnostics.support()." `alternative` repeats the advice
  (`INFERENCE_GAP` needs one).

## Routes (review M3)

- Covered by the two classifiers: TMLE (all point targets and two-phase), DRTMLE, CTMLE,
  AdaptiveIPTW, analytic Riesz, EP's targeting (if it classifies through `classify`; checked in
  implementation), LTMLE, SDR, IPSI and the longitudinal Riesz route.
- Added: `classify_blip_fit` (`BlipProjection`, default `(0.01, 1.0)`); `mediation_support` gains
  the fit's resolved bound and reads experimental when it is narrower than `"auto"` at the fit's n
  (the mediation studies ran `5 / (sqrt(n) log n)`).
- Already handled, stated in the PR: continuous and longitudinal survival read every non-default
  `g_bounds` experimental (`MEASURED_DEFAULTS`); ATMLE is always experimental; incremental TMLE
  refuses a non-auto `g_bounds`; `structural_key` has no `g_bounds`.

## Data: `STUDIED_G_BOUNDS` (review M5)

Keys are row ids. Entries at `(0.025, 0.975)`: every row of T02, T03, T04, T05, T08, C01, C03,
C04, C09, C10, C12.greedy, D02 and D12 (read from their manifests). C12's `option-patience` ran LC1
and LC2 at `(0.025, 0.975)` and LC3 at `(0.01, 0.99)`; the entry takes the narrowest bound every
licensing cell of the row ran under, and the test pins which. Declared-mechanism rows (T31, T32,
D06 at `(0.1, 0.9)`) need no entry: rule 1 exempts them. C11 stays at the default: its
`bounds_active` cell ran `(0.05, 0.95)` under `g_bounds_by_cell` and is measured against the
clipped parameter, not the ATE (a comment says so).

## Tests (targeted)

New `tests/unit/test_truncation_label.py`:
- point TMLE in sample and cross-fitted at `0.3` and `(0.05, 0.95)`: experimental, row id kept, one
  sentence; at `(0.01, 0.99)`, `0.01`, `"auto"`: supported;
- `g_bounds=0.02` at n = 1,000 (wider than `"auto"` there): supported; ATT at `(0.025, 0.975)`:
  supported;
- T02 cross-fitted at `(0.025, 0.975)`: supported; at `(0.03, 0.97)`: experimental;
- declared mechanism at `(0.1, 0.9)`: supported; direct Riesz at `0.3`: unaffected; analytic Riesz
  at `0.3`: experimental; a dose MTP on the density route at `0.3`: unaffected;
- LTMLE in sample at `(0.05, 1.0)`: experimental; at scalar `0.01` and at the default: supported;
  `SequentialGComputation` at `(0.05, 1.0)`: unaffected; `BlipProjection` at `(0.05, 1.0)`:
  experimental; mediation at a bound narrower than `"auto"`: experimental;
- B1 witnesses: a 0.3 fit's band and derived RR carry the sentence once; a positivity sweep of an
  `"auto"` fit labels its `(0.2, 0.8)` row experimental and its `(0.01, 0.99)` row as the fit;
- deliberate mutation: with the condition function patched to return `None`, the 0.3 fit reads
  supported. The statistical witness is the finding's smoke (p13), cited, not a gate.

`STUDIED_G_BOUNDS` against the evidence: for each row with an estimated mechanism, the narrowest
fixed `g_bounds` its evidence manifests record (including `g_bounds_by_cell` entries, with C11's
excluded by name) equals the entry, or is at least as wide as the default threshold when there is
none; a row whose manifests record no bound is checked against its study module's bound constants
(`G_BOUNDS`, `MECHANISM_BOUNDS`, `WIDE_G_BOUNDS`, `mediation_bound`), or named as `"auto"`.

Existing tests expected to move (review m3), each fixed only where it asserted `supported` for a
narrow bound on an estimated mechanism: `test_support_rows.py::test_the_allowlist_holds_the_declared_options`
(drop `g_bounds`), the summary fixtures with `(0.1, 0.9)`, `(0.2, 0.8)`, `(0.4, 0.6)` and LTMLE
`(0.2, 1.0)` (snapshot text gains the experimental note), `test_adaptive_iptw_truncation`,
`test_oat_per_arm_support`, `test_few_cluster_reference`, `test_drtmle_fit`, `test_multi_arm`,
`test_refusal_paths` and the positivity-sweep tests. Each edit is listed in the PR body.

## Docs

`docs/technical-reference/point-treatment-tmle.md:795`, `docs/user-guide/methods-learners.md:1132`
and the longitudinal-tmle.md bound text: a fixed bound narrower than the studied one and than the
default makes the estimate experimental, and why. The support-label owning page lists the
condition. The two method-evidence pages that ran narrow bounds are unchanged (they describe
studies). `python -m tests.docs_impact` decides the rest.

## Not in scope, filed

- Structural positivity at the default bound: X163-F4 (warning and diagnostics).
- `nuisance_bound`, the floor on the missingness and intermediate mechanisms, has the same
  remainder question and is neither keyed nor allowlisted: filed as X182-F7, fixed after F5 in
  this row.

No study runs or reruns: the change moves labels only.

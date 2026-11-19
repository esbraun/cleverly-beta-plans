# X106 J2e design review: one clever-weight base per regimen (plan rev 5)

Stage: plan review before implementation (independent reviewer, 2026-11-19). Reviewed: section
"Rev 5: J2e" of `comparison-plan.md`, against cleverly-tmle main `51e1f9a` in a read-only
worktree, X106 `plan.md` 2.1 to 2.4, and the scaling review procedure. A READY here permits
implementing the proposal. It accepts no memory claim.

## Verdict: READY WITH CHANGES

The storage change is sound. I traced every producer, and in each one the claimed base really
does not depend on the dimension the plan says it shares across. No reader reads past column
`horizon - 1`, reads the shape, or writes into the field. The bitwise normalisation cannot hide
a difference in the columns that are kept. Finding 3 lists what still needs closing. The changes
below are all "should" or "minor". None blocks implementation, but findings 1 to 5 must be in the
plan, and in the tests where they apply, before the acceptance pairs run.

## Independence check (question 1), for the record

| producer | inputs of the base | depends on cause / horizon? |
| --- | --- | --- |
| `hazard._cell_fits` single node (`hazard.py:4245-4262`) | `inputs.at_risk`, `inputs.q_observed()[r]`, `inputs.inverse_observed()`, all computed once before the loops from one `HazardInputs` | no. The `inputs` passed in is one object for every horizon and regimen in all three callers (`hazard.py:4041`, `4217`, `4389`). `_bounded_records` (`4038`, `4214`) replaces `reports` only. A weighted (MTP) walk's `q_observed` is a fresh `ones((R, n))` (`hazard.py:669-678`) |
| `hazard._cell_fits` multi-node | `carried = inputs.path_weight()` (`hazard.py:762-770`), `(R, n, T)`, once | no |
| `separable` (`separable.py:1220-1252`) | `state.composed(target.levels)` on the final walked state, `factual` from `state.survival`, `reads` from the levels, `at_risk`, `inputs.inverse` | no dependence on role (cause) or horizon. It depends on `levels` only, and `factual` is target-free |
| `hazard_backward._regimen_fits` (`hazard_backward.py:1626-1641`) | `at_risk` from `event_indicators(data)`, the pass's `weight` | no |
| `drift` (`drift.py:1471-1485`) | `view` (a frozen `PaperView`), `bounded` (built before the plan loop, plan-free) | no. `target_drift` copies its state (`_State(view.g_a.copy(), ...)`) and assigns nothing into `view` |
| `collaborative._regimen_fit` (`collaborative.py:2340-2353`) | `position.inputs` and the selected candidate of that (arm, horizon) | yes, which is why the plan correctly gives it no sharing |

Readers (question 2): `RegimenFit.scored_nodes` (`sequential.py:999-1012`, `range(1, horizon + 1)`),
`boundary_coefficient` (`sequential.py:4550`), and the `is not None` checks at `4491` and `4523`.
`scored_nodes` feeds `leverage`/`max_weight`/`effective_n` (`1022-1043`), `_summary.py:468`,
`weights.py:191,355,427`, `estimator.py:3499,8022,11211` and `validation/longitudinal.py:803`. Every
one multiplies or indexes into a new array, and none writes into `node.clever`. Tests:
`test_boundary_node_variance.py:133,509,864,939`, `test_hazard_time_varying.py:865,879`, and
`test_hazard_time_varying_multinode.py:448` read only columns below the horizon. The one study use is
`tests/studies/boundary_node_ltmle.py:381`, through `boundary_coefficient`. Nothing under `docs/` names
the field. `RegimenFit` has no `__post_init__`. No `id()`-based dedupe touches the field
(`_summary.py:1156` dedupes `fit.hazard`). The only `replace(fit, ...)` on a hazard record,
`estimator.py:4271`, carries the reference along. `n_jobs` parallelises learner fits only, so
the records are built in the parent process and the sharing survives `n_jobs=2`.

## Findings

1. **should: a source-mutation anchor sits inside `_cell_fits`.**
   Evidence: `tests/unit/test_boundary_node_variance.py:960-972` mutates `hazard._cell_fits` by
   source text and requires `"q[r][:, None] * inverse, 0.0)"` to occur exactly once in that
   function (`tests/unit/_source_mutation.py:45-46`). This test is the scale mutation control for
   the clever-weight witness that `docs/technical-reference/longitudinal-tmle.md:1097` cites.
   Required: the plan says either that the hazard commit keeps that expression verbatim inside
   `_cell_fits` (not hoisted into a helper), or that the same commit moves the anchor and still
   shows both parametrised mutations failing. Add `test_boundary_node_variance.py` to the plan's
   reader list. The M3 finite-difference witness there (`:946`) is the single-node value check,
   which the plan's "Values" bullet does not name.

2. **should: the separable value witness checks support only, so it cannot tell level pairs that
   read the same arms apart.**
   Evidence: in the new check, a record's nonzero rows equal "at risk, observed level in
   `levels`, `before > 0`". `before` is a clipped survival and is positive in practice
   (`separable.py:456-460`), so the check reduces to `at_risk & reads`. Separables `(1, 0)` and
   `(0, 1)` both read both arms and have identical support, yet their `before` differs
   (`lam_d[:, :, a_d]` against `h_y[:, :, a_y]`). A base keyed by the unordered level set, or by
   `reads`, would pass the witness and the role-keyed mutation would never exercise it.
   Required: (a) compare each separable record's values with an independent recomputation from
   the final state (`np.where(at_risk & reads & (before > 0), before * inverse_obs / factual_obs,
   0)[:, :h]`, with `before` from `state.composed(record levels)`). (b) The fixture holds `(1, 0)`
   and `(0, 1)` together with one static plan. (c) Add a mutation control "base keyed by
   `frozenset(levels)`", which must fail (a). Also say whether two labels with equal levels may
   share a base. Keying by `label` is equivalent within a label and makes "two regimens do not
   share" uniform across producers. If levels stays the key, state the cross-label sharing and
   test it.

3. **should: make the bitwise normaliser total, and give it its own control.**
   Evidence: `child.py:71-115` hashes arrays by dtype, shape and bytes, walks dataclasses by
   field, and records no flags or sharing. The plan's normalisation is sound in principle: the
   baseline tail is asserted exactly zero, and the candidate width is asserted equal to
   `horizon`. It is sound only if every reachable `RegimenFit` gets normalised. Records reached
   through `repeats`, `MSMRegimenFit` containers or other paths would be hashed raw. That gives a
   false failure in the best case. In the worst case, a record the walk skips would also skip the
   tail-zero assertion. Required: (a) apply the normalisation inside `feed` (type name `RegimenFit`,
   field `hazard_clever`), so every path is covered. (b) Each cell records the number of records
   normalised. It must be equal across the arms and positive in every hazard cell. (c) Add a
   self-test of the normaliser on synthetic records, run and recorded in the packet: a baseline
   record with one nonzero entry in its tail must trip the assertion, and a candidate record
   differing in one entry of column `horizon - 1` must change the digest.

4. **should: the cross-cause sharing has neither a guard fixture nor a size measurement.**
   Evidence: the primary cell `hazard_t8` has `J = 1` (plan: "R = 2, J = 1, H = T = 8"). The
   fast-suite sharing tests do not name a two-cause fixture. The two-cause size claim (1m, `T =
   H = 6`, 1.07 GiB to 92 MiB, arithmetic correct) rests on one descriptive RSS pair, and that
   pair is labelled `hazard_t8`, which is a different fixture (`T = 8`, one cause). Required: the
   single-node hazard and backward-hazard sharing tests use two causes and assert one base across
   both causes and every horizon. Add a descriptive traced-retained cell with two causes (for
   example the assessment's competing hazard case at 100k, or a 20k cell beside the other
   descriptive ones). Make the 1m descriptive cell name the fixture the size paragraph describes,
   or correct the paragraph. Record a guarded or timed-out 1m baseline as censored (procedure,
   "Compare like with like"): `hazard_t8`'s baseline whole-process peak is 1.23 GB at 100k
   (`postmerge-j2c.jsonl`).

5. **should: some configurations that reach `_cell_fits` have no bitwise cell.**
   Evidence: `node_bounds=` goes through `_bounded_records` (`hazard.py:4037-4038`,
   `estimator.py:3829`). No hazard cell in `bitcells.py` sets it (`step_bound` is a different
   option). `repeats=2`, observation weights and clusters are covered only on the iterated-mean
   path. Required: add hazard cells with `node_bounds`, `repeats=2` (which also exercises finding
   3's reach), and non-unit observation weights. They are cheap at 10k.

6. **minor: define "same `.base`" and the multi-node copy precisely.**
   Evidence: if the multi-node base is the view `carried[r]` (`hazard.py:4257` copies it today),
   then every regimen's records have `.base is carried`, so a `.base` check would wrongly report
   two regimens as sharing a base, while `np.shares_memory` would correctly not. Required: each
   regimen's base owns its buffer (`np.array(carried[r])`, `B.base is None`). The guard asserts
   that every record's `.base` (or the record itself when no slice is taken) is one object `B`
   per regimen, and that distinct regimens' `B` are distinct objects with no shared memory. As a
   deterministic memory guard (plan 2.2), it also asserts that the summed `nbytes` of the distinct
   owning buffers is `R * n * T * 8`.

7. **minor: collaborative should freeze its field as well.**
   The field comment will say "read-only". Collaborative is "width only", so one producer would
   carry a writable field under a comment that says otherwise. Freezing it costs nothing and lets
   the read-only test cover every producer. If it stays writable, say so in the comment.

8. **minor: say how pickling treats the read-only flag.**
   Evidence: `serialize.py:83` writes with cloudpickle and loads with joblib. An unpickled view is
   a fresh, writable C-contiguous array. Required: in the "Saving" paragraph, say that a loaded
   field is writable and unshared, and keep the read-only and sharing tests to in-memory results.
   Add one fast `dumps()`/`loads()` round trip of a hazard fit that checks the field's values and
   width and the summary. No old-format artifact is involved, so CLAUDE.md allows it.

9. **minor: counts and ladder.**
   P2 and P3 share the `hazard_t8` pairs. State that the pair count is the larger of the two
   counts the 2.2 rule gives. Give the seed of the 1m descriptive pair. The procedure and plan 2.2
   call for 300k "where safe". Either add a descriptive `hazard_t8` 300k traced-retained run (the
   claim is linear in n, so one run per arm is enough) or say why it is omitted. Seeds 105 to 113
   do not collide with earlier rounds, and the limits otherwise follow 2.2 and the rev 4
   conventions (N1 on the 0.05 s floor with `--laps 5`, as in rev 4 declaration 3).

10. **minor: M1's expectation is plausible but rests on the wrong head.**
    Evidence: 243.5 MiB is J2c's candidate `f87e193` (`acceptance.md:78`), not `51e1f9a` (J2a
    merged). No traced run exists on `51e1f9a` (`postmerge-*.jsonl` carry no tracemalloc
    figures). The removed bytes are fixed at 97.7 - 12.2 = 85.5 MiB, so a baseline retained figure
    above about 299 MiB would put the ratio under 1.4. Required: say that the expectation is
    `B / (B - 85.5 MiB)` with `B` the baseline traced figure measured in this round. Do not move
    the limit. The arithmetic itself checks out: 16 x 100k x 8 x 8 B = 97.7 MiB, and 2 bases =
    12.2 MiB.

11. **minor: list the remaining mutation controls.**
    Add these, each with its expected failing test: hazard base built from `r = 0` for every
    regimen, in both single-node and multi-node (the "two regimens do not share" check and the
    iterated-mean value checks must fail); the collaborative builder giving `horizon + 1`
    columns (width); and finding 2's level-set key. The listed drift control ("first plan for
    every plan") fails only the structural sharing test. Also name a value test: the
    `SurvivalDRTMLE` bitwise cell, or a unit check that each plan's nonzero rows are the rows
    at risk in its own arm.

12. **minor: rollback and handoff details.**
    Each producer-group commit carries its own guard tests, so reverting one commit leaves no
    orphan test. Readers accept either width, so a partial revert is safe. The roadmap edit goes
    through `python -m tests.prose`, the ledger update, and `nox -s docs` (CLAUDE.md). The field
    comment is rendered into the API page, so the docs build checks it. The plan's search of
    `tests/studies/` and `tests/canonical/` for writes found nothing in my grep either. Record
    the command in the packet.

## Not findings (checked)

- Sharing across causes is numerically exact. The stored weight carries no `kappa_{j,t}` factor,
  and every producer builds it before the cause loop or outside it.
- Bitwise-ness of a narrower build (collaborative) and of slicing (all the others). Every base is
  an elementwise `where` or a copy, with no reduction, so columns below `horizon` are the same
  bytes.
- A reader that read a column at or past `horizon` would now raise `IndexError` instead of
  reading a zero, so the failure is loud. No reader uses a negative column index on the field.
- Freezing order. A view taken before the freeze stays writable, but the "every record raises
  on write" test catches that.

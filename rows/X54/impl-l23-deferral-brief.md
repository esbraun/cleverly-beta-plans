# Implementation brief: deferred cells and step cells for S-l2 and S-l3

Opus 5.6 at medium effort. Rows: X54 part (l). Read, in this order: plan 5.8 "Deferred cells",
5.2 "Step cells in the property run", 5.9 on the gates table and the adverse rule, and
`design-review-l23.md` review 4. The plan is settled; report a disagreement to the row thread
("Redesign X54 S-l2 and S-l3 studies") instead of changing it.

**Branch:** start `claude/x54-l23-deferral` from `claude/x54-l23-code` (`42b62b94` or later) of
cleverly-tmle. No PR. Push after each step.

**Code** (`tests/studies/`):

1. `few_cluster_longitudinal_pilot.py`: the `deferred` column of the gates table; the clear-red rule;
   the expected share and the CPU hours under deferral; an optional step pilot directory whose
   readings give the step cells (licensing by missing combination, heavy flags, clear reds, timing)
   and enter the sizing table.
2. `few_cluster_longitudinal_looks.py`: `Gate.deferred`, its digest, and holding a configuration open
   only for cells that are gated and not deferred; the step keys (size-law names, step latent,
   stream `property-step`); gating by estimate on step keys without dropping a regimen from the fit;
   the resolution run (a command that takes the finished run, finds the cells without a verdict and
   without a standing red, and runs their configurations from replicate 0 in a new directory).
   One stamp still covers commit, library versions, gates, looks and stream.
3. `few_cluster_longitudinal_record.py`: the table of cells not decided; combine with resolution
   directories; `replay`, the cell checks, routes and floors as the plan says. A blank verdict must
   never read as a pass (`bool(nan)` is `True`).

**Tests** (targeted only, no full suite): a run with a deferred cell that is later resolved equals an
undeferred run, cell by cell; a cell not decided without a standing red is refused; an unlicensed
clause-1 fail is no standing red; a deferred regimen stays in the fit with estimates unchanged; a
configuration of deferred cells only runs nothing; step keys gate the licensed estimates only and
draw from a stream no pilot used. Each guard needs a mutation that fails its test.

**Check on data:** the S-l2 reading gives 2,195 expected CPU-h without step cells
(`diag/l23-read/README.md` says how to make the tables).

**Then:** a fresh Opus 5.6 medium review of the branch diff, repeated on the fixes until it finds no
blocker or major; fast-forward `claude/x54-l23-code` to the branch; record the review in
`code-review-l23-property.md` and the state in `progress.md` through a plans PR; tell the row thread
the head commit.

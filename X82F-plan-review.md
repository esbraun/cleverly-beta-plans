# Review of X82F-plan.md rev 1 (plans 203d3d1)

- Reviewer: X82 plan thread (cloud wcd6aj), Opus medium, 2026-10-22.
- Verdict: **amend, then implement**. F1a may proceed with B1 folded in. Settle M1 before F3 opens
  and M2 before F3 merges.
- Checked against: `X82-plan.md` rev 5 (5.8, 7.1), the plan's own contracts, and the shipped
  `simulated_confounding` surface.

## Blocker

| id | section | finding | fix |
| --- | --- | --- | --- |
| B1 | 3.2 (b) | The refusal of `"row"` and `"mixed"` on a cluster-constant treatment is broader than its reason. The reason is that a row-level flip breaks the cluster-constant assignment. That holds only for cells with a nonzero treatment strength. An outcome-only grid (every treatment strength 0) changes no treatment, so a row-level or mixed latent on `Y` is well posed there. It is the natural model of within-cluster outcome confounding. As written, the plan refuses a computable, well-posed request (CLAUDE.md: refuse only the unsupported composition). | Refuse `"row"` and `"mixed"` only when the grid has a nonzero treatment strength. Allow them on outcome-only grids. Add a witness: on a cluster-constant fit, an outcome-only `"row"` grid runs and leaves `A` identical in every cell. Add a mutation control: a nonzero treatment strength with `"row"` is still refused before any draw. Q2 answer: yes, refuse `"mixed"` with `"row"`, under this narrower condition. |

## Majors

| id | section | finding | fix |
| --- | --- | --- | --- |
| M1 | 6 (i) | "Enumerate and add a replay with a declared reading" leaves the contracts open. Each off-axis target needs its own reading, and some readings are not obvious. `ipsi` is an incremental odds tilt whose rule reads `g`. Under a treatment perturbation, the policy changes with the perturbed mechanism (your own (d) argument). That is a different reading from the policy reading of (d). A plan review cannot check contracts that are not written. | Before F3 opens, add a table to this plan: target, axis, reading (policy or incremental), what the replay freezes and what it refits, and a nonzero witness. Cover at least `ipsi` (incremental reading: rebuild the mechanism on the perturbed treatment, as the odds tilt requires), `policy` off-grid parameters, and any `arm` aliases still refused. Mark joint-axis fits X66 (c) and learned rules (F4) as out of scope. |
| M2 | 6 (e), (g) (Q5) | A declared attribute without a witness lets a future estimator opt in with no proof. "Witness deferred to part I" leaves the gate unguarded until then. | Q5 answer: accept the attribute gate only with an enumeration test in the same PR. The test collects every point-estimator class that declares `simulated_confounding_replay = True`, and for each one runs the zero-strength reproduction and one nonzero cell on a small law. `TMLE`, `CTMLE` and `DRTMLE` declare it now and pass. A class added later, such as `AdaptiveIPTW` in part I, enters the test automatically. Mutation control: a stub class that declares the attribute but whose refit ignores the perturbed column fails the nonzero cell. |

## Minors

| id | section | finding | fix |
| --- | --- | --- | --- |
| m1 | 3.3 (c) (Q1) | One unpenalized fit per report is the right call (no compatibility, CLAUDE.md). With 20 or more covariates, unpenalized logistic fits separate more often, so more numeric strengths become `nan` than today. | Q1 answer: agree. Have the report count `nan` strengths and print why. Add a witness on a separable law (`nan` plus the method text). |
| m2 | 4.3 (g) | `"logit"` becomes the default law on every `q_bounds` Gaussian fit, not only where today's shift leaves the bounds. `k_Y` then means log-odds on the scaled outcome, not outcome SD units. Readers compare strengths across fits. | Report the induced outcome association (`corr(U, Y')`) on every cell of these fits, as the comparable quantity. State the change of units in the summary. |
| m3 | 4.1 (e) | `observation_reads` is an assumption the code cannot verify. The report must say the cells are valid only under it. | Print "the treatment-axis cells assume the observation mechanisms read only `<names>`" in `population_lines()`. |
| m4 | 5 (F2) (Q3) | Agree with "define the induced association". With one strength per node and one shared tail rule, the flipped row sets are nested across nodes (`U >= Phi^{-1}(1 - s_t)`). The reading should say so, because it fixes the joint law of the flips. | State the nesting in the contract. Add a witness that the flipped sets are nested in strength order. |
| m5 | 6 (d) (Q4) | Agree with the policy reading. The rule reads the natural treatment, and in a perturbed cell the natural treatment is `A'`. | Name the contrast with `ipsi` (M1) in the reading text, so a reader sees why the two tilts differ. |
| m6 | 7 (F4) | The plasmode (A2c) resamples rows, so a frozen per-row rule value must follow the row index of the resample. "W unchanged" is true per row but not per position. `random_common_cause` adds a column, and the frozen per-row values are still right. | State that frozen rule values index the original rows, and that resampled and subset rows carry their source row's value. Add a witness on a plasmode or subset draw with a duplicate row. |

## Answers to section 9

| Q | answer |
| --- | --- |
| 1 | One unpenalized fit per report (m1). |
| 2 | Refuse `"mixed"` with `"row"`, only for nonzero treatment strengths (B1). |
| 3 | Define the induced association, and state the nested flips (m4). |
| 4 | Policy reading. Contrast it with `ipsi` (m5, M1). |
| 5 | Attribute gate plus an enumeration test over every declaring class, in F3 (M2). |

# X417 — stop before implementation

**Open question.** Should the tolerance for joining blocks also erase a known, nonzero population weight in a coefficient? The proposed change does both. A population-standardized cost contrast loses a needed reading in all seven arrangements tested. The review's single-precision failure also reproduces. A revised rule needs to address both.

## Why the stop applies

Consider a study that recruits 2,000 ordinary participants and 40 from a rare subgroup, half treated within each group. The target population prevalence is p = 1/2,000,000. Use separate lines in a centered baseline variable V for each treatment and group, with the group indicator coded G − p. The treatment coefficient at V = 0 is exactly (1 − p) times the common-group difference plus p times the rare-group difference. Oversampling the rare group is intentional.

In the deterministic example, routine costs range from $5 to $5.90. All 20 rare treated participants cost $5. A $2 million therapy claim in one of those 20 changes the target estimate by p × $2,000,000 / 20 = $0.05. This is a plausible synthetic cost scenario, not patient data or a coverage study.

| Claims | Estimate | BASE | Proposed cutoff |
|---|---:|---|---|
| 0 | −0.000000225 | constant_node_plugin | influence_curve [−0.025112, 0.025111] |
| 1 | 0.049999775 | influence_curve | same interval as BASE |
| 2 | 0.099999775 | influence_curve | same interval as BASE |

For example, if each eligible treated participant independently has a 5% chance of that claim, the expected increment is $0.05 and the chance of observing no claim is 0.95²⁰ = 35.85%. The expected increment alone is nearly twice the displayed half-width. This calculation uses no draws.

Both cutoffs find four blocks. BASE reads all 40 rare baseline rows for the always cell, the candidate reads zero. Only 20 of those rows are treated followers. The group is lost even though the product is computed in double precision. The estimate and variance agree bit for bit within each of nine pairs. Both zero-claim fits emit DataWarning, but only BASE withholds this coefficient. Across orders the candidate upper endpoint ranged from 0.0251111 to 0.0251132.

## Anchors and evidence

- BASE 3433b5da7c470b6b4ce4ec959a94ca4052edcc85, plans 055057537f635a3b742e3cdbd4d4454a2eeb00a1. X385 is the relevant merge. No net difference from ce2f794c in the three library and test files inspected.
- src/cleverly/_model_scope.py:208–213 thresholds both coordinates and inverse rows. The inverse for the population contrast has entries proportional to p and 1 − p. The ratio is about 5.000003e-7. The condition-number term is unchanged. The final mask is built at lines 250–255. src/cleverly/longitudinal/estimator.py:8559,8626–8639 applies it to the level check.
- evidence/build/prevalence.py:23,34,54–102 compares the original function with the review's in-memory one-constant mutation. Original order plus six joint permutations, three with signed changes of units. The candidate fails the required withholding in 7/7. Removing the mutation restores it. One- and two-claim controls vary the rare outcome and both show intervals. Each patch is scoped to one fit.
- evidence/build/verify.py:9–25 compares the saved numerical pairs and runs the review's std32 fit at seed 0. Condition number 2.825. BASE withholds none, the candidate withholds a, ag, ax and agx.
- evidence/build/screen.py:13–65 checks 21 designs of 480 rows, 12 permutations under each of equal and geometric weights spanning 1e-4 to 1e4. Half the permutations also rescale columns. No unresolved terms or order/unit discrepancies in 504 comparisons. Counts below are blocks at BASE → candidate, each repeated 24 times.

| Design | 320/160 | 474/6 | 460/12/5/3 |
|---|---|---|---|
| float32 standardized group × normal | 1 → 2 | 1 → 2 | 1 → 4 |
| calendar years 1990–2025 | 1 → 1 | 1 → 1 | 1 → 1 |
| lognormal log SD 2 | 1 → 2 | 1 → 2 | 1 → 4 |
| lognormal log SD 4 | 1 → 2 | 1 → 1 | 1 → 2 |
| dummies | 2 → 2 | 2 → 2 | 4 → 4 |
| V plus group offsets of 1e-4 or 1e-6 | 1 → 1 | 1 → 1 | 1 → 1 |

The near copies at 1e-4 lost 48 mask entries across the four-group comparisons, none at 1e-6. Log SD 4 lost 16,236 and 23,520 entries across the two rare designs respectively. These are repeated row-term counts, not interval counts. The fitted cost example establishes the decision loss independently.

## Scope and reproduction

The explicit stop condition took precedence before step 1. No library, shared test, threshold, label, documentation or release change. The unchanged anchors are tests/unit/test_constant_level.py:189–201 and docs/technical-reference/msm-projections.md:275. No registered cell moves in the empty patch. The rejected candidate's X385 replay designs remain unverified. No registered keys or studies ran. Steps 1–8, including the filtered constant-level suite, mutation suite, downstream routes, static tier, lint and types, were not run after the stop.

Use the locked Python 3.13 environment and one numerical thread. From the parent of the two checkouts, put the row's review-probes, base/src and base on PYTHONPATH in that order, using absolute entries. E denotes the row's evidence/build directory. The matching .txt files hold stdout.

| Command | Last line or result |
|---|---|
| git clone --filter=blob:none --no-checkout (each repository) | Cloning into 'tmle'... / Cloning into 'plans'... |
| git rev-parse HEAD in each checkout | Both library heads and plans match the pins above |
| uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project | + wcwidth==0.9.4 |
| python -c 'import cleverly; print(cleverly.__file__)' with each checkout | Each resolved to its own src/cleverly/__init__.py |
| python "$E/screen.py" | copies1e-06[460, 12, 5, 3] {'blocks (1, 1)': 24} |
| python "$E/prevalence.py" | 6 0 1e-06 rare read 0 blocks 4 influence_curve, upper 0.025113154630857348, DataWarning |
| python "$E/verify.py" | 1e-06 2.8249990846939608 ['a', 'ag', 'ax', 'agx'] |
| git -C tmle add -A -N then git -C tmle diff --binary "$B" | Empty |

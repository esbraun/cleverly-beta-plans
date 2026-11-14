# X106 plan review 2 (plan rev 2)

**Verdict: amend then implement.** Rev 2 resolves both blockers and most of review 1. It adds three
majors, all text fixes in sections 2.1, 2.4 and 3.10, so no decomposition changes. Part A can
start once R1 to R3 are fixed. Part A has no guard and no replay, so R1 to R3 do not block its code.

Counts (new in rev 2): 0 blockers, 3 majors, 6 minors, 2 nits. Review 1's 24 findings: 19
resolved, 4 partly (M2, M11, m5, m7), 1 superseded (m3).

Reviewed at cleverly-tmle `57ed060e`, against `rows/X106/plan.md` rev 2 and `plan-review.md`.

## Resolution of review 1

| id | status | where in rev 2 | note |
| --- | --- | --- | --- |
| B1 | resolved | 2.2 "Code isolation (B1)" | `PYTHONPATH` per arm, `cleverly.__file__` and HEAD recorded, refusal, sentinel. The rule does not reach the 2.4 replays: see R1 |
| B2 | resolved | 2.4 bullet 2 | replay rule with listed rows, declared keys, exact discrete outputs, float tolerance, regeneration fallback. Isolation and mechanism gap in R1 |
| M1 | resolved | 2.1 "Floats that feed a comparison"; A3a; E1; K2 | (a) bitwise or (b) δ contract with a count witness and replay |
| M2 | partly | 2.1 G | available-memory default, `max_memory_bytes=`, per-worker cells and the D3 rule are in. The chosen refusal code is unsound (R3), and the two existing fixed-budget guards that D3 and J2 extend are not reconciled with the definition (R2) |
| M3 | resolved | 2.1 G "Witnesses (M3)"; C1 | |
| M4 | resolved | A3a / A3b | split, correct callers, `np.partition` dropped |
| M5 | resolved | A4 | safe as written; it never fires (N4) |
| M6 | resolved | A1 | sort dropped; counts patterns on the same eligible rows |
| M7 | resolved | G1 | state snapshots and a later-test witness; restore mechanics in R5 |
| M8 | resolved | 3.1, 3.3, 3.4, 3.7, 3.9 to 3.11, section 4 | every overlap named; D moved after Fix-9; X100 replaced by X103 |
| M9 | resolved | 1.1, 1.2, 3.13, G4, G5, J1, J2, K1, K8, F1, F4 | every listed item placed or excluded with a reason |
| M10 | resolved | 2.2 default numbers | lower-bound acceptance, t and `s_80` sizing, REVISE above 30, upper-bound nonregression, incremental RSS. Small gaps in R6 |
| M11 | partly | section 3 preamble; B, F, G2, H option tables | generic rule present. C1, D3 and J2 have no option rows, and C1 does not say how `max_memory_bytes=` reaches the X101/X105 replays (R9) |
| M12 | resolved | 3.8 | estimand at m, outer reference, m and m/n, size and power; diagnostics excluded with a reason (assessment l. 242) |
| m1 | resolved | B1, B CI guard | |
| m2 | resolved | A1 CI guard | |
| m3 | superseded | section 5 | the roadmap PR already merged (R4) |
| m4 | resolved | 2.1 I; 3.9 | |
| m5 | partly | 3.12 | the API-change branch contradicts roadmap X106 (l) (R8) |
| m6 | resolved | D1 | |
| m7 | partly | E, G5, J, K | L still has no invalidation witness (R8) |
| m8 | resolved | 3.1 preamble | |
| N1 | resolved | 3.1 "Primary benefits" | |
| N2 | resolved | A4 | NaN witness removed |

## Checks of the new locators and rules

| check | result |
| --- | --- |
| `longitudinal/hazard.py:1887-1926` "existing path budget" | locator valid: `PATH_SLOT_BYTES`, `PATH_STATE_BYTES`, `PATH_DESIGN_BYTES`, `PATH_PEAK_LIMIT` and `path_peak`. What it guards does not fit J2's sentence: see R2 |
| refute rng sharing (`:5324`, `:5600`, `:5012-5016`, `:4837-4880`) | lines valid in `src/cleverly/validation/refute.py`, not `refute.py` (N3). One generator is shared, and every subset draw is read before the first refit (structural preflight at `:5601`). Restore mechanics in R5 |
| `utils.memory.available_memory` and the `learners/density.py:177` convention | exists (`utils/memory.py:156`, returns `int | None`); the density preflight skips when `None`. No finding |
| `RefusalReason` at `_refusal.py:49-53` | five members, no resource code, valid. The choice of `IMPLEMENTATION_GAP` is the problem: see R3 |
| `test_roadmap_layout.py:61-69` tiers | stale: the tier set already holds `scale`, and X106 is on the roadmap (R4) |
| 2.2 acceptance-count formula | coherent: with the half-width at most half the margin, the lower bound clears `log(threshold)` if the true mean sits halfway to the pilot estimate. `t(0.975)` matches the "lower 95% bound" of a two-sided interval. Gaps in R6 |
| study resume keys (does a candidate replay reuse baseline checkpoints?) | no finding: `tests/canonical/regenerate.py` `git_state()` puts the worktree's HEAD and dirty-tree digest in the key |

## New findings

### R1 (major). The 2.4 replay does not inherit the B1 code isolation, and it names no way to refit chosen keys

The isolation rule sits in 2.2 under "comparisons". 2.4's replay says "refit at baseline and at
candidate with the study's own driver" and does not refer to it. A driver run from the candidate
worktree as `python -m tests.canonical.<study>.regenerate` takes `tests` from the working
directory, but `cleverly` from the editable install, which points at `/home/user/cleverly-tmle/src`
(review 1, B1). So both arms would refit main's code. Every replay would then hold exactly, and
every non-bitwise E component would be marked result-neutral. That is a gate passing for the
wrong reason. It would be a blocker if the plan were implemented literally. It is rated major
because the fix is one sentence and the 2.2 rule exists.

The shared driver also cannot refit a chosen set of keys. Its CLI has `--replicates` (the first R
keys), `--n` and `--output` (`tests/canonical/regenerate.py:990-1012`), with no key selection. The
replay needs "every replicate whose selection or status sits near a decision threshold".

**Remediation.** In 2.4 item 2, say the replay runs under the 2.2 isolation rule: `PYTHONPATH`,
`cleverly.__file__` and HEAD recorded per arm, refusal, sentinel. Name the mechanism. Either
replay calls the study's own per-key fit function in a subprocess of each arm's worktree over the
declared keys, or the part adds a key-list option to the shared driver, as a test-only change.
Record the keys and both arms' rows in the evidence directory.

### R2 (major). D3 and J2 extend fixed-budget guards that the 2.1 G definition does not describe

Two of the "existing checks" that 2.1 promises not to tighten have fixed limits and their own
semantics:

- `DoseResponseTMLE._preflight_memory` (`estimators/dose_response.py:733-745`) compares the node
  bytes with `NODE_MEMORY_BUDGET` (fixed 4 GiB) and raises a plain `DataError`.
- The hazard path budget (`longitudinal/hazard.py:1876-1926, 2122-2136`) compares `path_peak`
  with `PATH_PEAK_LIMIT` (fixed 2 GiB) and refuses with `API_REDIRECTION` to
  `survival_model='iterated_mean'`. It runs only when some regimen draws from a known policy
  (`:2103-2109`, H17). `path_peak` is already a whole-fit `tracemalloc` peak model (walk state,
  candidate, best iterate, retained initial hazards), calibrated on the `PEAKS` fixtures in
  `tests/unit/test_hazard_multinode.py:982-994`.

D3 says it "extends the 4 GiB check ... under the 2.1 rules", and 2.1 sets the default budget to
`available_memory()`. These cannot both hold, and the plan does not say which budget D3 keeps. J2
says it extends the hazard budget "to the retained horizon arrays rather than adding a second
preflight". That causes three problems:

- The retained arrays are largely in the calibrated peak already, so adding terms double-counts.
  Under the fixed 2 GiB limit it then refuses fits that pass today.
- J2's own retention changes move the measured peak, so the 165/150-byte constants go stale in
  one direction or the other.
- Deterministic multi-node hazard fits never reach this guard, so "rather than a second
  preflight" leaves them unguarded.

**Remediation.** Add to 2.1 G a rule for an existing guard. It either keeps its fixed budget,
code and message and gains only `max_memory_bytes=`, or moves to the available-memory default.
The part states which and lists the requests whose outcome changes. In J2, re-measure `PEAKS`
after the retention change and refit the constants. Raise the prediction only for arrays outside
the calibrated peak. State whether the guard extends to deterministic multi-node fits. The
unchanged-limit witness is that every fixture that completes today stays under the limit. In
D3, name the budget (4 GiB or available memory) and show which requests passing today still pass.

### R3 (major). `IMPLEMENTATION_GAP` with roadmap id X106 is the wrong code, and it breaks when X106 is delivered

`IMPLEMENTATION_GAP` means "a valid method has no implementation here yet" (`_refusal.py:38-40`).
A memory guard is a permanent part of the method, not a gap X106 tracks. The repo's memory refusals
carry no gap code: the density preflight raises `MethodConfigurationError`
(`learners/density.py:211-216`), and dose response raises `DataError`. The test
`test_every_roadmap_id_is_a_literal_with_a_heading` (`tests/unit/test_refusal_codes.py:534-553`)
requires every literal `roadmap=` id to have a `### X106. ` heading in `docs/roadmap.md`. Section
5 moves X106 to the delivered page when the last part lands. At that point every guard refusal
fails the test, or someone rewrites every guard at close. The code also requires an alternative
(`test_a_code_other_than_invalid_declaration_needs_an_alternative`), and "free memory" is not a
call.

**Remediation.** Replace the 2.1 bullet. Guards raise the error class the package already uses for
resource refusals (`MethodConfigurationError` or `DataError`), naming the prediction, the budget
and `max_memory_bytes=`. Alternatively, part B adds a resource code with its
`test_refusal_codes.py` registration and an alternative that names the override. Either way the
refusal names no roadmap id.

### Minors

- **R4. Section 5 is stale.** At `57ed060e`, `9c4fdf86` ("Add X106 scaling and efficiency to
  the roadmap", an ancestor) is already merged. It adds the `scale` tier to the legend
  (`docs/roadmap.md:70`), the topic table (`:161-165`) and the contract `### X106.` (`:574`).
  `test_roadmap_layout.py:62` already accepts `scale`. Rewrite section 5 to record that and keep
  only "each part updates the contract row; the last moves X106 to the delivered page". Fix
  section 4 ("this thread keeps ... the roadmap PR") to match.
- **R5. G1 should not restore state onto the shared generator.** Assigning a snapshot to
  `rng.bit_generator.state` in pass 2 rewinds the generator that later tests draw from. It ends
  right only if pass 2 runs every draw in order with nothing in between, so a refit error mid-loop
  leaves later tests on a different stream. Regenerate from a separate
  `np.random.Generator(type(rng.bit_generator)())` whose state is set to the snapshot, and leave
  `rng` where pass 1 left it. The later-test witness then holds by construction.
- **R6. Acceptance-count gaps.**
  - When the pilot ratio is at most the threshold, the formula has no n. Say that this is REVISE
    (or BLOCKED for the claim).
  - Say whether the 5 pilot pairs count toward n (the plan should exclude them, since they set n).
  - Give the pair count for the 10k upper-bound nonregression checks. Sized by the 100k formula,
    the 10k upper bound can exceed 1.10 from noise alone.
- **R7. "Never refuses a request that completes today" is not guaranteed.** 2.1 allows a
  prediction up to k times the measured peak, and `available_memory()` is a point-in-time
  reading. So a request whose true peak fits but whose prediction does not will refuse. Restate
  2.1 and the roadmap contract ("never refuses one that fits") as: refuses only when the
  prediction exceeds the budget, with k declared, and with the override as the escape.
- **R8. L, its contract and its witnesses.** Roadmap X106 (l) promises a policy "that keeps
  replayed results reproducible". 3.12's second branch, an API change that lets eviction change
  results, contradicts it. Drop that branch or amend the roadmap with Eric's call. Add L's cache
  key and invalidation witnesses (m7).
- **R9. C1, D3 and J2 option rows.** Give each its option-table row. For C1, say whether
  `continuous_truncation_curve` and the X101/X105 assessment replays forward
  `max_memory_bytes=` or use the default, and pin that with a sweep or matrix test.

### Nits

- **N3.** The refute locators are `src/cleverly/validation/refute.py`, not `refute.py`.
- **N4.** A4's copy skip never fires. Both callers convert before `check_covariates`:
  `from_arrays` at `data/causal_data.py:675` and `longitudinal/data.py:1870-1871`. So `w` is
  already the float array, and `np.shares_memory(matrix, w)` is always true. It is safe, but
  without effect. Either do the alias check in the callers against the user's original object, or
  drop the copy skip and keep only the digests.

# X106 J2f design review (comparison plan rev 6: a2 and a4 re-enter)

Stage: plan review before any J2f acceptance run. Reviewer: independent Opus subagent, 2026-11-19.
Read: `comparison-plan.md` sections "J2a", "Rev 4 declarations", "a2/a4 profile result", "Rev 6";
`design-review.md`, `implementation-review-j2a.md`, `acceptance-review.md`, `acceptance.md`;
plan 2.1, 2.2, 2.4; the review procedure; `evidence/2026-11-19-j2e/a2a4.{sh,jsonl,log}`,
`sentinels-J2a-a2a4.json`, `bitcells.py`; the candidate `claude/x106-part-j2f` (`42739ce`) against
main `2e52eb6` in `/tmp/claude-0/wt_a2a4`.

## Verdict: REVISE (narrow)

| component | verdict | reason |
| --- | --- | --- |
| a2 cleaned blocks, weak history caches | REVISE | no cell attributes any of T1 to a2, the component that carries the memory cost and the read-only-design change (1) |
| a4 presence fast path | READY WITH CHANGES | exact by construction; bitwise list lacks an object-label cell (5) |
| T1 and its count | READY WITH CHANGES | the rev 5 profile is a legitimate pilot; state the retired rule and allow for drift (2) |
| memory nonregression (P1, R1, P2) | READY WITH CHANGES | adequate for the fixtures named, but no cell stresses covariates (3) |
| N1, N2 | READY | the held blocks are about 0.4 MiB at 10k; the cells are the J2a ones that passed |

Adopting finding 1 as written makes the plan READY WITH CHANGES without another design review.

Checked and sound: the profile's candidate source is the J2f head's (`git diff 32e9813 42739ce`
touches only `tests/unit/test_longitudinal_fit_cache.py`; the sentinel `c163aaeb...` equals
`sha256(_fit_cache.py)` at `42739ce`). All 5 pairs bitwise, isolation true. Recomputed from
`a2a4.jsonl`: geomean 1.180 [1.144, 1.217], SD of log ratios 0.0251, `s_80` 0.0391, so the 2.2
count against 1.10 is 8, as declared. T1's 1.10 was fixed in rev 5 before the profile ran, so it is
not chosen after seeing data. Incremental fit RSS c/b in the profile is 1.017 (+8 to 13 MiB),
matching the held blocks (I8 100k: 9 columns, 6.9 MiB) plus noise.

## Findings

### 1. Blocking (a2). a2 still has no cell of its own, and T2 has no comparator or working sentinel

The procedure asks for a verdict per component, and `design-review.md` finding 2(c) asked for "an arm
candidate without the a2 commit ... and fix a2's own limit before the pilot". Rev 6 measures a2
and a4 together in T1. Its T2 ("I8 100k, candidate without a4, stage wall, descriptive") names
no comparator. The round-1 attribution was weak: T2 [0.854, 1.041] over 3 pairs, all one order
(`acceptance-review.md` F8). The cost sits with a2: the strong held store, which adds about
1.5 to 1.7 per cent to the traced peak at 100k (round 1 against rev 4 heads in `acceptance.md`:
D8 399.1 to 406.0, I8 440.3 to 447.2, I32 1729.4 to 1754.5 MiB). a2 also hands read-only designs
to user learners. a4 has no memory cost and holds most of the diagnosed time (`_check_presence`
1.06 of 11.7 s at I8). If a4 delivers most of T1, a2 is accepted on a4's gain.

Required: add J2f-T3: I8 100k, main against main + a2 (the candidate with `1dcfbee` reverted),
baseline over a2-only, lower bound at least a declared limit (for example 1.03). Size it with its
own 5-pair pilot and the 2.2 count. Above 30 pairs, or a pilot at or below the limit, is REVISE
for a2: a4 then ships alone and the held store leaves with a2. Keep T2 as a descriptive
a2-only-against-candidate cell, or drop it, since T1 and T3 give a4's share. Each arm needs a
sentinel that differs, and `_fit_cache.py` is identical in a2-only and the candidate. Use the
source hash of `data._check_presence` plus `_present_objects` (absent on main) for T2 and T3.
Report the `from_frame` kernel cell that round 1 declared and never reported (F8), or withdraw it
by name.

### 2. Should (T1). The pilot is legitimate; state what changed in the rule and allow for drift

- Rev 2 ruled that "the pilot fixes T1 at the measured lower bound if that is higher". That rule
  set the 1.09 that a2/a4 failed. Under it, T1 would now be 1.144 and need 28 pairs. Rev 6 drops
  the rule silently. Say that it was specific to J2a rev 2, is not a plan 2.2 rule, and is retired
  because it tied the threshold to pilot noise. 1.10 was declared before the profile.
- The profile was a gate, and only a passing run became a pilot, which biases its ratio up. The
  last round fell from pilot 1.137 to acceptance 1.109. `acceptance-review.md` F1 also recorded
  batch drift: the P2 pairs of I8 gave 1.194 in the same session where T1 gave 1.109. Eight pairs
  sized on one batch's SD do not cover that. Plan 2.2 permits tightening. Size T1 against a
  shrunk pilot ratio (1.15 gives 15 pairs, 1.16 gives 11, with the same `s_80`), or run the 8
  pairs in two sessions and report both halves.
- 4 of the 5 profile pairs ran base first (pairs 0, 1, 2, 4). Use strictly alternating or
  balanced order for T1 and T3 (plan 2.2 "ABAB").

### 3. Should (memory). No cell stresses the held store's own dimension

The held store is `8 n (p_0 + Σ_t p_t)` per panel object. Every P1, R1 and P2 fixture uses two
baseline covariates and one per node, so the store is 1 to 2 per cent of each peak and the
1.05 limits cannot fail. The plan's "Dimensions stressed" names covariates as what the cached
designs grow with. Add one traced P1/R1 cell with wide covariates (for example I8 or D8 at 100k
with 20 covariates per node), where the store is a large share of the peak. Large T is covered by
I32. 1m needs no limit, since the store is linear in n like the rest of the peak. One descriptive
1m RSS pair of I8 would let the packet state the absolute rise (about 69 MiB).

R1 (retained at most 1.01) is right in principle, because `fit_cache` drops its `_FitCache`
when the draw returns. Back it with a fast-suite guard: a weakref to a held block is dead after
`fit()` (finding 4 of the implementation review).

Restate the size bound against today's main. `implementation-review-j2a.md` m1 asked for "per
panel object read in the draw", and rev 6 repeats "exactly the panel's own". I instrumented the
four `FITS` of `test_longitudinal_fit_cache.py` on `42739ce`. Each draw holds one entry, of
`8·600·4` = 19,200 bytes, for one panel object. The prototype's second survival panel
(`design-review.md` 11) is gone. Say so and add the fit-level guard.

### 4. Should (controls). The key list and the controls do not match the code

The code caches three things weakly, not one: `covariate_history` (`"history"`, panel, `time`),
`window_covariates` (`"window"`, panel, `time`), and `history_design` (panel,
`(time, include_current)`, observed treatment only) (`data.py:3246`, `:3319`, `:3568-3575`).
Rev 6 names only the last. I ran these scratch mutations against `test_longitudinal_fit_cache.py`.
- `include_current` dropped: fails `test_the_design_with_and_without_the_current_arm_differ`.
- `"history"` keyed without `time`: fails `test_the_covariate_blocks_are_cleaned_once_per_panel`.
- `"window"` keyed without `time`: **survives** that file and also
  `test_longitudinal_markov_order.py` and `test_option_markov_order_{design,witness}.py`
  (140 passed). A weak window entry dies before the next read, so no fit exposes the key.
- held store keyed without the panel (`(self,)` replaced by `()`): **survives** (24 passed). No
  test reads two panels in one cache.
- Plan designs routed into the cache: caught by `test_sequential_design.py`.

Required: list every key with its components. Add a nonzero witness per keying decision, inside
one `fit_cache()` that holds both values: two windows at two times under `markov_order=1`, and two
panels with different covariates (each equal to its uncached matrix, `len(strong) == 2`). Name the
failing test for each control in the packet. Both held-store controls in rev 6 need the two-panel
witness.

### 5. Should (bitwise). Name the cells; add a4's input classes

"The 31 untimed configurations of J2a (every `c_*` that is not a hazard cell) plus the J2e hazard
cells (18)" does not match `evidence/2026-11-19-j2e/bitcells.py`. It has 43 cells: 27 non-hazard
and 16 hazard (J2a's 31 included 4 hazard cells). List the cells by name, or say "all 43". No cell
feeds `from_frame` an object column that reaches a4's second or third path. `tfix.py` builds float
treatments, so only the exact-float path runs. Add three 10k cells, digest and summary or error
text compared: string-labelled treatment with censoring (missing labels as `None`); the same with
`pd.NA`; and one refusal, a label recorded after censoring, comparing the `DataError` message.

### 6. Minor (read-only designs, threads, workers)

- Rev 6 does not restate J2a's declared refusal change: learners receive read-only designs inside
  a fit. Restate it. Repeat the writer search over `src/`, `tests/studies/` and `tests/canonical/`
  on `2e52eb6`, recording the command, since K2b, J3 and fix3 merged after the J2a search. I
  found no writer into a design in the `70ccd44..2e52eb6` diff and no in-place write by any
  caller of the three readers.
- loky workers at `n_jobs > 1` see no context and compute as before (`c_ltmle_surv_jobs2`,
  `c_hazard_jobs2`). New since J2a, `survival/_chunked.py:100-124` copies the context into
  threads, so a thread shares the cache. A `held` race only stores a bitwise-equal value twice.
  Note it under the existing "a thread that shares the context" sentence.
- Replays outside the cache (`c_postfit`, `c_hazard_postfit`, `c_hazard_multi_postfit`) are in
  the list. Good.

### 7. Minor (rollback, docs)

- "a2 and a4 are separate commits, and the held store goes with a2": on the branch `held` arrives
  in `89993af`, after a2 (`ae8e95d`), which cannot import alone. The restored tests sit in a
  final commit. Fold the store into a2's commit and each component's tests into its commit (the
  J2e precedent), so that the T2/T3 arms and a rollback are single reverts.
- If J2f is accepted, the roadmap X106 (j) sentence gains a wall-time claim, and the
  `_fit_cache.py` docstring's percentages should come from J2f's P1 cells (implementation
  review 2). Name both edits and the doc procedure (`python -m tests.prose`, `nox -s docs`).

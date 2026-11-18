# X106 part B design review (stage: plan review, before implementation)

Reviewed: `rows/X106/B/comparison-plan.md` rev 1, against `rows/X106/plan.md` rev 3 (2, 3.2) and
the review procedure, at cleverly-tmle `ace81996`. Probes ran with NumPy 2.5.4, 4 cores, under 2.5 GB.

## Verdicts

| component | verdict | reason |
| --- | --- | --- |
| B1 (E, bitwise blocks) | **REVISE** | The algorithm is sound, and the bitwise argument holds (probes 1 to 3). Three witnesses cannot fail on the bugs they target (findings 2, 3), and two equality cells cannot be byte-compared as written (finding 1). |
| B2 (G, `max_memory_bytes=`) | **REVISE** | The byte model leaves out fixed terms that dominate at the budget-capped block size, and the guard witnesses never exercise that regime (finding 4). The "no code" claim is wrong (finding 5). Validation and refusal come after the expensive fit (finding 6). |

## Probes

1. `Generator.random` in row blocks of 1, 7, 13 and 50, for U = 999 and 1000, equals one `(50, U)` call bitwise.
2. Current `half_sample_draws` with `chunk` 1, 7, None and D = 61. Crossed over untied/tied scores,
   iid/clustered units (shuffled clusters of 7), unit/exponential weights, two scores, and every route
   (shipped, `cut="fixed"`, `ranks="fixed"`, `tie_rule="at_or_above"`, `scores="one_step"`,
   `paired=False`): 0 differing arrays. Every reduction is per row, and I found no cross-row
   dependence (no whole-array branch in `block_weights`, `_shares` or `_shipped_draws`; no NumPy
   SIMD transcendental on the path, since `_harmonic` is scipy `digamma`).
3. Keys rounded to 1 to 3 decimals, U from 11 to 100,001. Blocked argsort (b = 1, 7) and 1-D
   argsort equal the full `(D, U)` argsort. `kind="stable"` changes the half-sample set in up to
   171 of 200 rows. **`argpartition(kth=half-1)` changed the set in 0 rows in every case** (AVX-512
   machine).
4. Baseline `tracemalloc` peak at U = n = 5,000, D = 2,000: 404.7 MB shipped (the plan's 405 MB is
   reproduced), 404.7 MB with `paired=False` and one score, and **2,452.9 MB with `cut="fixed"`**.
   The last is about 76 block-sized `(b, K)` arrays at the old 800-draw chunk.
5. One argsort of 1m keys takes 0.045 s; a crude per-draw reduction at 1m takes 0.03 s. P1m's
   half-sample stage is about 5 to 10 minutes, so the 60-minute limit is safe.

## Findings

1. **major: U100 and M10 cannot be byte-compared as written.** `control_values` defaults to
   `random_state=None` (`targeting_curves.py:1587`, passed through at `:1617-1622`). So the
   first score's draws are unseeded (`:483`) and differ between arms. `paired=False` changes only
   scores after the first (`:494`). U100 as described ("`paired=False` through
   `control_values(curve, paired=False)`") would either fail spuriously or, on a one-score curve,
   never touch the unpaired stream. *Fix:* in U100 and M10, pass `random_state=0` explicitly, and
   build U100 on the C100 two-score curve (`compare="T"`).

2. **major: the witnesses never run the multi-block path except through `chunk=`, and witness 2
   does not cross it with the configurations that carry state across blocks.** At witness 1's
   sizes the default block is at least D. At U = n = 1k, per draw is about 8·16·1k ≈ 128 KB, so
   64 MiB / 128 KB ≈ 500 > D = 200, and the run is a single block. So these bugs would pass
   witness 1:
   - recreating `default_rng(random_state)` per block;
   - recreating the unpaired stream `default_rng([seed, index])` per block;
   - restarting the unpaired stream on the primary generator.

   Witness 2 lists block sizes, but not the configurations it runs them on. *Fix:* run witness 2's
   `chunk ∈ {1, 7}` (D not a multiple of 7) over the whole witness 1 matrix: two scores paired and
   unpaired, clusters, weights, each mutation keyword, and caller masks. Add a mutation control
   that re-seeds a generator per block and must fail.

3. **major: witness 3 cannot detect the rejected `argpartition`, and the plan states its tie
   behavior as fact.** Probe 3 shows `argpartition` gives the same half-sample sets as `argsort`
   under heavy key ties on this machine. Its rejection is still right, because NumPy guarantees
   neither algorithm's tie order. But "the first changes which unit wins a key tie" (§2) is an
   assumption, not an observation. Witness 3 does catch `kind="stable"` (171 of 200 rows), which
   is the realistic regression. *Fix:*
   - reword the rejection as "no guarantee that the tie order matches";
   - give witness 3 a deliberate-mutation control (`kind="stable"` must fail);
   - run witness 3 at `chunk=1` as well;
   - state that the oracle copy calls the same patched `_keys` helper, so it is not verbatim in
     that one line.

4. **major: the byte model leaves out fixed terms, and witness 5 never tests where they
   dominate.** `fixed = 8·(n + 3nS + D·keys·S)` omits these:
   - **(a)** the hoisted mutation-route arrays, now held for every score at once rather than
     one score at a time as at `:497-508`. `ranks="fixed"` holds `fixed_weights`, about
     `4 + 3|G∪E| + |E|` arrays of length K per score: about 39 at the default grid, or 624 MB at
     K = 1m with S = 2. `cut="fixed"` holds `fixed_shares`, `|G∪E|` arrays of length K per score;
   - **(b)** the temporaries of `np.unique(units, return_inverse=True)` and of `_layout`, and any
     hoisted `mass[order]` and `gamma[order]`;
   - **(c)** the output pieces. At b = 1 that is `D·keys·S` one-element arrays (about 100 bytes of
     object each, not 8), plus the `np.concatenate` copy at `:533`.

   `ranks="fixed"` is a third route with its own `c_K`, besides the shipped and general routes. The
   general route's `c_K` is about 76 at the default grid (probe 4), not "about `3|G∪E|`".
   Witness 5 checks k at small n with the default b ≥ D, where `b·per_draw` hides every fixed
   term. Its mutation control drops only the largest per-draw term. *Fix:*
   - add terms (a) and (b) to `fixed`, with ranks-fixed as its own route;
   - preallocate each output as `np.empty(D)` and assign block slices. This is bitwise the same,
     removes (c) and the concatenate copy, and makes the `D·keys·S` term exact;
   - run witness 5 at a budget-capped b = 1 and at the default b, on a two-score `ranks="fixed"`
     fixture and on a non-default grid (for example 40 points) for the general route;
   - add a second mutation control that drops the largest fixed term.

5. **minor: "no `RefusalReason` code" is false.** `MethodConfigurationError` takes
   `default_reason = INVALID_DECLARATION` (`exceptions.py:98, 116`; class at `:167`), so the
   refusal carries that code, as the density refusal (`learners/density.py:211`) does. The
   settlement is acceptable: parent 2.1 allows it, and INVALID_DECLARATION ("cannot run on the
   declared sample or design") fits a resource limit. *Fix:* reword §2 B2 as "carries
   INVALID_DECLARATION, the class default, with no roadmap id and no new code". A guard test should
   assert `error.reason`.

6. **minor: invalid values and refusals arrive after the expensive fit.** `max_memory_bytes` is
   validated and checked only in `targeting_fit` and the kernel. Those run after `estimator.fit`
   (`study.py:5815`), and on the split route after the refit and the ATE fit
   (`_curve_assessment.py:827-830`). `max_memory_bytes=1.5` would raise `DataError` only after the
   whole fit at 1m. *Fix:*
   - validate in both facades at entry;
   - run the preflight there before any fit. Use `K ≤ n_eval` as the bound, or the real layouts on
     the external route, where the score columns exist before the fit. U is known from
     `data.cluster` or the split's units;
   - keep the kernel check for direct callers;
   - drop the `targeting_fit` check before `_target`, which predicts a later stage and only adds a
     second point-in-time reading;
   - accept NumPy integers (`operator.index`, rejecting `bool`), not only `int`.

7. **major: the P10 small-data memory metric measures allocator retention, not use.** Stage
   "incremental RSS (stage end minus stage start)" misses transient peaks. The baseline's
   480 MB mask arrays are mmapped and returned on free, so they barely show. The candidate's
   blocks, each under glibc's dynamic mmap ceiling (32 MiB), can come from the heap and stay
   resident. The 1.05 / 20 MiB limit can then fail or pass on `malloc` behavior. *Fix:* define
   stage RSS as the stage's peak minus the stage-start RSS. Write `5` to `/proc/self/clear_refs` at
   the stage marker to reset VmHWM, then read VmHWM at the end. Label it, and report end-minus-start
   beside it.

8. **minor: the study-impact evidence is wrong; the conclusion stands.** The largest call is not
   n = 2,000. `k_untargeted_ratio` runs the facade and `control_values` at
   `K_RATIO_N = 20,000` with 1,000 draws (`tests/studies/targeting_curves.py:1286-1316`).
   `tests/studies/targeting_curves_oracle.py:152` (kernel) and
   `tests/studies/targeting_curves_pilot.py:281` (split facade) are further callers, and §6's
   "no other study calls these functions" leaves them out. They belong to the same study's
   evidence. *Fix:* list them, with the one-draw prediction at 20k.

9. **minor: an entry point is missing, and the forwarding text is inaccurate.**
   `ASSESSMENT_CAPABILITIES` declares `targeting_curve` (`assessment.py:833`). `assess()` binds an
   operation's arguments to the diagnostics method's signature (`assessment.py:2637-2687`). The new
   keyword therefore becomes reachable, and recorded in effective arguments, through
   `assess(arguments=...)`. `_curve_assessment.targeting_curve` has no `**overrides` (`:680-692`),
   so §5.6's and §7's "before `**overrides`" holds for the study facade only. *Fix:*
   - add `assess()` to the entry table and the option table;
   - decide whether a machine-dependent budget belongs in the recorded arguments;
   - extend witness 6 to the `assess()` route;
   - name the pinning test now, not "checked in implementation". No sweep or capability test
     enumerates these signatures today.

10. **minor: block-size claims are imprecise.**
    - At large U, one draw exceeds `BLOCK_BYTES`: about 128 MB shipped and about 600 MB general
      at U = n = 1m. So b = 1, and the working block is `max(BLOCK_BYTES, per_draw)`, not
      "≤ 64 MiB" (§2 dimension table).
    - `chunk=` is now capped by the budget, so its docstring must say so.
    - On the `masks=` route, specify `b = max(1, …)` and no refusal; §2 implies `(budget − fixed) // per_draw` can reach 0.
    - D is `masks.shape[0]` on that route.

11. **minor: calibration robustness across the CI matrix.** CI resolves NumPy 2.4.6 on Python 3.11
    (`uv.lock:1932`), 2.5.4 on 3.12, and latest on 3.13 (`.github/workflows/ci.yml:103`). If
    `c_n` and `c_K` are calibrated on 2.5.4 alone, the "predicted ≥ measured" side may fail where
    temporaries differ. *Fix:* calibrate on 2.4.6 and 2.5.4, keep witnesses 5 and 7 off the
    3.12-only ignore list, and state that k bounds the `tracemalloc` peak. Sort-internal buffers
    and allocator overhead are not seen. The CI guard bound itself is sound. The candidate's
    prediction at U = n = 5,000 is about 64 MiB + under 1 MB fixed + 0.6 MB outputs ≈ 68 MB.
    100 MB leaves a margin of about 1.5×, against a 4× baseline excess.

12. **minor: `_masks` has direct test callers.** `tests/unit/test_targeting_curves.py:539, 563`
    call `tc._masks`. *Fix:* say whether `_masks` stays as the block primitive with the same
    signature, or those tests move to the new helper.

13. **minor: `max_memory_bytes` semantics.** The budget counts bytes the half-sample stage adds
    above arrays already held. It does not cap the process, and it does not cover the ATE fit or
    `_target`. *Fix:* say this in the docstring and the technical reference. Also list the doc
    procedure (`python -m tests.prose`, ledger, `nox -s docs`) in §7.

14. **minor: the measurement procedure has gaps.**
    - Declare per-run wall timeouts and an RSS kill threshold for the 10k and 100k cells.
      Baseline P100 holds about 4.8 GB of masks plus chunk temporaries.
    - State the retry policy.
    - State that cold and warm runs do not apply, since no cache is involved.
    - List the environment record fields (CPU model and quota, MemAvailable, cgroup limit,
      versions).
    - Derive the P300 and P1m ceilings (8 and 12 GiB) from a prediction, such as a candidate
      ATE-only run plus the model. Otherwise state them as "fits a 16 GiB machine".
    - "ABAB" is mislabelled: the declared order alternates which arm runs first.

15. **nit: an unseeded first stream still allows a bitwise check.** Under `random_state=None` the
    unpaired second-score stream is seeded `[0, index]` (`:495`). Witness 1 can therefore compare
    second-score draws bitwise directly, instead of "through the stream construction".

16. **nit: settle mask dtypes in the plan.**
    - Decide the boolean internal mask now. The bool→float multiply is exact (0.0 and 1.0, then
      the same product), and the choice changes the byte model (U against U/8).
    - Caller masks of another dtype are copied whole by `np.asarray(masks, dtype=float)` (`:487`),
      outside the model. Convert per block slice instead.

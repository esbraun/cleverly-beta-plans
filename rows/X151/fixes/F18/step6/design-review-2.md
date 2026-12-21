# sparse-arm-support revision F18, step 6: design review 2

2026-12-21. This is the Opus re-review of the design review 1 remediation:

- **Library:** cleverly-tmle `claude/x151-f5-v0212` at `0a17f259`, diffed against `51c2c10e`. Only
  the study module, the inputs JSON and the unit module changed.
- **Plans:** `claude/x151-f18-step6` at `a51380eb`: `abfb131f`, `f05e364c`, `a0dc89cb`, `2c228816`
  and `a51380eb`, diffed against `d1235bd1`.

I changed no code and did not edit the declaration. My probes are in `probes/review2/`. None of
them fitted a draw.

## Verdict

**No blocker, in the ATT read or anywhere else.** The remediation resolves B-1, all six majors
and all eleven minors. M-1 is resolved by the alternative review 1 offered, and the implementer's
reason for choosing it is correct: my 1.05 bar was wrong (see M-1). I found four new minors and
no new major.

**The design is ready for the ATT read**, which is already running. After the read, it goes to
the refile and Eric's go/no-go card, as section 7 files. One thing the card should state plainly:

- If the read confirms no shortfall, the expected predictive family is about 0.564 × 0.87 × 0.99
  ≈ 0.49.
  - 0.564 is the family without the two ATT gates.
  - 0.87 and 0.99 are review 1's expected post-read rule 1′ and rule 3′ (a).
- The plug-in is about 0.98.

So the run goes ahead under the 12-16 precedent, with that figure stated, not with a family
near 0.95.

**Tests.** `tests/unit/test_sparse_arm_support.py` at `0a17f259` gives 34 passed and 1 failed.

- The failure is `test_the_committed_record_passes_every_gate_at_the_library_pins`. The
  committed 0.2.11 record carries `CLUSTER_ARM_ALLOWANCE` 2.42; the pins say 0.
- It has been red since 5e (`96d25cc5`), and declaration section 9 says so.
- The remediation did not introduce it. It clears when step 7 regenerates the record.

## The ATT read (checked first): no blocker

**Stream: disjoint from every registered and earlier stream.**

- The registered run seeds `SeedSequence([seed_root(c), rep])`.
- Dev, held and the pilots seed `[18, b, root, rep]` with b = 5, 6 and 7 (`d2_select.py`,
  `d1_select.py`).
- No file in the plans repository uses block 8 except this read.
- **Enumeration (`probes/review2/` command log).** I enumerated `generate_state(4)` for the 26,400
  fresh keys and set it against two lists:
  - every registered key of every study cell, reps 0 to R − 1;
  - the 5/6/7 keys of the eleven cells.

  There are 0 collisions in each.
- **A caveat for future stream keys.** `SeedSequence` pads short entropy with zeros, so `[a, b]`
  seeds exactly as `[a, b, 0, 0]`. I checked this with numpy at the library's lock. A
  four-word key `[18, 8, r, rep]` could therefore only meet a two-word registered key if a root
  were 18. No study root is 0, 5, 6, 7, 8 or 18; the smallest is 121,885,064. See n-4.

**The monkeypatch takes.**

- `one_rep` looks up the module global `replicate_seeds` when it is called.
- The driver replaces it before it creates its `fork` pool, so every worker inherits the patched
  module. That includes workers refreshed by `maxtasksperchild`.
- None of the eleven cells has a `pair`. The stream's spawn into two children matches
  `replicate_seeds`. The smoke uses replicates from 100,000 on, which `load` refuses on a real
  read.

**The decision rule was filed before any read draw.**

- `f05e364c`, at 18:59Z, holds section 5.1's rule. The driver `a0dc89cb` came after it, at
  19:03Z.
- Section 5.1 is unchanged from `f05e364c` to `a51380eb` apart from the added "Run and read"
  paragraph.
- The rule is review 1's B-1 rule as filed: rule 1′'s own Holm verdict on held + fresh, the
  `L0.01_noid` `[F_att, 2F_att)` point under 0.92, and rule 3′ (a)'s law share under 0.99.
- The reader implements it as written:
  - `rule1_verdict` tests bands of at least 200 fits against `binom.cdf(x, n, 0.935)`, one Holm
    family at 0.01, as `att_rule1` reads the run;
  - `rule3_law` excludes errored replicates, because `arrays` drops them, as `_rule3` reads it;
  - the route strings match.

**The reader reproduces the filed figures, and its forecast swap does not leak** (`fc.py`,
`dev.py`):

- On held, `forecast()` gives rule 1′ 0.4620 and rule 3′ (a) on the ATT 0.7314. The plug-ins are
  0.938 and 0.996, and the family is 0.1907.
- Called again after a held + synthetic-fresh call, it returns the same figures. `inputs` is
  `@cache`d, but the driver replaces the name and `forecasts()` looks it up each time; the only
  other cache, `xstar`, depends on N alone.
- With dev as the fresh part, it gives 0.827 / 0.986, which are review 1's dev + held figures.
  So `dev_part` reads `devatt.json` correctly.
- The held-only guard (N 600) and the refusals (mixed heads, other streams or pins, duplicate or
  foreign replicates, missing units) are in place.

**The brief is sound.**

- `PREV`'s script is byte-identical to the branch head's.
- The guard lines `CAP_H = 2.5`, `STREAM = 8` and `FRESH_R = 2400` are present.
- The shards are disjoint: 12 units of each cell per shard.
- The cap (2.5 core-h a shard) is about 2.3 times the measured basis.
- The output goes to separate per-shard branches through a private index.

One presentation point for the card follows (n-2). It does not change the rule.

## Review 1's findings

| finding | status | note |
| --- | --- | --- |
| B-1 | **resolved** | See below |
| M-1 | **resolved** | See below |
| M-2 | **resolved** | D-7 to D-12 are declared with the registered form, the read and what each tests now. The forks are committed (`out/controls_fork_{normal,t99}.json`) and named in section 4. The shared commit `c6cacf52` is disclosed. The list goes on Eric's card (section 7.4). The rule "bar before the probe" is adopted, and the ATT read followed it |
| M-3 | **resolved** | M2 and M3 are out of `MUTATIONS` and in `REPORTED_CONTROLS`, reported through `_witnesses` with the paired width ratio, SE ratio, coverage and mean √shift. M3's description is corrected. `summarize`'s gates read only `mutations`, so a witness cannot enter the verdict |
| M-4 | **resolved** | The null is reported at R 2,400, with its point, its 99% interval against the unchanged band and the mean √shift. Draws 2,000-2,399 have no shipped partner; `paired_width` matches by replicate, so they enter only the SE ratio, as stated. The `MIN_POWER` statement is corrected, and no counted null remains (D-12) |
| M-5 | **resolved** | Every forecast, the bands, the ATT pool, rule 1′, rule 3′ and the counted mutations included, must reach `SIZING_TARGET` unless it is in `STATED`. `STATED` holds `att_rule1` 0.462 and `rule3a att` 0.731, pinned to 5e-4 with their decision. The family is pinned at 0.191. Mutations are now held to 0.95, which is stricter than `MIN_POWER` |
| M-6 | **resolved** | Every pilot cell sizes at its base R by step 1. I reproduced each `sized_R` and each predictive against `pilots-read-wave1.json` to the fourth decimal (`pilot.py`). No cell takes the N_max fallback. Section 7.4 files the go/no-go card with its contents |
| m-1 | **resolved** | Section 4's notes state what `uncal` holds fixed, the exact replay's P of 0.937, and why it fires |
| m-2 | **resolved** | `wrong_arm` is called a wiring witness. The derivation gives 0.086, and keeping the filed 0.10 is right: it is above the derived floor and so harder to fire. Lowering it would loosen a bar set after a read, and power is 1.000 either way. D-8 discloses its origin |
| m-3 | **resolved** | Section 5's table gives each low reading's R → ∞ predictive |
| m-4 | **resolved** | N = round(n / `supported_share`). `L0.04_id` keeps `N_bands` 600, which `band_counts` reads. It is the only refiled band member: the forecasts would raise a `KeyError` otherwise, and they run |
| m-5 | **resolved** | `DRTMLE_scale` is at 800. The SL_scale rounding, A3_ATT in sample and the DRTMLE configuration are all stated |
| m-6 | **resolved** | Section 8 cites P04 a10's 296 s, `att3` at 0.72 s, and that the SL block gates nothing |
| m-7 | — | No change was needed |
| m-8 | **resolved** | `att_rule1_pass` now reads `min p > α/m`; the forecast is unchanged at 0.462 |
| m-9 | **resolved** | Folded into M-4. `test_mutation_controls_have_power` has no null exemption |
| m-10 | **resolved** | The held sums are pinned: 1,734 / 1,821 over the E1 eight and 2,645 / 2,777 over D7's twelve. The brief restates them at the refile |
| m-11 | **resolved** | 576 is the expected count at E1's R, and dev's 0.938 sits beside held's 0.917 |

### B-1

- The ATT read is filed with its decision rule before any draw.
- "Larger R" is withdrawn.
- Rule 3′'s R is attributed to the 12-16 "twice R" call.
- 0.462 is no longer attributed to `L0.01_noid`'s band.
- `PENDING` blocks `run` until the refile.
- The read itself is checked above.

### M-1

**The implementer is right, and my fix was wrong.**

- The factor multiplies the **variance**. At unit weights and b = 0, the derived factor is
  (c + 1)/(c − 1), and the first-order factor is 1 + 2/c.
- On c in [20, 80/3), the half-width ratio is therefore 1.038-1.051 (derived) or 1.037-1.049
  (first order).
- A 1.05 median bar sits inside that range, so it would have been a coin flip on a working
  factor.
- Any bar tight enough to separate a working factor from a weakened one would have to come from
  the run's own leverage pieces.

**What the study does instead.**

- It names `test_arm_leverage.py` and `test_arm_leverage_derived.py` as the counted witnesses.
  They hold exact fixtures with nonzero witnesses: the jackknife level, the unbiased level, the
  contrast's share-weighted combination and the cap.
- The study reports `factor`: the near-floor band under the uncorrected interval, and the median
  multiplier per group.
- This is review 1's stated alternative, and it fits the evidence table's instrument split.
- See n-3 for one cheap addition.

## New findings

No blocker and no major.

**n-1 (minor). `scale_rigidQ`'s fresh pilot moved a long way from held; put the pooled sensitivity
on the card.**

- **The readings.** Held, 600 draws, reads SE ratios of 0.961 (sd 0.031) on EY1 and 0.968 on the
  ATE. The 1,200 fresh draws read 1.070 and 1.077. That is about +0.11, roughly 2.9 combined SDs,
  on both estimands together.
- **Other scale cells swing too.** `scale_noise30` EY1 went the other way: held 1.081, fresh
  1.017, a difference of −1.7 SD.
- **This is not post-hoc selection.** Plan 5.7 filed "a scale cell's 1,200 fresh draws alone"
  before the pilots ran, and section 6 states the rigidQ swing.
- **But it is the largest block-to-block move among the gated readings.**
  - At R 2,000, a true ratio near held's 0.96 would put the 99% lower end at about 0.92, on the
    gate.
  - Pooled held + fresh reads about 1.03, which still passes comfortably.
- **Fix:** on Eric's card, give `scale_rigidQ`'s held + fresh predictive beside the fresh-only
  figure. It is gated under O-4, so its risk is part of the go/no-go.

**n-2 (minor). On the card, give the fresh-only `L0.01_noid` point beside held + fresh.**

- **Why.** The held block's 132/144 is the reading that started B-1, so pooling it pulls the
  combined point toward it.
- **The size of the effect.** At a true 0.935, the held + fresh point has a mean of 0.931 and an
  SD of 0.008. It falls under 0.92 about 8% of the time. At a true 0.94 that is about 3%, and at
  0.95 about 0.2%.
- **The rule stands.** It was filed before the read and is review 1's own rule. A card is a
  question for Eric, not a fail. But the card should show the fresh 2,400 draws' own point and CP
  interval, which `att-read.json` already holds in `fresh.att_rule1`, so that Eric can see
  whether a trigger is the old block or the new one.

**n-3 (minor). Give the `factor` witness a reading that shows a dead factor.**

- The reported median multiplier has a theory floor above 1. At unit weights it is
  √((c + 1)/(c − 1)) > 1.038 on the near-floor band, and every derived factor with A > 0 exceeds
  1.
- **Fix:** have the report print, ungated, the share of the band's fits with multiplier
  ≤ 1 + 1e-9, which should read 0. A zeroed factor then shows in the report rather than only in
  the library tests.
- This is optional and result-neutral.

**n-4 (minor, informational). `SeedSequence` zero-pads its entropy.**

- `SeedSequence([a, b])` produces the same states as `SeedSequence([a, b, 0, 0])`.
- This read is safe, because no root is 18.
- **The rule for the future:** a stream key must never equal another key's words followed by
  zeros. A future `[18, b, root]` without `rep`, or a root of 0, could collide.
- One sentence in `guide/studies.md`'s seed section would cover it.

## Checklist (delta from review 1)

- **Laws:** unchanged.
- **Controls:** every counted control can fire under a broken component.
  - The counted controls are `uncal`, `bare` (the 0.2.11 interval), the `wrong_arm` wiring
    witness, `att_weight`, `weights_ignored` and M1.
  - The factor's counted witnesses are the library tests.
  - M2, M3 and the null are reported.
- **Sizes:** the pilot fill reproduces. Every gated cell sizes at its base R, and none takes the
  N_max fallback.
- **Forecast:** 0.191 predictive and 0.927 plug-in, which I reproduced. Without the ATT gates it is
  0.564 and 0.991. The two ATT gates wait on the read.
- **Does every check have something to measure?** Yes. `scale_IS` stays reported, because it has
  no supported fit at F_is 160.

## Probes (`probes/review2/`)

- `fc.py` runs the driver's `forecast()` on held, on held + 4 × held, and on held again: the
  filed figures and the no-leak check.
- `dev.py` runs `dev_part` and the dev + held forecast through the reader.
- `pilot.py` compares the filed pilot readings with `pilots-read-wave1.json`, and gives each
  pilot cell's `sized_R` and predictive.
- The stream check was a one-off command. It enumerated the fresh, registered and 5/6/7 keys of
  the eleven cells (26,400 fresh, 0 and 0 collisions) and checked the zero-padding
  equivalence.

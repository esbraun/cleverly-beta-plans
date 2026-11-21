# X106 H acceptance packet

Owner: thread "Add sampled refutation". Plan: `comparison-plan.md` (section 6 study, section 7
performance) under `support-decision.md` rev 2, both through the [design review](design-review.md).
Candidate: cleverly-tmle branch `claude/project-thread-swo2lb` (implementation `6258f064`, study
artifacts `4311979f`). Threads pinned to 1 on a 4-core container. Harness and records:
`evidence/2026-11-21/` (`harness/measure.py`, `harness/drive_block.py`, `raw/`).

## Registered study `refuter-sampled` (support)

Declared run at `6258f064` by the run-only runner thread, one pass, about 52 minutes, artifacts
committed at `4311979f`. Every gated property row passed; no trial failed.

| family | readings | result |
| --- | ---: | --- |
| `refuter_size` (I2-F, I2-H, I2-T) | 9 | 44 to 58 rejections of 1,000, limit 73: **PASS** |
| `refuter_size_relative` (I2-H, I2-T, I1-T, C-H, C-T vs their full cell) | 15 | every 90% interval inside ±0.05; widest endpoint 0.029: **PASS** |
| `refuter_power` (I2 strong defects) | 12 | 49 or 50 of 50, floor 38: **PASS** |
| `refuter_mutation` (I2-T, I1-T, C-T, sliced-fit reference) | 3 | 793 to 881 of 1,000, each interval wholly outside the margin: **PASS** (the control is red as declared) |

Verdict scope as declared: every I2 trial printed a verdict for each rule, no I1 or clustered
trial printed one. Weak defects show the power cost of sampling: I2-T (m 2,000 of 20,000) detects
the weak stale rows 25/50 and the weak control 29/50, P-20k (full) 50/50 each, I2-F 29 and 30.

Primary sanity row (200 replications of the I2-F ATE) is red: bias interval 0.0002 to 0.0149
crosses the 0.0100 margin; SE-ratio interval 1.066 to 1.373 crosses the 1.20 screen; coverage
0.98. The study's 1,000 I2-F trials of the same fit read bias 0.0027 (MC SE 0.0015), SE ratio
1.015, coverage 0.950, and X82's sanity row reads 1.009, so it is read as under-resolved. Owner:
`X82-short-study-sanity` (the same T1 Gaussian fit).

Registration: `StudyRecord`, descriptions, evidence page, grid row "sampled refutation verdict
rules", `tests/unit/test_refuter_sampled_registry.py`, clause bindings (5 of 5 bound), audit
screens, red-cell ledger. No `VerdictEvidence` row changes (D3).

## Performance (benefit)

Blocked pairs (three alternating processes per arm, median). Five-pair pilots sized each cell at
the floor of 7 pairs.

| cell | comparison | pilot | pairs | ratio | 95% bound | limit | result |
| --- | --- | --- | ---: | ---: | ---: | --- | --- |
| P1 | 300k, `sample_limit=20_000` vs `None`, default battery | 11.26 | 7 | unsampled/sampled 11.75 | lower **11.40** | ≥ 5 | **PASS** |
| P2 | 300k, `sample_limit=20_000` vs `refute()` on the pre-fitted sampled baseline | 1.016 | 7 | sampled/direct 1.038 | upper **1.078** | ≤ 1.10 | **PASS** |

Refute-stage medians: P1 96.5 s unsampled, 8.3 s sampled; P2 7.9 s direct, 8.1 s sampled. P2's
two arms printed bitwise-identical values in every pair (digest `14cbc40ce5b35f2d`), the
end-to-end form of W1.

M1 (reported, one process each, 1m rows): incremental refute-stage RSS 195.5 MiB for the
unsampled two-refit `subset` probe, 1.2 MiB for the sampled default battery (8.6 s).

A first confirmatory P1 attempt overlapped a local test run for four minutes; it was stopped and
discarded before analysis, and the counted P1 and P2 pairs ran with nothing else on the machine.

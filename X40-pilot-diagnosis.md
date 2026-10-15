# X40 S1 calibration pilot: diagnosis of `p4_sdr` and `p4`

Date: 2026-10-15. Worktree `/home/claude/x40-studies` (branch `x40-studies-local`, head 21f873e6),
`cleverly.__file__` = `/home/claude/x40-studies/src/cleverly/__init__.py`. Pilot under diagnosis:
`reviews/x40/pilots/s1-calibration-pilot.json`, parts `/home/claude/x40-pilots/s1-calibration/pilot__*`.
Probe scripts and outputs: `/tmp/claude-0/x40-diag/` (listed in the last section).

## Verdict

| arm | verdict | cause |
| --- | --- | --- |
| `p4_sdr` | **design fault in the cell, no estimator defect.** The red is a finite-sample remainder that vanishes with n, but at n = 2,000 the cell measures the instability of its first-node learner, not the calibration of the SDR transform it targets (plan 5.2, "the SDR transform under branches and atoms") | the study's first-node learner `RichPseudo` (unpenalized least squares on 35 columns plus an intercept: degree 5 in `A1`, with one copy per value of `W2`) regresses SDR's unbounded transform. Under P4's ratios that transform reaches 15 to 40 in absolute value. The fitted `m_1` then misses the true `m_1 ∈ [0, 1]` by up to 19 at the assigned dose. That adds a variance term that is independent of the efficient term, and the influence-curve SE does not include it |
| `p4` (LTMLE) | **finite-sample, no defect** | heavy-tailed weights (max cumulative ratio median 66, up to 375 per draw) skew the per-draw SE. The mean SE sits below the SD (rms SE / SD = 0.986, mean SE / SD = 0.942). On 300 paired draws at n = 2,000 the ratio reads 1.02, and at n = 8,000 it reads 1.01 |

No term is missing from the SDR influence curve. The truth, the efficient bound and the oracle
ratio are correct (the oracle one-step estimator matches the bound). Shipped SDR does what its
docstring says: it does not clip the pseudo regression, for `lmtp` parity
(`src/cleverly/longitudinal/estimator.py:4567-4571`, `sequential.py:2268-2270`, `sdr.py:268`).

## Evidence

### E1. The committed parts: the SE is right, the estimator is too noisy

`parts.py` over the 3,000 positive rows of each arm:

```text
p4     SD 0.0372  mean SE 0.0351  rms SE 0.0367  ratio 0.942  cov 0.934
       SE quantiles [0.0196 0.0224 0.0258 0.0324 0.0462 0.076 0.1544]
p4_sdr SD 0.0599  mean SE 0.0343  rms SE 0.0356  ratio 0.573  cov 0.798
       SE quantiles [0.0195 0.0228 0.026 0.0321 0.0448 0.0695 0.1461]
       error quantiles [-0.311 -0.161 -0.066 0.000 0.065 0.170 0.496]   (p4: [-0.140 ... 0.149])
```

The two arms report the same SE distribution, and both match the efficiency bound
(`BOUNDS["p4"] / sqrt(2000)` = 0.0363). Only the SDR estimates spread more, with tails to
+0.50. So the SDR SE is not too small for the efficient curve. The SDR estimator carries
variance that the curve does not describe.

### E2. Paired probe at n = 2,000: the exact `m_1` restores calibration

`probe.py 0 300 2000 ... ltmle,sdr,sdr_oracle1,oracle` on the first 300 `p4_sdr` pilot seeds
(the SDR rows reproduce the committed estimates and SEs to all digits). `sdr_oracle1` is the
same SDR fit with the first-node learner replaced by the exact `m_1`
(`common.first_regression`), so only that one nuisance changes. `oracle` is the one-step
estimator from the closed-form EIF (`common.eif`).

```text
n=2000 draws=300  efficient SD of ate/sqrt(n)=0.03631
  ltmle   ate SD=0.03408 meanSE=0.03483 ratio=1.022 cov=0.930   95% boot [0.946, 1.112]
  sdr     ate SD=0.05968 meanSE=0.03463 ratio=0.580 cov=0.817   95% boot [0.491, 0.689]
  sdro    ate SD=0.03454 meanSE=0.03553 ratio=1.029 cov=0.947   95% boot [0.949, 1.118]
  or      ate SD=0.03472
  SDR minus SDR-oracle-m1 (ey): SD=0.04939  corr with SDR-oracle=+0.011
  IC SD mean: ltmle=1.642 sdr=1.627 oracle=1.661
  max r1*r2 per draw: median=65.5 q90=140.2 max=375.3; mean r1max=28.0
```

With the exact `m_1`, SDR is calibrated, so the transform, its curve and the oracle ratio are
right. The extra term `SDR − SDR(m_1 exact)` has SD 0.049 and is uncorrelated with the rest.
The variances add: 0.0345² + 0.0494² = 0.00363 against 0.0597² = 0.00356.

### E3. Where the extra term comes from

`decomp.py 0 25` refits `RichPseudo` to each node's regression target on 25 of the same draws.
It then compares the fit with the exact `m_1` at the assigned dose `d(A1)`. The table shows the
means over the 25 draws.

| quantity | SDR (target = node-2 transform) | LTMLE (target = targeted `m_2` at `d(A2)`) |
| --- | --- | --- |
| SD of the target | 0.99 | 0.14 |
| max \|target\| | 15.4 (up to 39.6) | ≤ 1 |
| rms of `m̂_1 − m_1` at `d(A1)` | 0.368 | 0.051 |
| max \|`m̂_1 − m_1`\| at `d(A1)` | 6.8 (up to 18.9) | n/a |

`Delta = P_n[e(d(A1)) − r1 e(A1)]` with `e = m̂_1 − m_1` has SD 0.039 and correlation 0.52 with
the SDR error. `Delta` has mean zero for any `e`, because the ratio is exact, so the estimator
stays unbiased. Its variance, though, is that of `e` weighted by `r1` (mean max 28). LTMLE uses
the same basis on a target in `[0, 1]`, and its `e` is seven times smaller. That is why only
the SDR arm is red.

### E4. Larger n: the term vanishes, so the effect is finite-sample

`probe.py ... 8000 ... ltmle,sdr,sdr_clip`, 202 draws on seeds outside every study stream:

```text
n=8000 draws=202  efficient SD of ate/sqrt(n)=0.01815
  ltmle   ate SD=0.01838 meanSE=0.01862 ratio=1.013 cov=0.946   95% boot [0.931, 1.123]
  sdr     ate SD=0.02054 meanSE=0.01824 ratio=0.888 cov=0.921   95% boot [0.812, 0.986]
  sdrclip ate SD=0.01880 meanSE=0.01840 ratio=0.978 cov=0.936   95% boot [0.899, 1.078]
  SDR minus LTMLE (ey): SD=0.00843   (n = 2,000: 0.04924)
```

In root-n units, the SDR − LTMLE gap falls from 2.20 to 0.75, so it is o_P(n^-1/2). The excess
variance over the bound falls from 1.80 to 0.26 times the efficient variance for a fourfold n.
The SDR ratio rises from 0.58 to 0.89. Interpolation puts n = 4,000 near 0.75 to 0.80. So plan
rule 2's move to n = 4,000 does not make the declared cell pass. Under that rule it would end
as a `reporting` row.

### E5. A projected learner removes the term at n = 2,000

`sdr_clip` is the same `RichPseudo` with each prediction projected onto `[0, 1]`. That interval
is the known range of every `m_t`, because `Y` is binary. The probe used the same 300 pilot seeds
as E2 (`clip2000.jsonl`):

```text
n=2000 draws=300
  sdrclip ate SD=0.03498 meanSE=0.03418 ratio=0.977 cov=0.927   95% boot [0.903, 1.062]
  sdrclip ey  SD=0.03540 meanSE=0.03600 ratio=1.017 cov=0.953
```

The projection uses no truth. It can only move a prediction toward `m_1`, because
`m_1 ∈ [0, 1]`, so it never increases the remainder. Shipped SDR accepts a pseudo learner that
clips (`estimator.py:4567-4571`). The estimand, the law, the plan and the margins stay the same.

### E6. The LTMLE arm `p4`

The pilot reads ratio 0.942 and coverage 0.934 on its own 3,000 seeds. The rms SE (0.0367) is
within 1.4% of the SD (0.0372), so the mean SE falls short because the SE is right-skewed
(quantile 99% 0.076, max 0.154, against a median of 0.032). That skew comes from rare large
weights. The paired probe gives 1.022 at n = 2,000 (300 draws) and 1.013 at n = 8,000. This
satisfies plan rule 2's "diagnosed finite-sample SE bias": move the cell to n = 4,000 and re-pilot.

## Fix

**Recommended (design change, fresh declaration):** the SDR calibration cells (`p4_sdr`,
`p5_sdr`) read `RichPseudo` projected onto `[0, 1]` at the first node. The LTMLE cells and the
primary rows do not change. The primary rows keep the unclipped learner for the `lmtp_sdr`
smoke gate at 1e-6. Patch: `/tmp/claude-0/x40-diag/sdr-unit-range-pseudo.patch` (62 lines,
`patch -p1 --dry-run` applies cleanly in the worktree). It adds
`mtp_boundaries_common.UnitRangePseudo`, a `pseudo_learner=` keyword on
`canonical_mtp_boundaries.fit`, and the switch in `mtp_boundaries_properties.calibration_fit`.
The declaration commit records the reason: E2 and E3.

Before the declaration:

1. Re-pilot `p4_sdr` and `p5_sdr` at 3,000 draws on the `diagnostic` stream. The clipped arm read
   0.977 [0.903, 1.062] on 300 draws, so the screen is not yet known to pass.
2. Re-pilot `p4` (LTMLE) at n = 4,000 under plan rule 2, or record why it stays at n = 2,000.
3. Add to the design test the probe that witnesses the fault: the clipped and the unclipped fit
   on one seeded P4 draw must differ (E3 draw 0: ey 0.571 unclipped against 0.498 with the exact
   `m_1`). That makes the learner choice visible in the record.
4. Report the unclipped finding with an owner. It is a real property of `lmtp`-parity SDR under
   heavy ratios, with SE ratio 0.58 at n = 2,000 and 0.89 at n = 8,000. A `reporting` note or a
   docs caveat on the SDR page shows it, so the design change does not hide it.

**Why this is not gaming.** The change does not move a margin, buy replications, weaken law B or
P4's overlap, or drop a cell. It uses only the known outcome range, not the truth or any oracle
nuisance. The cell's stated target is the transform's calibration, and E2 shows that the
transform is calibrated once the learner's extrapolation is removed.

**Alternative (no design change):** apply plan rule 2 as written. `p4_sdr` moves to n = 4,000,
is re-piloted, and E4 predicts that it ends as `reporting` with an owner.

**Library option, not a defect fix:** SDR could project its pseudo regression onto the declared
outcome range (`q_bounds`, or `[0, 1]` for a binary outcome). That breaks `lmtp_sdr` parity, which
the docstring names as the reason for `clip=None`. It needs its own plan row, and this diagnosis
does not propose it.

## Files and commands

All under `/tmp/claude-0/x40-diag/`. Python: `/home/claude/cleverly-tmle/.venv/bin/python` with
`PYTHONPATH=/home/claude/x40-studies/src:/home/claude/x40-studies`, run from the worktree.

| file | what |
| --- | --- |
| `parts.py` | E1, summary of the committed parts |
| `probe.py <start> <stop> <n> <out> <modes>` | E2, E4, E5: modes `ltmle`, `sdr`, `sdr_oracle1`, `sdr_clip`, `sdr_cf2`, `oracle`. Seeds are the `p4_sdr` pilot seeds at n = 2,000 and `900000 + r + 10000 n` otherwise |
| `analyze.py <jsonl...>` | the summaries quoted above, with a 2,000-resample bootstrap of the SE ratio |
| `decomp.py 0 25` | E3 |
| `n2000a.jsonl`, `n2000b.jsonl` | E2 (300 draws) |
| `clip2000.jsonl` | E5 (300 draws) |
| `n8000.jsonl`, `n8000b.jsonl` | E4 (202 draws; stopped at 200 by design) |
| `sdr-unit-range-pseudo.patch` | the proposed study patch |

Side observation: two-fold cross-fitting (`sdr_cf2`, two smoke draws only) made SDR worse
(draw 0: SE 0.054, estimate −0.038 against a truth of −0.111). Each fold fits the same 35-column
basis on half the rows, so cross-fitting is not a remedy here.

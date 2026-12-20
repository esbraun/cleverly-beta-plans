# R · X165-F10 after the information floor

**The original 200 attempts now all refuse. On the same law, when intervals
do issue, two supported 95% intervals miss their nominal target.** On the
single fresh confirmation, coverage was **93.58%** for the first blip and
**93.75%** for the second blip's A1 modifier. Both crossed the prespecified
lower-tail cutoff. Every issued estimate carried the learner-rate caveat.
No fit emitted a Python warning. Under this extreme law the estimated
probability of issuing at all is only **0.0682%**.

**Disposition.** EFA-048, S1 for residual supported undercoverage in
this historical workflow. The [independent refutation](reviews/X165-refute.md)
and [integer recount](runs/R-long-confirm165/recount.jsonl) confirm both
signals. The outcome GLM misses the true conditional mean, and the
published floor study uses a different success criterion. Calibration
under the documented nuisance conditions and the cause of the shortfall
remain open. The earlier [identification bypass](R-continuation.md) has a separate witness and
disposition.

## Evidence and population

Library [e42b72ba6b8aea7dde178f4c02ab8eb85654a62e][pin]. The
[declaration](R-long-sampling.md), [excluded pilot](R-long-sampling-results.md),
[original assignment](briefs/R-long-sampling-x165.md),
[first reader](briefs/R-long-read165.md) and
[confirmation](briefs/R-long-confirm165.md) fix the design and commands.
The [first summary][main] and [fresh summary][fresh] supply all readings
below. Both readers completed with status zero. The reader holds are
addressed separately below.

| Stage | Worker revision | Verified deposit | Ledger |
| --- | --- | --- | --- |
| First, including history | `89e12e53d3abb79a8ae1d79d8271e8552b6fa438` | `ed043ba98f4079fa1f14bca3a21772c5c33ab1c6` | 204 chunks, 10,200 attempts, 12 commands |
| Fresh 4R | `1f4ad3f3cf4fc13549efded593f5366716e54e74` | `fd9fa9880b01805036c81e62356667c9dbd94f51` | 320 chunks, 16,000 attempts, 9 commands |

The [main](runs/wave-rmain-x165-a.txt) and [fresh](runs/wave-rmain-x165-confirm-a.txt)
environments used Linux x86_64, Python 3.13.18 and single-thread native
pools. The [first](probes/R/long_sampling_read165.py) and
[fresh](probes/R/long_confirm165_read.py) readers checked expected IDs,
publication and verification hashes, worker stamps, truth and inventory
before computing performance. No pilot, historical, replaced or pooled
draws enter the coverage tests.

For zero-based i, historical data and split seeds were 500+i and i.
The first data seeds in tail, milder, dense and fresh 4R were 30700000,
30800000, 30900000 and 35700000. Each stream increments by i and adds
1,000,000 to the data seed for the split.

The [original r04b probe](../library-audit-2026-12-06/evidence/X165/probes/r04b_snmm_weak_warned.py)
and [audit probe](probes/R/long_sampling.py#L153-L205) use 2,000 people,
one five-fold split, complete data, a Gaussian outcome and binary treatments.
The call is `StructuralNestedMean({"a": 1, "n": 0}, reference="n",
blip_features={1: [], 2: ["A1"]}, outcome_learner=GLM(),
treatment_learner=GLM(family="binomial"), n_folds=5, random_state=fit_seed)`.
W is baseline and L2 precedes A2. Write s for the logistic inverse.
Independent standard normals W, U and V and independent treatment
innovations give A1 with probability s(W), L2 = W + A1 + U, A2 with
probability s(.5 L2 + c A1), and Y = W + L2 + A1 + (.5 + .7 A1) A2 + V.
Substitution gives Y(a,b) = 2W + U + V + 2a + .5b + .7ab.
The four fixed-noise contrasts, independently checked, are

| Short name | Endpoint | Truth |
| --- | --- | ---: |
| A1 | `blip[A1:1:intercept]` with future treatment at reference | 2 |
| A2×A1 | `blip[A2:1:A1]` | .7 |
| A2 | `blip[A2:1:intercept]` | .5 |
| a−n | `ate_regimen[a vs n]` | 3.2 |

For c=6.4, K counts A1=1, A2=0. In this saturated binary design each
positive cell pair u,v supplies uv/(u+v) rows of information, strictly
less than its smaller count. A [missing level][missing] refuses first.
The [floor of five][floor] therefore implies K≥6 for this joint fit.
The readers independently checked both A1 strata and the first-node
marginal, with no accepted counterexample. The excluded pilot refused
all eight K=5 attempts and issued on all eight K=6 attempts.

Under the original law K is binomial with n=2,000 and p=.000514150583,
checked by independent integration. P(K≥6)=.000682492276. Tail and fresh
4R draw K from this truncated binomial, select the requisite hits and
misses from independent histories, shuffle and draw independent V.
There is no conditioning on fit success in the sampler. For issuance I,
I implies K≥6, so P(cover given I,K≥6) equals P(cover given I) against
the original targets. Multiply P(I given K≥6) by the tail mass to obtain
P(I). This argument uses the original coding and joint fit.

Before selecting returns, both samples had zero K below six. Against
P(K=6 given K≥6)=.8563893691 the exact two-sided checks gave 3,432/4,000
(p=.78678) and 13,628/16,000 (p=.09527). Both passed at .001 and the
stuck-at-six control rejected in each (p=6.81×10⁻²⁷⁰ and numerical zero).
This checks one sensitive frequency, with the sampler construction
providing the distributional argument.

## Attempts, refusals and warnings

Each count of returns also counts issued, supported intervals **per
endpoint**. No crashes, withheld returns or experimental labels occurred.
The last column gives issuance in the indicated sampling stream, with
Monte Carlo SE in parentheses and central exact 95% limits in brackets.

| Stream | c | Attempts | Missing level | Floor | Split | Returned | Issuance (MCSE) [95%] |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Original seeds | 6.4 | 200 | 73 | 127 | 0 | 0 | 0 (0) [0, .018275] |
| Tail given K≥6 | 6.4 | 4,000 | 0 | 0 | 2 | 3,998 | .99950 (.0003535) [.998195, .999939] |
| Milder, ordinary | 4 | 4,000 | 0 | 136 | 0 | 3,864 | .96600 (.0028655) [.959908, .971399] |
| Dense, ordinary | 0 | 2,000 | 0 | 0 | 0 | 2,000 | 1 (0) [.998157, 1] |
| Fresh 4R given K≥6 | 6.4 | 16,000 | 0 | 0 | 3 | 15,997 | .9998125 (.0001082) [.999452, .999961] |

The ordinary c=6.4 return, issuance and supported issuance estimates from
tail sampling are .0006821510 (MCSE 2.4124×10⁻⁷, 95% [.0006812604,
.0006824509]) at first look and .0006823643 (7.3875×10⁻⁸, [.0006821184,
.0006824659]) on fresh draws. Coverage remains conditional on issuance.
The [earlier finding](../library-audit-2026-12-06/findings/X165-F10.md)
reported 47 fits and 12 warned fits before the floor. Its .68 coverage
estimate rests on those 47 fits. The current 200 historical attempts
supply flow only, with zero available intervals and a gap of 500.

**Review of the holds.** The readers retained “unclassified refusal”
for both tail streams. The [first inventory][main] line 4 and
[fresh inventory][fresh] line 3 identify every such refusal as a
`DataError` from the [training-fold identification check][split].
All A1=1,A2=0 observations fell in the indicated held-out fold, leaving
its training rows without level zero where the feature is nonzero.

| Stage | Data seeds | Held-out fold |
| --- | --- | ---: |
| First | 30700406, 30701372 | 4 |
| Fresh | 35702990, 35711726 | 2 |
| Fresh | 35709027 | 1 |

These match the [documented pre-learner refusal][refusals]. The first
two had six identifying observations apiece, as checked in the
[confirmation brief](briefs/R-long-confirm165.md). This resolves the
classification question for this interpretation. The original flags
remain in the records. All five refusals stay in flow, sampler checks
and whole-attempt resampling. None counts as a coverage miss.

**What an analyst sees.** Every return was `supported` under
`G42.two_nodes` with `influence_curve` status and `skew_t` limits.
The [probe](probes/R/long_sampling.py#L114-L149) checked public CI and SE
equality with the diagnostic pair and recorded warnings with the filter
set to “always”. No warning event appeared, including on refusals.
The no-warning, no-PositivityWarning, returned plug-in, issued and
supported-issued sets coincide. Every warned, experimental-issued and
withheld diagnostic subset has m=0, 500 short of a coverage reading.

The [warning code][warn] tests a finite residual identification ratio
against [the default .01 margin][margin]. It does not test whether a cell
barely cleared five. The [technical reference][warn-doc] describes this
learner dependence. No identification ratios were saved, so the silence does not
quantify overlap. The observed support reason includes
[“The interval assumes learner fits that converge fast enough”][reason]
and directs the analyst to `result.assess()`. This study captured fit
warnings and support reasons. It did not run that post-fit assessment.

## Declared coverage screens

The [family rule](R-long-sampling.md#readout-alarms-and-power) reserves
88 comparisons across X164 and X165, including the eight tail and milder
first-look endpoints here. No unused error budget was reallocated. For
m≥500 supported issued intervals, h is the largest count with lower
Binomial(m,.95) tail ≤.0002. Signal at hits≤h. Near means
400(hits−h)²≤19m on either side. The union bound for up to two looks
is .0352 under independent attempts with the stated coverage null.
The endpoints share attempts, so their signals are dependent. The 95%
Clopper–Pearson intervals below are marginal descriptions. The exact h
rule controls the decision. Every estimable mask exceeds the 1,600 size
minimum for reassurance. Passing a screen cannot establish equivalence.

| Stream | Endpoint | Hits/m | Coverage (MCSE) [95%] | h | Signal |
| --- | --- | ---: | --- | ---: | --- |
| Tail | A1 | 3748/3998 | 0.93747 (0.00383) [0.92951, 0.94478] | 3747 | no, near |
| Tail | A2×A1 | 3743/3998 | 0.93622 (0.00386) [0.92819, 0.94360] | 3747 | yes, near |
| Tail | A2 | 3803/3998 | 0.95123 (0.00341) [0.94409, 0.95770] | 3747 | no |
| Tail | a−n | 3792/3998 | 0.94847 (0.00350) [0.94116, 0.95512] | 3747 | no |
| Milder | A1 | 3669/3864 | 0.94953 (0.00352) [0.94216, 0.95622] | 3620 | no |
| Milder | A2×A1 | 3653/3864 | 0.94539 (0.00366) [0.93776, 0.95235] | 3620 | no |
| Milder | A2 | 3673/3864 | 0.95057 (0.00349) [0.94326, 0.95719] | 3620 | no |
| Milder | a−n | 3655/3864 | 0.94591 (0.00364) [0.93831, 0.95283] | 3620 | no |
| Dense | A1 | 1895/2000 | 0.94750 (0.00499) [0.93680, 0.95686] | — | descriptive |
| Dense | A2×A1 | 1895/2000 | 0.94750 (0.00499) [0.93680, 0.95686] | — | descriptive |
| Dense | A2 | 1907/2000 | 0.95350 (0.00471) [0.94333, 0.96231] | — | descriptive |
| Dense | a−n | 1889/2000 | 0.94450 (0.00512) [0.93355, 0.95413] | — | descriptive |
| Fresh 4R | A1 | 14970/15997 | 0.93580 (0.00194) [0.93189, 0.93955] | 15097 | yes |
| Fresh 4R | A2×A1 | 14997/15997 | 0.93749 (0.00191) [0.93363, 0.94119] | 15097 | yes |

The first A1 count was one above h and the modifier four below.
Both required the **fresh test itself** to signal. Both did, with no
further look. A2 and a−n in the fresh sample contribute flow only.
No milder endpoint triggered confirmation. The dense control is
descriptive. The [main records][main] lines 21–24, 34–37, 47–51 and
[fresh records][fresh] lines 13–15 preserve the numerical decisions
and separate review flags. No stages or targets were combined.

## Calibration and paired controls

Bias is the mean signed error, with MCSE SD/√m. The ratio is mean SE
divided by sample SD. Signed standardized bias uses the same SD. For
these last two ratios and RMSE the entries give estimate (bootstrap SD)
[99% percentile limits]. The readers took 10,000 whole-attempt
resamples per stream, reapplying masks with shared indices across
targets and mutations. Seeds were 32700000, 32800000, 32900000 and
37700000 in table order by stream. No undefined bootstrap reading
affected a reported comparison.

| Stream and endpoint | Bias (MCSE) | SD | Mean SE | SE ratio | Standardized bias | RMSE |
| --- | --- | ---: | ---: | --- | --- | --- |
| Tail A1 | -0.00010 (0.00639) | 0.40433 | 0.35976 | 0.88977 (0.01088) [0.86242, 0.91913] | -0.00024 (0.01572) [-0.03996, 0.03967] | 0.40428 (0.00452) [0.39227, 0.41599] |
| Tail A2×A1 | -0.00139 (0.00640) | 0.40457 | 0.36118 | 0.89273 (0.01100) [0.86503, 0.92275] | -0.00343 (0.01571) [-0.04390, 0.03687] | 0.40453 (0.00456) [0.39250, 0.41649] |
| Tail A2 | -0.00270 (0.00106) | 0.06683 | 0.06673 | 0.99856 (0.01085) [0.97145, 1.02790] | -0.04041 (0.01588) [-0.08118, 0.00045] | 0.06688 (0.00073) [0.06499, 0.06877] |
| Tail a−n | -0.00419 (0.00121) | 0.07640 | 0.07724 | 1.01102 (0.01153) [0.98211, 1.04209] | -0.05480 (0.01609) [-0.09675, -0.01307] | 0.07651 (0.00087) [0.07425, 0.07877] |
| Milder A1 | 0.00895 (0.00505) | 0.31396 | 0.29331 | 0.93423 (0.01159) [0.90464, 0.96507] | 0.02850 (0.01638) [-0.01273, 0.06932] | 0.31405 (0.00378) [0.30447, 0.32415] |
| Milder A2×A1 | -0.00955 (0.00509) | 0.31644 | 0.29503 | 0.93234 (0.01143) [0.90265, 0.96205] | -0.03018 (0.01634) [-0.07028, 0.01153] | 0.31655 (0.00376) [0.30707, 0.32641] |
| Milder A2 | -0.00041 (0.00108) | 0.06689 | 0.06666 | 0.99668 (0.01165) [0.96719, 1.02750] | -0.00610 (0.01610) [-0.04640, 0.03508] | 0.06688 (0.00078) [0.06488, 0.06893] |
| Milder a−n | -0.00101 (0.00127) | 0.07906 | 0.07730 | 0.97772 (0.01121) [0.94952, 1.00739] | -0.01278 (0.01617) [-0.05344, 0.02828] | 0.07906 (0.00091) [0.07674, 0.08144] |
| Dense A1 | 0.00275 (0.00200) | 0.08956 | 0.08829 | 0.98584 (0.01629) [0.94602, 1.02962] | 0.03067 (0.02241) [-0.02483, 0.08867] | 0.08958 (0.00147) [0.08578, 0.09337] |
| Dense A2×A1 | -0.00335 (0.00218) | 0.09761 | 0.09662 | 0.98994 (0.01571) [0.95168, 1.03169] | -0.03428 (0.02231) [-0.09293, 0.02316] | 0.09764 (0.00155) [0.09369, 0.10162] |
| Dense A2 | 0.00123 (0.00151) | 0.06768 | 0.06681 | 0.98717 (0.01520) [0.94974, 1.02729] | 0.01824 (0.02250) [-0.03896, 0.07572] | 0.06767 (0.00104) [0.06505, 0.07035] |
| Dense a−n | 0.00064 (0.00186) | 0.08318 | 0.08181 | 0.98356 (0.01565) [0.94623, 1.02484] | 0.00765 (0.02240) [-0.04947, 0.06617] | 0.08316 (0.00132) [0.07983, 0.08647] |
| Fresh 4R A1 | -0.00653 (0.00323) | 0.40874 | 0.36068 | 0.88243 (0.00529) [0.86896, 0.89585] | -0.01597 (0.00794) [-0.03679, 0.00435] | 0.40878 (0.00226) [0.40307, 0.41477] |
| Fresh 4R A2×A1 | 0.00295 (0.00325) | 0.41051 | 0.36209 | 0.88205 (0.00532) [0.86867, 0.89568] | 0.00719 (0.00794) [-0.01271, 0.02802] | 0.41050 (0.00228) [0.40472, 0.41645] |

The fresh estimates have small signed biases relative to their spread
and mean SEs about .88 times the observed SD. The interval uses a skew-t
adjustment, so the raw SE ratio alone cannot decide coverage. The first
tail regimen contrast has a small negative standardized bias with a
99% interval excluding zero. Its coverage did not signal. The milder
blip ratios are around .93 and the dense ones around .99. Changing c
also changes selection and the regression functions. These independent
streams do not identify a paired effect of overlap.

**All paired controls passed.** Halving both interval distances about
the estimate gave hits≤h on each mask, including the descriptive controls.
Halving every SE put the upper 99% SE-ratio limit below .93. Adding half
the original subset SD to each estimate moved absolute standardized bias
above .1 with its 99% interval outside [−.1,.1], and increased RMSE.
Changes are mutated minus original. Coverage-change MCSE uses the sample
SD of paired indicator differences divided by √m. The final two columns
use the same bootstrap notation as above. Full mutation rates, exact
limits and paired changes in both ratios are in [main][main] and
[fresh][fresh] performance records.

| Stream and endpoint | Shortened hits / h | Coverage change (MCSE) | Half-SE ratio upper | Shifted standardized bias | RMSE change |
| --- | ---: | --- | ---: | --- | --- |
| Tail A1 | 2840 / 3747 | -0.22711 (0.00663) | 0.45957 | 0.49976 (0.01675) [0.45689, 0.54351] | 0.04769 (0.00289) [0.04027, 0.05504] |
| Tail A2×A1 | 2828 / 3747 | -0.22886 (0.00664) | 0.46137 | 0.49657 (0.01663) [0.45479, 0.53980] | 0.04714 (0.00288) [0.03982, 0.05432] |
| Tail A2 | 2683 / 3747 | -0.28014 (0.00710) | 0.51395 | 0.45959 (0.01678) [0.41622, 0.50319] | 0.00667 (0.00049) [0.00539, 0.00791] |
| Tail a−n | 2721 / 3747 | -0.26788 (0.00700) | 0.52104 | 0.44520 (0.01671) [0.40197, 0.48918] | 0.00712 (0.00057) [0.00563, 0.00857] |
| Milder A1 | 2731 / 3620 | -0.24275 (0.00690) | 0.48253 | 0.52850 (0.01761) [0.48437, 0.57283] | 0.04103 (0.00230) [0.03518, 0.04667] |
| Milder A2×A1 | 2712 / 3620 | -0.24353 (0.00691) | 0.48103 | 0.46982 (0.01719) [0.42594, 0.51517] | 0.03304 (0.00237) [0.02706, 0.03913] |
| Milder A2 | 2607 / 3620 | -0.27588 (0.00719) | 0.51375 | 0.49390 (0.01710) [0.45085, 0.53747] | 0.00771 (0.00049) [0.00648, 0.00894] |
| Milder a−n | 2592 / 3620 | -0.27510 (0.00718) | 0.50370 | 0.48722 (0.01727) [0.44296, 0.53134] | 0.00888 (0.00059) [0.00738, 0.01037] |
| Dense A1 | 1362 / 1863 | -0.26650 (0.00989) | 0.51481 | 0.53067 (0.02415) [0.47186, 0.59431] | 0.01179 (0.00090) [0.00955, 0.01413] |
| Dense A2×A1 | 1342 / 1863 | -0.27650 (0.01000) | 0.51585 | 0.46572 (0.02362) [0.40600, 0.52558] | 0.01001 (0.00101) [0.00731, 0.01255] |
| Dense A2 | 1316 / 1863 | -0.29550 (0.01020) | 0.51364 | 0.51824 (0.02358) [0.45944, 0.58018] | 0.00854 (0.00068) [0.00678, 0.01027] |
| Dense a−n | 1333 / 1863 | -0.27800 (0.01002) | 0.51242 | 0.50765 (0.02383) [0.44820, 0.57171] | 0.01010 (0.00084) [0.00793, 0.01229] |
| Fresh 4R A1 | 11321 / 15097 | -0.22811 (0.00332) | 0.44792 | 0.48403 (0.00843) [0.46187, 0.50573] | 0.04531 (0.00149) [0.04136, 0.04907] |
| Fresh 4R A2×A1 | 11326 / 15097 | -0.22948 (0.00332) | 0.44784 | 0.50719 (0.00835) [0.48617, 0.52870] | 0.04977 (0.00146) [0.04609, 0.05354] |

## What the evidence can support

**Why the earlier grid can pass.** The [support implementation][row]
cites S2, H, P and M for this key, including five-fold cells.
The [reported study][study] used finite laws. The [separate decision
studies][few-doc] tested floor and fold rules. Their [six-law design][design]
and [five-fold extension][few] used n=500 and 2,000, one weak-cell
target per law, tuned information bands [5,10), [6,12), [8,16) and
[10,20), with lower-half admission and credit across bands. The
[coverage rule][band] uses an exact 99% interval inside [.92,.98]
and a failure bound, without a separate raw SE-ratio gate.
The current question is rejection of .95 from below, conditional on
issuance under one fixed law. The fresh point estimates lie inside that
earlier tolerance. This audit does not rescore the old study.

| Prior five-fold GLM, n=2,000, [5,10) | Tuned c | Rare level and target | Prior hits/kept | Exact 99% | Prior status |
| --- | ---: | --- | ---: | --- | --- |
| [r04][r04cell] | −5.8 | A2=1 under A1=1, modifier | 6756/7200 | [.93067,.94541] | pass |
| [complement][compcell] | +5.4 | A2=0 under A1=0, second intercept | 6762/7200 | [.93155,.94620] | pass |

The prior [r04 grid][grid] runs from −9 to 0 and the [complement
law][draw] applies the shift to 1−A1. The [targets][targets] and
[tuning values][tuning] show why neither row tests c=+6.4 applied to
A1 with A2=0 rare at A1=1. Each prior row combines draws at its tuned
c with credits from other bands, 1,026 for r04 and 1,293 for complement.
The fresh sample concentrates at K=6 and
tests both the first blip and the modifier. The earlier decision-study
results already show similar shortfalls from .95. Calling those passes
evidence of exact nominal coverage would overstate the published tests.

**The nuisance specification matters independently.** The blip model
is exact and the two own-treatment logits W and .5L2+cA1 are in the
fitted classes. But the [nuisance code][nuis] regresses observed Y on
each history. At time two its true mean under the ordinary law is

```text
E[Y given W,A1,L2] = W + L2 + A1 + (.5 + .7 A1) s(.5 L2 + c A1).
```

Even at fixed A1 this is nonlinear in L2. The supplied [default GLM][glm]
fits a main-effects linear Gaussian regression for this continuous target.
At time one the mean also involves the integrated future treatment
probabilities. Separate regressions predict A2 and A1×A2 given W.
Correct own logits do not validate every nuisance. The
[estimating-equation discussion][point] distinguishes consistency of
the point from the [rate and positivity conditions for inference][rates].
The [support limits][limits] expressly assign learner adequacy to the
analyst. Here the Gaussian model cannot converge to the true second
outcome mean in the documented sense. Neither small observed bias nor the conditional sampler
proves the requisite product rate. Conversely, showing misspecification
does not show that it caused either shortfall.

**Impact and severity.** An analyst reading only the label and the absence
of a positivity warning could attach nominal precision to a first-stage
effect or an effect modifier estimated with very few contrary decisions.
Even though ordinary issuance is rare here, the relevant risk to that
analyst is conditional on receiving the interval. There is no basis here
for extrapolation to all supported keys, other learners, repeated splits,
bands, the prevalence of this law in practice or a general point-estimate
failure. The [audit standard](../external-follow-up-audit.md) treats
unwarned supported undercoverage as critical and asks for learners that
converge on the law. The decision concerns the missing point-of-use
qualification in the historical regression. This example cannot satisfy
the separate convergent-learner stress requirement. The [separate correctly specified GLM
design](R-sn-correct.md) addresses that objection on another law.
It supplies no additional look at r04b.

**Suggested mitigation.** Surface the weakest cell information and
the limited calibration evidence near the floor beside the affected
intervals. Check the rare level in both directions and both coefficients
with correctly specified nuisances before changing a cutoff.

## Regression and scorecard handoff

| Earlier ID | Still reproduces? | Close variant fails? | EFA ID |
| --- | --- | --- | --- |
| X165-F10 | The exact 200 now refuse. Two supported conditional coverage signals remain on the original law with new draws. | c=4 had no primary signal. The shifted-feature refusal bypass is separate. | EFA-048 for coverage. EFA-016 for recoding. |

| Family or tool | High-stakes ready? | Validity | Seams | Scale envelope reached? | Decisive evidence |
| --- | --- | --- | --- | --- | --- |
| StructuralNestedMean, five-fold r04b near the floor | No for relying on nominal precision here | Two supported coverage signals, nuisance conditions unresolved | Rate caveat present, no fit warning specific to weak identification | No, n=2,000 only | EFA-048, mechanism unresolved |

[pin]: https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
[main]: runs/R-long-x165/read165.jsonl
[fresh]: runs/R-long-confirm165/read165.jsonl
[missing]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/structural.py#L2846-L2865
[floor]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/structural.py#L3075-L3110
[split]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/structural.py#L3363-L3392
[refusals]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/structural-dynamic-effects.md#L499-L500
[warn]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/structural.py#L3444-L3486
[margin]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/structural.py#L1479
[warn-doc]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/structural-dynamic-effects.md#L510-L512
[reason]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support.py#L1550-L1555
[row]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L6906-L6914
[study]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/structural-nested-mean.md#L16-L27
[few-doc]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/structural-dynamic-effects.md#L302-L325
[design]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/snmm_cell_floor.py#L24-L48
[few]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/snmm_few_folds.py#L13-L22
[band]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/snmm_few_folds.py#L100-L107
[r04cell]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/snmm_few_folds/primary/cells_final.csv#L723
[compcell]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/snmm_few_folds/primary/cells_final.csv#L419
[grid]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/snmm_cell_floor.py#L477-L484
[draw]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/snmm_cell_floor.py#L499-L510
[targets]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/snmm_cell_floor.py#L554-L564
[tuning]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/snmm_cell_floor/tune/tuning.csv#L40-L71
[nuis]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/structural.py#L517-L610
[glm]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/glm.py#L18-L130
[point]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/structural-dynamic-effects.md#L167-L177
[rates]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/structural-dynamic-effects.md#L221-L226
[limits]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/structural-dynamic-effects.md#L338-L371

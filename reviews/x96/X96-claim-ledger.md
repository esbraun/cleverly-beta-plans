# X96 claim ledger

One fate per claim of each removed or rewritten cell (cell ids as in the notebooks at main 85039c81).
Fates: kept, simplified, moved, linked (the claim stands on the linked page), dropped (with reason).

## cross-fitting

| cell | claim | fate |
| --- | --- | --- |
| protocol-heading | the protocol records decisions; results store its fingerprint | linked: point-treatment-tmle protocol step |
| identify-heading | `study.identify(...)` states the question, lists the conditions, shows the methods | linked: point-treatment-tmle |
| protocol-reading | death before day 30 counts as worst score | linked: point-treatment-tmle protocol-reading |
| identify-reading | four conditions, with definitions; only overlap checkable | simplified (names kept, definitions linked) |
| sensitivity-heading | definitions of cf_y, cf_d, robustness value | simplified, definitions linked to point-treatment |
| sensitivity-reading | RV 0.419 (0.398) floor | kept |
| sensitivity-reading | benchmarks: discharge_risk capped at 1, 0.0449 weight side, max shift 0.0621, tipping 0.208 about twice prior_utilization 0.1058 | dropped: same law and method as point-treatment, whose benchmarked bound (another draw) is linked |
| sensitivity-reading Details | gain 1.4480 clips cf_y; benchmark gain proxies (Chernozhukov et al.) | linked: point-treatment Details holds the same statements |
| sensitivity-reading Details | fitted nu^2 4.5363 vs law 4.83, DR nu^2 reads low, mean 4.50, RV 0.409 at the law's nu^2 | kept |
| interpret | confounder needs about twice the weight-side strength | replaced by the RV floor 0.419 |
| repeated-bounds-reading | median-of-splits bound; no study licenses its limits | simplified into repeated-folds-reading; numeric 0.413 dropped (agreement to first decimal is not a lesson) |
| bounded-reading | simulated_outcome 10 refits L1 mean 0.1379 vs 0.1382 | dropped: L1 reading repeats point-treatment's |
| bounded-reading | heterogeneous simulated effect, fixed patients, so no SE ratio or coverage | moved: refutation Details |
| bounded-reading | placebo skipped because point-treatment runs it; no negative-control outcome in these data | moved: refutation-reading |
| bounded Details | 400 refits pass, bias -0.03615 in (-0.1341, 0.06185) | moved: refutation Details |
| evalue-reading | E-value 3.09 / 2.94, continuous conversion 1.844 | dropped: point-treatment shows the continuous E-value on the same law |
| surface-heading | declaring the team column does not remove confounding by team practice | moved: one sentence in team-clusters-heading |
| surface-reading | team-level latent moves estimate at most 0.02645 < 1 team SE; induced association <= 0.0142; grid says little about confounding | dropped: the reading itself says the grid says little; RV is the page's answer |

## collaborative-tmle

| cell | claim | fate |
| --- | --- | --- |
| evalue-intro | E-value definition | dropped with the E-value; point-treatment defines it |
| evalue-reading | standard TMLE RR 1.397, E-value 2.14 (1.74); collaborative close | dropped: point-treatment and population-impact show the E-value; the bound and surface remain the page's sensitivity |
| evalue-reading | collaborative fit's E-value limit carries no calibration | dropped with the E-value |
| stress (kept) | diagonal flips barely move either estimate | kept |

## survey-nonresponse

| cell | claim | fate |
| --- | --- | --- |
| skipped-checks | no pre-treatment control; refute refuses a control that is an adjustment column; simulated confounding refused unless observation_reads=, F12 | simplified into refutation-reading (all kept except the adjustment-column refusal detail, dropped: no control exists in the data anyway) |

## population-impact

| cell | claim | fate |
| --- | --- | --- |
| generated-outcomes-reading | dummy 0.0081 vs 0, others near 0.2040 at L1; dummy interval just excludes 0 | dropped: survey-nonresponse runs the same three tests on a missing-outcome fit, with the 400-refit probe; linked from refutation-reading |
| skipped-checks | no pre-treatment control; simulated confounding refused (F12) | simplified into refutation-reading |

## msm-projections

| cell | claim | fate |
| --- | --- | --- |
| surface-reading | outcome-only push moves slope -1.44 SE via chance correlation 0.0372; swaps up to -0.1696 (-19.74 SE); slope stays positive (min 0.0991) | dropped: the reading defers to the bound; swaps are mislabeling, shown on point-treatment and plots |

## interventions

| cell | claim | fate |
| --- | --- | --- |
| generated-reading | 10-refit means near truth, descriptive | dropped: point-treatment shows the L1 reading |
| generated-reading | 400 refits: raise and null screen pass; screen and nudge miss the bias band; fractional-logit follow-up | moved: refute-regimes-reading Details |
| generated-heading | nudge needs plasmode because its truth depends on the true offer chances; raise has no plasmode (continuous intensity) | moved: same Details; callback refusal assertions kept |
| generated-reading | untested causes (doubled-odds weights, clipping); first simulation found no clear screen bias | dropped: secondary to the moved finding |

## treatment-rules

| cell | claim | fate |
| --- | --- | --- |
| refute-reading tail | generated outcomes on the random offer's gain | dropped; linked to point-treatment |
| refute-reading tail | no simulated truth for a learned rule yet | kept |
| refute-generated-reading | 0.0271 vs 0.0261, bias within about 0.6 SD at 20 refits | dropped: L1 reading repeats point-treatment's |

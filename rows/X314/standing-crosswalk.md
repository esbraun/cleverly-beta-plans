# X314 standing warning impact crosswalk

Provisional source map at cleverly-tmle `613d6582743`, pending outside clearance.
The [hold](row.md) remains. No launch, new evidence or decision that a historical
verdict stands. This covers only [Standing impact audit](boundary-design.md) for
the eleven entries in [the original audit](evidence-audit.md). The broader
[solver audit](solver-scope.md), ordinary-use draws and registered studies have
separate populations and budgets. Recheck the map at the eventual implementation pin.

## Registry to fit keys

Paths below start at `tests/studies/` unless specified. Registry numbers are lines
in `evidence/registry.py`. Expand each combination of size, regime and variant.
B, M, S, L and D denote the laws below. P and F mean pooled and foldwise
**reduced** regressions. C, O, T and W mean `both_correct`, `outcome_correct`,
`treatment_correct` and `both_wrong`. Each key belongs to the named slug and every
additional use listed here. Count each key once in its first row.

| Slug and registry line | Keys and downstream use | New keys |
|---|---|---:|
| canonical-drtmle 984 | BP C/O/T/W at 1500 and 3000, C at 500 and 4500, O/T/W at 6000. Primary C/O/T at 3000 reads both means and ATE. Properties read ATE for robustness (all at 1500), root-n/efficiency (C at 500/1500/4500), calibration (C at 3000) and contraction (O/T/W at 1500/3000/6000). | 13 |
| drtmle-foldwise 1139 | BF C/O/T primary at 3000, same three targets. ATE properties at 3000 are BF W and five separate BF variants, T Benkeser, T bivariate, O bivariate, T five folds and T spline. Fold locality pairs BF T and BP T at 1000. Include MF property T at 2000 and SF O at 2000, with respective property targets below. | 13 |
| drtmle-foldwise-n1500 1140 | BF C primary at 1500, both means and ATE. BF O/T ATE at 1500 paired to corresponding BP O/T for pooled minus foldwise displacement. | 3 |
| canonical-multi-arm-drtmle 985 | MP primary C at 2000. MP properties C/O/W at 1000 and T at 2000 for robustness, C at 500/2000/8000 for rate, oracle Q with correct g at 2000 for calibration, O/T/W at 2000/4000/8000 for contraction (T at 2000 already counted). At 500 pair the C unstratified rate fit with a treatment-stratified C diagnostic. | 18 |
| multi-arm-drtmle-foldwise 1141 | MF primary C at 2000 and MF property O at **1000**. | 2 |
| canonical-stratified-drtmle 964 | SP C/O/T/W at 2000. C supplies primary and calibration, all four supply robustness. | 4 |
| stratified-drtmle-foldwise 1142 | SF C primary at 2000 and SF T/W contraction at 2000/4000/8000. | 7 |
| drtmle-one-wrong 1138 | L at 4000 for `q_wrong_g_glm` and `q_wrong_g_glm_cf`. L at 1000/4000/16000 for each of `q_wrong_g_slow` and `q_slow_g_wrong`. | 8 |
| small-sample-wald 1058 | Reuse SP C and SF C at 2000 and both L settings specified below at 4000. | 0 |
| default-simultaneous-bands 1177 | BP C at 3000 and MP primary C at 2000 with simultaneous inference enabled, separate from the primary fits above. | 2 |
| refuter-calibration-point 1170 | D2 at 2000, one original and two sets of 20 refits per trial. | 1 |

This gives **71 specifications** (27 B, 21 M, 12 S, 8 L, 2 bands and 1 D2).
At 400 new draws per specification that is 28,400 specification observations,
including 400 original D2 trials. Add 8,000 ordinary and 8,000 stale placebo refits
for **44,400 planned fit calls** before failures. Paired keys share data, so
28,400 is not a count of independent datasets. D2 uses both readings on every
new trial to give each 400, extending the historical nested 50 power / 200 size
design for development only. No historical threshold is reapplied to 400.

## Fit definitions and reverse lookup

All keys use complete binary outcomes, estimated treatment, both guards, univariate
reduction, drtmle order, no simultaneous band, tolerance 1e-10 and unstratified
outer folds unless varied above or below. B/M/S use cross-fitting, state 0,
outer and inner caps 100 each, linear least squares for reduced Q and mechanism
residual. L/D inherit caps 50 and 20. See `src/cleverly/estimators/`
`drtmle.py:204–205,239,786–816`, `targeting.py:193`, `tmle.py:2102–2107,2136–2137`.

### B — binary paper law

Use `canonical_drtmle.py:45–60,165–178,192–237,309–404,425–443`.
W1 uniform on [-2,2], W2 Bernoulli(.5), treatment logit x = −W1 + 2 W1 W2,
outcome logit x + .2 A. Correct GLMs retain W1 W2 interaction, wrong GLMs
omit it. Initial and reduced treatment logistic fits use ColumnLogistic
(unpenalized Newton-Cholesky, 5000 iterations, tolerance 1e-10). Supply ten
folds from sample seed + 1, bounds (.01,.99), request ey0, ey1 and ate even
where only ATE is read. Preserve finite-score and bound audits.
See `drtmle_properties.py:22–26,57,156–216,260–275` and
`evidence/property_verdicts.py:96` for the property union.

F uses `drtmle_foldwise.py:71–76,113,145–169,190–212,238–285,394–419`.
Each variant changes only its named option. Five folds changes the supplied
vector too. Spline changes reduced Q alone to cubic splines with five knots
then least squares. The pooled locality control uses the same pooled settings
as BP. Group definitions and reads are in
`drtmle_foldwise_properties.py:166–173,645–731,743–802`.
For n1500 see `drtmle_foldwise_n1500.py:95–102,273–304,343–381,415–445`.
Use new paired observations for displacement, never join them to archived rows.

### M — multi-arm binary law

Use `multi_arm_common.py:29–106` law(effect=.6), labelled arms high, low,
medium, high reference, bounds (.025,.975), five folds. Primary fits supply
the vector from seed + 1 and use logistic models with C=1e6, lbfgs and 5000
iterations for Q, g and reduced g. Read three means plus both contrasts vs
high for each of ATE, RR and OR, retaining log ratio inference.
See `canonical_multi_arm_drtmle.py:36–45,144–152,230–322` and
`multi_arm_drtmle_foldwise.py:86–95,231–257,310–351`.

Properties instead use Sampler(), estimator-generated folds and estimands
`"ate"`, reading `ate[medium vs high]`. Correct logistic learners and reduced
g have 2000 iterations, C=1e6. Wrong learners drop W1 only with 5000 iterations.
Calibration uses OracleMultiOutcome. Keep the diagnostic split override even
though the declared policy says none. Its unstratified arm and ordinary C at
500 both return no strata and otherwise have identical settings. Reuse only
on the same sample and realized folds. The other arm balances treatment.
See `multi_arm_properties.py:39–74,133–143,154–224,362–364,408–455`,
`multi_arm_drtmle_properties.py:40–54,79,102–180,219–254`,
`evidence/property_verdicts.py:2208,2275–2286` and
`src/cleverly/estimators/tmle.py:9869–9899`. Preserve CoverageStudy's
Y/A fit with inferred covariates (`evidence/properties.py:255–256,286–303`).
MF T comes from the binary foldwise record's multi-arm property, MF O
from the dedicated foldwise record.

### S — stratified paper law

Use `stratified_alternating_law.py:492–521,538–547`. Add V=0/1/2 with masses
.5/.3/.2 to B, logits x+.4−.4V and x−.3+.4V+(.2+.3V)A. Keep V and A×V
in Q, V in g, omit W1×W2 only in wrong learners. Use B's logistic settings,
fold protocol and bounds, fit with V as stratum, request ey and ate.
SP primary reads both means and ATE in each stratum, SF primary adds
marginal ATE. Keep ey[1][V=2] with its finite-sample qualification.
Properties read marginal and all three stratum ATEs, including SF O via
the binary foldwise record. SF ladder decisions read marginal and V=1 only.
Retain derived calibration controls without new fits.
See `canonical_stratified_drtmle.py:49–77,198,243–337`,
`stratified_drtmle_properties.py:76–99,125–180`,
`stratified_drtmle_foldwise.py:107–131,193–200,374–423` and
`stratified_drtmle_foldwise_ladder.py:450–467`.

### L and Wald consumers

Use `drtmle_one_wrong.py:65–81,87–120,363–365,398–474,566–584`.
Independent standard normals, logits .6W1+.3W2 and −.2+.5A−W1+2W2.
Wrong Q keeps A,W1. GLM g uses both covariates, slow g adds n^(−1/3) W2,
wrong g keeps W2. Slow Q uses both and adds 3 n^(−1/3)(2W1+W2)/√5.
Use the study's OffsetLogistic and cubic reduced least squares / logistic
learners, bounds (.01,.99), state 0, in sample except the ten-fold
`_cf` fit with foldwise reductions. Retain nonconvergence and projected SE
diagnostics. Both means and ATE are read, with ladder means reported and
ladder ATE the first-order control. See
`drtmle_one_wrong_properties.py:84–97,165–189,198–213,225–249`.
Keep the estimated side's paired identity. The known side has no warning
exposure and is outside this count, including its primary registration.

Wald `drtmle_v2` reads SP C ey1 and ATE at V=2 and SF C ey1 there.
`nonh1_glm_g_cf` reads both means from `q_wrong_g_glm_cf`.
Despite the name, `nonh1_slow_g` reads ATE from **q_slow_g_wrong**.
Keep the non-H1 limitations. See `small_sample_laws.py:92` and
`small_sample_wald.py:331,368–377,435–438,498–503`.

### Bands and D2

Bands keep all three B and nine M members respectively. Keep both simultaneous
and pointwise joint controls from each fit, membership, qualification, critical
values, limits, refusals and misses. Only M disables require_unbounded.
See `default_bands.py:90,129–144` and
`default_band_properties.py:121–147,202–204,242–250,278–293`.

D2 uses `refuter_calibration_point.py:113–149,200–206,275–328,484–540,555–561,577–598,610–662`.
Use draw_law("binomial") with 20 independent normal covariates and the
latent treatment term. Estimate g, ignore declared columns. Use five folds,
automatic bounds, trial fit seed, pooled reductions, linear signed reductions
and unpenalized logistic Q, g and reduced g (2000 iterations). ATE only.
Use separate streams for data, fit, ordinary permutation and stale permutation
(700 uniformly chosen treatments kept, permute the remainder). Keep raw
statistics, p-values and rejection at .05 alongside status, suppression and
configuration checks. Report both per-trial and refit shares, resampling
whole trials. Flag mixed configurations before interpreting any conclusion
(`refuter_calibration_point_properties.py:136–157,173–209,280`).

## Accounting boundaries

Use fresh development streams and preserve within-draw comparisons, including
P/F counterparts, fold diagnostics, Wald pairs and the shared D2 original.
Reuse requires the same data, split, randomization, learners, estimator options
and requested outputs. Preserve every source label, reader and target even
when collapsing repeated keys. Historical replication streams, derived slopes,
controls, band members and contrasts add no new fits. Do not replace failed
draws or silently restrict denominators to supported fits.

Exclude D1, other refuter cells, law M missingness, known mechanisms, MAR bands,
unrelated Wald and band shapes, t-reference records and the historical sparse
variance exception as in [the audit](evidence-audit.md). These exclusions apply
only to the warning inventory. Compare old, .07 and selected warnings on the
same corrected fits by specification, retaining incremental rates, clear
yield and uncertainty. Investigate losses of at least ten percentage points
and any verdict movement under the rerun rule.

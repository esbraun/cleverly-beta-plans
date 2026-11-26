# X122 part (c) plan review (plan rev 1, code `f1b5596c`)

**Verdict: amend then implement.**

Counts: 1 blocker, 3 major, 5 minor, 2 nits.

Scratch scripts cited below are in
`/tmp/claude-0/-home-user/f6ad05f8-6a26-5685-ab49-71323fec49ab/scratchpad/review/`. Each was run
with `cd /home/user/cleverly-tmle && .venv/bin/python <script>`.

Observation, not a finding: the cleverly-tmle working tree on this branch is already dirty with
the implementation (`?? docs/examples/sampling-weights.ipynb`, `?? reviews/notebook-review/probes/sampling-weights/`,
edits to `docs/README.md`, `docs/examples/index.md`, `docs/user-guide/data-design.md`,
`docs/development/example-notebooks.md`, `tests/docs_map.py`). This review reads `HEAD`
(`git show HEAD:...`) and did not review those files.

## Verified plan claims

| claim | verdict |
| --- | --- |
| `biased_sampling_dgp`: `W1, W2 ~ N(0,1)`, `g = expit(0.4 W1 - 0.3 W2)`, `Q(a,W) = 1 + W1 + 0.5 W2 + a(1 + 1.2 W1)`, unit Gaussian noise (`synthetic.py:1466-1488`, `DGP.noise_scale = 1.0`) | true |
| `pi(W1) = clip(expit(0.9 W1 - 0.2), 0.15, 0.9)`, `sampling_weight = 1/pi`, only kept rows returned (`synthetic.py:1491-1563`) | true |
| truth: population ATE 1.0; `ate_selected` is the average over the kept rows' covariates | true (`truth["ate"] = 0.9999996`; `ate_selected` is a sample average, see F6) |
| `make_longitudinal_weighted`: keep 0.3 if `W1 > 0` else 0.9, `w = 1/pi`, truth = population regimen means (`longitudinal.py:434-490`) | true |
| `dP_w = w dP_S / E_S[w]` equals the population law here | true: `dP_S = pi dP / E[pi]` and `E_S[1/pi] = 1/E[pi]`; the clip does not matter because the clipped `pi` is the one used to select |
| stratum truths `1 +/- 1.2 sqrt(2/pi)` = 1.9575 / 0.0425 | true (quadrature: 1.95746 / 0.04254, command under F6) |
| composite indicator `I(A = a, R_A = 1)`, identified with recording MAR given `W` and `A` | true for identification (`composite.py:8-20`); the factor models are not correctly specified under the page's rule (F5) |
| T07 = weighted, continuous, `fluctuation="linear"`, in sample (`_support_rows.py:407-416`) | true; the weighted fit reads `supported`, row T07 (`labels.py`) |
| unweighted ATE (failure mode) reads `supported` | **false** with the same method (F1) |
| weighted + strata: every row experimental | true (`labels.py`, reason "Nearest row: T07, differing on qualifiers (strata)") |
| weighted + missing treatment: experimental | true (reason "Nearest row: T07, differing on missing") |
| weighted LTMLE regimen means, 5 folds: `supported` G04 | true (`ltmle.py`); the unweighted comparison reads `supported` G02 |
| in-sample rationale: cross-fitted continuous needs `q_bounds`; missing treatment refuses cross-fitting | true (`data-design.md:96-99`; `_support_rows.py:3622`, `composite.py:86`) |
| `strata=` is not a survey design stratum; SE treats rows as independent draws; no FPC | true (`data/weighting.py:254-268`, `_summary/vocabulary.py:1396`) |
| refutation verdict column `descriptive` on this fit | true (`ref.py`: all three tests `rung L0, verdict descriptive, passed None`) |
| pre-plan probe numbers | reproduced at 200 draws (F6 gives the output) |
| sensitivity: `robustness_value`, `benchmark`, `omitted_confounding` run on the weighted fit | true (`sens.py`); limits need a reading (F4) |

## Findings

### F1 (blocker). The unweighted fit's support label is misreported

The plan's table gives the unweighted ATE `supported`, "point rows", and §3 item 8 fits it as
"same method without `weights=`", which keeps `Targeting(fluctuation="linear")`. That fit reads
`experimental`. Only the default fluctuation matches T01.continuous, and the weighted fit with the
default fluctuation is experimental in turn. The unweighted stratified fit of §3 item 9 is also
experimental and is missing from the table.

Evidence (`labels.py`, seed 11, `n_population=8000`):

```text
weighted   ate  psi=1.0322 ci=(0.935,1.125) label=supported row=T07
w-default  ate  psi=1.0315 ci=(0.934,1.125) label=experimental row=None
unweight   ate  psi=1.4876 ci=(1.410,1.565) label=experimental row=None
unw-def    ate  psi=1.4874 ci=(1.410,1.565) label=supported row=T01.continuous
strata-u   ate[high_risk=0.0] psi=0.2864 ... label=experimental row=None
unweight | No registered study covers this configuration. Nearest row: T01.continuous (canonical-tmle), differing on options (fluctuation='linear').
strata-u | ... Nearest row: T01.continuous (canonical-tmle), differing on qualifiers (strata), options (fluctuation='linear').
```

The callback's "support labels equal the narrated ones" would assert `supported` and fail. Worse,
a reading could quote the plan's label without anyone noticing.

Remediation: fit the failure mode with the default `Targeting()` (supported, T01.continuous; the
estimate moves by 0.0002), and say in one sentence that the weighted fit uses the linear update
because that is the setting the weighted study measured. Otherwise keep the linear update and
narrate `experimental`. Add the unweighted stratified rows to the table as `experimental`, with
their reason, and assert every printed label in the callback.

### F2 (major). The interval statement in the Details contradicts the page's own fit

§2 says the page will state that "the interval needs both models reasonably accurate (rate
condition)". The page fits a wrong outcome model, and its callback asserts that the interval
covers 1.0. The probe gives coverage 0.955 with SD/SE 0.998 (F6 output). A reader would conclude
from the Details that the shown interval cannot be trusted. That statement is the sufficient
condition for flexible learners. Here the treatment model is a correctly specified parametric
model fitted by maximum likelihood. With such a model the estimator stays consistent when the
outcome model is wrong, and the influence-curve standard error is asymptotically valid or
conservative, because the variance gain from estimating the treatment model is ignored
(van der Laan and Robins 2003, Theorem 1.3 and Section 2.3.7).

Remediation: in the Details, say that the estimate stays on target because the treatment model is
right. Say that with a correct parametric treatment model the interval is valid or slightly wide
even though the outcome model is wrong, and cite the simulation run for this page (SD/SE 1.00).
Say that with flexible learners both models must be estimated well enough (the rate condition),
and link the point-treatment reference for that condition.

### F3 (major). The page list is incomplete

At `HEAD` these pages list tutorials and are not in §7:

- `docs/technical-reference/point-treatment-tmle.md:31-34` names the tutorials of the entry.
  `docs/README.md:18-21` requires each method entry and its tutorials to link to each other in
  both directions. The new page links the entry, so the entry must link the page. The natural spot
  is the "Weights, strata, and clusters" section at about line 510.
- `docs/user-guide/sensitivity.md:584-592` ("The analyses in the tutorials") and
  `docs/user-guide/refutation.md:541-550` ("The checks in the tutorials") list what each tutorial
  runs. Add a row for the bound on a weighted fit and for the default checks.
- `docs/examples/index.md:7-8`: besides "Twenty-one" -> "Twenty-two", change "The twenty-second
  uses real birth records" to "twenty-third".
- `docs/README.md:18` says "twenty tutorials and the TWINS notebook", already stale at `HEAD`
  (`git ls-tree --name-only HEAD docs/examples/ | grep -c ipynb` gives 22: 21 simulated pages and
  TWINS). Update the count with the table row.
- §13 links "the composite study `composite-missing-drtmle` page". That is the slug, and the file
  is `docs/technical-reference/method-evidence/observational-missing-data-dr-tmle.md`.

`scripts/render_for_reader_review.py:29-40` needs no entry: the default budget is 2,000 and the
plan targets that. `tests/docs_map.py` areas: the plan's two (`point-treatment` `see=` and the
`synthetic.py`/`longitudinal.py` datasets area at `HEAD:tests/docs_map.py:622-631`) are right. The
observation-weights area (`HEAD:tests/docs_map.py:233-238`) is a third natural home.

Remediation: add these pages to §7, and run `python -m tests.docs_impact` as the plan's §8
already says.

### F4 (major). The bound's confidence limits on a weighted fit are uncovered and must read as descriptive

The point bound is derived on the weighted law: `validation-methods.md` writes the stratum share as
$P_w(S=s)$ (section "Second mechanisms and strata of the bound") and the $\sigma^2$ and $\nu^2$
curves carry $w$ (section "Standard error of the omitted-variable bound"). So "bounds read the
weighted population" is right. The limits are another matter. `validation-methods.md:1384-1385`:
"The cluster sum and fixed-weight calculations use the same row curve, but the registered study
does not measure their coverage". Every `ovb_limit` row also requires a binary outcome
(`validation-methods.md:1268-1272`). The fit still reports `limit_descriptive False` because "the
shipped bound asks the registry nothing" (`sens.py`: `descriptive False None`). The plan's reading
of `robustness_value()` would quote `rva` (0.328 at seed 11) with nothing saying it is uncovered.

Two further points for the reading, from `sens.py` at seed 11:

```text
RV: RobustnessValue(ate, rv=0.353, rva=0.328)
BENCH: BenchmarkResult(W1, cf_y=1.000, cf_d=0.046, rho=0.971)
BENCH2: BenchmarkResult(W2, cf_y=0.186, cf_d=0.019, rho=-0.914)
OC: SensitivityBounds(ate=1.032, range [0.516, 1.548], cf_y=1, cf_d=0.0460352)
```

The `discharge_risk` benchmark sits at the top of the outcome scale (`cf_y = 1.000`), so "a
confounder as strong as discharge risk" means one that explains all remaining outcome variation.
$\sigma^2$ is read from the fitted outcome model, which omits `A x W1`, so the bound at a given
`cf_y` is wider than the bound under the true regression.

Remediation: read `rv` as the point bound in the weighted population. Read the value at the
confidence limit as descriptive in one sentence, citing the uncovered weighted and continuous
case. Plan the `cf_y = 1` benchmark reading. Note in one clause that the outcome scale is relative
to the fitted model's remaining variation.

### F5 (minor). The missing-offer fit has no correctly specified treatment-side model

`composite.py:11-17` factors $g_{c,a}(W) = \pi_A(W)\, g(a \mid \Delta_A = 1, W)$. Recording
depends on the offer (`expit(1.5 + 0.8 age - 0.7 offer)`), so $\pi_A(W)$ is a mixture of two
logistic curves. $\operatorname{logit} g(1 \mid \Delta_A = 1, W)$ adds a log ratio of expits.
Neither factor is logistic in `W1, W2`, and the outcome model is wrong too. The "treatment model
is right" argument of the main fit does not carry over. The misspecification is mild
(`bigmiss.py`, `n_population=600_000`, 275,417 rows):

```text
weighted 1.005363823759172 0.005369402522329111
miss-w 0.9998553130792897 0.006526301715873216
complete-record 0.9821343809166119 0.006499978451376322
```

The plan's choice to show no complete-record fit is right: its bias of about -0.018 is invisible
at page size (SE about 0.06).

Remediation: in the missing-offer reading, say that the logistic models are approximations here
because recording depends on the offer. Cite the simulation run for this page (coverage 0.955, bias
+0.0001) as the reason to trust the result on this law. Do not reuse the main fit's
double-robustness sentence.

### F6 (minor). The probe's "own target" is a sample average. Use the exact selected-population truth

`truth["ate_selected"]` averages the effect over the kept rows of each draw. That removes the
covariate part of the variance, so the unweighted interval over-covers it. Against the exact
selected-population ATE it covers 0.930 (`sweep2.py`, a copy of the prototype sweep with
`Pool(2)` and one extra target, 200 draws, seeds 1000-1199, 49 s):

```text
w      bias -0.0023 (mcse 0.0033) cover 0.955 sd/se 0.998
u_sel  bias +0.0006 (mcse 0.0024) cover 0.970 sd/se 0.872
u_pop  bias +0.4859 (mcse 0.0029) cover 0.000 sd/se 1.047
u_selx bias -0.0007 (mcse 0.0029) cover 0.930 sd/se 1.047
s_hi   bias +0.0009 (mcse 0.0033) cover 0.930 sd/se 1.034
s_lo   bias -0.0037 (mcse 0.0044) cover 0.965 sd/se 0.916
s_ate  bias -0.0026 (mcse 0.0032) cover 0.945 sd/se 0.989
mt     bias +0.0001 (mcse 0.0038) cover 0.955 sd/se 0.961
```

Exact targets by quadrature (`scipy.integrate.quad` of `sampling_probability` against the normal
density):

```text
P(S=1)= 0.4590931691406659 selected ATE= 1.4865601600171625
stratum hi 1.9574614729634385 lo 0.04253852703656147
selected stratum hi 2.0887851488022466 lo 0.2535293964775238
```

Remediation: the probe and callback score the unweighted fit against 1.48656, recomputed by
quadrature in the callback. Print the selected-stratum truths 2.089 and 0.254 beside the unweighted
stratum rows. Each row then has its own target, and the "pulled up" reading becomes a comparison
with a known number instead of a direction. Both strata are pulled up, not only the low one.

### F7 (minor). The two-decision contrast is weak at `n=4_000`

The population draw of 4,000 keeps about 2,400 rows. A large-sample fit (`ltmle_big.py`,
`n=100000`, in sample) shows a selection shift of -0.048 (`always`) and -0.055 (`never`):

```text
{'weights': 'w'} ey_regimen[always] 0.7746 [0.7675, 0.7815] supported G03
{'weights': 'w'} ey_regimen[never] 0.4251 [0.414, 0.4362] supported G03
{} ey_regimen[always] 0.732 [0.7243, 0.7394] supported G01
{} ey_regimen[never] 0.364 [0.3555, 0.3725] supported G01
```

At page size (`ltmle.py`, seed 3, 5 folds) the unweighted `always` interval [0.7123, 0.784] covers
the truth 0.7804. The logistic learners also leave a weighted bias of about 0.006 at large n.

Remediation: use `n=8_000` (about 4,800 rows, shift about 3 to 4 SE), or narrate only "closer to the
truth" with no claim that the unweighted interval misses unless a sweep backs it. State the rename
mapping for this generator's columns (the data-step rule) and that its outcome is yes-or-no.

### F8 (minor). The story implies the full cohort is available

"The program interviews a sample of discharges" suggests the program holds the record of every
discharge (`W`, `A`) and lacks only the score of the patients who were not interviewed. With that
data, the efficient analysis is a missing-outcome fit on the whole cohort with a known response
chance, which is `survey-nonresponse.ipynb`'s design, and weighting the interviewed rows discards
information. The generator returns only the interviewed rows.

Remediation: say in the `plan` cell that only the interviewed patients' records reach the analyst,
for example from an outside survey firm. Add one sentence in Where to go next that, when every
discharge's record is at hand, `survey-nonresponse.ipynb` analyzes the unrecorded scores as
missing outcomes.

### F9 (minor). Callback and test details

- Assertions on the `sensitivity` and `refutation` outputs (the tipping `cf_d`, the robustness
  value, refutation rows) belong in `check_refits`. The fast tier does not run refit cells, so
  `check` must not read their names (`example-notebooks.md`, "Refit cells and the slow tier"). §4
  names no `check_refits`.
- Say which SE the "gap exceeds 5 standard errors" witness divides by. Use
  `sqrt(se_w^2 + se_u^2)`, which is conservative for estimates that share rows. At seed 11 the gap
  is 0.455 against SEs of about 0.05, so the witness can fail only if the weights stop entering.
- §3 item 10's rationale "in-sample unpenalized logistic calibration slope is 1 by construction"
  is wrong: `LogisticRegression(max_iter=1000)` is L2-penalized (`C=1.0`), and
  `validation-methods.md:613` names only unpenalized fits as slope one. Leaving the slope out is
  still fine, but fix the stated reason.

### F10 (nit). `age` is a standard normal

`W2` is N(0, 1), so the protocol and the missing-offer rule (`0.8 age`) should say "age,
standardized" to pass the protocol step's unit check.

### F11 (nit, outside this part). The weights note names `id=`

`_summary/vocabulary.py:1396-1398` ends both weight notes with "a multi-stage design must give
its sampling units with id=". `PointTreatment` spells that `cluster=` (`study.py:678`). If the
page quotes the note, use `cluster=`. The message itself belongs to X124.

## Open questions

1. Title and stem: accept stem `sampling-weights` and the proposed title. It follows the sibling
   pattern "<data situation>: TMLE with <feature>" (`Missing survey answers: TMLE with a model of
   who responds`).
2. Strata on the main path: yes, as its own landmark, provided both stratified fits read
   `experimental` in the table and the callback (F1), the selected-stratum truths are printed
   (F6), and the marginal answer comes from the supported unstratified fit. If the budget is
   crossed, move the unweighted stratified rows to Go deeper before moving the landmark.
3. Two-decision lesson: keep it under Go deeper in one cell. Both fits are supported (G04
   weighted, G02 unweighted at 5 folds). Apply F7.

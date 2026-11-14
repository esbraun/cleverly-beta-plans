# X35 plan review 2 (plan rev 2)

**Verdict: amend then implement.**

Counts: 0 blocker, 2 major, 6 minor, 0 nit.

Reviewed 2026-11-14 against cleverly-tmle `709e2207` (`git log --oneline -1 709e2207` printed
`709e220 Merge pull request #645: heavy inverse-weight intervals (Fix-5)`). Code was read with
`git show 709e2207:<path>` and in a temporary detached worktree of that commit (removed after
use), so the concurrent edits on `claude/project-thread-hutgbn` did not enter. Scratch scripts are in
`/tmp/claude-0/x35-review2/` (`lawS.py`, `control.py`, `heldoffset.py`), each run with
`/home/user/cleverly-tmle/.venv/bin/python <script>`.

Rev 2 resolves 17 of the 19 rev 1 findings outright. Two are resolved in part: the reader table
(rev 1 finding 1) misses one reader family and rests on a false premise for another, and the
calibration redesign (finding 5) has no deliberately invalid control. The study numbers recompute
as the plan states.

## Rev 1 findings against the Rev 2 table

| rev 1 finding | rev 2 change | status |
| --- | --- | --- |
| 1 readers | table 2.5, tests 4.9 | **partly**: findings 1 and 3 below |
| 2 study API | 3.5 | resolved. Cites check out: `Targeting` `methods.py:626`, `SHORTCUTS` entry `:956` (dict at `:941`), point translation `:1326`, `_LONGITUDINAL_POINT_ONLY` `:1017`. `EPMethod` refuses every `Targeting` field outside `_EP_TARGETING_FIELDS` (`methods.py:1351`, `:1456`) and `AdaptiveTMLEMethod` every field outside `ATMLE_FIELDS` (`:2166-2191`), so both refuse the new field with no new code. SDR, the baselines and IPSI translate with `longitudinal=True` (`:2343`, `:2427`, `:2776`), where `_LONGITUDINAL_POINT_ONLY` refuses it |
| 3 exact law, `delta=`, multi-arm | 4.1 | resolved: hosts verified below |
| 4 variance witness | 2.2, 4.3 | resolved. $(N-1)\,\mathrm{SE}^2=(N-1)\,s^2/N=\frac1N\sum(\mathrm{ic}-\overline{\mathrm{ic}})^2=\operatorname{Var}_P D$ with `np.var(ic, ddof=1)/n`, so the stated identity is exact |
| 5 calibration cells, R | 5 | **partly**: R = 2,800 is right for four cells (below); finding 2 (controls) and finding 4 (family) |
| 6 efficiency gate | 5 | resolved: one-sided paired gate, named verdict function; pass probability recomputed below |
| 7 / 8.3 CDE | 1, 4.1 | resolved (`discrete_law_cde.py` host verified). Stale references to refusal 4 remain: finding 8 |
| 8 weighted exact law | 4.1 | resolved: `WEIGHT_FUNCTIONS["baseline"] = 1.0 + 0.6 * w` tilts on `w` alone (`tests/discrete_law.py:681-684`; its comment: "leaves G and Q where they were") |
| 9 refusal 1 | 1 | resolved: `RefusalReason.INFERENCE_GAP` exists (`src/cleverly/_refusal.py:52`) |
| 10 constructor copies | 3.1 | resolved |
| 11 stacked `q_bounds` | 5 | resolved: support $[-5.0622, 7.5622]\subset(-8,8)$ (below) |
| 12 plug-in witness | 4.4 | resolved |
| 13 Law B three-arm truths | 5 | resolved |
| 14 verdict sentence | 2.3 | resolved |
| 15 page list | 6 | resolved, except the point-treatment "Readers" table: finding 3 |
| 16-19 nits | 2.2, 5 | resolved |

## Verified claims (new or changed material)

| claim (section) | verdict |
| --- | --- |
| Law S support $Y\in[-5.1,7.6]$, so `q_bounds=(-8, 8)` contains it (5) | **correct**. `lawS.py`: `Y support [-5.0622, 7.5622]`. The largest mean is $1+2.5\sqrt3+0.5=5.830$, plus $\sqrt3$ noise |
| uniform noise has unit variance; ratios 0.9014 / 0.9081 unchanged (5) | **correct**. `uniform noise variance 0.9999999999999999`. The bounds depend on the noise only through $\sigma^2=1$, so the Gaussian values carry over exactly: `att: ... SD(D_AM) 3.1889 SD(D_KS) 2.8745 ratio 0.9014`, `atc: ... SD(D_AM) 3.1922 SD(D_KS) 2.8989 ratio 0.9081` |
| $g_0\in[0.116,0.874]$ inside the ATT `"auto"` pair (5) | correct: `g range [0.1159, 0.8735]` |
| control constant 0.49 is the population $P(A=1)$; bias about -0.66, about 10 SD (5) | **correct**. `P(A=1) = 0.489987`. With any constant declaration the known-score plug-in tends to the ATE (1.0), so the bias is $-0.6631$. The control's own SD: `control.py` prints `control mean 1.0005  SD 0.06016  bias vs ATT -0.6626  bias/SD -11.0`, with the 99% interval of the standardized bias at R = 1,000 about [-11.10, -10.93] against the 0.25 margin (`registry.py:39`). Power is 1 to print precision |
| paired gate: SE(log ratio) about $0.0138\sqrt{1000/R}$, pass probability near 1 (5) | **correct, slightly conservative**. $\operatorname{Var}\log(s_{KS}/s_{AM})\approx(1-\rho^2)/R$ with $\rho=\operatorname{Corr}(D_{AM},D_{KS})=\mathrm{SD}_{KS}/\mathrm{SD}_{AM}$. `lawS.py`: `paired att R=1000: SE(log ratio) 0.01369`; `paired atc R=1000: SE(log ratio) 0.01324`; at R = 2,800, `P(99% upper < 1) = Phi(10.1)` (ATT) and `Phi(9.6)` (ATC) |
| calibration family R about 2,800 for four cells (5) | **correct**, at target by normal approximation, SD of the SE ratio $1/\sqrt{2R}$: `R=2400: ... cell 0.9770  family4 0.9111`; `R=2800: P(SE band) 0.9922 P(cov band) 1.0000 cell 0.9922  family4 0.9693 family6 0.9543`. Rule read at `property_verdicts.py:398-438` (99% bootstrap SE-ratio interval inside (0.93, 1.07), exact coverage interval inside (0.92, 0.98)). The guide's 0.16 / 0.80 / 0.95 at 800 / 1,600 / 2,400 agree (`R=1600 ... P(SE band) 0.8336`) |
| exact-law hosts carry fixed-`G` functionals (4.1) | **correct**. The declaration must equal the sampled law's mechanism for the Gateaux derivative and the TMLE column to agree. One-off `python -c` printed `base ... max\|G_EXACT-G\| 0.0`, `mar ... 2.7755575615628914e-17`, `multi ... 1.1102230246251565e-16` (shape (3, 3)), `cde ... 0.0`; counts are integers in `mar` and `cde`. `tests/discrete_law.py:592-615` `contamination_eif(functional, probs, support)` differentiates any analytic functional on any module's support, so the three other modules need no new helper |
| baseline weight function leaves `G` unchanged (4.1) | correct (rev 1 finding 8 row) |
| zero-gain and constant-`G` controls (4.3) | correct (rev 1 `witness.py`: constant tau gain 2.6e-33, constant G = 0.4 gain 0.0024) |
| reader cites in 2.5 | correct: `tmle.py:4938` `retarget`; `missingness.py:983-991` indicator average; `_tilt_targeting.py:579`; `missingness.py:597`; `_mechanism_stack.py:823`; `marginal.py:1017-1020` treated indicator; `score.py:935` score columns |
| simulated confounding carries (2.5) | correct: each cell declares the flipped or swapped declaration (`sensitivity/simulated_confounding.py:1988-2002`) |
| truncation curve carries (2.5) | correct: the sweep never evaluates a pair that moves a declared value (`sensitivity/positivity.py:1519-1555`), so the weight $g_0$ is never clipped |
| positivity report, balance, overlap plot | no finding: they read the clever covariate or describe weights, which the option does not change |

## Findings

### 1. major: generated-outcome refutations on the held design compare a known-score fit with the sample ATT

Evidence. The `refute` tests `dummy_outcome` and `simulated_outcome` hold $(W, A)$ and draw only
$Y$ (`validation/refute.py:42-51`). Their truth for `att` / `atc` sums the process contrast
over the held rows of the conditioning arm. `PointTarget.population` is `"value"` for att and
`"reference"` for atc (`refute.py:3000-3001`). `held_weights` then keeps only rows with
`data.treatment == code` (`validation/_point_generated.py:587-608`). Given the held design, a
known-score fit estimates $\sum_i g_0(W_i)\tau(W_i)/\sum_i g_0(W_i)$, not
$\sum_{A_i=1}\tau(W_i)/n_1$. The two differ by the fixed term $\sum_i(g_0-A_i)\tau_i/\cdot$,
which is the same in every draw. It is zero when $\tau$ is constant: `dummy_outcome`, and the
Gaussian process, whose treatment term is the additive $c(a)$ (`outcome_processes.py:144-181`).
It is not zero under `BernoulliAdjustmentOutcome(link="logit")`, which puts $c(a)$ inside the
logit (`outcome_processes.py:527-564`). The bias reading passes when its 95% interval lies
inside ±0.20 draw SD (`validation/_readings.py:289`), a half-width of about 0.098 at 400 draws.
`heldoffset.py` draws held designs ($n=2{,}000$, $g=\operatorname{expit}(W)$) and expresses the
offset in units of the known-score estimate's SD across outcome draws:

```text
m = expit(-0.5 + W + a):        offset/conditional SD: mean -0.000  sd 0.031  P(|offset|>0.5) 0.00
m = expit(-1 + 2W + 2a):        offset/conditional SD: mean 0.002 sd 0.128 P(|o|>0.1) 0.45 P(|o|>0.2) 0.115
```

In the second law the offset exceeds 0.10 draw SD in 45% of designs. At that size the bias
reading fails with probability at least one half, against a different estimand. The
`plasmode` truth is right for both forms. It weights by the frozen model, which for a declared
mechanism is the declaration (`_point_generated.py:772-777`, `:876-880`).

The grep the task asked for (`git grep -cE '"att"|"atc"' 709e2207 -- src`) also hits
`src/cleverly/_curve_assessment.py:843-863`. There `_ate_kwargs` copies every `TMLE.__init__`
keyword of the producing estimator and sets `estimands=("ate",)`. A carried
`conditional_form="known_score"` would then hit refusal 2 inside a curve diagnostic, if a
curve-producing fit can request att. I did not establish that it can.

Remediation. Add a row "`refute` generated outcomes": `plasmode` and `dummy_outcome` carry;
`simulated_outcome` carries with `held_weights` multiplied by the declared
`known_treatment.values[:, col(code)]` (over all held rows) on a known-score fit, which is the
exact held-design truth of the g-weighted parameter. Alternatively, refuse `simulated_outcome` on
a known-score att/atc row when the covariate part does not vanish. Test: a Bernoulli-logit
`simulated_outcome` on a known-score fit reads its truth from the g-weighted sum. Reset
`conditional_form` to `"arm_mean"` in `_ate_kwargs` (the ATE does not read it), or record why it
cannot arise.

### 2. major: the calibration cells have no deliberately invalid control, and the paired gate none

Evidence. `docs/development/method-benchmarking.md:416-420`: "Positive claims need a control
that makes the same instrument fail: ... coverage or standard-error calibration includes
deliberately invalid inference". The shared machinery is `calibration_controls` and
`DERIVED_CELLS` (`property_verdicts.py:999-1101`; `method-benchmarking.md:111`). It derives a
`shrunken_se_control` and a `noise_control` from the positive rows at no fitting cost. Sibling
studies with `efficiency_bounds` use it (for example `tests/studies/cde_tmle_properties.py:293`).
The plan's only control is the wrong-mechanism bias cell, which tests the bias instrument, not
calibration. The paired gate has no control either. On a law where $\tau$ is constant the gain
is zero, so the gate must fail with probability about 0.995, which shows that it reads the
variance gain.

Remediation. Declare `DERIVED_CELLS` for the four calibration positives through
`calibration_controls` (the efficiency bounds 2.8745 / 2.8989 give the noise scale). Add the
controls to the family's pass probability in the design test. Optionally, add a zero-gain
paired control (Law S with $\tau\equiv1$) that must fail `paired_sd_ratio_below_one`.

### 3. minor: the placebo row rests on a false premise, and the docs "Readers" table is stale

Evidence. Table 2.5 says the placebo's "permuted treatment's mechanism is estimated (shipped), so
the option would hit refusal 1". At `709e2207`, `_placebo_data` keeps a declared mechanism: the
empirical arm shares, constant in $W$ (`validation/refute.py:4617-4650`), and the report says
"The refit keeps a known mechanism: the placebo law's own arm shares" (`refute.py:5333-5336`).
So a known-score placebo refit is valid as is. With constant $g$ its plug-in is $P_n\tau^*$,
centred at 0 under the placebo. The source of the error is the docs row
`docs/technical-reference/point-treatment-tmle.md:1295` ("dropped ... The refit estimates it"),
which disagrees with the code. The plan's section 6 does not list that table
(`point-treatment-tmle.md:1290-1301`), which needs rows for the new readers anyway.

Remediation. Placebo: carry, with the test "runs and records the form". Do not refit with
`"arm_mean"`. Add the "Readers" table to section 6: new rows, and the placebo row corrected to
the code.

### 4. minor: the arm-mean `efficiency_bounds` cells have no home in the shared harness, and the family is not enumerated

Evidence. `apply_shared_verdicts` fills the efficiency columns only for `interval_calibration`
cells, keyed by the label before `__` (`property_verdicts.py:398-429`). Every calibration label
needs a bound, or the lookup raises a KeyError. An `efficiency` family's arm-mean cells get no
efficiency columns unless they are `interval_calibration` cells, and then they join the
calibration family. With six cells, 2,800 still gives `family6 0.9543` (`lawS.py`), close to
the floor. The guide's arm-pooled predictive rule presumes pilots (`guide/studies.md`, "Sizing").
The plan names the rule but no pilot, and quotes the review's normal-approximation estimate.

Remediation. Either make the paired arm-mean in-sample fits `interval_calibration` cells
(labels such as `att_am__in_sample` with bounds 3.1889 / 3.1922) and size the family as six
positives plus derived controls, or compute the arm-mean efficiency ratio inside
`paired_sd_ratio_below_one` and keep it reporting. State the pilot size per arm, or use the
guide's at-target fallback, and print the family pass probability in the design test.

### 5. minor: the `IMPLEMENTATION_GAP` reader refusals need a roadmap id, and X35 leaves the roadmap

Evidence. `tests/unit/test_refusal_codes.py:574-590` (`TestEveryImplementationGapNamesAnItem`)
fails any `IMPLEMENTATION_GAP` refusal without `roadmap=`. Section 2.5 gives that code to the
MNAR tilt, marginal bound and mechanism stack refusals. Section 6 removes X35 from the roadmap
and opens no follow-up.

Remediation. Open a roadmap item for the known-score readers (MNAR tilt, marginal bound,
mechanism stack, OVB), name it in the refusals, and list it in section 6.

### 6. minor: engine-level subclass refusals

Evidence. The plan refuses the option at construction only for `AdaptiveIPTW` (3.2) and in the
study API (3.5). `DRTMLEMethod`, `CollaborativeTMLEMethod` and `AdaptiveIPTWMethod` forward
`super().estimator_kwargs()` (`methods.py:1721`, `:1878`, `:1993`), so the keyword reaches the
engines. A direct `CTMLE(conditional_form="known_score")` without a declaration meets refusal 1,
whose alternative "Declare treatment_probabilities=" leads to `KNOWN_CTMLE_REFUSAL`
(`tmle.py:2278`).

Remediation. Refuse a non-default value in `CTMLE` and `DRTMLE` themselves, before refusal 1:
`CTMLE` beside its option table (`estimators/ctmle.py:698`), `AdaptiveIPTW` through
`_OUTCOME_KEYWORDS` (`iptw.py:179`). Test each.

### 7. minor: the red-cell reading departs from the guide's calibration route

Evidence. The plan reads a calibration miss as a defect that "blocks the row". `guide/studies.md`
("Red cells") defines a finite-sample red: the 99% SE-ratio interval contains 1, coverage is
consistent with 0.95, and diagnosis finds no defect. Such a row goes to `reporting` with an
owner. At R = 2,800 the designed chance of a red positive is $1-0.9693=0.031$ (four cells,
before controls), and the plan gives that event no route.

Remediation. Declare the guide's reading verbatim, with the designed red-row probability.

### 8. minor: stale refusal numbering

Evidence. Section 3.2 implements "refusals 1, 2 and 4 of section 1", and section 6 adds
"refusals 1, 2, 4" to the docs table. Refusal 4 was removed (section 1, item 4). Section 3.2
also omits refusals 3, 5 (`AdaptiveIPTW`, already there) and 6 (readers).

Remediation. Write "refusals 1, 2, 3, 5 and 6" in both places.

## No finding

- Section 4.1 hosts, the weighted case, 4.2 witness, 4.3 identity and controls, 4.4 floor.
- The study-API plumbing (3.5) beyond finding 6.
- Law S numbers, control power, paired-gate power, calibration R for four cells.
- The OVB `INFERENCE_GAP` choice and the carry rows for retarget, bootstrap, refit, subset,
  `random_common_cause`, measurement error, negative-control outcome, E-value, score check,
  simulated confounding and `variable_importance`.

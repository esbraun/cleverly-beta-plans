# X11 parts (f4) and (j4): plan (rev 2)

## Rev 2

Rev 2 resolves every finding of `rows/X11/plan-review-f4-j4.md` (0 blockers, 2 major, 6 minor,
1 nit). All nine are adopted and none is rejected. Where a rev 1 passage conflicts with this
table, the section named here supersedes it.

| finding | decision | sections changed |
| --- | --- | --- |
| 1 (major): `with_treatment(Z)` keeps A's arm declaration, labels and covariate restriction | adopted. The derived design is built from scratch with `CausalData.from_arrays` (`causal_data.py:713-803`), Z under its own name, levels and codes, no known mechanism and no treatment-covariate restriction. The alias is read by Z's level label. A failed build reaches R3. W-p2 adds a fit whose A is coded `("control", "treated")` and a three-arm A at a level | 1.2 (R3), 2.3 (the reference), 3.5, 4.6 (W-p2, W-p6) |
| 2 (major): the printed detail claims the `t` keeps its reference law, a large-sample claim with no study | adopted. The detail, the condition line and `validation-methods.md` say what the reference is and that the reading is descriptive; no sentence states the `t`'s law. Section 2.3's argument is relabelled the design reason for an efficient reference, under the rate conditions, not a calibration result. W-p4 stays a single-seed witness of the reference's direction. The reviewer's 40-dataset pilot is recorded in 2.3 | 2.3 (supersedes "Why the `t` reading still has its reference law" and the probe 7 paragraph), 3.5 (detail), 4.6 (W-p4), 5, 7 |
| 3 (minor): docs list misses pages | adopted: `scope-and-refusals.md:116` and `:1054-1063`, the witness table `validation-methods.md:2036-2042`, the docstring `simulated_confounding.py:1855-1857` ("and repeat seeds"), the comment `:2002-2005`, the sweep docstring `_capability_sweep_support.py:540` | 3.3, 7 |
| 4 (minor): the stratum gap range in W-f4s3 is wrong | adopted. Observed gaps in probe 3 are 0.032, 0.064, 0.055 and 0.023; the margin is 0.01, half the smallest, recorded beside the observed values | 4.1 |
| 5 (minor): R3's witness may be unreachable | adopted. Before writing W-p6 the implementer probes for a configuration the fit admits and the derived preflight (`tmle.py:4234-4272`) refuses, and records it. If none exists, R3's preflight source is defensive and is tested by patching the preflight. The derived-data build (finding 1) is a second, reachable source of R3 and gets its own case | 1.2 (R3), 4.6 (W-p6) |
| 6 (minor): a new public field while 3.6 says none | adopted. `SimulatedConfoundingResult.rule_replay` gets its `Parameters` entry (`simulated_confounding.py:259-290`) and is listed in 3.6 as the one public addition | 3.3, 3.6, 6.4 |
| 7 (minor): no witness that a comparator or contrast alias gets its fit's reading | adopted as W-f4r8 and W-f4c-read | 4.2, 4.5 |
| 8 (minor): no fold-weight witness for (f4c) | adopted. The fold-weight witness (folds of 81 and 80 rows) is extended to one (f4c) alias and to the frozen level replay | 4.3, 4.5 |
| 9 (nit): W-f4r5's "named floor" | adopted. Under `simultaneous=False` each column is targeted on its own, so the comparator cell is asserted at `abs=1e-12`. If the probe shows otherwise, that is a defect to diagnose, not a floor to set | 4.2 |

The review's answers to the open questions agree with rev 1's recommendations, and section 9
records them. On question 1 the coordinator should tell the (n2) plan's author that this plan
owns `_refuse_learned_rule_comparators`. On question 2 the PR body says that a roadmap rule is
reworded. On question 3 the behaviour change goes into the release notes of the next release.
Question 5 is closed: no reading is needed.

Roadmap X11 in cleverly-tmle `docs/roadmap.md` ("### X11. Learned-policy follow-ups", the parts
table rows (f4) at line 888 and (j4) at line 890). Base: cleverly-tmle `main` 415fca9. Every code
anchor is `file:line` at that commit. A parallel plan (`rows/X11/plan-n2.md`) owns part (n2), the
omitted-variable bound compositions; this plan touches no bound code. The earlier X11 plan
(`rows/X11/plan.md`, rev 2) and its PR 3 notes (`impl-notes-pr3.md`, `impl-review-pr3.md`) built
the relearning replay this plan extends; their decisions hold unless this plan says otherwise.

Probes run for this plan at 415fca9 are in `rows/X11/scripts/f4j4-probe{2,3,6,7}.py` (run from the
cleverly-tmle root with `PYTHONPATH=.`); "probe N" below quotes them where they decide a design
point. Probe 3 and probe 6 bypass the refusals by patching `_FIT_WIDE_RULES` and call the shared
checks directly.

## 0. Sources read

No external paper was read in this session: journals, arXiv and PMC are blocked in this
container. The plan needs none, because every step is the shipped estimator applied to another
table, the shipped regime freezing, or the linearity step of the roadmap's Eligibility table.
The base results are the repository's own written contracts, which record their sources:

| source | locator | what it gives |
| --- | --- | --- |
| cleverly-tmle `docs/technical-reference/point-treatment-tmle.md` | "An intermediate held at each level", lines 2553-2600 | the target at level $z$, $\tilde\psi^z = V^{-1}\sum_v E_0\bar Q_0(d^z_{v}(W), z, W)$ with $d^z_v(w) = \arg\max_a \bar Q_v(a, z, w)$; the clever covariate $1\{A = d^z\}1\{Z = z\}/(g\,q)$; the composition table, including the (j4) refusals this plan replaces |
| same page | lines 2432-2436 | the value of the optimal rule at a level, $\Psi^z_{d_0^z}$, and its sensitivity rows |
| cleverly-tmle `docs/technical-reference/validation-methods.md` | "Learned rules" and "The value of the optimal rule" under the simulated common-cause surface, lines 2022-2061; the CDE row at line 1699; the refusal table at lines 2321-2340; the placebo rules at lines 3081, 3884-3897 and 3962-3968 | the frozen replay and the relearning replay as shipped, with their witnesses; the controlled-direct-effect axis (treatment held, intermediate flipped, outcome moved); the placebo law, its `t` rule and the rung table (a learned-rule placebo is descriptive) |
| cleverly-tmle `docs/references.md` | lines 19-25 (van der Laan and Rubin 2006, DOI 10.2202/1557-4679.1043, Section 4.2) and lines 630-645 (van der Laan and Luedtke 2015, DOI 10.1515/jci-2013-0022, Sections 6, 7, Theorem 6) | the TMLE expansion and remainder that the placebo reference inherits; the learned-rule target. Both read first-hand by the project, per that page; not re-read here |
| cleverly-tmle `docs/roadmap.md` | "Eligibility" lines 234-372; "Definition of done" lines 373-413 | the standard steps (linearity is the one this plan adds) and "an interval or another repeated-sampling claim also needs a registered study" |
| cleverly-tmle `docs/development/method-benchmarking.md` | line 436 | "Repeated-sampling, large-sample, and flexible-learner claims belong in a registered study" |

Rev 1's open question 5 listed two optional readings. The review closed it: no reading is
needed, because the reference's influence function and product remainder are the shipped `ey`
contract.

## 1. Scope

### 1.1 What ships

**(f4a) The relearning replay of the value of the optimal rule with baseline strata.**
`simulated_confounding` of a fit of `ey_optimal_rule` with `strata=` (`OptimalRuleValue()` on
`PointTreatment(strata=...)`, or the engine fit through a study) runs for the marginal alias and
for every stratum alias. Each cell refits the stored estimator with the declared `LearnedRule` on
the fit's folds and repeat seeds, as the shipped replay does, and reports the requested alias of
that refit: one rule learned per fold and read stratum by stratum, the shipped stratified
fold-evaluated construction (X28). Probe 3 shows the cells already compute once the refusal is
lifted; the work is the witnesses and the docs.

**(f4b) The relearning replay of the value of the optimal rule beside comparators.** On a fit of
`ey_optimal_rule` beside known regimes (`OptimalRuleContrast(against=(...))` or
`interventions=[...]` on a study-identified fit), with `Static`, known `Rule`, known
`Stochastic` or `NaturalCourse()` comparators, the replay runs for `ey_optimal_rule[...]`, every
`ey_known_regime[...]`, every `ate_optimal_rule[... vs ...]`, and each of their stratum aliases.
Each cell refits with the rule relearned and every comparator frozen at the arrays the fit stored
(the shipped fixed-regime freezing, `_simulated_confounding_fixed.py:237-289`). The comparators
read only $W$, which no cell moves, so freezing equals re-evaluation; the freeze guards against a
stateful callback, as on a fixed-regime replay. The alias `ey_natural_course[...]` refuses (text
R2 below); the contrast with the natural course runs.

This also fixes a defect found while planning (probe 2): `OptimalRuleContrast(against=(NaturalCourse(),))`
passes `_refuse_optimal_rule` today, because the natural course sits outside the regime set, and
then `validate_optimal_rule_replay` raises "simulated_confounding found inconsistent
optimal-rule parameter metadata" (`invalid_declaration`, `_simulated_confounding_learned.py:146-166`)
for a well-formed fit.

**(j4a) The frozen replay of a learned-rule fit at a level of the intermediate.**
`simulated_confounding` of `LearnedRuleValue(intermediate=z)` (and of a known-regime value, a
contrast or a stratum alias beside it) runs. Each cell holds the treatment, flips $Z$ in the latent
tail with `ConfounderStrengthGrid(intermediate=...)`, moves $Y$, and refits with the fit's folds,
its repeat seeds and the `FrozenLearnedRule` of the level (`learned.py:667-712`, whose
`intermediate_level` the shipped `freeze_learned_rule` already records, `learned.py:777-811`). The
refit holds $Z$ at the fit's level (`simulated_confounding.py:2147-2157` passes
`intermediate_value=result.intermediate_value`). A treatment strength keeps the shipped F15
refusal (`_INTERMEDIATE_REFUSAL`, `_simulated_confounding_request.py:194-205`).

**(j4b) The relearning replay of the value of the optimal rule at a level.**
`simulated_confounding` of `OptimalRuleValue(intermediate=z)` (and `OptimalRuleContrast(...,
intermediate=z)`) runs as (j4a), with the rule relearned at the level in every cell, as (f3) does
without an intermediate.

**(j4c) The placebo of a level.** `refute(..., tests=("placebo",))` runs on the learned-rule value,
the value of the optimal rule, a known-regime value beside either, and each stratum alias, with
`intermediate=` held at $z$. The refits are the shipped placebo refits (the treatment permuted,
the rule relearned as the fit did). The reference is a TMLE of
$\theta_z = E_W E(Y \mid Z = z, W)$ fitted once on the original rows with the intermediate as the
treatment (section 2.3). The reading stays descriptive (no pass or fail), as every learned-rule
placebo is today (`validation-methods.md:3896-3897`).

**(f4c) The frozen replay of a learned-rule value beside comparators** (subject to open question
1). `_refuse_learned_rule_comparators` (`_simulated_confounding_request.py:388-418`) refuses a
replay and cites (n2), but (n2) holds no replay. It is the frozen twin of (f4b): the learned rules
frozen as `FrozenLearnedRule`, the comparators frozen as in (f4b). This plan builds it in the same
helper, so either owner can take it; the recommendation is that this plan does.

**A seed fix found while planning.** The relearning replay passes the fit's repeat seeds only when
the requested alias is `ey_optimal_rule` (`simulated_confounding.py:2004-2008`). Once (f4b) admits
`ey_known_regime[...]` and `ate_optimal_rule[...]` on an optimal fit, those cells would redraw the
learner seeds of an unseeded fit, the defect PR 3's review found (impl-review-pr3.md, M2). The
condition becomes "the request freezes folds" (every learned-rule replay, frozen or relearning).
The frozen replay then also keeps the fit's repeat seeds, which it does not today, so a stochastic
outcome learner on an unseeded fit no longer displaces a frozen cell by learner noise (open
question 3).

### 1.2 Refusals that remain or are new, with text

- R1 (kept, unchanged). A nonzero treatment strength on any fit at a level:
  `_INTERMEDIATE_REFUSAL` (`_simulated_confounding_request.py:194-205`, F15). The intermediate and
  outcome axes run.
- R2 (new, `invalid_declaration`, no roadmap id). The natural-course alias beside a learned or
  optimal rule:
  "simulated_confounding refuses {estimand!r}, the value of the natural course beside the rule: it
  is E[Y], with no counterfactual treatment dependence for a simulated common cause to move."
  Alternative: "Replay the contrast {contrast!r}, which compares the rule's value with the natural
  course." It mirrors the `NaturalCourseMean` refusal (`_simulated_confounding_request.py:1764-1775`).
- R3 (new). The placebo reference cannot be built or fitted under the fit's settings. It has two
  sources. One is the build of the derived design $(W, Z, Y)$ (section 3.5), which is reachable.
  The other is the derived estimator's preflight, which may be only defensive (W-p6). Reason,
  roadmap and remedy are the inner refusal's; the condition is
  "the placebo of {estimand!r} reads its refits against the value of every rule at Z = {z:g} under
  the placebo law, E_W E(Y | Z = z, W), which a TMLE with the intermediate as the treatment
  estimates, and that fit refuses: {inner condition}". The alternative is the inner one, followed
  by "The stability tests run on this fit: refute(result, estimand={estimand!r},
  tests=('random_common_cause', 'subset'))." It is decided before any permutation, from the
  derived build and the derived estimator's preflight (`TMLE._refit_configuration_refusal`,
  `tmle.py:4234`). Neither fits a model, so the capability row and the call agree.
- R4 (kept). The frozen replay of a fit with `repeats` above 1 keeps `learned_rule_splits`
  (`_simulated_confounding_request.py:314-326`), at a level and beside comparators too. The
  relearning replay keeps admitting `repeats` above 1.
- R5 (kept text, new use). Stored comparator arrays that disagree with the declared comparators on
  any stored draw: `DataError("declared regime densities disagree with a stored cross-fitting
  draw")` raised as `invalid_declaration`, the fixed replay's text (`_simulated_confounding_fixed.py:268`).
- Every composition the fit itself refuses keeps that refusal: strata with `id=` (X28), strata
  with an intermediate under `cv_evaluation=True` (X28), a rule learner with `intermediate=` (j2),
  a natural course with `intermediate=` (`natural_course_intermediate_refusal`, `learned.py:2063`).
- An engine fit (`TMLE(...).fit(...)`, no study) keeps "simulated_confounding needs
  identification metadata" (unchanged). The placebo needs no identification and runs on engine
  fits at a level.

Removed: `OPTIMAL_RULE_REPLAY_REGIMES_REFUSAL` (`learned.py:339-352`),
`OPTIMAL_RULE_REPLAY_STRATA_REFUSAL` (`learned.py:354-363`), the intermediate branch of
`_refuse_optimal_rule` (`_simulated_confounding_request.py:372-384`), `_refuse_learned_rule_level`
(`:329-353`), `_refuse_learned_rule_comparators` (`:388-418`, under (f4c)), and
`_refuse_learned_rule_intermediate_placebo` (`refute.py:1696-1726`).

### 1.3 Out of scope

The omitted-variable bound in every composition (part (n2), the parallel plan); rule learners
with an intermediate (j2); the treatment axis of a controlled direct effect (F15); a verdict for
any learned-rule placebo (open question 4); longitudinal learned regimens (b2); more than two
arms at a level (admitted and experimental as today; the replay runs there through the same code
and carries no claim).

## 2. Theory

### 2.1 What a replay cell is

`simulated_confounding` makes no repeated-sampling claim. A cell is the shipped estimator run on
one perturbed table $O' = (W, A', Z', Y')$, and the surface reports its movement from the fit.
The new cells read:

| item | cell estimand on the perturbed law $P'$ |
| --- | --- |
| (f4a) stratum $s$ | $V^{-1}\sum_v E_{P'}[\bar Q'(d'_v(W), W) \mid S = s]$, with $d'_v$ relearned on fold $v$'s perturbed training rows |
| (f4b) comparator $K$ | $\Psi'_K = E_{P'}\sum_a K(a \mid W)\bar Q'(a, W)$, with $K$ frozen; the contrast is the relearned rule's value minus $\Psi'_K$ (or minus $E_{P'}Y'$ for the natural course) |
| (j4a) frozen rule at $z$ | $V^{-1}\sum_v E_{P'}\bar Q'(d^z_v(W), z, W)$ with $d^z_v$ the fit's level-$z$ fold rules |
| (j4b) relearned at $z$ | the same with $d'^z_v(w) = \arg\max_a \bar Q'_v(a, z, w)$ |
| (f4c) frozen beside comparators | the frozen value of the fit's rules and each frozen comparator, and their difference |

Identification on $P'$ is the fit's own (backdoor, plus the controlled-direct-effect conditions
at a level), now violated by the latent $U$ by construction; that violation is what the surface
displays. No cell carries an interval, an influence curve or a remainder claim, so there is no
new estimating equation. Every number is a shipped estimator's output, and the step that makes a
cell equal to "the estimator on the perturbed table" is checked by an exact witness (section 4).
The frozen comparators are fixed functions of $W$, and no cell moves $W$, so the frozen arrays are
the arrays the refit would compute. The latent is independent of $(W, A, Z, Y)$ given the data, so
a declared known treatment mechanism is rebuilt for a flipped treatment as shipped; at a level the
treatment never moves (R1), so the declaration is kept unchanged.

### 2.2 Linear-remainder verdict for the replays

Not applicable: no replay ships an interval. The fits they replay keep their own remainders,
unchanged by this plan.

### 2.3 The placebo of a level

**The placebo law.** The placebo permutes $A$ among the units and keeps $(W, Z, Y)$. On the
permutation law $A \perp (W, Z, Y)$, so for every arm $a$
$E(Y \mid A = a, Z = z, W) = E(Y \mid Z = z, W) =: Q_z(W)$ and $q(z \mid a, W) = q(z \mid W) :=
P(Z = z \mid W)$. The value of every rule $d$ at level $z$, learned or known, is therefore
$$\theta_z = E_W Q_z(W),$$
independent of $d$. Inside baseline stratum $s$ it is $\theta_{z,s} = E[Q_z(W) \mid S = s]$. With
weights it is the weighted-population value. $\theta_z = E[Y]$ only when $Z$ carries no
information on $Y$ given $W$, which is why the shipped reference $E_n[Y]$ is wrong at a level
(`refute.py:1696-1726`, and `test_learned_rule_intermediate.py:875-951`, whose strong-$Z$ law
has $E[Y] = 0.563$ and $\theta_0 = 0.295$, $\theta_1 = 0.731$).

**The reference.** $\theta_z$ is the treatment-specific mean of $Y$ with $Z$ in the role of the
treatment and $W$ as the adjustment set, a statistical functional of the observed law. Its
efficient influence function is
$$D_\theta = \frac{1\{Z = z\}}{q(z \mid W)}\,(Y - Q_z(W)) + Q_z(W) - \theta_z,$$
the influence function of the shipped `ey` arm mean on the derived design $(W, Z, Y)$. That design
is built from scratch, with $Z$ as the treatment under its own name, levels and codes, and no
declaration carried over from $A$ (section 3.5). The
reference $\hat\theta_z$ is the shipped TMLE of `ey[z]` on that design: the fit's own outcome
learner (now reading $(Z, W)$), the fit's intermediate learner as the mechanism of $Z$ given $W$,
the fit's folds, seed, report (`cv_evaluation`), targeting scheme, bounds, weights, clusters and
strata. It is fitted once per call on the original rows and does not involve $A$, so it is
constant across permutations, as $E_n[Y]$ is.

**Why an efficient reference (the design argument, not a calibration result).** The argument below
is why the plan chooses an efficient reference over a plug-in. It holds under the rate conditions
of the fit and of the reference. It is not printed and makes no claim about the `t`'s null law:
that would be a large-sample claim, and such a claim needs a registered refuter-calibration row
(`method-benchmarking.md:435-436`; open question 4). Write the placebo law's nuisances with a
superscript $\pi$. A placebo draw is the shipped CV-TMLE at level $z$ on the permuted table, so
$\hat\psi^\pi - \theta_z = P_n D^\pi + R^\pi$ with
$D^\pi = \frac{1\{A^\pi = d^\pi(W)\}1\{Z = z\}}{g^\pi(A^\pi \mid W)\,q(z \mid W)}(Y - Q_z(W)) +
Q_z(W) - \theta_z$, since $g^\pi(a \mid w) = p_a$, the arm share, and $\bar Q^\pi(a, z, w) =
Q_z(w)$. The reference satisfies $\hat\theta_z - \theta_z = P_n D_\theta + R_{\rm ref}$. Subtract:
$$\hat\psi^\pi - \hat\theta_z = P_n\!\left[\Big(\frac{1\{A^\pi = d^\pi(W)\}}{p_{d^\pi(W)}} - 1\Big)
\frac{1\{Z = z\}}{q(z \mid W)}(Y - Q_z(W))\right] + R^\pi - R_{\rm ref}.$$
A permutation keeps the arm counts, so $E_\pi 1\{A^\pi_i = a\} = p_a$ exactly. With the fold rule
learned on other rows than the validation row it is applied to, the bracket has conditional mean
zero over permutations up to the learning of $d^\pi$ and $g^\pi$, which is second order. Its
spread across draws is of order $n^{-1/2}$, the spread the `t` reads. Both remainders are
$o_P(n^{-1/2})$ under the rate conditions of the fit and of the reference TMLE. So for a fixed
number $R$ of draws the deviation of the draws' mean from $\hat\theta_z$ is the Monte Carlo term
plus $o_P(n^{-1/2})$. A plug-in reference would add a first-order error. With no intermediate the same display holds with $D_\theta = Y - E Y$,
$\hat\theta = E_n[Y]$ and $R_{\rm ref} = 0$; that is the shipped case. The only new term is
$R_{\rm ref}$, the remainder of a shipped TMLE of an arm mean, a product of the errors of
$\hat q(z \mid W)$ and $\hat Q_z$. The step is the standard linearity step (the difference of two
asymptotically linear estimates on the same rows). No limit theorem is new.

This is not the computed-projection case the shipped placebo withholds (`refute.py:6270-6276`,
X82 plan 5.1.4). There the reference is a plug-in projection of the fitted regression, whose
first-order term is not the draws' first-order term, so the mean misses it by order $n^{-1/2}$.
Here the reference is efficient for $\theta_z$, so the first-order terms cancel. Two measurements
point the same way, and neither is calibration evidence. Probe 7, one dataset at $n = 2{,}000$ on
the strong-$Z$ law with the fixture's GLM learners and 20 draws, gives a `t` of $+0.01$ at $z = 0$
and $-1.30$ at $z = 1$ against the reference, and $-53.4$ and $+49.8$ against $E_n[Y]$. The
review's pilot ran 40 datasets per law. It found pooled rejection rates of 0.050 (strong-$Z$) and
0.037 (confounded), but per-level `t` SDs of 0.75 to 1.34 against 1.057 for $t_{19}$, each 2 to
2.5 Monte Carlo SEs away. So the reading stays descriptive and prints no law.

**Designs not chosen, and why.**

- The plug-in $E_n \hat Q_z(W)$ of a regression of $Y$ on $(Z, W)$: not efficient, so its error
  is first order and the `t` loses its reference law (the projection case above).
- Mixing the fit's own $\bar Q_n(a, z, W)$ with an estimate of $P(A = a \mid Z = z, W)$: a
  plug-in again, and it needs a nuisance no fit stores.
- Permuting $(A, Z)$ jointly against $(W, Y)$: the null would be $E_n[Y]$ again, exactly, but the
  placebo law would then have $Q(a, z, w) = E(Y \mid W = w)$ free of $z$. A pipeline that reads
  $\bar Q$ at the observed $Z$ instead of $z$, or drops the factor $1\{Z = z\}/q$, still returns
  $E[Y]$ there, so the test would be blind to exactly the level-specific mistakes the shipped
  witnesses guard (`test_learned_rule_intermediate.py:404-420` and `:616`). Under the permutation
  of $A$ alone, reading $\bar Q$ at the observed $Z$ returns $E[Y] \ne \theta_z$, so the chosen
  design sees it.

**Linear-remainder verdict for the placebo.** The reference TMLE is the shipped cross-fitted
TMLE of an arm mean; its remainder is the product $\int (\hat q - q)\,(\hat Q_z - Q_z)/\hat q$,
with no reduced regression on an estimated index, so it is not of the linear-remainder form. No
interval ships: the placebo reading of a learned-rule fit is descriptive at every rung
(`validation-methods.md:3896-3897`), and stays so.

## 3. Code

### 3.1 `src/cleverly/sensitivity/_simulated_confounding_request.py`

- Remove `_refuse_learned_rule_level` (`:329-353`) and `_refuse_optimal_rule` (`:356-385`), and
  under (f4c) `_refuse_learned_rule_comparators` (`:388-418`), with their rows in
  `_FIT_WIDE_RULES` (`:559-561`) and the imports at `:26-31`. `learned_rule_splits` stays.
- `_eligible_binary_parameter_names` (`:677-708`): a learned-rule-axis alias is eligible when its
  stem is in the fit's replay family (below) and is not `ey_natural_course`.
- Dispatch (`:1817-1823`): route by the fit, not the alias. On `key.axis == "learned_rule"`:
  `reports_optimal_rule(result)` goes to `validate_optimal_rule_replay`, any other learned-rule
  fit to `validate_learned_rule_replay`. Before either, `key.estimand == "ey_natural_course"`
  raises R2.
- `_ValidatedRequest` (`:74-114`) gains `rule_replay: Literal["frozen", "relearned"] | None`,
  set by the two validators.

### 3.2 `src/cleverly/sensitivity/_simulated_confounding_learned.py`

One shared check replaces the duplicated blocks of the two validators (`:44-103`, `:106-167`):

- `_LEARNED_FAMILY = {"ey_learned_rule", "ey_known_regime", "ate_learned_rule", "ey_natural_course"}`
  and `_OPTIMAL_FAMILY = {"ey_optimal_rule", "ey_known_regime", "ate_optimal_rule",
  "ey_natural_course"}` (the stems of `targets/builtin.py:1215-1290`, all `parameter_axis
  ="learned_rule"`).
- `check_registered_target` (`_simulated_confounding_common.py:116-137`) compares
  `identified.functional.target` with `key.estimand`. Probe 6: on
  `OptimalRuleContrast(against=(Static(1), Static(0)))` the functional's target is
  `ate_optimal_rule` and `ey_optimal_rule[learned rule]` fails it. The learned-rule validators call
  a family form instead: `key.estimand` in the fit's family and in `result.config.estimands`, the
  functional's target in the same family, and `_matches_registered_point_identification`
  (`study.py:5123-5150`) read with the functional's own target.
- `check_only_declared_axis` (`_simulated_confounding_common.py:192-215`): admit
  `functional.intermediate` on the `learned_rule` axis (`:208` today admits it on `arm` only;
  probe 6 shows this is the only shared check a level fit fails), and admit the estimator slot
  `interventions` on the `learned_rule` axis when the functional declares comparators after the
  rule (`:209` and `_AXIS_SLOTS` at `:85-94`).
- Structure checks: `tuple(functional.interventions)` equals `(rule, *comparators)` with
  `comparators` the estimator's `interventions` plus its `natural_course`; `regimes.names` equals
  `(rule.name, *known names)` with the learned column first; `regimes.values` has shape
  `(n, n_arms, 1 + K)`; the record's `intermediate_level` equals `result.intermediate_value` and
  `functional.intermediate` (a mismatch is `invalid_declaration`); fold sizes match the record per
  stored split, as today.
- `_freeze_comparators(result, estimator)`: evaluate the known comparators with
  `RegimeSet.evaluate` on the stored data, require every stored draw's columns `1..K` to equal
  them (R5), and return a copy of the estimator whose `interventions` are `_FrozenRegime` columns
  on `_BaselineRows` (reuse `_checked_regimes`, `_FrozenRegime` and `_BaselineRows` from
  `_simulated_confounding_fixed.py:109-289`; move them to `_simulated_confounding_common.py` if
  the import would be circular). The natural course carries no array and is left as declared.
- `validate_learned_rule_replay` returns `frozen_rule_replay(_freeze_comparators(...),
  freeze_learned_rule(result))`, the fit's folds, and `rule_replay="frozen"`. The one-hot check of
  the realized rule (`:95-99`) reads column 0 only.
- `validate_optimal_rule_replay` returns `_freeze_comparators(result, estimator)` (the declared
  `LearnedRule` kept), the folds of every stored split, and `rule_replay="relearned"`.
- The module docstring (`:1-11`) names the level and the comparators.

### 3.3 `src/cleverly/sensitivity/simulated_confounding.py`

- `:2000-2008`: `frozen_seeds = _fit_repeat_seeds(result, root_seed) if request.frozen_folds is not
  None else None`.
- `SimulatedConfoundingResult` gains `rule_replay` (`"frozen"`, `"relearned"` or `None`), set from
  the request at `:2223-2265`. The reading lines at `:523-540` and the summary notes
  `learned_rule_reading` and `optimal_rule_reading` key on it, not on the alias prefix, so a
  comparator or contrast alias of either fit gets its reading. At a level, the reading adds
  "every rule holds the intermediate at {name} = {z:g}"; the existing intermediate line (`:600-607`)
  stays. The field gets its own `Parameters` entry in the class docstring
  (`simulated_confounding.py:259-290`), because numpydoc reads the generated signature (review
  finding 6).
- Docstring `:1855-1860`: replace the refusal sentence with the admitted compositions. The
  sentence "A learned-rule fit keeps the fit's folds and each row's realized rule" (`:1855-1857`)
  becomes "keeps the fit's folds, its repeat seeds and each row's realized rule".
- The comment at `:2002-2005` describes the seeds of every learned-rule replay, frozen or
  relearning, not only the relearning one.

### 3.4 `src/cleverly/interventions/learned.py`

Remove `OPTIMAL_RULE_REPLAY_REGIMES_REFUSAL` and `OPTIMAL_RULE_REPLAY_STRATA_REFUSAL`
(`:337-363`), and their `__all__` entries if present.

### 3.5 The placebo: `src/cleverly/validation/refute.py` and a new module

- New module `src/cleverly/validation/_level_placebo.py` (joins the validation area of
  `tests/docs_map.py`):
  - `level_reference_estimator(result) -> TMLE`: a copy of `result.estimator` with
    `learned_rule=None`, `interventions=()`, `natural_course=None`, `estimands=("ey",)`,
    `treatment_learner=result.estimator.intermediate_learner`, `intermediate_learner=None`; every
    other setting kept.
  - `level_reference_data(result) -> CausalData`: built from scratch with
    `CausalData.from_arrays` (`causal_data.py:713-803`), not with `with_treatment`.
    `with_treatment` (`causal_data.py:1908-1965`) is the placebo's replacement: it requires A's
    arm codes and keeps A's name, levels and any `with_treatment_covariates` restriction
    (`:1867`), so it would raise on a three-arm A and mislabel a non-0/1 A. The build passes the
    covariates $W$; $Z$ as the treatment under its own name, levels and codes; $Y$ with its
    family and bounds; and the weights, cluster ids and strata of `result.data`. It declares no
    known mechanism, no treatment-covariate restriction and no intermediate.
  - `level_reference_refusal(result, estimand) -> Refusal | None`: a `DataError` or
    `CapabilityError` from the build, or the derived estimator's
    `_refit_configuration_refusal(derived data)`, wrapped as R3. No model is fitted.
  - `level_reference(result, estimand) -> float`: refit the derived estimator with
    `frozen_folds` and `frozen_seeds` of every stored split and the fit's seed. It reads the
    `ey` alias of Z's level whose code is the fit's `intermediate_value`, by Z's level label, or
    its stratum alias for a stratum alias of the fit (the stratum code of
    `_learned_rule_stratum`, `refute.py:1523-1538`); with several splits, the mean of the split
    estimates, as the learned-rule fit combines them.
- `refute.py`:
  - Remove `_refuse_learned_rule_intermediate_placebo` (`:1696-1726`) and its row
    `("learned_rule_placebo", ...)` in `_REQUEST_RULES` (`:1943`). Add a row
    `("level_reference", ...)` in the same position that returns `level_reference_refusal` for a
    placebo request on a learned-rule level at an intermediate.
  - `_placebo_null` (`:1668-1683`) returns a marker `_ESTIMATED_LEVEL_REFERENCE` (a float NaN is
    not usable: `_refuse_no_effect_null` treats `None` as refused, `:1728-1752`) on a level at an
    intermediate, so the request rules admit it without fitting.
  - In the run (`:6123-6126`) resolve the marker once with `level_reference(result, estimand)`
    before any permutation.
  - Detail (`:6311-6315`): at a level, "The reference {ref:.5g} is the TMLE of E_W E(Y | Z = z, W)
    with the intermediate as the treatment, the value of every rule at Z = {z:g} under the
    placebo law, estimated on these rows. The reading is descriptive". The detail states no law
    for the `t` (review finding 2). The condition line takes the same sentence, and
    `expectation` reads `~ {ref:g} (estimated)`.
  - Docstrings of `_learned_rule_reference` (`:1499-1520`) and `_placebo_null` updated.

### 3.6 Signatures that do not change

`simulated_confounding(...)`, `refute(...)`, `ConfounderStrengthGrid`, every estimand class and
every result class's public methods. The one public addition is the field
`SimulatedConfoundingResult.rule_replay` (`"frozen"`, `"relearned"` or `None`), documented under
`Parameters`. No new public function, class or estimand.

## 4. Tests

Margins follow the repository practice: each declared margin is about half the value observed at
implementation, recorded beside it in a comment (as `W_J2_SHARE` at
`test_learned_rule_intermediate.py:74-75`). Near-zero comparisons use a named floor, never
`atol=0`. Fixtures are the shipped ones: `test_optimal_rule_sensitivity.py:703-751` (`_study`,
`_replay_fit`, `_perturbed`, `_relearned`), `test_learned_rule_intermediate.py:145-167` and
`:875-913` (`cde_tmle`, `fit_cde`, `strong_z_frame`, `_strong_z_placebo_values`), and
`test_learned_rule_optimal_compositions.py:268-318` (`_method_level_pair`, `PAIRS`).

### 4.1 (f4a) strata, in `tests/unit/test_optimal_rule_sensitivity.py`

- W-f4s1. Anchor: the zero cell of the marginal and of each stratum alias equals the stored
  estimate, and a manual relearning refit on the fit's folds and seeds reproduces each exactly.
- W-f4s2. Every nonzero cell of each alias equals the same alias of the manual relearning refit
  of its perturbed table with the rebuilt known mechanism (`abs=1e-12`), at `repeats=1` and
  `repeats=2`.
- W-f4s3 (the stratum mask, nonzero). In one refit the marginal cell equals the share mixture of
  the stratum cells (`1e-12`), and the two stratum cells differ by more than a declared margin
  of 0.01, so a replay that read the marginal for a stratum alias fails. The margin is half the
  smallest gap observed in probe 3, where the two stratum cells of the four cells differ by
  0.032, 0.064, 0.055 and 0.023. Those values are recorded beside the constant, and the margin is
  re-derived from the witness fixture's own observed gaps if the fixture differs from probe 3's.
- W-f4s4 (one rule per fold). The refit's fold rules are one set shared by the strata, equal to
  the manual refit's, and differ from the fit's on more than 2% of entries (the relearning
  witness of `:767-777`).
- W-f4s5 (the population). A stratum cell's `target_population_fraction` and induced association
  are computed on the stratum's rows (`_baseline_population`, `_simulated_confounding_request.py:711-741`)
  and differ from the marginal cell's.
- Mutation controls: a replay that froze the rules (the frozen validator) fails W-f4s2 by more
  than a declared margin on a flipped cell; a replay that redrew the folds fails it too.

### 4.2 (f4b) comparators, in `tests/unit/test_optimal_rule_sensitivity.py`

Fits: `OptimalRuleContrast(against=(Static(1), Static(0)))`, one with a known `Stochastic` plan
and `NaturalCourse()`, and `known_regimes_strata`, all study-identified, known $g$ supplied.

- W-f4r1. Anchor and manual refit for every alias, as W-f4s1.
- W-f4r2. Each nonzero cell of each alias equals the manual relearning refit with frozen
  comparators (`1e-12`), at `repeats=1` and `repeats=2`.
- W-f4r3 (the contrast's sign and columns). In each cell the contrast equals the rule cell minus
  the comparator cell of the same refit (`1e-12`); the rule cell and each comparator cell differ
  by more than a declared margin, so a column swap fails; a fit with `reference=` naming the rule
  reverses the sign of every contrast cell.
- W-f4r4 (the comparators are frozen). The replay estimator's comparator columns equal the
  stored ones bit for bit; a `Stochastic` comparator whose callback returns a different array on
  its second call is refused with R5 before any draw (mutation control of the freeze).
- W-f4r5 (the rule is relearned). The refit's learned column differs from the fit's on more than
  2% of entries; the frozen-rule replay of the same cell moves the rule and contrast cells by more
  than a declared margin, while the comparator cell equals the manual refit's at `abs=1e-12`.
  Under `simultaneous=False` each column is targeted on its own, so the comparator cell does not
  read the rule. If the implementation probe shows a difference above `1e-12`, diagnose it as a
  defect; do not set a floor.
- W-f4r6 (the natural course). The contrast with the natural course equals the relearned value
  minus the weighted mean of the cell's perturbed outcome (`1e-12`), and moves at an outcome-only
  cell by more than a declared margin (nonzero). `ey_natural_course[...]` raises R2 before any
  draw (`forbid_draw_and_refit`), and its capability row reads the same text.
- W-f4r7 (seeds for every alias). On an unseeded fit with a random-forest outcome learner, the
  refit a cell runs for `ate_optimal_rule[...]` and for `ey_known_regime[...]` carries
  `frozen_seeds` equal to the repeat seeds, and rerun on the unperturbed table reproduces the
  stored estimate exactly (the spy pattern of `:794-842`). Mutation: the 415fca9 condition
  (`key.estimand == "ey_optimal_rule"`) fails the spy for the contrast alias.
- Defect witness: the `NaturalCourse()`-only fit of probe 2 replays its contrast instead of
  raising "inconsistent optimal-rule parameter metadata".
- W-f4r8 (the reading follows the fit, review finding 7). On the (f4b) fit the surfaces of
  `ey_known_regime[always 1]` and `ate_optimal_rule[learned rule vs always 1]` carry the
  `optimal_rule_reading` note and population line and not `learned_rule_reading`, and their
  `rule_replay` is `"relearned"`. The same holds for the strata and level aliases of 4.1 and 4.4.
  Mutation: routing a comparator alias of an optimal fit to the frozen validator gives
  `rule_replay == "frozen"` and the wrong note, and this test fails.

### 4.3 (j4a) frozen at a level, in `tests/unit/test_simulated_confounding_learned_rule.py`

Fit: `LearnedRuleValue(intermediate=z)` at both levels (the `_method_level_pair` setting), plus
one beside `Static(1)`.

- W-j4f1. Anchor equals the stored estimate; a manual frozen refit at level $z$ on the fit's folds
  and seeds reproduces it exactly.
- W-j4f2. Each nonzero cell of the intermediate and outcome axes equals the manual frozen refit at
  level $z$ of its perturbed table (Z flipped by the published flip, Y moved, A identical)
  (`1e-12`).
- W-j4f3 (moves with the latent, nonzero). An intermediate-only cell (intermediate 0.2, outcome 0)
  moves the estimate by more than a declared margin, and reports
  `induced_intermediate_association` above a declared floor.
- W-j4f4 (the rules are the level's). The refit keeps every row's level-$z$ rule and the folds. A
  relearning refit changes the level's rules on more than 2% of entries and the cell by more than a
  declared margin (mutation). Replaying with the other level's frozen rules, built by hand past the
  validator, misses the cell by more than a declared margin: the planted fixture's two levels'
  rules differ on a quarter of the rows (`test_learned_rule_intermediate.py:326-337`).
- W-j4f5 (the guard). A record whose `intermediate_level` disagrees with the fit's level is refused
  as `invalid_declaration` before any draw.
- W-j4f6. A nonzero treatment strength raises R1 before any draw.
- W-j4f7 (seeds, the frozen replay). The spy of W-f4r7 on an unseeded frozen level fit: the refit
  carries `frozen_seeds`; without them it does not reproduce the stored estimate (mutation).
- W-j4f8 (fold weights at a level, review finding 8). On folds of 81 and 80 rows (the shipped
  witness, `validation-methods.md:2042`) the level cell equals the mean of the fold values and
  not the row-weighted mean.

### 4.4 (j4b) relearned at a level, in `tests/unit/test_optimal_rule_sensitivity.py`

Fit: `OptimalRuleValue(intermediate=z)` at both levels, and `OptimalRuleContrast(against=(Static(1),),
intermediate=1.0)`.

- W-j4o1, W-j4o2 as W-j4f1, W-j4f2 with a manual relearning refit at the level.
- W-j4o3 (relearned, nonzero). At a flipped-$Z$ cell the refit's level-$z$ rules differ from the
  fit's on more than 2% of entries; the frozen-rule replay of that cell misses it by more than a
  declared margin.
- W-j4o4. R1 on a treatment strength.

### 4.5 (f4c) frozen beside comparators, in `tests/unit/test_simulated_confounding_learned_rule.py`

`LearnedRuleContrast(against=(Static(0), offer))` and `(NaturalCourse(),)` (the sweep fixtures at
`_capability_sweep_support.py:1293-1311`): anchor, manual frozen refit of every alias, the
contrast identity and column-swap margin of W-f4r3, the freeze of W-f4r4, R2, and R4 at
`repeats=2`. Also:

- W-f4c-fold (review finding 8). On folds of 81 and 80 rows, the frozen rule's cell and the
  contrast cell beside `Static(0)` equal the mean of the fold values, not the row-weighted mean.
- W-f4c-read (review finding 7). Every alias of these fits, `ey_known_regime[...]` and
  `ate_learned_rule[...]` included, carries `learned_rule_reading` and not
  `optimal_rule_reading`, with `rule_replay == "frozen"`.

### 4.6 (j4c) the placebo, in `tests/unit/test_learned_rule_intermediate.py`

Replace `TestThePlaceboWithAnIntermediate` (`:916-951`). Add a second law,
`strong_z_confounded_frame`, with $W_1$ moving $Z$ strongly (for example
$\mathrm{logit}\,P(Z = 1) = 0.2 + 0.6A - 1.5W_1$) so that $\theta_z$ differs from the unadjusted
$E(Y \mid Z = z)$; on the shipped strong-$Z$ law they are only 0.016 and 0.008 apart (probe 7).

- W-p1 (the exact law, nonzero). On each law, by the quadrature helper, $|\theta_z - E[Y]| > 0.1$
  at both levels (kept from `:919-922`), $|\theta_0 - \theta_1|$ above a declared margin, and on the
  confounded law $|\theta_z - E(Y \mid Z = z)|$ above a declared margin (target 0.05).
- W-p2 (the reference is the derived TMLE). `level_reference` equals the estimate for level $z$
  of a manual `TMLE` fit on $(W, Z, Y)$ with the fit's learners, folds and seed, bit for bit. It
  is checked at both levels, under the fold-evaluated and the stacked report, with weights, and
  for each stratum alias of a stacked stratified fit. Two more cases come from review finding 1.
  One is a fit whose A is coded `("control", "treated")`: the reference reads Z's label, not A's.
  The other is a three-arm A at a level: the derived build does not raise. In both the derived
  design carries Z's name and levels and no restriction from A.
- W-p3 (the reference is consistent). At $n = 20{,}000$ with correct parametric learners the
  reference is within 3 of its own SEs of $\theta_z$ at both levels (probe 7 has 0.290 against
  0.295 at $n = 2{,}000$). Mutations, each failing by more than a declared margin: $E_n[Y]$;
  the unadjusted mean of $Y$ on $Z = z$ (confounded law); the other level's reference; the
  unweighted reference on the weighted fit; the marginal reference for a stratum alias.
- W-p4 (the reference's direction, a single-seed witness; not calibration). On the strong-$Z$
  law at $n = 2{,}000$ with 20 draws and a fixed seed, the reading's `t` lies in $[-3, 3]$ at both
  levels, and the same draws read against $E_n[Y]$ give $|t| > 10$ (probe 7: $|t| \approx 50$).
  `passed is None`, the `expectation` names the estimated reference, and the detail and condition
  line carry the sentence of section 3.5. A negative check confirms the detail contains no
  sentence about the `t`'s law or degrees-of-freedom reference beyond the shipped
  `_placebo_detail` wording.
- W-p5 (aliases). The placebo runs on `ey_learned_rule[...]`, `ey_known_regime[always 1]` beside
  it, `ey_optimal_rule[...]` and each stratum alias, each against its own reference; the contrast
  still reads 0 (`:940-945`), and a fit without an intermediate still reads $E_n[Y]$
  (`:947-951`).
- W-p6 (R3, review finding 5). Two cases, each raising R3 before any permutation
  (`forbid_draw_and_refit`) with the capability row reading the same text:
  - The build source. A derived design that `CausalData.from_arrays` refuses, for example a
    stratum with no row at $Z = z$ that the level fit still admits. Find it by probe and record
    it.
  - The preflight source. Before writing it, probe for a configuration that the level fit admits
    and that the derived estimator's `_refit_configuration_refusal` (`tmle.py:4234`) refuses, and
    record what was tried. If none exists, this source is defensive. Mark it so in the docstring
    and test it by patching the preflight to return a refusal, as other defensive rows are
    tested.
- W-p7. The default `refute(result, estimand=...)` on a level now runs its three default tests
  (replaces `:933-935`).

### 4.7 Tests that change with the removed refusals

`test_optimal_rule_sensitivity.py:853-899`, `test_learned_rule_optimal_compositions.py:79-80`
and `:1057-1070`, `test_learned_rule_optimal.py:778`, `test_learned_rule_intermediate.py:700-709`,
`:808-817` and `:916-951`, the rule-name pins of `_FIT_WIDE_RULES` in
`test_simulated_confounding.py:2236-2238` and `:2281-2282`, and the `refute` request-rule order pin
that names `learned_rule_placebo` (`test_capability_row_predicates.py:612`).

### 4.8 Checks before handoff

`pytest -q -n auto --dist loadgroup` on the files above plus `tests/unit/test_capability_row_sweep.py`,
`tests/unit/test_capability_row_predicates.py`, `tests/unit/test_sweep_coverage.py`,
`tests/unit/test_plotting_result_matrix.py`, `tests/unit/test_documentation_api.py` and
`tests/unit/test_registry.py`; `nox -s docs`; `python -m tests.prose`; `python -m tests.docs_impact`.
No notebook or callback changes, so the `slow` tier is not needed.

## 5. Studies

No registered study. The rule: a registered study carries an interval or another repeated-sampling
claim (`roadmap.md` Eligibility, "its own evidence"; `method-benchmarking.md:436`). This plan adds
none:

- A replay cell is one estimate on one perturbed table and carries no interval. The shipped
  frozen replay (`validation-methods.md:2036-2042`, `test_simulated_confounding_learned_rule.py`)
  and the shipped relearning replay (`validation-methods.md:2056-2061`,
  `test_optimal_rule_sensitivity.py:758-899`) shipped on exact witnesses with no study, and the
  first X11 plan recorded that choice (`rows/X11/plan.md`, section 5). The new cells are those
  replays on more aliases, so exact witnesses (a cell equals a manual refit, with mutation
  controls) are the evidence the rule asks for.
- The placebo of a learned-rule fit prints no verdict: a verdict needs rung `L2`, which only a
  registered refuter-calibration row gives, and no row covers a learned-rule fit
  (`validation-methods.md:3884-3897`). The level placebo keeps that status. Its `t` is printed as
  a descriptive statistic, and nothing printed or documented states its null law (review finding
  2). A sentence that the `t` keeps its $t_{R-1}$ law would be a large-sample claim, and it waits
  for a registered refuter-calibration row (open question 4). The review's 40-dataset pilot
  (section 2.3) shows that one probe cannot carry such a claim. Section 2.3 is the design reason
  for an efficient reference, and W-p2 to W-p4 are exact or single-seed witnesses of the
  reference.

Study CPU-hours: 0. Fast-tier cost: about 25 new fits of 400 to 2,000 rows (0.1 to 0.3 s each,
probe 7) plus one $n = 20{,}000$ reference fit and about 120 placebo refits; under two CPU-minutes
in total.

The X11 header (`roadmap.md:877-878`) says each part needs "its own contract, witnesses and
registered study". Open question 2 proposes the wording that matches the Eligibility rule.

## 6. Plots and assessment

### 6.1 Per operation

Fits affected: the learned-rule value and the value of the optimal rule at a level, beside
comparators, and with strata, each study-identified (engine fits differ only where noted).

| operation | after this plan |
| --- | --- |
| `simulated_confounding` | supported on the compositions of section 1.1 (tests 4.1 to 4.5). Refused: R1 (`implementation_gap`, F15), R2 (`invalid_declaration`), R4 (`different_estimand`), R5 (`invalid_declaration`); an engine fit keeps "needs identification metadata" (`invalid_declaration`) |
| `refute`: `placebo` | supported at a level, descriptive (4.6). R3 carries the derived fit's reason. Without an intermediate, unchanged |
| `refute`: `random_common_cause`, `subset`, `bootstrap_stability`, `bootstrap_measurement_error` | unchanged: they already run at a level with the frozen rules (`test_learned_rule_intermediate.py:867-872`) |
| `refute`: `negative_control_outcome` | unchanged: a level has no fixed null, `_refuse_no_effect_null`, `invalid_declaration`. A contrast runs |
| `refute`: `dummy_outcome`, `simulated_outcome`, `plasmode` | unchanged: refused, a learned rule has no generated truth (`validation-methods.md:3403`, `implementation_gap`, X82) |
| `refute`: `future_treatment` | unchanged: longitudinal only |
| `omitted_confounding`, `robustness_value`, `elements`, `contour`, `benchmark` | unchanged here. At a level, beside comparators (optimal) and with strata they refuse with `implementation_gap`, X11 (n2), the parallel plan's scope |
| `evalue` | unchanged: `implementation_gap`, F27 |
| `missingness`, `tipping_gamma` | unchanged: `implementation_gap`, F27 |
| `marginal_bounds` | unchanged: refused, not an arm mean |
| `support`, `nuisance_models`, `score_equations`, `truncation_curve`, `corrections` | unchanged: the fits do not change |
| `assess()` | runs the rows above; at a level its default `refute` now runs the placebo |
| `plotting.confounding` | draws each new surface, including the intermediate axis (`plotting/_confounding.py:790-801`, `:973-975`); one test per surface kind (`confounding(surface).axes`, as `test_optimal_rule_sensitivity.py:847-851`) |
| `plotting.sensitivity` | unchanged: `TypeError` on a surface, as on every surface (asserted beside the draw test) |
| `forest`, `curve`, `influence`, `overlap`, `weights`, `balance`, `learners`, `calibration`, `repeats`, `bootstrap` | unchanged: they read the fitted results, which do not change. No plot reads a `RefutationResult` |
| `targeting`, `zipper`, `notes` | unchanged: other inputs |

### 6.2 Capability sweep (`tests/unit/_capability_sweep_support.py`)

- New kinds: `optimal_rule_strata_study` (`OptimalRuleValue()` on `PointTreatment(strata=("W2",))`),
  `optimal_rule_level_study` (`OptimalRuleValue(intermediate=0.0)` on the `fit_learned_rule_level`
  design, `:535-570`) and `optimal_rule_natural_course_study`
  (`OptimalRuleContrast(against=(NaturalCourse(),))` through `_learned_contrast_study`,
  `:1273-1290`). Each is `_kind(..., *_LIVE, "simulated_confounding")`, with the grid supplied the
  way the continuous-survival kinds supply theirs (`:3391-3401`); confirm with `sweep_arguments`
  (`:3612-3631`).
- Changed kinds: `learned_rule+level` (`:3171`) and `optimal_rule_contrast_study` (`:3353`) add
  `"simulated_confounding"` to their must-run rows; under (f4c) so do `learned_rule_contrast_study`
  and `learned_rule_natural_course` (`:3349-3350`). Update the comments at `:3170` and `:3351-3352`.
- Mutation M3 (`:3898-3972`): remove `learned_rule+level` and `optimal_rule+intermediate` from its
  `fails_on` set (`:3945-3950`), because their default `refute` now runs.
- `OPTIMAL_RULE_KINDS` (`:3848`) picks up the new `optimal_rule_*` kinds by prefix; M1 (`:3858-3879`)
  then expects them to fail as every optimal kind does. M8 (`:4001-4053`): the bound refuses on the
  three new kinds with (n2), so add them only if the sweep shows the benchmark row reads available
  under the identity gate. Record what the sweep shows in the implementation notes.

### 6.3 Plot result matrix

`tests/unit/test_plotting_result_matrix.py` pins plots per fitted-result family. No result class
or family is added and no fit changes, so it needs no entry; the surfaces are drawn in the tests of
section 4.

### 6.4 What is added

Result classes: none. New fields: `SimulatedConfoundingResult.rule_replay`, a public field
documented under the class's `Parameters` (section 3.6), and the private
`_ValidatedRequest.rule_replay`. Fitted methods, target families, estimands and support-key values:
none. The placebo reading's rung stays descriptive.

## 7. Docs

- `docs/technical-reference/validation-methods.md`: the "Learned rules" replay paragraph and table
  (`:2022-2042`, a level and comparators, seeds, (f4c)). Its witness table (`:2036-2042`) gains
  the seed witness (W-j4f7) and the (f4c) fold-weight witness; "The value of the optimal rule" paragraph
  and table (`:2044-2061`, strata, comparators, a level, the new witnesses); the stops sentence at
  `:2279-2281` (drop `optimal_rule` and `learned_rule_level`); the `learned_rule_comparators` row at
  `:2298` (removed under (f4c)); the refusal rows at `:2326-2327` (removed) and new rows for R2
  and R5; the learned-rule refute paragraph at `:3962-3968` (the level reference, its condition,
  the descriptive reading). The paragraph says what the reference is and that the reading is
  descriptive. It may give section 2.3's argument as the reason for choosing an efficient
  reference, labelled a design argument under the rate conditions. It states no law for the `t`
  (review finding 2).
- `docs/technical-reference/point-treatment-tmle.md`: the optimal-value `simulated_confounding` row
  at `:2436`; the intermediate table rows at `:2598-2599`.
- `docs/technical-reference/scope-and-refusals.md`. In row `:113`, drop "the placebo and
  `simulated_confounding` of a level with `intermediate=`" and the matching sentence. In row `:116`
  (the value of the optimal rule), drop "`simulated_confounding` beside known regimes, with strata
  or with an intermediate" and "The replay ... does not rebuild known regimes, strata or a level of
  an intermediate". In `:1054-1063`, drop the learned-rule and optimal-rule compositions from the
  fit-wide stops. Edit rows 113 and 116 together with the (n2) plan, which edits the same rows.
- `tests/unit/_capability_sweep_support.py:540`: the `fit_learned_rule_level` docstring no longer
  says `simulated_confounding` "refuses the level by name (X11 (j4))".
- `docs/technical-reference/evidence.md`: the rows for `test_learned_rule_intermediate.py`
  (`:206`), and rows naming the replay witnesses in `test_optimal_rule_sensitivity.py` and
  `test_simulated_confounding_learned_rule.py`.
- `docs/user-guide/learned-rules.md`: `:200-207` (where the replay of the optimal value runs) and
  `:271-285` (the placebo and `simulated_confounding` at a value of the intermediate now run; say
  in plain words what the placebo compares against at a held value). Data-scientist page: plain
  words, a link to the owning technical page instead of a list of cases.
- Docstrings: `simulated_confounding` (`simulated_confounding.py:1855-1860`), the two validators,
  `_placebo_null`, `_learned_rule_reference`, the new module.
- `docs/roadmap.md`: remove rows (f4) (`:888`) and (j4) (`:890`); drop (f4) and (j4) from the
  header list (`:877`) and from the readiness cell of the main grid (`:114`); rewrite the sentences
  at `:1012-1013` ("The placebo and the simulated confounding of a level are part (j4)") and the
  optimal-value paragraph's replay sentence (`:1045-1046`) as shipped prose; `:2540` keeps "(i2)
  to (n2)" only if still accurate, else list the parts. X11 stays: parts (b2), (c2), (c3), (c4),
  (d2), (f2b), (i2), (j2) and (n2) remain.
- `docs/roadmap-delivered.md`: a row "X11 parts (f4) and (j4)" linking the roadmap at the last
  commit that holds them.
- `tests/docs_map.py`: the new module joins the validation area.
- Run `python -m tests.docs_impact --worktree --body-file <draft>`, `python -m tests.prose`, judge
  each finding, `--update` the ledger.

## 8. Order of work, PR split, dependencies

One cleverly-tmle PR for (f4), (j4) and (f4c). They share `_simulated_confounding_request.py`,
`_simulated_confounding_learned.py`, one dispatch, one fit-wide rule table and the same docs
tables, there is no study to wait for, and splitting would make the second PR re-edit every
first-PR line. Commits, in order:

1. The shared learned-rule validator, the comparator freeze, the seed condition and
   `rule_replay`; remove the (f4) refusals; tests 4.1, 4.2 and the R2 path.
2. The level: `check_only_declared_axis`, the level guard; remove `_refuse_learned_rule_level`
   and the intermediate branch; tests 4.3, 4.4.
3. (f4c), if open question 1 lands here; tests 4.5.
4. The placebo reference module and `refute.py`; tests 4.6.
5. Sweep kinds and mutations (6.2), pins (4.7), docs (section 7), roadmap.

Dependencies. The (n2) plan edits the same docs rows (`scope-and-refusals.md:113`,
`point-treatment-tmle.md:2435-2436` and `:2597`, the X11 paragraphs of the roadmap) and the M8 set
of the sweep; whichever PR lands second rebases those lines. Neither PR's code depends on the
other's. No other row is a dependency.

The 0.2.9 release thread: this work touches no notebook and no callback, so it does not affect the
release's notebook runs and needs no `slow` tier run. `treatment-rules.ipynb` calls
`simulated_confounding` on a fixed-regime contrast and `assess()` on a learned-rule value with no
comparator and no intermediate, whose rows do not change. It can merge before or after the
release.

## 9. Open questions

1. **Who owns `_refuse_learned_rule_comparators`** (`_simulated_confounding_request.py:388-418`)?
   It refuses the frozen replay of a learned-rule value beside comparators and cites X11 (n2), but
   (n2)'s row holds only bound work. Recommendation: this plan owns it as (f4c), because it is a
   replay built from the same freeze as (f4b); the (n2) plan should leave it alone, and its text's
   citation goes away with it. The review agrees. The coordinator tells the (n2) plan's author,
   so that neither plan edits the refusal.
2. **The X11 header** (`roadmap.md:877-878`) asks every part for a registered study. Recommendation:
   reword to "its own contract and witnesses, and a registered study for each interval or other
   repeated-sampling claim", matching Eligibility, since (f3)'s replay already shipped without
   one and this plan's parts carry no such claim. The PR body says that a roadmap rule is
   reworded.
3. **The frozen replay's seeds.** The plan makes every learned-rule replay pass the fit's repeat
   seeds (section 1.1), which changes the shipped frozen replay on an unseeded fit with a
   stochastic learner: its cells stop carrying learner-seed noise. Recommendation: adopt it; the
   frozen replay already freezes the folds for the same reason, and the docs' "keeps the fit's
   folds" becomes "folds and repeat seeds". The review verified it: with the seeds, an unseeded
   random forest reproduces the stored estimate exactly, and without them it moves by 6.4e-4.
   Record it as a behaviour change in the next release's notes.
4. **A verdict for the learned-rule placebo.** No refuter-calibration row covers any learned-rule
   placebo, with or without an intermediate. Recommendation: no verdict in this row. A verdict is
   a new repeated-sampling claim for every learned-rule placebo, a refuter-calibration study's
   subject, and the level placebo should not be the only learned-rule placebo with one. By the
   same rule, the level placebo prints no law for its `t` (review finding 2).
5. **Readings for the local research thread.** Closed in rev 2: the review found none needed,
   because the arm-mean influence function and its product remainder are the shipped `ey`
   contract. The rev 1 text follows for the record. (Not blocking:) (a) van der Laan and Rubin (2006),
   DOI 10.2202/1557-4679.1043, Section 4.2, to confirm that the remainder of the reference TMLE is
   the product form section 2.3 states; (b) a published statement of the efficient influence
   function of $E_W E(Y \mid Z = z, W)$, for example van der Laan and Rose (2011), *Targeted
   Learning*, DOI 10.1007/978-1-4419-9782-1, the chapter on the treatment-specific mean.
   Recommendation: proceed without waiting; the reference is the shipped `ey` arm mean applied
   with $Z$ as the treatment, so its curve is the one the shipped fit already uses.
6. **The reference's report.** The plan fits the reference under the fit's own report
   (`cv_evaluation`) and targeting scheme. The pooled cross-fitted TMLE is equally efficient.
   Recommendation: mirror the fit, so the reference and the draws share folds and construction and
   differ only in the treatment part.
7. **The treatment axis at a level.** The roadmap's (j4) text says the replay "would ... flip the
   treatment or the intermediate". The shipped controlled-direct-effect surface refuses a treatment
   flip (F15) because the latent would then confound the intermediate by an unnamed path.
   Recommendation: keep F15 at a level; (j4) ships the intermediate and outcome axes.

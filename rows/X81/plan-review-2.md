# X81 plan review 2

**Verdict: amend then implement.**

Read: `rows/X81/plan.md` rev 2 at plans `17c5735d` (plan commit `cd0f5ba`), with
`git diff 4a8d9a7 cd0f5ba -- rows/X81/plan.md`, review 1 (`rows/X81/plan-review.md`) and its
remediation table, and `rows/X81/sources.md`. Code at cleverly-tmle `197a7f5c`. Only the sections
the remediation touched were re-reviewed (Summary, 0, 1, 2.3, 2.4, 3.1, 3.3, 3.4, 4.3, 4.4, 5, 7,
9).

Counts: blocker 0, major 1, minor 6, nit 2.

Scripts this review cites are in `rows/X81/proto/`: `review2_shift.py`, `review2_timing.py`,
`review2_paired.py`. Each command below was run from `/home/user/cleverly-tmle` with
`.venv/bin/python`.

## Review 1 findings

| finding | fix verdict | note |
| --- | --- | --- |
| 1 (major) Lemma 2 covers only bounds that do not bind | **right, mostly complete** | The widened rule ("does not clip $g_0$", touching included) is correct; I checked it below. The derivation in 2.4 covers only the $g$ factor of $R_1$-$R_3$ (new finding 3). 5.3 overstates what the calibration cells measured at a touching pair (new finding 4). Section 0, Q6, the 2.4 attribution, the PR 4 docstring and the 5.3 disclaimer are fixed as asked |
| 2 (major) natural-course `truncation_curve` refusal | right and complete | The rule and the `truncation_axis` change are dropped. 4.4 item 6 pins the shipped refusal, a `par`/`paf` witness and the flat complete-data curve. `_closed_form_only` (`iptw.py:1056-1064`) is as quoted |
| 3 (major) `adaptive-iptw-repeats` sizing | **right in substance; two gaps** | The 2,000-draw input, the joint bootstrap and R = 8,400 reproduce exactly. The pilot is informative. But the declared red-cell reading departs from the guide (new finding 1), the pilot's "R stands" tolerance is too loose for sizing (new finding 2), and the rule is a variant of the shared one, not that rule (new finding 6) |
| 4 (minor) reduced-regression seed | right; test needs one change | 2.3 and 3.3 state the convention, and the anchors are correct (`iptw.py:1520-1524`, `tmle.py:5952-5973`, `drtmle.py:733-740`, `1600-1607`). The stochastic case of 4.3 item 2 cannot be built as written (new finding 5) |
| 5 (minor) counter has no `only=` | right and complete | `FitCounter.cross` is at `src/cleverly/_planned_fits.py:868-878` and `count_cross_fit` at `660`. 3.1 names the module correctly |
| 6 (minor) part (a) source wording | right and complete | |
| 7 (minor) Q1 rewrites the acceptance line | right; Q1 is incomplete | No PR rewords the line. Option (ii) does not say what each study would need (new finding 7) |
| 8 (minor) `rm_cf_d__untargeted` power | right and complete | Reproduced (below): displacement 1.1103, ratio 1.2348, so 0.899 SD |
| 9 (minor) docs list | right and complete | Section 7 adds the `adaptive-iptw.md` rows, the WP302 entry, the p. 6 remark and the two print errors |
| 10 (nit) 0.926 | fixed | |
| 11 (nit) repeated rows' kinds | fixed | 3.3: `point` and `wald` only |

`necessity_table()` check for finding 8:

```
$ .venv/bin/python -c "import sys; sys.path.insert(0,'.'); from tests.unit import test_adaptive_iptw_study_design as t; tab=t.necessity_table(); print({k: tab[k] for k in tab if 'rm' in k})"
{'rm_d': {'displacement': 1.1102860360898046, 'targeted_b': 1.847927479277592e-13, 'ratio': 1.2347609686215046, 'exact_variance': 0.47340914728041705, 'n': 3000}}
```

## Checks

**Part (c): the touching-bound derivation.** It is correct, with the gap of finding 3.

- Treatment factor, $g$ estimated, $l = \inf g_0$. Clipping to $[l, u]$ projects onto an interval
  that contains $g_0(W)$, so $\lvert \operatorname{clip}(g_n) - g_0 \rvert \le \lvert g_n - g_0
  \rvert$ row by row. This includes the rows where $g_n < g_0 = l$, which the clip moves *toward*
  $g_0$. The same holds for the final clip of the tilt, and $\operatorname{clip} \ge l$ gives the
  p. 6 condition with $\delta = l$. The $\bar g^*_n - \bar g_0$ factor of $R_1$-$R_3$ therefore
  keeps its rate.
- I also checked the point at the influence-curve level, for a known mechanism that touches $l$
  on a set $S$. The bounded score $F(\epsilon)$ is kinked at 0. Where $\epsilon H < 0$ on $S$,
  those rows drop out of both $F'$ and $\psi'(\epsilon) = -P_n[I T (1 - g) H / g]$. With
  $H = H^r_0$, $E[\psi'] / E[F'] = 1$ on any row subset, because both are
  $E[Q^r{}^2 (1 - g)/g \cdot 1_{\text{subset}}]$. So $\psi^* - \psi(0) \approx -P_n H^r_0 (A -
  g_0)$ from either side: the influence curve is unchanged at a touching bound. The plan does not
  need this argument, but it confirms the claim.
- Composite (`mechanism=True`). `composite_mechanism` clips each factor separately
  (`composite.py`, `composite_mechanism`), and `composite_bounds` takes the floor as the product
  of the factor floors. A product of unclipped true factors therefore lies inside the product
  bounds, and the same projection argument applies. No finding.
- Labels. A known complete-data curve never evaluates a clipping pair. The default grid omits it,
  and an explicit one is refused (`positivity.py:1599-1615`). `_moved_known_count`
  (`positivity.py:1727-1738`) uses `Propensity.truncate`'s mask `bound(v) != v`
  (`_nuisance.py:300-313`), so a touching value counts as unmoved and is admitted, as 2.4 says. A
  weighted `"sample"` declaration skips the omission (`divides_by_declaration`,
  `data/known_mechanism.py:379-402`), but that fit is an estimated-mechanism fit and reports no
  interval. Every estimated-mechanism point reports plug-in columns only. The package cannot tell
  whether an estimated $g$ is clipped, so a per-point label cannot exist. The docstring and the
  5.3 disclaimer carry the descriptive reading. No finding beyond 4.
- The 4.4 item 4 witness is a real implementation witness. It forces the bounded branch (a row of
  the targeted mechanism sits at the bound), checks the bounded score, and builds the SE longhand
  at the clipped tilt, with a mutation that fails. It cannot witness the asymptotic claim, and the
  plan should not call it that (finding 4).

**5.1 sizing.** `repeats_sizing.py` reproduces every number the plan quotes:

```
$ .venv/bin/python /home/user/cleverly-beta-plans/rows/X81/proto/repeats_sizing.py
readings: min 0.9695 max 1.0246; bootstrap SD 0.0149-0.0174 (model c/sqrt(2P) = 0.0169)
effective independent cells (sum ev)^2 / sum ev^2 = 3.5 of 20
pairs with ratio-estimate correlation > 0.98: 26
distinct estimands: 9; tau REML 0.0000, REML 80% upper 0.0002, floor at k=4 0.0185; tau used 0.0185
posterior means: min 0.9801 max 1.0061; pooled mu 0.9960
 6000          0.891     0.957 |           0.550  |              0.949 | 0.885
 6400          0.906     0.962 |           0.580  |              0.965 | 0.923
 8400          0.951     0.979 |           0.689  |              0.995 | 0.991
chosen R (arm-pooled predictive, family >= 0.95, cells >= 0.90): 8400
expected red calibration rows at R=8400: 0.116; P(at least one) 0.049
coverage leg at R=8400: min cell pass 0.9828
99% half-width of an SE ratio at R=8400: 0.0218; a row passes up to a point reading of 1.0482
```

(rows abridged.) The bootstrap covariance is the right input, because all 20 cells are read on
the same 2,000 frames. The per-cell bootstrap SD (0.0149-0.0174) agrees with the model SD 0.0169.
The 2,000-draw input meets the guide's condition that the predictive SD be well inside the band
(0.016 against the 0.07 half-band). The shared rule's per-arm screen (half-width
$2.576 \cdot 0.0169 + 0.01 = 0.0535$) and its `OFF_MEAN` test ($\lvert 0.996 - 1 \rvert < 0.015$)
both pass. The plan does not state them (finding 6).

**The "1.02" reading.** The "expected reading" bullet (1.00-1.04 on the 1.017-1.025 cells) moves
no margin: the band stays [0.93, 1.07], and such a row passes at R = 8,400 whatever the bullet
says. The red-row bullet is the problem (finding 1). Both are declared before the run.

**Budget.** The arithmetic is right: $8400 \cdot 6.6 + 400 \cdot 6.6 + 800 \cdot 3.16 + 1600
\cdot 2.66 + 400 \cdot 3.8$ s = 18.4 h, and $1.5 \times 18.4 = 27.6$, declared as 28. The smoke
timings were wall-clock with threads unpinned. Re-timed at one thread:

```
$ OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 .venv/bin/python /home/user/cleverly-beta-plans/rows/X81/proto/review2_timing.py
targeted  arms    wall 1.63s cpu 1.63s threads=1
targeted  regimes wall 2.20s cpu 2.19s threads=1
one_step  arms    wall 1.44s cpu 1.43s threads=1
one_step  regimes wall 1.99s cpu 1.99s threads=1
```

That is 7.26 s per `pd_repeats` draw instead of 6.6 s, so about 20.1 CPU-h of work. The declared
28 h still covers it (1.4×). No finding.

**The paired pilot.** The pilot is informative. It refits the gate's own frames, so data noise
cancels in the paired difference:

```
$ .venv/bin/python /home/user/cleverly-beta-plans/rows/X81/proto/review2_paired.py
ate: sd(psi5-psi1)/mean se1 = 0.0294; mean(se5/se1)-1 = +0.00028; sd(se5/se1) = 0.00380; corr(psi1,psi5) = 0.99964
ey1: sd(psi5-psi1)/mean se1 = 0.0278; mean(se5/se1)-1 = +0.00013; sd(se5/se1) = 0.00542; corr(psi1,psi5) = 0.99938
```

(16 PD frames.) With a correlation of about 0.9995 between the two estimates, the paired
SE-ratio difference over 400 frames has an SD of a few thousandths, against 0.038 for an unpaired
400-draw SE ratio. So the plan no longer sizes from a pilot whose SD is half the band; it sizes
from the 2,000-draw readings and checks the shift with a pilot that resolves about 0.005. The
pilot's *threshold* is the gap (finding 2).

**New code anchors.** These are correct: `iptw.py:1056-1064`, `1520-1524` and `1712-1740`;
`tmle.py:5952-5973`; `drtmle.py:733-740` and `1600-1607`; `_planned_fits.py:868-878` and `660`;
`positivity.py:1573-1611` and `1727-1738`; `fluctuation/mechanism.py:644-685`;
`evidence.md:548-561`; `adaptive_iptw_laws.py:453-488`; `necessity_table()`;
`canonical_adaptive_iptw.py:975-1000` (`RED_READING`); and `nc_check.py`, whose output matches
review 1. One anchor is wrong (nit 2).

## New findings

### 1. major: the declared red-row reading replaces the guide's finite-sample test with a looser one

Evidence. `guide/studies.md` "Red cells" (lines 118-120), `guide/step-prompts.md:487`, and the
gate's own `RED_READING` (`tests/studies/canonical_adaptive_iptw.py:975-978`) all say that a red
calibration row is finite-sample only when "the 99% interval of its SE ratio contains 1". Plan
5.1's reading drops that condition. In its place, (i) accepts a row whose point SE ratio lies
within 0.038 of its own single-draw gate reading.

At R = 8,400 the 99% half-width is 0.022, so a red row reads ≥ 1.048 or ≤ 0.952. Its interval
then cannot contain 1, and under the guide every red row of this study is a defect suspect. Under
(i), a row at 1.06 on a cell whose gate read 1.025 is "finite-sample" (difference 0.035 < 0.038)
and can end as an owner row. That is a 3.5% SE shift that the theory of 2.3 says the median
cannot produce (the median moves an SE ratio by well under 0.01; `review2_paired.py` reads
+0.0003 and +0.0001). So the reading lets a real defect of the repeat rule pass as a
finite-sample red. The 0.038 tolerance is also inflated by the gate reading's own noise (SD
0.017), which has nothing to do with the repeated cell.

Remediation. Adopt the guide's reading verbatim: the 99% SE-ratio interval contains 1, the
coverage condition as written, and no defect found. Keep (iii), the pilot condition, as an extra
defect-suspect trigger. If the plan wants a gate-relative reading because the gate itself reads
1.025, put it to Eric as a declared exception and do not adopt it silently. Then make the
tolerance the repeat rule's own predicted shift plus the noise of the repeated reading alone
(about $2 \times 0.0085$), not the sum with the gate's noise.

### 2. minor: the pilot lets R = 8,400 stand under shifts that undersize the family

Evidence. 5.1 says R = 8,400 stands whenever every paired-difference 99% interval lies inside
±0.02, and that the rule is rerun only otherwise. Shifting every reading by a value the pilot
tolerates:

```
$ SHIFT=0.01  .venv/bin/python /home/user/cleverly-beta-plans/rows/X81/proto/review2_shift.py
 8400          0.948     0.972 |           0.617  |              0.959 | 0.855
$ SHIFT=0.019 .venv/bin/python /home/user/cleverly-beta-plans/rows/X81/proto/review2_shift.py
 8400          0.859     0.915 |           0.438  |              0.699 | 0.194
```

(column 2 is the pooled family probability; it is 0.950 at `SHIFT=0` with 100,000 draws.) The
pilot resolves about 0.005 (Checks), so ±0.02 is four times looser than what it measures, and a
shift of that size would itself be a defect signature under H2.

Remediation. Always rerun the declared rule with $x_j$ shifted by each estimand's measured paired
difference, and take R as the larger of 8,400 and what that run returns. Make the defect trigger
a paired interval that excludes 0 by more than the predicted median shift, for example lying
outside ±0.01, rather than ±0.02.

### 3. minor: the 2.4 derivation shows the rate only for the $g$ factor of $R_1$-$R_3$

Evidence. 2.4 argues from non-expansiveness that "every rate condition that holds for the fit
holds at the bound". $R_{1,n}$ and $R_{2,n}$ also contain $\bar Q^r_{0,n} - \bar Q^r_0$ and
$H^r_n - H^r_0$, and at a bound both are built on the clipped index. They hold, but by two further
steps that the plan does not state:

- $\sigma(g_0) \subset \sigma(g_0, \operatorname{clip} g_n) \subset \sigma(g_0, g_n)$, so by
  Pythagoras $\lVert E(Y \mid A{=}1, g_0, \operatorname{clip} g_n) - \bar Q^r_0 \rVert_2 \le
  \lVert \bar Q^r_{0,n} - \bar Q^r_0 \rVert_2$.
- $1/\operatorname{clip}(g)$ is Lipschitz with constant $1/l^2$.

Both bound the remainders only in their Cauchy-Schwarz (norm-product) form. A product condition
stated directly is not monotone under the clip. The clipped fit's $\epsilon$ also differs from
the unclipped fit's, so the comparison runs through the clipped initial $g$, the refit $Q_r$ and
$\epsilon = O_P(n^{-1/2})$, not through the final clip alone. Separately, for two arms on the
simplex the clip acts on $g(1 \mid W)$ only (`_nuisance.py:303-311`), so "does not clip $g_0$" means
$l \le g_0(1 \mid W) \le u$, not the same interval for every arm. That matters for an explicit
asymmetric pair.

Remediation. Add the two steps and the norm-product form to the [derivation] bullet, and state
the two-arm condition on $g(1 \mid W)$.

### 4. minor: 5.3 says the touching-pair intervals are a configuration the calibration cells measured

Evidence. 5.3 says each curve interval "is the H2 fit at a bound that does not move it, the
configuration the `AI.known_*` calibration cells measure". Every registered cell runs
`g_bounds=(0.01, 0.99)` on laws where the bound is inert. `solve_bounded_mechanism` then returns
the unconstrained root untouched (`fluctuation/mechanism.py:677-682`), so no cell ran the bounded
branch. At a touching pair 4.4 item 4 makes that branch run by design. Touching pairs are common:
a declared design probability of 0.05, 0.1 or 0.2 equals a canned grid value
(`positivity.py:1610`). The interval there rests on the 2.4 derivation, which is sound (Checks),
and on the unit identity. It does not rest on a measurement. A direct fit at that `g_bounds` is
in the same position today, so the curve adds no new exposure, but the sentence is false.

Remediation. Reword 5.3 and the PR 4 docstring: the calibration cells measured inert bounds. At a
pair that touches the declared mechanism, the interval rests on the derivation of 2.4 and the
4.4 item 4 identity, as a direct fit at that bound does. Call 4.4 item 4 an "implementation
witness of the touching case", not a "witness for 2.4". Optionally add the influence-curve line
of the Checks.

### 5. minor: 4.3 item 2's stochastic reduced learner must be unseeded

Evidence. `resolve_learner` keeps an explicit seed and seeds only an unset `random_state`
(`learners/super_learner.py:817-860`, `seed_unset`). A "seeded `RandomForestRegressor`" as
`reduced_outcome_learner` ignores both the base seed and the draw seed. The leg "differs by more
than `1e-8` from the fit whose reduced learner takes the draw seed" therefore cannot fail as
intended, and the test would fail.

Remediation. Use `RandomForestRegressor()` with `random_state=None`, so that the resolver's seed
decides, and assert that the learner's `random_state` was unset before resolution.

### 6. minor: the sizing rule is a variant of the shared arm-pooled rule, but the plan calls it the guide's rule

Evidence. The shared rule (`tests/studies/mtp_study_tools.py:1-20`, `smallest_replicates`)
predicts each arm as the pooled mean plus $N(0, \sigma_P^2/k + \tau^2)$. It ignores the per-arm
readings, which suits small pilots. The plan instead conditions on each reading through a
correlated posterior. At the plan's own inputs the shared function gives:

```
$ .venv/bin/python -c "import sys; sys.path.insert(0,'.'); from tests.studies import mtp_study_tools as m; [print(a, m.smallest_replicates(0.996, 2000, a)) for a in (4, 9, 20)]"
4 (19200, 0.987309411937396, 0.9508550956397908)
9 (7600, 0.9946047762314862, 0.953278472056887)
20 (6000, 0.9974673320996543, 0.9511971923215985)
```

The plan's variant is the better use of 2,000-draw readings, and its R falls inside that range.
But the plan presents it as "the arm-pooled model of `tests/studies/mtp_study_tools.py`" and as
"the guide's rule", and it omits the shared rule's per-arm screen and `OFF_MEAN` defect test.

Remediation. Declare the rule as a variant: name what it changes (conditioning on the readings,
the bootstrap covariance, $\tau$'s floor at the effective $k = 4$) and why each change is
admissible. Add the screen and the `OFF_MEAN` check, both of which pass. Have the design test
record the shared function's output beside it.

### 7. minor: Q1's option (ii) does not say what each study would need

Evidence. Q1 (ii) reads "each of (c) and (d) gets a registered study before it ships". Option (i)
is fully specified: the 4.4 and 4.5 unit tests and the 5.3 reading. Option (ii) names no cells,
law, R, budget or schedule. For (c) it would be hard to specify: the only interval claim is the
known-mechanism interval at admitted pairs, and the touching case (finding 4) is the only part no
cell measured.

Remediation. Add one or two lines per part. For (c): calibration cells at a touching pair on a
PD-like law, with R from the 5.1 rule and its cost. For (d): one nonzero confounding cell per
regime key, with bias and calibration rows, its R and cost. Say which PR each would block.

### Nits

1. 5.1 says the plug-in with the correlation kept "reaches [0.95] at 6,000". It reads 0.949 at
   6,000 and first reaches 0.95 at 6,400 (the output above).
2. 2.3 cites `tmle.py:1179-1182` for "draw $r$ redraws the outer folds … from its own seed".
   Those lines are docstring text on the median and the joint refusals. The seed rule is
   `tmle.py:5852-5861` (`_repeat_draws`), used per draw at `3737-3764`.

## Remediation (plan rev 3)

| finding | verdict | section changed | note |
| --- | --- | --- | --- |
| 1 (major) red-row reading looser than the guide | adopted | 5.1 "Declared red-cell reading" | The calibration bullet is the guide's and the gate's `RED_READING` verbatim: the 99% SE-ratio interval contains 1, the coverage condition, no defect. Reading (i) is gone and no gate-relative exception is proposed. The pilot condition stays as an extra defect-suspect trigger, at $[-0.01, 0.01]$. The plan states the consequence: at R = 29,200 a red row reads beyond 1.058 or 0.942, so every red calibration row is a defect suspect. The bias and control bullets also now copy the gate's text |
| 2 (minor) pilot tolerance ±0.02 | adopted | 5.1 "The pilot …", 8 item 3 | The pilot always reruns the declared rule on $x_j + d_j$ for all 20 rows, and R is the larger of 29,200 and the rerun's R; the budget follows. A paired interval lying wholly outside $[-0.01, 0.01]$ is a defect suspect. A rerun with no R (or a failed screen or `OFF_MEAN`) stops the declaration and returns the plan to review. A uniform +0.005 shift already gives no R, which the plan records |
| 3 (minor) 2.4 derivation covers only the $g$ factor | adopted | 2.4 first bullet | Four steps: non-expansiveness, the Pythagorean step on the nested σ-fields for $\bar Q^r$, the $1/\delta^2$ Lipschitz step for $H^r$, and the norm-product form, with the chain through the clipped initial $g$, the refit $Q_r$ and $\epsilon = O_P(n^{-1/2})$. The two-arm condition is on $g_0(1 \mid W)$, and arm 0 lies in $[1-u, 1-l]$; three or more arms are clipped column by column. The influence-curve line at a touching bound is added |
| 4 (minor) 5.3 claims the calibration cells measured touching pairs | adopted | 2.4 "Intervals", 3.4 docstring bullet, 4.4 item 4, 5.3 (c), 7 (`adaptive-iptw.md` PR 4 row), Q1 | The cells measured inert bounds only. At a touching pair the interval rests on the 2.4 derivation and the 4.4 item 4 identity, as a direct fit does. 4.4 item 4 is now called an implementation witness of the touching case |
| 5 (minor) seeded reduced learner cannot fail | adopted | 4.3 item 2 | `RandomForestRegressor()` with `random_state=None`; the test asserts that it is unset before resolution |
| 6 (minor) sizing rule is a variant | adopted, by replacing the variant with the shared rule rather than declaring the variant | 5 intro, 5.1 table, "Sizing rule", "The arm count is 20", "R = 29,200", budget, placement; `rows/X81/proto/repeats_sizing.py` rewritten | `replicates_from_pilot` over the 20 rows, with the screen (0.0305 against 0.0535) and `OFF_MEAN` (0.0019 against 0.015), both passing: R = 29,200. The rule cannot express the duplicate rows (7 distinct cells), so a check with the correlation kept, one departure per distinct cell and the readings conditioned on must reach 0.95 at the rule's R. It reads 0.977, and the design test asserts it. The same check reads 0.851 at rev 2's 8,400: the variant's REML $\tau \approx 0$ came from giving `ate`, `rr` and `or` separate departures. The 7-arm application (no R) and the shared function at 4, 7, 9 and 20 arms are recorded. Budget at 7.26 s per draw: 62.2 CPU-h of work, declared 94 CPU-h, on four cloud runners |
| 7 (minor) Q1 option (ii) unspecified | adopted | 9 Q1 | Cells, law, n, R (with the no-R case), cost and the PR each study would block, for (c) and for (d) |
| nit 1 (plug-in reaches 0.95 at 6,400) | adopted | 5.1 | The sentence went with the variant's comparison columns |
| nit 2 (seed anchor) | adopted | 2.3 | `_repeat_draws`, `tmle.py:5852-5861`, used per draw at `tmle.py:3737-3764` |

Counts: 9 adopted, 0 rejected.

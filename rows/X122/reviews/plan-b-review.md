# Review of X122 part (b) plan rev 1, "Effects by group, with intervals"

Reviewer: independent plan review, 2026-11-26. Base: cleverly-tmle `origin/main` f1b5596c, read in a
detached worktree at `/home/user/x122b-review`. My probes are in the session scratch dir
`x122b-review/` (`r1.py` to `r4.py`). They run the plan's own `gen.py` law at n = 8,000, seed 2,
with logistic learners, unless a finding says otherwise. I re-read the plan's sweep CSVs
(`x122b/sweep_100.csv`, `sweep_150.csv`) and recomputed every rate myself.

## Verdict: approve with changes

The plan is sound. A new page is the right call, the closed-form truths are correct, and every
support label it quotes matches the code. Three changes are blocking: the seed rule (B1), the
sweep's coverage of the relations the page narrates (B2), and one false statistical statement
about the 7-day visit (B3). None of them changes the design of the page.

## Blocking findings

**B1. BLOCKING. The seed rule picks the draw from its fitted results.** Plan-b.md:331 (Q6) picks
"the first seed from 1 whose draw shows the sweep's typical story". That rule looks at fitted
results and uses a judgment ("typical story"), so a flattering draw can get through.
`docs/development/testing-strategy.md:104` says "Do not select samples from their fitted
results". The house practice for tutorials is a fixed rule that never reads the fit: "the first
seed of the swept range" (`tests/unit/tutorial_semantics/sequential_offers.py:369`,
`sequential_pricing.py:418`, the sweep starting at the pinned seed 1000, `sequential_pricing.py:996`).
The probed seed 2 also lies outside the swept seeds 100 to 199 (plan-b.md:217), so the sweep says
nothing about the shown draw's configuration at that seed. **Change:** pin the page at seed 100,
the first seed of the committed sweep, and state that rule in a callback comment. Alternatively,
re-run the sweep from the seed you pin. Then narrate whatever that draw shows. A miss can be
called sampling variation, because the sweep covers near nominal (B2, N5). For the record, seed
100 covers every swept term and gives p = 0.0003 (`sweep_100.csv` row 1). The honest rule
therefore costs the page nothing.

**B2. BLOCKING. The sweep does not measure several relations that the page narrates.**
`docs/development/example-notebooks.md:277` asks for a plain-words qualifier on a relation that
holds on fewer than 90% of swept draws. Line 279 requires a committed source for each such rate.
The plan adopts that rule (plan-b.md:272-273), but its sweep (`x122b/sweep.py`) records only the
coverage of the Indicators, Additive, log-ratio and direct-effect-at-visit-0 terms, plus the test's
p-value and the errors. It does not record the following relations, all of which the callback
asserts and the readings narrate:
- the naive differences below the truth, with gaps above 0.03 (callback 2, plan-b.md:249-250);
- the age slope's interval excluding 0. Plan-b.md:236-238 notes this one but leaves it to the
  implementer;
- the direct effect at visit 1, and the band of a direct effect (callback 8);
- the coverage of the three `strata=` slopes (callback 9);
- the two refutation relations: the placebo within 2 SDs, and subset and common cause within 0.01
  (callback 11). Also put `refute` in the sweep, or keep those relations out of the prose.

**Change:** extend `sweep.py` to record each of these on the same 100 draws, and commit a log with
named columns (the current CSVs have the header `0,1,...,20`). Word any relation that falls below
90% as "in this sample".

**B3. BLOCKING. "The visit adds the same 0.053 in every group" is false as written.** Plan-b.md:91-93
calls 0.053 "the indirect part", and the direct-effect reading (plan-b.md:162) says "the visit adds
the same 0.053 in every group". By the law, total minus the direct effect at visit 0 is
0.10 × 0.30 + 0.04 × 0.575 = 0.030 + 0.023 = 0.053. Only 0.030 of that runs through the visit's
change. The other 0.023 is the offer-by-visit interaction, evaluated at E[Z(1)]. Against the direct
effect at visit 1 (τ + 0.04), the gap is 0.013, not 0.053. CLAUDE.md requires every statistical
claim to stay accurate. **Change:** write "the total effect exceeds the direct effect with the
visit held at no by the same 0.053 in every group (0.013 with the visit held at yes)". Drop the
word "indirect" in the generator's docstring and its truth key. The claim the page actually needs
still holds: the group differences (0.120, 0.040) are the same for the total and both direct
effects.

## Non-blocking findings

**N1. NON-BLOCKING. A new notebook is right, and it does not duplicate #842's purpose.** I measured
`conditional-effects.ipynb`'s main path at 1,934 of 2,000 words with
`scripts/render_for_reader_review.py`. Its coupon law has no categorical column and no
intermediate (its `trial` cell already needs a second simulated dataset). `grep` confirms that no
notebook uses `Indicators`, `ConditionalContrast` with `strata=`, or a `ControlledDirectEffect`
with a conditional contrast. Only `population-impact` uses `ControlledDirectEffect`, and with
`ATE`. Some mechanics repeat #842: the band, the test, `predict(interval=True)`, `Additive`, and
the bound on a coefficient. They are justified because this page makes them the main path, which
is the user guide's own main path (`docs/user-guide/conditional-effects.md:1-31`). Make sure the
routing is explicit both ways: a continuous characteristic goes to `conditional-effects.ipynb`,
groups go here. The plan's section 7 does that.

**N2. NON-BLOCKING. The truths are correct. One stated bound is wrong.** I checked by Monte Carlo
with exact potential-outcome chances (n = 2,000,000, `gen.py`'s law):
- group effects: 0.07302, 0.19304, 0.11297 (plan: 0.073, 0.193, 0.113);
- E[Y(0) | group]: 0.3776, 0.2973, 0.3776;
- log risk ratios: 0.1768, 0.5003, 0.2617 (closed form 0.1768, 0.5000, 0.2619);
- least squares of the row effect on (1, alone, carer, age): −0.1370, 0.1200, 0.0400, 0.00300.

The log-CRR target with a saturated `Indicators` basis is log E[Q̄₁ | V] − log E[Q̄₀ | V]
(`docs/technical-reference/conditional-effects.md:39-51`), so the ratio of group means is the
right truth. The direct-effect truths τ_g + 0.04z follow from the definition at
`conditional-effects.md:141-145`. The outcome chance does **not** stay inside (0.09, 0.88)
(plan-b.md:87). Over the corners of the covariate box it spans **(0.08, 0.72)**: the minimum is
alone, risk 1, age 90, A = 0, Z = 0, which gives 0.50 − 0.08 − 0.30 − 0.04. Fix the number in the
docstring and the test. The treatment chance's range of 0.10 to 0.92 is right.

**N3. NON-BLOCKING. Make the generator test bite on the drawn frame, not only on the law.**
Plan-b.md:121-127 compares the closed-form truth with Monte Carlo from "each row's exact
potential-outcome chances". Its wrong-truth controls are good, and each fails easily: the MC SE at
n = 400,000 is about 1e-4, against perturbations of 0.04 to 0.08. But both sides read the law's
functions, so a wiring error in the frame would pass: for example, `home_30` drawn with the visit
*probability* instead of the drawn `pcp_visit_7d`, or the group column shuffled after drawing.
**Add** one check on the drawn columns at large n:
- an oracle-IPW estimate of each group effect, using the true g, within 4 SEs of the truth;
- the frame mean of `pcp_visit_7d` by arm against 0.575 and 0.275.

Also add a mutation control on the frame. Keep `truth` a flat `dict[str, float]` as every other
generator does. Examples are `population_impact_truth() -> dict[str, float]`
(`src/cleverly/datasets/population_impact.py:134`) and population-impact's `"cde_ate[visit=1]"`
key style. Do not use nested `projection[indicators][<term>]` dicts (plan-b.md:109-111). The
`Indicators` and `Additive` projections share term names with different intercepts, so prefix
their keys. The signature `make_home_support(n, *, seed, backend)` returning `(frame, truth)`
matches `make_treatment_rules` (`src/cleverly/datasets/treatment_rules.py:226-286`). Text-valued
generator columns have precedent (`datasets/offers.py:394`, `schedules.py:276`).

**N4. NON-BLOCKING. The support labels check out against the code.** From `r1.py` and `r2.py`:

| item | label or behavior | owning row |
| --- | --- | --- |
| `Indicators` coefficients | `supported` | `T49`; the basis is not in the key (`src/cleverly/_support_rows.py:3480-3481`, `conditional-projection.md:213`) |
| `Additive(Indicators, Linear)` | `supported` | `T49` |
| 3-point band (critical value 2.43) | `supported` | `T49` band (`_support_rows.py:3868`) |
| heterogeneity test | no support label of its own (attrs: `df, p_value, ...`); size and power studied on `Linear(W1, W3)` | `conditional-projection.md:124-125` |
| `robustness_value`, `omitted_confounding` on `cate_projection[home_support[alone]]` | run (rv 0.063, rva 0.045) | `example-notebooks.md`, "a conditional effect" sensitivity row |
| `evalue`, `simulated_confounding`, `marginal_bounds` on a coefficient | `CapabilityError` | same row |
| direct-effect coefficients | `supported`; band `experimental` | `T49.intermediate`, `_support_rows.py:3500-3508, 3702-3711` |
| `strata=` | every row `supported` | `T49.strata` |
| log ratio | `supported` | `T50` |

The bound on a coefficient is descriptive, as the user guide's dropdown says
(`docs/user-guide/conditional-effects.md:171`). The plan's `robustness_value(estimand=...)` is
shorthand for `fit.sensitivity.robustness_value(...)`: the result object has no such method.
Callback 7's `0 < rva` holds for "alone" only. "Paid carer" gives rv 0.006 and rva 0.000, so do
not generalize it.

**N5. NON-BLOCKING. The 0.93 to 1.00 sweep is sound and fairly described, with one nuance.** I
reproduced every number in plan-b.md:221-231 from the CSVs:
- 100 draws, seeds 100 to 199;
- coverage as the plan's table gives it;
- p < 0.01 on 93 draws and p < 0.05 on 99;
- mean errors −0.0005, 0.0014, 0.0039 against SDs 0.015, 0.026, 0.030;
- 5.8 s per draw.

The sweep fits exactly the page's configuration, although it passes `adjustment=` directly where
the page derives the protocol, which gives the same fit. The nuance: the direct effect's intercept
covers 100 of 100 draws. Under nominal 0.95 coverage that happens with probability about 0.006, so
the interval is conservative there. The page may call a miss sampling variation, but it must not
say "covered about 95%" for the direct effect. Write "at or above the nominal level" if a rate is
quoted.

**N6. NON-BLOCKING. D1 reproduces. It is a crash, not an explicit refusal. Route it to X123.**
`calibration()`, `risk_comparison()`, `stability()`, `targeting_curve()` and
`curve.assess(include_refits=True)` each raise `DataError: the modifier column 'home_support' is
not in the rows given` (`r2.py`, `r4.py`). `curve.assess()` without refits runs (21 rows). The
cause is `_CurveDiagnostics._frame` (`src/cleverly/_curve_assessment.py:677-678`). It rebuilds a
frame from the one-hot covariate matrix and its names, and `bases.py:539` then fails to find the
raw column.

It is not a refusal, for three reasons. The message is false, because the user did give the
column. The support row says these checks run and read `experimental` ("not measured and stay
experimental", `_support_rows.py:3490-3491`). And the user guide promises that "a check that cannot
run on this curve ... is listed with its reason" (`docs/user-guide/conditional-effects.md:163-165`),
while `assess(include_refits=True)` raises instead. CLAUDE.md's rule about refusing explicitly does
not apply, because the composition is supported. The right fix is to make the checks run, not to
add a refusal.

`scope.md` sends every code change to X123 or X124 rather than a docs PR, so X123 is correct. A
regression test there should cover a string-level `Indicators` curve for each of the five calls.
The fix is likely small, since `_frame` only needs the raw modifier columns, so sequencing X123
first would let a later pass add a calibration line (Q3). **On the page:** do not write "defect D1"
or "fail today" in reader prose (plan-b.md:148). One neutral sentence is enough: "the held-out
checks of the curve are not shown: no study has measured them for a fit like this". That sentence
is true by the support row. Keep D1 in the PR body and in X123.

**N7. NON-BLOCKING. D2 and the forest figure.** D2 is confirmed. `curve.plot()` on a group-only
curve raises `ValueError: the curve reads the continuous modifiers []`. That is a refusal of an
unsupported plot, and its message could name the reason better, which is X124 material. X123 at
low priority is fine. `plotting.forest(fit)` of the coefficients draws family's effect (the
intercept) and two *differences* on one axis around 0. That invites the misreading that paid
carer's effect is near zero. Prefer a forest of the three per-group effects from
`predict(interval=True)`, using `truth=` for the true values, or label the rows "family: effect"
and "alone minus family".

**N8. NON-BLOCKING. The `strata=` and `Tensor` comparison needs care.** In `r3.py`, only the family
rows match directly: −0.178226 and 0.003608 in both. The other groups match only after summing the
`Tensor` interaction terms. For example, alone's intercept is −0.178226 + 0.110720 = −0.067506. So
"gives the same numbers" must say "after adding family's terms". Callback 9 must sum before it
compares. The plan probed to 4 decimals, and 1e-8 may be tighter than library rounding allows
(CLAUDE.md, "Tests and tooling"), so use 1e-6. The strata output also prints pooled
`cate_projection[(intercept)]` and `[age]` rows, which the reading must gloss. Consider dropping
the `Tensor` cross-check from the page and keeping it in the callback only.

**N9. NON-BLOCKING. Budget: move `by-age` first, not sensitivity.** About 1,700 planned words is
plausible against `conditional-effects`' 1,934. The headings count too, because the renderer
counts every main-path markdown line (`scripts/render_for_reader_review.py:419-425`). The
fallback at plan-b.md:152-154 moves `sensitivity` first. The outline lets "What if a confounder is
missing?" leave the main path only when trimming is not enough
(`docs/development/example-notebooks.md:127-133`), and new material goes under Go deeper unless it
is the point of the page. The page's question is groups (Q1 title), so `by-age` is the first
candidate to move.

**N10. NON-BLOCKING. Wording of the heterogeneity test.** With a saturated `Indicators` basis, the
guide's caveat that the effect "can change in a way the basis cannot draw"
(`docs/user-guide/conditional-effects.md:113-115`) applies only to variation *within* groups, by
age or risk. Between groups, a large p-value means only that the data could not tell the groups
apart. Say both in plain words.

**N11. NON-BLOCKING. Small items:**
- `navigation_protocol()` lists eligibility "Age 18 years or older" (`src/cleverly/datasets/navigation.py:166`) while the law draws ages 50 to 90. Either say the draw covers ages 50 to 90, or add `eligibility` to `changed_fields`.
- The examples index's question table has a "the mistake it shows" column. The new row needs one: the naive within-group comparison understates the gain for patients living alone.
- `docs/README.md:18` should read "twenty-two tutorials and the TWINS notebook". The index's count "Twenty-one ... twenty-second" becomes "Twenty-two ... twenty-third".
- Check runtime (about 12 s outside refits, 28 s refit), `REFIT_CELLS = ("refute",)`, the `docs_map` areas (`tests/docs_map.py:390-399, 584-596`), the `docs_impact` routing, and the freshness and `-m slow` runs. These are all consistent with the house rules. No `PRELUDES` entry is needed.

## Open questions

| # | recommendation |
| --- | --- |
| Q1 | `subgroup-effects`. Agree |
| Q2 | Yes, keep `assess_score` and `targeting_curve` out and link `conditional-effects.ipynb` |
| Q3 | Do not wait. Write the neutral sentence of N6, and add calibration after X123 |
| Q4 | Keep sensitivity on the main path, and move `by-age` under Go deeper first if the budget is crossed (N9) |
| Q5 | Yes, as one lesson. Make the `Tensor` comparison sum the terms, or drop it (N8) |
| Q6 | n = 8,000 is fine. Pin the seed by a rule that does not read the fit: the first seed of the swept range (100), or a sweep that starts at the pinned seed (B1) |

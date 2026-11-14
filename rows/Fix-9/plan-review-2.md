# Fix-9 plan review 2 (rev 2)

**Verdict: amend then implement.** Blocker 1, major 4, minor 6, nit 2.

Reviewed 2026-11-13 against `rows/Fix-9/plan.md` rev 2 and `rows/Fix-9/probes/rev2/`. Code read at
cleverly-tmle `0ffb28e5` (`claude/project-thread-3rxpsh`, clean). I edited no repository file. My
checks are in `/tmp/claude-0/fix9-review2/`. They import the probe modules (`recon.py`, `grids3.py`,
`laws.py`, `mm.py`) unchanged, plus `tests/studies/mtp_boundaries_common.py` from the `0ffb28e5`
tree, and each ran in one process in under 5 minutes.

Rev 2 resolves the rev 1 blocker and most of the rev 1 findings, and its numbers reproduce. The
reading has a new failure that no law in the plan exercises. Where a row's conditional density stops
inside the pooled grid, the corrected polygon collapses. That happens with a covariate-dependent
support, which the package ships (`Support(l(h), u(h))`) and which two studies on the regeneration
list use. Implementation should start once finding 1 is amended and measured. Findings 2 to 5 are
fixed in the row. Findings 3 to 5 do not block PR 1's code.

## Rev 1 findings

| rev 1 finding | disposition | evidence checked |
| --- | --- | --- |
| 1 (blocker) one extreme dose undoes the fix | resolved | `outlier2.jsonl`: rev 2 0.0531, 0.0621, 0.0734 with the extreme dose against 0.0517, 0.0662, 0.0748 clean at 2,000. At 20,000 it is 0.0092, 0.0221, 0.0211 against 0.0129, 0.0227, 0.0211. The cap is `(e[K-1] - e[1])/(K-2)` (`grids3.py:47`). W4b is vacuous at 2,000 (new finding 6) |
| 2 not exact for exponentials on unequal widths | resolved | `w3b.py`: max relative error 1.55e-15 at slope -1.3. At slope -16 it is 7.96e-13 after 20 passes and 3.44e-15 after 50. The correction is also the cause of new finding 1 |
| 3 grid specification when `n/K < 20` | resolved | core edges kept, floor only inside split core bins (`grids3.py:_merge`), bounds stated in 2.5 |
| 4 learned-hazard evidence incomplete | partly resolved | four laws, three learners, 10 draws at 2,000. Not done: the default stacked density library (one fit over 45 minutes), and boosting at 20,000 has 2 draws. The adverse boosting tail is reported but has no declared reading (new finding 3) |
| 5 OQ1 omits the stacked classifier | resolved | Table 3 matches `lrn.jsonl` (`slclf` rows). The framing has new problems (new finding 4) |
| 6 log frequency polygon left out, OQ3 misread | resolved | polygon in Tables 1, 2 and 4. OQ3 corrected |
| 7 rate claims not derived | resolved | 2.6 separates derived from measured. The LS exponent recomputes to 0.370 (fall 0.427 per decade; plan says 0.44, nit 2). The defended fall over 2,000 to 20,000 is 0.457 |
| 8 calibration arithmetic | resolved | `kurt.py`: 0.9922 per arm and 0.9618 for five at R = 2,800, coverage SD 0.00412. Estimator excess kurtosis at n = 2,000 is at most 0.034 on C (EIF kurtosis 71.2, 1,000,000 draws), so the normal formula holds |
| 9 empty-neighbour statement, W3d mutation | resolved | |
| 10 both-wrong bias and missing outputs | resolved | `bothwrong2.jsonl`: TMLE bias 2.18 SE (G) and 1.85 SE (T) at 8,000, giving coverage 0.413 and 0.544 |
| 11 preflight, memory, cached slopes | resolved | no cache. The "one call" claim conflicts with the branch code (new finding 7) |
| 12 study details | resolved | the T control must fail the 2,000 bound: all 10 shipped T gaps lie in 0.060 to 0.111, and the bootstrap P(median of 80 at most 0.05) is 0 |
| 13 docs and test inventory | resolved | one page missing (new finding 10) |
| 14 crossing warning without replacement | resolved | `flat_fraction`. Wording (nit 1) |
| 15 Fix-5 and X70 coordination | resolved | |
| 16 sources | resolved | no van Leer, Kooperberg-Stone cited only for linear log tails (`sources.md` section 3). Published Díaz numbering is still unread (new finding 9) |
| 17, 18 (nits) | resolved | |
| C1, C2 | resolved | law G and law C labelled outside Theorem 3 and C4, as `sources.md` 1 and 6 require |

## New findings

### 1. Blocker: the reading collapses where a row's density stops inside the grid

**Evidence.** Occupancy is a property of the whole sample, but a row's own bin probability can be
zero or near zero in an occupied bin. That happens whenever the support of `A | W` depends on `W`.
The log level then drops to `log(1e-300)` (`recon.py:_ell`) or to the hazard floor. The central
secant next to that drop is huge, `phi(s w) ~ |s w|/2` pulls the neighbouring knot down by hundreds
of log units, and the segment rescale moves the row's mass elsewhere. The fixed point converges,
but to this pathological point.

Toy case: equal widths, `p = (0.25, 0.25, 0.25, 0.25, 0, 0)`, every bin occupied. Truth 0.25 on
[0, 4) (`zero2.py`):

```text
floor 0.0   bin masses ['0.00169', '0.998', '2.98e-10', '2.6e-54', '5.51e-238', '0']  max at x=1.5000 val 9.43
floor 1e-12 bin masses ['0.392', '0.381', '0.221', '0.00549', '1.97e-10', '1.89e-16']
```

The study law: `mtp-boundaries` law B, `A1 | W ~ N(u - 1.6 + 0.4 W1, 1.2²)` truncated to
`[0, u]`, `u = 6 + 2 W2`, with exact bin masses (the study's `OracleHazard`) on the rev 2 grid
(`bnd2.py`, seed 1; `bnd3.py` at `oracle_bins`, K = 320):

| n, K | reading | share of rows with `g^/g0 < 0.5` | min `g^/g0` | median abs log error |
| --- | --- | --- | --- | --- |
| 2,000, 26 | (a) rev 2 | 0.0445 | 2.4e-143 | 0.0325 |
| 2,000, 26 | uncorrected segmented polygon | 0.0035 | 2.5e-70 | 0.0014 |
| 2,000, 26 | (a) with a row-wise break where `p_b = 0` | 0.0000 | 0.737 | 0.0008 |
| 2,000, 26 | histogram | 0.0050 | 0.344 | 0.0150 |
| 20,000, 55 | (a) rev 2 | 0.0215 | 3.7e-139 | 0.0096 |
| 20,000, 55 | (a) with a row-wise break | 0.0000 | 0.732 | 0.0002 |
| 2,000, 320 | (a) rev 2 | 0.0020 | 1.2e-16 | 0.0009 |
| 2,000, 320 | (a) with a row-wise break | 0.0000 | 0.65 | 0.0001 |

So `g(a - delta)/g^(a)` reaches 1e16 to 1e143 for rows near their own support edge. One such row
dominates the TMLE. The configuration is shipped (`continuous_treatment={"A": Support(l(h), u(h))}`).
Two studies on the regeneration list run it:

- `mtp-boundaries`: law B with an oracle hazard at `oracle_bins` (`canonical_mtp_boundaries.py:15-17, 269-297`);
- `mtp-pricing`: support `[4 + 2 L_t, 8 + 2 L_t]` on a pooled grid. Its `SplineHazard` sets hazard 0 below `l_t`
  and hazard 1 at the bin that reaches `u_t` (`mtp_pricing_common.py:583-593`), so the zeros are exact.

The plan's laws G, T, C and S all have a support that does not depend on `W`. T's bounds sit at the grid
ends, so no witness, gate or control can see this. Rev 2's own claims also fail here: "local accuracy
`O(h²)`" (2.4) and "the outer bins' relative error is bounded" (2.6). Learned hazards are hit too.
With the `1e-12` floor the toy's last support bin keeps 0.0055 of its 0.25.

**Remediation.**

1. Break segments row-wise: a bin where the row's `p_b = 0` is empty for that row. That fixes
   exact zeros (oracle hazards and declared-support learners), as the table shows.
2. Decide how a declared `Support` enters the reading. For example, bins outside the row's
   declared support are empty for that row, and the bin that straddles `l(h)` or `u(h)` is read
   over its supported part.
3. For learned near-zero cliffs with no declared support, design and measure a rule. For example,
   stop the correction from carrying a cliff: cap `|s_b w_b|` inside `phi`, or take the slope used
   in `phi` from the smaller adjacent secant at a cliff. Re-run Tables 1, 2 and 4 on the four laws
   if the rule can touch them.
4. Add a law with a covariate-dependent support (law B itself, or G truncated to `[l(W), u(W)]`
   inside the grid):
   - a fast witness with exact masses: min and median of `g^/g0`, and the ratio error;
   - mutation controls: "no row-wise break" and "declared support ignored";
   - a gated `ic_gap` cell on that law in `mtp-density-tails`, with a learned-hazard reported cell.

### 2. Major: occupancy is computed from the wrong sample when the edges come from elsewhere

**Evidence.** Plan 3.1 computes `occupied` inside `fit_conditional_density` "from the grid sample".
With explicit `edges=`, that is `a[mask]`, the fit rows. Two shipped callers pass edges read from a
different sample:

- `longitudinal/sequential.py:2176-2186`: a training fold's density (`fit_rows`) reads its edges from every row at
  risk "so at the fold's held-out rows it is the model the out-of-fold mechanism uses there", and
  fits on `fit_at`;
- `estimators/_nuisance.py:2083-2089`: the mixed density reads its edges from `edge_rows` and fits on the rows with no
  atom.

A bin occupied in the edge sample but empty in the fit rows splits a segment in one density and not
in the other. That breaks the sequential.py contract and the plan's own statement (2.4) that "the
reading is the same in every reader". Plan 3.4 says these callers need "no code change beyond passing
`occupied` where they build a `ConditionalDensity`", but they build edges, not densities.

**Remediation.** Occupancy travels with the edges. Wherever `bin_edges` is called, compute
`occupied` from the same values and pass `occupied=` to `fit_conditional_density` beside `edges=`.
User-supplied `edges=` take the fit rows' occupancy. Add a test: an SDR `fit_rows` density and the
out-of-fold density read identical values at the held-out rows on a grid with an isolated one-row
bin.

### 3. Major: the refined grid's worst case under the default booster has no reading or diagnosis

**Evidence.** Table 2, boosting on G at 2,000: (a) median 0.39, max 3.8, against 0.35 and 0.74 for
the reading on the equal-mass grid. Grid-only reaches 15. At 20,000 one of the early draws read 0.59
with the polygon on the rev 2 grid, against 0.10 on the equal-mass grid. On T, C and S at both sizes
the medians of (a) and of the reading alone are within 0.03 of each other. So with the
default-library booster the refined grid does not help at practical n, and in 1 of 10 draws it
produces a ratio error of several efficiency SDs. Every gated cell uses the oracle hazard. The
declared reading for boosting is only "falls by at least a third", a median statement that a 10%
tail of failed fits passes.

**Remediation.**

- Before the PR 2 declaration, diagnose the bad draws on cached fits: which bins, what the booster
  predicts in the 20-row outer bins, and whether the correction amplifies it (the uncorrected
  polygon's max is 4.3).
- If the cause is learner variance in thin outer bins, decide on merits whether a learned fit needs
  a different floor or design. Do not decide on cost.
- Declare a tail reading for the boosting and stacked-density cells, for example the share of draws
  whose ratio error exceeds 0.5. Route a breach as a defect suspect.
- The docs say the density route's evidence is oracle-hazard evidence and that learned fits can
  misfit the outer bins.

### 4. Major: OQ1's numbers favour the density route and overstate its convergence

**Evidence.**

- The "best density" column of OQ1 and Table 3 picks, per law and using the truth, the best of
  three learners: pooled logistic on G, C and S, and per-bin logistic on T. It sets that against the
  classifier route's default stack, with no selection. The like-for-like comparison, the default
  stacked density, is not measured.
- "After PR 1 the density route does so [converges] on all four laws with a flexible hazard learner"
  rests on boosting with 2 draws at 20,000, one bad 20,000 draw and a 3.8 draw at 2,000 (finding 3).
  The convergence that is measured is the oracle hazard's.
- The arithmetic is right. On G the ratio of best density to classifier is 6.9 at 2,000
  (0.18/0.026) and 15.6 at 20,000 (0.14/0.009).

**Remediation.** In OQ1, label the column "best of three learners, chosen with the truth" and add
the boosting column as the like-for-like flexible learner. Say that the default stacked density was
not measured. Restate the convergence claim as measured with the oracle hazard and reported with
boosting.

### 5. Major: the classifier's capped-shift stall belongs in this row

**Evidence.** The plan recommends "open a row to diagnose the classifier route on capped shifts".
The project rule is that a defect found along the way is fixed in the row (`guide/science.md`,
"Defects found along the way"; accepted: "fixes stay within the row"). The suspicion is concrete. On
T the true odds are 0 on `[l, l + delta)` and jump by 1 at `u - delta`. The stack design gives the
classifier no feature at either place, although the route already adds indicators "so the odds of
the label can jump at an atom" (`learners/density_ratio.py`, `atoms` parameter). A smooth stack then
keeps a bias that does not shrink with n, which is the 0.081 to 0.090 plateau of Table 3. It is not
a blocker for PR 1, which does not touch the classifier route.

**Remediation.** Diagnose within Fix-9 before OQ1 goes to Eric:

- T at 2,000 and 20,000 with at least 10 draws;
- the default stack against a tree-only stack and against the stack with policy-derived indicators `1{a > u - delta}` and
  `1{a < l + delta}`.

If it is a defect, fix it in the row and add the classifier-route cells it moves to 5.3. Candidates
are `refuter_calibration_band` and Fix-5's law-P cells.

### 6. Minor: W4b is vacuous at n = 2,000

`outlier2.jsonl` at n = 2,000 gives 0 bins starting above the 99th percentile, clean and extreme, in
every draw. The range-based mutation also gives 0 there (`rev1_*_B99`: 0, 0, 0). The mutation fails
only at 20,000 (5 to 2, 5 to 3, 4 to 2). Fix W4b at n = 20,000, or use a lower quantile.

### 7. Minor: the reading's speed is not a PR 1 gate, and the "one call" claim conflicts with the code

5.3 says PR 1 must vectorise the reading, but section 7's PR 1 gate and 3.1 do not, and no target
is given. The probe costs 8 s per oracle fit at 20,000, against 0.2 s shipped. Plan 3.2 says
"numerator and denominator are read in one `density_at` call" with the branch code unchanged. But
`_shift_ratio` calls `density(a - shift.delta)` and `density(a)` separately (`policy.py:1758-1759`),
and so does Scale (1795-1796). Each call recomputes the knots. Put a measured timing target in PR 1's
gate. Either batch the branch reads, or keep a private memo that is dropped from the pickled state.
Dropping a cache from pickling is not compatibility code.

### 8. Minor: the "loose upper bound" of 1,616 CPU-h is not an upper bound

The arithmetic 473.9 + 4.2 x 272 = 1,616.3 is right. It leaves out the reading's own cost on
oracle-hazard studies (40 times the shipped cost until finding 7 is met) and the 25% margin. It also
applies the boosting factor to `mtp-pricing`, whose learned density is a spline logistic: the plan
measures the logistic learners at 1.8 to 12 times at 20,000. Call it an illustration, and keep the
per-study re-timing as the budget.

### 9. Minor: the dose-response quadrature loses its exactness on the polygon

`curve.quadrature(edges)` breaks pieces at the bin edges only (`dose_response.py:376-379`; docstring
365-366: "so that each piece sees a density that is constant"). The polygon has kinks at the bin
centres, so an 8-node Gauss-Legendre piece straddles a kink. Pass the centres as extra breaks. Each
piece is then exponential-linear and the rule is accurate again. Raising `nodes_per_piece` (plan 3.4)
does not restore that.

### 10. Minor: the Díaz et al. numbering and one missing docs page

- The JASA main text was not read (`sources.md` 0). Section 6 plans to write "Theorem 3 covers
  bounded ratios" into the docs. Existing docs cite published numbering:
  `natural-extension-verdicts.md` row (p) cites "Section 5.3, page 854: Lemma 3, Lemma 4 and
  Theorem 4", and `guide/science.md` warns that the two numberings differ. Have the local research
  thread read the published locators, or cite arXiv v4 by name in every Fix-9 docs line.
- Add `docs/technical-reference/natural-extension-verdicts.md` row (p) to section 6: "its bin edges
  are quantiles of the dose over every row at risk" no longer describes the grid.

### Nit 1. `flat_fraction` wording

"Where the ratio is exactly 1" holds for a shift whose `a - delta` and `a` share a flat bin. The
definition uses `a` and `d(a)`. For `Scale(c)` the ratio in a flat bin is `1/c`. Say "where the
ratio carries no information from the density".

### Nit 2. Small corrections

- `icmax.jsonl` was computed at a T bound of 0.03 (0.8785). The plan's 0.982 is at 0.04; I get
  0.9821. Commit the rerun.
- The fall per decade is 0.43, not 0.44.
- 2.4 says "the nearest inner secant" for a segment's end bins. The reference takes the second
  secant (`recon.py:segment_slopes`, `seg[:, 1]`). Say which.

## Checks with no finding

- **Code claims.** I opened every new `file:line` in rev 2:
  - `density.py`: 80-95, 122-218, 220-252, 360-440, 527-580, 737-771, 821-888, 890-900, 1036-1048,
    1091, 1112;
  - `policy.py`: 131, 1582, 1633, 1712-1800, 1958-1961, 2880-2890, 3004-3008, 4628-4642, 5100-5104,
    5212-5222, 5680-5683, 5719-5722;
  - `joint_density.py`: 1150-1208, 1360-1385;
  - other src files: `tmle.py` 823-827, 1303, 1536; `methods.py` 450-459; `known_mechanism.py`
    73-88; `targeting.py` 443-449; `estimators/dose_response.py` 643-667, 755-766;
    `validation/longitudinal.py` 1180, 1199; `_nuisance.py` 2083-2089; `sequential.py` 2176-2186;
  - tests: `oracle_density_bins.py` 1-15; `discrete_law_policy_point.py` 11-19, 264.

  Each says what the plan says. A grep of `src` for `bin_of`, `bin_probabilities`, `.widths`,
  `_lookup`, `mass_between`, `crossing_fraction`, `warn_if_unresolved`, `bin_edges` and
  `ConditionalDensity` finds no reader beyond 3.1-3.4.
- **Normalisation.** Every row integrates to one. Segments are rescaled to their mass, and empty and
  one-bin segments read `p_b/w_b` (`recon.py:cpoly`). This holds even in finding 1's cases, where
  the shape is wrong but the mass is kept.
- **Readers.** `density_at`, `_lookup`, `mass_between`, `MixedDensity`, the collapse paths, the
  branch ratios (Shift, Scale, Piecewise, ModifiedPolicy, caps), `PolicySupport`, the continuous MSM
  and the validation log loss all read through the same reading. The zero-outside-the-edges contract
  (`joint_density.py:1378-1382`) is kept.
- **Theory.** Estimand, EIF, product remainder and the linear-remainder verdict are unchanged.
  Theorem coverage matches `sources.md`: G and C are outside Theorem 3 and C4, T is inside, S has a
  bounded ratio. The contraction argument is right on any bounded set of levels, and the levels are
  bounded because they are floored. The plan labels it as its own.
- **Standard steps and citations.** Linear interpolation of log density with linear log tails
  (Kooperberg-Stone Section 2, prior art only), a closed-form mass, and the bin-average correction,
  derived in `sources.md` section 2 and verified (W3b). No limiter, no van Leer, no unread source.
- **Witnesses.**
  - The correction: W3b, uncorrected knots 0.24.
  - Gap-bin breaks: W3d and W4c.
  - The robust cap: W4b, valid at 20,000 (finding 6).
  - `flat_fraction`: W8, both directions fail under crossing semantics.

  Each can fail. At the study level the uncorrected polygon passes every `ic_gap` clause (Table 4:
  0.066, 0.030, fall 0.46 < 0.6), so W3b is the correction's only control. That is enough under the
  rule that each changed term has its own check.
- **Studies.**
  - Pass probabilities: 0.9922 per arm and 0.9618 for the family reproduce.
  - The 20,000 bounds: G 0.9956 at 0.10, T 0.9821 at 0.04, C 1.0000 at 0.10 (lognormal on
    `ictm_poly.jsonl` pc).
  - The fall at 0.6: 1.0 on G, T and C (`icboot4.jsonl`). The pre-fix controls pass with probability
    0 on G and C.
  - The red-cell reading is declared. The 5.1 budget arithmetic sums to 58.9 and 73.6 CPU-h.
  - Regeneration list: complete. My grep of `tests/studies` finds no further study that fits a binned
    density. `parametric-gformula` fits none, `support_cases.py` fits nothing, and `ovb_limit_coverage`
    and `refuter_calibration_band` stay out. Every entry is result-moved, not a refactor. The 473.9
    CPU-h sum is right.
- **Rates.** The derived and measured parts are honestly split. The defended fall is 0.457 over
  2,000 to 20,000. The 0.6 rule leaves the stated margins. The learner condition is an assumption.

## The planner's flags (check 6)

- **Classifier stall on capped shifts:** a probable design gap in the shipped classifier route. Diagnose it in Fix-9
  (finding 5). Not a blocker for PR 1.
- **Boosting misfitting refined outer bins:** major (finding 3). Diagnose before the PR 2 declaration. Not a
  blocker for PR 1's code.
- **Reading speed:** vectorisation goes into PR 1's gate with a target (finding 7). Not a blocker.
- **Default stacked library unmeasured:** affects OQ1's framing (finding 4) and the study budget (20 h at a
  guessed 1 h per fit). Not a blocker for PR 1.

## Scratch files

`/tmp/claude-0/fix9-review2/`: `zero.py`, `zero2.py` (toy cliff), `bnd.py`, `bnd2.py`, `bnd3.py`
(law B), `w3b.py` (exactness), `kurt.py` (pass probabilities, EIF kurtosis), and copies of the probe
modules they import. Commands: `/home/user/cleverly-tmle/.venv/bin/python <file>` from that
directory.

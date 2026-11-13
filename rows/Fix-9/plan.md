# Fix-9 plan: MTP density-ratio tail weighting

Rev 2, 2026-11-13. Planner: Opus (cloud thread "Fix MTP density-ratio tail weighting", 3rxpsh).
Code read at cleverly-tmle `0ffb28e5` (origin/main); every `file:line` below is at that commit
unless it names another ref. X70's hazard-MTP code was read with `git show` at
`origin/claude/x70-part-c` (rev 1 at `92036ad`; the cited lines still match at `953fe59`, per the
review). Sources: the first-hand reading in `rows/Fix-9/sources.md` (plans `origin/main`). Rev 1 is
commit `41dbe74`; its review is [plan-review.md](plan-review.md).

Probes. Rev 1's probes stay in `rows/Fix-9/probes/`. Rev 2's are in `rows/Fix-9/probes/rev2/`:

- `laws.py`: laws G, T, C, S with exact bin masses, ratio, EIF and truth (`truth2.json`).
- `grids3.py`: the rev 2 grid. `grids.py` and `grids2.py` hold rev 1's grid and an intermediate one.
- `recon.py`: every reading compared. The shipped reading is `cpoly`; the rev 2 draft's
  mass-preserving reading is `v4`.
- Exact-mass comparisons: `rep4.py`, `rep5.py` and `rep_dm.py`.
- Learned hazards and the classifier route: `lrn.py` (with `law.py` from rev 1). `dread.py` and
  `mkexact.py` re-read the cached fitted bin probabilities under every reading.
- TMLE-level gaps with an oracle hazard: `ictm.py` with `patch2.py` (draft) and `patch3.py`
  (shipped design). `icboot2.py`, `icboot3.py` and `icmax.py` give the pass probabilities.
- Small checks: `w3b.py`, `w3poly.py`, `iters.py`, `outlier2.py`, `witness2.py`, `bothwrong2.py`,
  `drproxy2.py`, `gridcheck3.py`, `diagC.py`.

Each probe sits next to its `.jsonl` output. They import cleverly from the `0ffb28e5` tree and were
run from `/tmp/claude-0/fix9-plan/`, so their `sys.path` lines need editing to rerun. Rev 2 probe
compute: about 20 CPU-hours on at most 3 processes, single-threaded BLAS.

## Rev 2: findings and their disposition

Every finding of [plan-review.md](plan-review.md) is adopted; none is rejected. The coordinator's
two later messages are folded in as C1 (Fix-5 runs now) and C2 (the source reading landed).
Findings 4 to 6 asked for a fair comparison, and its result changed the reading. The rev 2 reading
is a **corrected, segmented log polygon**, not rev 1's mass-preserving minmod reconstruction. 1.2
gives the evidence.

| id | finding (short) | disposition | sections changed |
| --- | --- | --- | --- |
| 1 (blocker) | one extreme dose undoes the fix | adopted and extended. The width cap now comes from the interior core span. A run of empty pieces becomes an empty *gap bin*, so no bin straddles a gap. The reading treats empty bins as segment breaks. Laws C (contaminated mixture, gated) and S (location t5, reported) join the witnesses and the study. The reviewer's case is re-measured: one dose at `c + 25` leaves rev 2's error unchanged (0.053 against 0.052 at 2,000; 0.009 against 0.013 at 20,000), where rev 1's rose to 0.44-0.53 and 0.25-0.26 | 1.2, 1.3, 2.4, 2.5, 4, 5.1 |
| 2 | not exact for exponentials on unequal widths; W3b would fail | adopted. Knots sit at the bin-average-corrected log levels (`phi(x) = log(sinh(x/2)/(x/2))`, fixed point). W3b: 1.3e-15 relative; the uncorrected polygon errs by 0.24 and rev 1's reading by 0.083 | 2.4, 4.1 |
| 3 | grid specification contradicts itself when `n/K < 20` | adopted. Core edges are never removed. The floor is `min(TAIL_ROWS, rows in the stretch)` and applies only inside split core bins. True bounds on `B` are stated, with W4 cases at `oracle_bins` and n = 200. `oracle_density_bins.py` and the `density_bins` docstrings are restated | 2.5, 3.1, 4.1, 4.2 |
| 4 | learned-hazard evidence incomplete and partly adverse; single draws | adopted. Four laws, three hazard learners (boosting, pooled logistic, per-bin-slope logistic) and five readings, on 10 draws at 2,000 and 2 to 10 at 20,000 (Table 2). The default stacked hazard library was started, but one fit at 2,000 ran past 45 minutes, so the study measures it (5.1). Width 1 against 2 and floor 20 against 40 are compared on every learner. The adverse cells are reported: with a misspecified logistic hazard the refined grid raises the error at 20,000. The docs say so | 1.2, 1.5, 5.1, 6 |
| 5 | OQ1 omits the stacked-classifier probe | adopted. The default stacked classifier is measured on four laws at 2,000 and 20,000 (Table 3). It wins plainly on G, stalls on the capped shift T, and loses on C. OQ1 is a decision for Eric; the recommendation is to keep `"density"` and diagnose the capped-shift stall | 1.2, 8 |
| 6 | the log frequency polygon left out; OQ3 misreads it | adopted, and it changed the design. With learned bins the polygon beats the mass-preserving reading on every law and learner, so the shipped reading is a polygon. It is corrected to be exact for exponentials and segmented by gap bins. OQ3 is corrected | 1.2, 2.4, 8 |
| 7 | rate claims not derived as stated | adopted. 2.6 separates what is derived from what is measured. The derivation is the plan's own argument, outside the published theorems for law G. The measured exponent on G is 0.37. The learner condition is an assumption. The defensible rate predicts a fall of about 0.45 per decade on G in the studied range, too close to X70's 0.5, so the study's fall rule is 0.6. Its pass probability, computed from measured oracle-hazard gaps at 80 and 30 draws, is 1.0 on G, T and C | 2.6, 5.1 |
| 8 | calibration pass-probability arithmetic | adopted. At R = 3,200 the figures are 0.9975 per arm and 0.990 for four. The study now has five gated arms at R = 2,800: 0.9922 per arm and 0.962 for the family. The design test computes it | 5.1 |
| 9 | empty-neighbour statement and W3d mutation | adopted. The property is now a rule: an empty bin breaks a segment. W3d's mutation is "treat empty bins as ordinary bins" | 2.4, 4.1 |
| 10 | both-wrong control bias is the one-step remainder; two outputs not committed | adopted. The TMLE-limit bias is computed (2.18 SE on G, 1.85 on T, at 8,000). `witness2.jsonl` and `bothwrong2.jsonl` are committed in `probes/rev2/` | 4.1, 5.1 |
| 11 | preflight advice, memory formula, cached slopes | adopted. The preflight computes the refined grid for each candidate core count. Knots are recomputed on demand, with no cached property, so nothing extra is pickled | 3.1 |
| 12 | study details (T control clause, per-study timing, one-n rule) | adopted. Each control names the clause it must fail on each law. Regenerations are re-timed per study under PR 1 before queueing, with the measured cost factors stated. The gap and DR sizes are property-only sizes, as in X70 | 5.1, 5.3 |
| 13 | docs and test inventory incomplete | adopted. The 16 further failing tests and the four further pages and files are listed, and the RM18 diagnostic's committed rows are regenerated | 3.5, 4.2, 5.3, 6 |
| 14 | crossing warning without a replacement | adopted. `flat_fraction` replaces it: the share of moved rows whose dose and moved dose share one flat bin (an empty bin or a one-bin segment), where the ratio is exactly 1. The 50% warning is kept | 1.3, 3.1, 3.2 |
| 15 | Fix-5 and X70 coordination | adopted. Fix-5 has been told (coordinator). X70's flip is stated as a prediction | 7 |
| 16 | sources | adopted. Section 0 is replaced from `sources.md`, and nothing in section 2 rests on an unread source. The shipped reading has no limiter, so no van Leer source is needed. Kooperberg-Stone is cited only as prior art for linear log tails, which they state | 0, 2.4, 6 |
| 17 (nit) | `TAIL_ROWS` rationale | adopted. The boosting leaf is an analogy, stated as such. The floor is argued from the variance of a bin probability and compared at 40 on every learner | 2.5 |
| 18 (nit) | Super Learner wording | adopted. The module docstring says the ensemble selects bin masses, from which the reading derives a density | 3.1 |
| C1 | Fix-5 runs `mtp-policy-variance` now | adopted. The order dependency is dropped, and the density-route cells of `mtp-policy-variance` join the regeneration list | 5.3, 7, 8 |
| C2 | the source reading landed | adopted. Law G is outside Díaz et al. Theorem 3 and Haneuse-Rotnitzky C4, which both need a bounded ratio, so G's rate argument is labelled the plan's own. Theorem 3 is cited for law T and the capped shift. The rev 1 claim "exact for exponential pieces" was false on unequal widths, and the rev 2 reading earns it (W3b). Minmod and the van Leer citation are gone with the limiter. Díaz-van der Laan's cross-validated bin family is weighed as a candidate (Table 1) | 0, 1.2, 2.1, 2.4, 2.6 |

## 0. Sources read

### 0.1 Literature (first-hand reading in `rows/Fix-9/sources.md`)

| source | read version and locator | what this plan uses it for |
| --- | --- | --- |
| Díaz, Williams, Hoffman & Schenck (2023), *JASA* 118(542):846-857, doi:10.1080/01621459.2021.1955691 | arXiv v4 (2006.01366v4) and the JASA supplement. Eq. (3) and the capped-shift display (Section 4, p. 14); EIF, Theorem 2 (p. 15); remainder, Lemma 1, eq. (5)-(6) (p. 16); Theorem 3 (Section 5.2, p. 22); Lemma 2 (pp. 22-23); classifier ratio, Section 5.4 (pp. 27-28). The JASA main text was not obtained, so the published numbering is unverified | the capped-shift ratio and the product remainder (2.1); Theorem 3's rate and **bounded-ratio** hypothesis (`P{r < c} = P{r^ < c} = 1`), which covers law T and the capped shift only; the classifier route's construction. The paper gives no rate for any ratio estimator and nothing on bins or tails |
| Haneuse & Rotnitzky (2013), *Stat Med* 32(30):5260-5277, doi:10.1002/sim.5907 | published layout, Sections 2-3; C3 (p. 5266), identity (7) (p. 5266), C4 (p. 5269) | identification (unchanged). C4 is a bounded-ratio condition, like Theorem 3. The self-normalised weights note in the docs (6) |
| Díaz Muñoz & van der Laan (2011), *Int J Biostat* 7(1), Art. 38, doi:10.2202/1557-4679.1356 | published version. Section 2 (estimator, eq. (3), p. 4; pooled hazard, p. 5); Section 2.2-2.3 (Denby-Mallows bin positions, cross-validated selection, pp. 5-6, eq. (6)); Section 4 (p. 13) | the pooled-hazard histogram the package ships; the remark that equal-mass bins oversmooth the tails; the cross-validated bin family weighed in 1.2. No consistency or rate result |
| Kooperberg & Stone (1991), *CSDA* 12(3):327-347, doi:10.1016/0167-9473(91)90115-I | published version. Section 2 (log-spline model, linear tails, pp. 329-330), Section 4 (transformation, pp. 331-333), Section 5 (knots, pp. 334-337) | prior art for a log density that is linear beyond the extreme knots, which the polygon's end half-bins do. No rate |
| Scott (1979), *Biometrika* 66(3):605-610, doi:10.1093/biomet/66.3.605 | published version. Eq. (4) (IMSE) and Eq. (5) (optimal width, p. 607) | the `n^(-1/3)` order of the core count, for a fixed-width histogram of a density with two bounded derivatives only. It is not a rate for a ratio or an unbounded dose |
| van Leer (1983), *Computational methods for ideal compressible flow*, NASA CR-172180 | public report, Sections 1.3 (eq. (2)), 2.1 (eq. (34)-(35)), 2.2 (eq. (39)) | read as a substitute for van Leer (1979) when rev 2 still had a limiter. It gives the clipping limiter `min(2 Delta-, delta, 2 Delta+)` and never mentions minmod. The shipped reading has no limiter, so it is not cited |

Not read (nothing below rests on them): van Leer (1977, 1979, 1980); the JASA main text of Díaz et
al. (2023); Stone (1990), *Ann Statist* 18:717-741; the Haneuse-Rotnitzky Supporting information;
Denby & Mallows (2009); Van Albada et al. (1982); Scott (1985) on frequency polygons. No source read
gives a consistency or rate result for a binned or a classifier ratio.

### 0.2 Code, studies and guides

| source | locator | what it gives |
| --- | --- | --- |
| Defect evidence | plans branch `claude/project-thread-tkiwcw`, `rows/X70/design-review-c.md` finding 1 | the untruncated density-route IC gap (0.17 to 0.71 at n = 2,000; 0.11 to 0.29 at 20,000) |
| X70 | `origin/claude/x70-part-c`: `tests/unit/test_hazard_mtp_study_design.py:462-522`, `tests/studies/hazard_mtp_law.py`, `tests/studies/hazard_mtp_pilot.py`, `tests/studies/canonical_hazard_mtp.py:26-78` (`GaussianDoseHazard` on `bin_edges(..., oracle_bins(n))`) | the halving rule (`IC_GAP_FALL` 0.5; bounds 0.30 and 0.10) and `test_the_untruncated_density_route_does_not` (513-518) |
| Binned density | `src/cleverly/learners/density.py` 1-53, 86-120, 122-218 (`hazard_design_bytes`, `_refuse_unaffordable`), 220-252 (`bin_edges`), 255-457 (`integrated` 398-410), 459-610 (`mass_between` 553-580), 614-700, 728-900 (`_grid` 737-758, preflight 821-888, `_lookup` 890-900), 940-1110, 1112-1160 | the shipped grid and histogram reading |
| Readers | `interventions/policy.py` 131, 1512-1660 (1633), 1712-1960, 2867-2890, 3004-3007, 4628-4641, 5100-5103, 5212-5220, 5682, 5721; `interventions/joint_density.py` 1-95 (76), 938, 1029, 1150-1208, 1360-1385, 1450-1500; `estimators/_nuisance.py` 2000-2101 (2085-2089), 2310-2370; `longitudinal/sequential.py` 1245, 2160-2230 (2185-2186); `estimators/targeting.py` 443-449; `estimators/dose_response.py` 41, 643-667, 763-766; `dose_response.py` 357-388; `validation/longitudinal.py` 1180, 1199; `estimators/serialize.py` 75-89 | every reader of the binned density; the review's grep confirms the list is complete |
| Configuration | `methods.py` 450-459, 509-532, 1117; `estimators/tmle.py` 823-827 (default learners), 1536; `longitudinal/estimator.py` 4401, 4506; `learners/library.py` 32-60 (53); `data/known_mechanism.py` 75, 87 | `density_bins`, `ratio`. The classifier route is refused beside a declared mechanism (87), and a known continuous density is refused (75) |
| Fixtures and tests | `tests/discrete_law_policy_point.py` 1-180, 264; `tests/discrete_law_shift.py` 84-87; `tests/discrete_law_shift_cde.py` 126-170; `tests/discrete_law_vector_density.py` 47-48; `tests/unit/test_density.py` 100, 196-209; the reviewer's `six.log` and `more.log` (54 tests failing under a reading-only patch) | 3.5, 4.2 |
| Studies | `tests/studies/canonical_policy_point_mtp.py` 406-489, `canonical_longitudinal_mtp.py` 364-380, `canonical_longitudinal_sdr.py` 658-668, `canonical_shift_policies.py` 131, 311-338, `canonical_stratified_incremental_msm.py` 199, 369-396, `oracle_density_bins.py` 1-15, `mtp_tuning` (`oracle_density`, 187-191); `rows/Fix-5/plan.md` rev 5, 6.5 (budget table) | entry points, `oracle_bins` users, budgets |
| Guides | `guide/science.md`, `guide/studies.md` (Sizing, Red cells, Design rules), `guide/linear-remainder-audit.md` rows 72, 75, `TRACKER.md` rows 1b, 49, 55 | process and rules |

## 1. Scope

### 1.1 Diagnosis (unchanged from rev 1, verified by the review)

Law G (`probes/rev2/laws.py`): `W1 ~ N(0, 1)`, `W2 ~ Bernoulli(1/2)`, `c(W) = 1 + 0.5 W1 + 0.5 W2`,
`A | W ~ N(c(W), 1.5²)`, `Y = Q0(A, W) + N(0, 1)`, `Q0(a, w) = 0.5 a - 0.1 a² + w1 + 0.5 w2 + 0.3 a w1`,
policy `Shift(+1)`. `psi0 = 0.7621`, efficiency SD 2.1803 (Monte Carlo, 4,000,000 draws). The ratio
`r0 = g(a - 1 | w) / g(a | w)` and the EIF `D0 = r0 (Y - Q0) + Q0(A + 1, W) - psi0` are closed form.

On main, with an oracle hazard (each row's exact bin probabilities, so only the representation is
left) and the correct outcome regression, the IC gap `SD(IC - D0)/SD(D0)` has median 0.35 at
n = 2,000 (10 draws, 0.23 to 0.70) and 0.48 at 20,000 (5 draws, 0.42 to 0.61) (`ictm.jsonl`,
shipped mode). The top equal-mass bin `[q(1 - 1/K), max]` is 2.3 wide at 2,000 and 3.0 at 20,000
against a shift of 1, so it widens with n. The histogram reads `r = 1` wherever `a` and `a - 1`
share it: the sample maximum read 1.0 against a true 2.9 to 8.2, and that bin carries 95 to 99% of
the squared ratio error. With exact bin masses the error `||r_n - r0||_n / SD(D0)` does not fall:
0.39, 0.43, 0.45, 0.46 at n = 2,000, 8,000, 20,000, 128,000 (Table 1). With a wrong outcome
regression (OLS on `[1, A, W1, W2]`) the remainder `sqrt(n) E_n[(r_n - r0)(Q0 - Q_n)] / SD(D0)`,
with exact masses, is -1.0, -2.1 and -5.8 SE at n = 2,000, 8,000 and 32,000 (means of 8, 8 and 4
draws, `drproxy2_v4.jsonl`). The density route is therefore not doubly robust on an unbounded dose.
On law C the remainder is 14.7, 18.9 and 30.9 SE.

### 1.2 The design comparison

Four laws, each with closed-form `r0` and EIF (`laws.py`):

| law | dose given `W` | policy | ratio | why it is here |
| --- | --- | --- | --- | --- |
| G | `N(c, 1.5²)` | `Shift(+1)` | unbounded | the defect; outside Díaz et al. Theorem 3 |
| T | G truncated to [-2, 4.5] | `Shift(1, cap=4.5)` | bounded | inside Theorem 3 and Haneuse-Rotnitzky C4 |
| C | `(1 - 0.0015) N(c, 1.5²) + 0.0015 N(20, 1.5²)` | `Shift(+1)` | unbounded | contamination: a few doses (about 3 at n = 2,000, 30 at 20,000) far beyond a gap (finding 1) |
| S | `c + 1.5 t_5` | `Shift(+1)` | bounded (ratio of t densities) | heavy tails with isolated extreme doses |

Truth and efficiency SD (Monte Carlo, 4,000,000 draws): G 0.7621, 2.1803; T 0.8013, 2.1639; C 0.7108,
2.5763; S 0.6111, 2.5332 (`truth2.json`).

The candidates, all on the same fitted bin masses:

- (a) **rev 2**: the grid of 2.5 read by the corrected, segmented log polygon of 2.4 (`cpoly`).
- (b) the **log frequency polygon**: the plain interpolant through `(m_b, log(p_b/w_b))` with
  linear tails, renormalised. It is rev 1's `TI` reading, with no correction and no segments.
- (c) the **shipped classifier route**: `ratio="classifier"` with the default stacked library.
- (d) the **shipped density route**: the equal-mass grid read as a histogram.

Beside them come rev 1's design and the rev 2 draft. The draft is the same grid read by a
mass-preserving piecewise exponential with minmod-limited corrected secants (`v4`). Also compared:
each half of (a) alone, the uncorrected segmented polygon, width factor 2, floor 40, and the
Díaz-van der Laan histogram family.

**Table 1. Exact bin masses (no learner, no targeting).** Median over draws of
`||r_n - r0||_n / SD(D0)`: 10 draws at 2,000 and 20,000, 3 at 128,000. Ranges are in
`probes/rev2/rep4_*.jsonl` and `rep5_*.jsonl`.

| candidate | G 2k | G 20k | G 128k | T 2k | T 20k | C 2k | C 20k | C 128k | S 2k | S 20k | S 128k |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| (d) shipped: equal-mass grid, histogram | 0.391 | 0.450 | 0.464 | 0.075 | 0.036 | 2.868 | 2.589 | 2.318 | 0.432 | 0.656 | 0.720 |
| reading only (equal-mass grid, rev 2 reading) | 0.082 | 0.064 | 0.054 | 0.014 | 0.0028 | 0.092 | 0.085 | 0.080 | 0.015 | 0.012 | 0.011 |
| grid only (rev 2 grid, histogram) | 0.225 | 0.092 | 0.048 | 0.036 | 0.014 | 0.204 | 0.076 | 0.043 | 0.098 | 0.026 | 0.010 |
| rev 1 (range cap, uncorrected minmod) | 0.066 | 0.025 | 0.015 | 0.012 | 0.002 | 0.184 | 0.737 | 0.430 | 0.030 | 0.009 | 0.003 |
| rev 2 draft (mass-preserving, minmod) | 0.062 | 0.0205 | 0.0101 | 0.012 | 0.0019 | 0.052 | 0.018 | 0.0090 | 0.019 | 0.0064 | 0.0020 |
| (b) log frequency polygon, rev 2 grid | 0.060 | 0.026 | 0.015 | 0.013 | 0.0019 | 0.062 | 0.019 | 0.0079 | 0.019 | 0.0050 | 0.0014 |
| uncorrected segmented polygon | 0.065 | 0.026 | 0.016 | 0.013 | 0.0019 | 0.054 | 0.025 | 0.014 | 0.019 | 0.0059 | 0.0019 |
| **(a) rev 2** | **0.044** | **0.0196** | **0.0100** | **0.012** | **0.0019** | **0.038** | **0.0156** | **0.0084** | **0.016** | **0.0058** | **0.0019** |
| (a) with width factor 2 | 0.045 | 0.018 | 0.0102 | 0.012 | 0.0019 | 0.041 | 0.019 | 0.0089 | 0.012 | 0.0054 | 0.0023 |
| (a) with floor 40 | 0.082 | 0.023 | 0.0117 | 0.014 | 0.0019 | 0.068 | 0.023 | 0.0098 | 0.019 | 0.0064 | 0.0020 |
| Díaz-van der Laan histogram, best of 56 (oracle selector) | 0.058 | 0.037 | | 0.019 | 0.005 | 0.035 | 0.021 | | 0.027 | 0.015 | |

The Díaz-van der Laan row picks, per draw and *using the truth*, the best of 7 bin counts (5, 9,
13, K/2, K, 2K, 4K) times 8 positions (`c` from 0, equal width, to infinity, equal mass). It
therefore bounds what any cross-validated selection over that library can reach. It picked the
largest count, 4K, in every draw, and still falls only by a factor of 1.6 per decade on G, against
2.2 for (a)
(`dm_*.jsonl`). With exact masses more bins always help, so the selector runs to the edge of the
library. A histogram also keeps the defect inside each bin, whatever the bin positions.

**Table 2. Learned hazards.** Median `||r_n - r0||_n / SD(D0)` over draws, maximum in brackets.
Each density is fitted once per grid and read by every reading (`lrn.jsonl`, and `dread*.jsonl`
from the cached fits). The learners:

- boosting: the default library's `HistGradientBoostingClassifier` settings, cross-fitted;
- pooled logistic: bin indicators with a common `W` slope, which is what a user passing
  `LogisticRegression` gets; fitted in sample;
- per-bin-slope logistic: fitted in sample.

The logistic learners are misspecified for all four laws. The number after the learner counts
the draws. Cells in italics, in the logistic rows at 20,000, were read by the plain polygon (b),
because those fits ran before (a) was added to the probe and were not cached. At 2,000, (b) and (a)
agree within 10% on these learners. The default stacked hazard library (`treatment_learner=None`,
cross-fitted) was started on G at 2,000: one fit had not finished after 45 minutes (its random
forest on the long table dominates), so it is not in the table. The study runs it (5.1).

Boosting at 20,000 has 2 cached draws per law, because one fit on both grids costs 16 to 33
minutes. On G the rev 2 grid columns come from draws 3 and 4, and the
shipped and reading-only columns (italics: plain polygon) from draws 0 to 2, which ran before
caching. One of those early draws, draw 1, was a bad boosting fit on the rev 2 grid: 0.34 with the
draft reading and 0.59 with the plain polygon, against 0.10 on the equal-mass grid. Together with
the draw of 15 at 2,000, this shows that boosting can misfit the refined outer bins. The study's 20
and 10 draws (5.1) measure how often.

| learner | law | n | (d) shipped | reading only | grid only | rev 2 draft | uncorrected seg. polygon | **(a) rev 2** | (a) width 2 | (a) floor 40 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| boosting (10) | G | 2k | 0.71 [1.7] | 0.35 [0.74] | 0.59 [15] | 0.55 [7.1] | 0.31 [4.3] | **0.39 [3.8]** | | |
| boosting (10) | T | 2k | 0.43 [0.66] | 0.34 [0.52] | 0.40 [0.63] | 0.39 [0.52] | 0.35 [0.57] | **0.36 [0.57]** | | |
| boosting (10) | C | 2k | 5.25 [9.1] | 0.31 [0.98] | 0.41 [0.67] | 0.32 [0.36] | 0.24 [0.27] | **0.28 [0.33]** | | |
| boosting (10) | S | 2k | 0.76 [1.4] | 0.20 [0.28] | 0.28 [0.33] | 0.24 [0.34] | 0.18 [0.21] | **0.19 [0.22]** | 0.19 [0.94] | |
| pooled logistic (10) | G | 2k | 0.47 [1.0] | 0.15 [0.17] | 0.32 [0.50] | 0.20 [0.33] | 0.17 [0.22] | **0.18 [0.26]** | 0.15 [0.20] | 0.14 [0.18] |
| pooled logistic (10) | T | 2k | 0.17 [0.39] | 0.13 [0.27] | 0.18 [0.85] | 0.17 [0.60] | 0.16 [0.43] | **0.17 [0.45]** | 0.16 [0.31] | 0.13 [0.27] |
| pooled logistic (10) | C | 2k | 3.36 [5.2] | 0.16 [0.23] | 0.23 [0.44] | 0.15 [0.21] | 0.13 [0.16] | **0.14 [0.19]** | 0.12 [0.14] | 0.12 [0.16] |
| pooled logistic (10) | S | 2k | 0.56 [1.1] | 0.10 [0.16] | 0.18 [0.22] | 0.14 [0.21] | 0.11 [0.14] | **0.11 [0.14]** | 0.10 [0.13] | 0.10 [0.16] |
| per-bin logistic (10) | G | 2k | 0.37 [1.1] | 0.14 [1.0] | 0.30 [0.77] | 0.28 [0.66] | 0.19 [0.59] | **0.20 [0.63]** | 0.18 [0.29] | 0.14 [0.56] |
| per-bin logistic (10) | T | 2k | 0.17 [0.20] | 0.13 [0.15] | 0.17 [0.28] | 0.18 [0.30] | 0.15 [0.21] | **0.15 [0.25]** | 0.13 [0.16] | 0.13 [0.15] |
| per-bin logistic (10) | C | 2k | 2.87 [3.3] | 0.18 [0.92] | 0.27 [0.51] | 0.23 [0.50] | 0.17 [0.21] | **0.18 [0.24]** | 0.15 [0.20] | 0.13 [0.27] |
| per-bin logistic (10) | S | 2k | 0.46 [0.92] | 0.11 [0.14] | 0.21 [0.24] | 0.20 [0.22] | 0.14 [0.16] | **0.14 [0.16]** | 0.12 [0.99] | 0.11 [0.13] |
| boosting (2) | G | 20k | 0.63 [0.63] | *0.14 [0.15]* | 0.20 [0.25] | 0.17 [0.19] | 0.14 [0.16] | **0.14 [0.17]** | | |
| boosting (2) | T | 20k | 0.13 [0.15] | 0.096 [0.10] | 0.11 [0.11] | 0.11 [0.11] | 0.092 [0.10] | **0.093 [0.10]** | | |
| boosting (2) | C | 20k | 2.53 [2.65] | 0.14 [0.15] | 0.13 [0.13] | 0.12 [0.13] | 0.11 [0.12] | **0.11 [0.12]** | | |
| boosting (2) | S | 20k | 1.11 [1.56] | 0.058 [0.06] | 0.090 [0.10] | 0.086 [0.09] | 0.073 [0.08] | **0.073 [0.08]** | | |
| pooled logistic (10) | G | 20k | 0.75 [0.98] | *0.15 [0.18]* | 0.31 [0.51] | 0.27 [0.36] | | *0.22 [0.35]* | *0.21 [0.25]* | *0.27 [0.34]* |
| pooled logistic (10) | T | 20k | 0.19 [0.20] | *0.16 [0.19]* | 0.25 [0.37] | 0.25 [0.37] | | *0.23 [0.36]* | *0.22 [0.26]* | *0.23 [0.36]* |
| pooled logistic (10) | C | 20k | 3.27 [3.7] | *0.15 [0.16]* | 0.28 [0.60] | 0.20 [0.59] | | *0.16 [0.22]* | *0.14 [0.19]* | *0.18 [0.21]* |
| pooled logistic (10) | S | 20k | 0.69 [1.9] | *0.08 [0.09]* | 0.15 [0.19] | 0.15 [0.23] | | *0.13 [0.15]* | *0.10 [0.11]* | *0.12 [0.14]* |
| per-bin logistic (10) | G | 20k | 0.58 [0.68] | *0.13 [0.16]* | 0.28 [0.47] | 0.22 [0.27] | | *0.19 [0.26]* | *0.16 [0.19]* | *0.20 [0.29]* |
| per-bin logistic (10) | T | 20k | 0.10 [0.11] | *0.09 [0.10]* | 0.16 [0.34] | 0.16 [0.33] | | *0.15 [0.32]* | *0.09 [0.10]* | *0.15 [0.32]* |
| per-bin logistic (10) | C | 20k | 2.72 [3.0] | *0.15 [0.15]* | 0.23 [0.42] | 0.17 [0.41] | | *0.12 [0.18]* | *0.11 [0.13]* | *0.13 [0.18]* |
| per-bin logistic (10) | S | 20k | 0.68 [1.7] | *0.07 [0.08]* | 0.13 [0.18] | 0.13 [0.23] | | 0.12 [0.18] | 0.08 [0.10] | *0.12 [0.13]* |

**Table 3. The classifier route** (default stacked library, `ratio="classifier"`, cross-fitted):
`||r_n - r0|| / SD(D0)` and the TMLE IC gap. Medians over 10 draws at 2,000 and 2 at 20,000, with
ranges. Beside it is the best density-route cell of Table 2 for the same law and size: the best
learner read by (a) at 2,000, and boosting read by (a) at 20,000.

| law | n | classifier ratio error | classifier IC gap | best density route, (a) | seconds per fit (classifier) |
| --- | --- | --- | --- | --- | --- |
| G | 2,000 | 0.026 (0.014-0.041) | 0.041 (0.029-0.069) | 0.18 (pooled logistic) | 68 |
| T | 2,000 | 0.081 (0.069-0.103) | 0.084 (0.078-0.107) | 0.15 (per-bin logistic) | 68 |
| C | 2,000 | 0.73 (0.46-1.95) | 0.57 (0.22-1.27) | 0.14 (pooled logistic) | 66 |
| S | 2,000 | 0.12 (0.10-0.17) | 0.12 (0.10-0.22) | 0.11 (pooled logistic) | 69 |
| G | 20,000 | 0.009 (0.008-0.010) | 0.012 (0.010-0.014) | 0.14 (boosting) | 610 |
| T | 20,000 | 0.090 (0.085-0.094) | 0.094 (0.090-0.097) | 0.093 (boosting) | 605 |
| C | 20,000 | 0.16 (0.14-0.18) | 0.16 (0.15-0.16) | 0.11 (boosting) | 614 |
| S | 20,000 | 0.059 (0.058-0.060) | 0.061 (0.060-0.062) | 0.073 (boosting) | 609 |

On law T the classifier's error does not fall from 2,000 to 20,000 (0.081, then 0.094 and 0.085),
while the density route's falls from 0.36 to 0.093. Two draws cannot settle it, but it is the
pattern of a bias. A capped shift's ratio has a jump at `u - delta`, and the treated piece ends at
`u`, and a smooth log-odds model fits neither. OQ1 asks for a row to diagnose it.

**Table 4. TMLE level with an oracle hazard** (exact bin probabilities fitted through the package,
correct outcome regression, no cross-fitting). The IC gap `SD(IC - D0)/SD(D0)`: median over 40 draws
at 2,000 and 20 at 20,000, with the fall (the ratio of the two medians). Shipped: 10 and 5 draws.
Sources: `ictm.jsonl`, `ictm40.jsonl`, `ictm_poly.jsonl`.

| reading on the rev 2 grid | G 2k | G 20k | G fall | T 2k | T 20k | T fall | C 2k | C 20k | C fall | S 2k | S 20k | S fall |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| (d) shipped (equal-mass grid, histogram) | 0.349 | 0.483 | 1.39 | 0.077 | 0.035 | 0.45 | 2.61 | 2.66 | 1.02 | 0.483 | 1.03 | 2.14 |
| rev 2 draft (mass-preserving, minmod) | 0.063 | 0.021 | 0.34 | 0.027 | 0.0087 | 0.33 | 0.053 | 0.019 | 0.35 | 0.020 | 0.0069 | 0.36 |
| uncorrected segmented polygon | 0.066 | 0.030 | 0.46 | 0.027 | 0.0088 | 0.32 | 0.056 | 0.025 | 0.46 | 0.021 | 0.0068 | 0.32 |
| **(a) rev 2** | **0.051** | **0.0195** | **0.38** | **0.027** | **0.0088** | **0.33** | **0.041** | **0.0159** | **0.39** | **0.017** | **0.0065** | **0.38** |

**Choice.** On merits the density route ships (a). Three findings drive this.

- **The reading must interpolate.** With learned bins, every polygon beats the mass-preserving
  reading on every law and learner. On G with boosting at 2,000 the error is 0.31 to 0.39 against
  0.55 for the draft. A mass-preserving reading reproduces each bin's noisy level, and the
  polygon's log density between two centres is a convex combination of two levels, which averages
  their errors (2.4).
- **The polygon must be corrected and segmented.** Without the correction, its oracle-hazard gap
  falls only by a factor of 0.46 per decade on G and C, close to X70's 0.5 rule, and its exact-mass
  error on G at 128,000 is 0.016 against 0.010. Without segments, the plain polygon interpolates
  across gaps: with a pooled logistic on G at 2,000 its worst draw is 3.2, against 0.26 for (a). The correction costs
  something with noisy learned bins: the uncorrected polygon is 1 to 25% better there (boosting on G
  at 2,000: 0.31 against 0.39). The plan accepts that cost, because the gated property is
  convergence and the correction is what keeps it.
- **The grid is needed for convergence.** It is not always better at fixed n. With exact masses,
  the reading without the grid stalls: 0.082, 0.064 and 0.054 at 2,000, 20,000 and 128,000 on G,
  and 0.092, 0.085 and 0.080 on C. With the grid, the error falls at about the rate of 2.6. With
  misspecified logistic hazards, the refined grid raises the error at 20,000: for the pooled
  logistic on G, 0.22 on the rev 2 grid against 0.15 on the equal-mass grid, both read by a
  polygon. The extra outer bins expose the misspecification. Those learners are inconsistent
  whatever the grid, so the docs point their users to a flexible hazard learner.

Width factor 2 and floor 40 trade exact-mass accuracy for learned-hazard variance. Floor 40 loses
with exact masses at 2,000 on every law (G 0.082 against 0.044) and wins only with the logistic
learners. Width 2 is within 10% of width 1 with exact masses and 5 to 20% better with the logistic
learners at 2,000. The plan keeps width 1 and floor 20. Its own gates use the oracle hazard, where
width 1 is the measured design. OQ3 puts width 2 to the reviewer with these numbers.

The classifier route against the density route is a separate question, put to Eric as OQ1. On G
the classifier is 7 to 15 times more accurate than the best density route at both sizes. On T it
is 2 times more accurate at 2,000 and level at 20,000, where it has stopped improving. On S it is
level at 2,000 and 20% better at 20,000. On C it is worse: 0.73 against 0.14 at 2,000, with an IC
gap of 0.57, and 0.16 against 0.11 at 20,000.

Finding 1's case is law G with row 0 moved 25 above its centre, exact masses, and the error taken
over the other rows (`outlier2.jsonl`, 3 seeds at each size). The extreme dose leaves (a) unchanged:
0.053, 0.062, 0.073 against 0.052, 0.066, 0.075 clean at 2,000, and 0.009, 0.022, 0.021 against
0.013, 0.023, 0.021 at 20,000. Rev 1 rose to 0.44 to 0.53 and 0.25 to 0.26, and the shipped route to
3.9 to 4.9.

### 1.3 What ships

One representation for every binned conditional density in the package:

1. **Grid** (2.5). `bin_edges(values, n_bins)` returns the equal-mass core of `n_bins` bins. Every
   core bin wider than the interior mean core width is split, runs of empty pieces become gap
   bins, and split pieces are merged so each non-gap bin holds at least
   `min(TAIL_ROWS, rows in its stretch)` observations. Core edges are never removed. Edges stay
   whole-sample and fold-independent. Explicit `edges=` are used as given.
2. **Occupancy.** Every `ConditionalDensity` carries `occupied`, the `(B,)` mask of bins that hold
   at least one observation of the sample the edges came from.
3. **Reading** (2.4). `density_at` and every other reader evaluate the corrected, segmented log
   polygon of each row's bin probabilities. Segment masses are kept, so the total mass, the fitted
   hazards, the pooled likelihood and `integrated()` are unchanged. Bin masses inside a multi-bin
   segment move by the interpolation.
4. **Interval masses** in closed form (`ConditionalDensity.mass_between`), used by
   `MixedDensity.mass_between` and the vector collapse paths.
5. **Diagnostic.** `crossing_fraction`, `warn_if_unresolved` and `_CROSSING_WARNING` are replaced by
   `flat_fraction(shifted, observed)`. It is the share of moved rows whose observed and moved dose
   fall in one flat bin (an empty bin, or a one-bin segment), where the ratio is exactly 1. A fit
   warns when it exceeds one half, as the old warning did (finding 14). The polygon has no flat
   bins elsewhere, so the warning now fires only where the grid has no information.

### 1.4 Refused, and with which text

Nothing new is refused. `bin_edges` keeps its `DataError` for too few distinct values
(density.py:239-244), naming the requested core count. Rule B of `_refuse_undeclared_atoms`
(policy.py:2884) stays on the core count `K` (policy.py:3007, 5103).

### 1.5 Out of scope

- Hazard-learner consistency. The pooled logistic and the per-bin-slope logistic are misspecified
  for these laws, and their rows are reported (5.1). The docs say the density route needs a
  hazard learner flexible enough for the dose. They also say that with a parametric hazard learner
  the tail refinement can raise the error, on a bounded dose and, at 20,000, on an unbounded one
  (Table 2).
- The default `ratio` (OQ1, a decision for Eric). PR 1 makes the density route correct whatever the
  default is. The default is `"density"` today (`tmle.py:1303`). The classifier route covers point
  fits with a `ModifiedTreatmentPolicy` and longitudinal fits with a continuous or vector node
  (`methods.py:454-458`). The density route stays the only route for mixed doses with atoms, the
  dose-response readers, and fits beside a declared mechanism
  (`known_mechanism.py:87`).
- The core count `default_density_bins` (OQ6).
- Self-normalised weights (Haneuse-Rotnitzky's `mu_Q`): a docs note only.

## 2. Theory

### 2.1 Estimand, EIF, remainder

`O = (W, A, Y)`, `A` continuous with density `g(a | w)`, `Q(a, w) = E[Y | A = a, W = w]`, policy
`d(a, w)`, `psi(P) = E_P[Q(d(A, W), W)]`, `g^d` the density of `d(A, W)` given `W` (needs
`g^d << g`), `r = g^d / g`. Uncapped shift: `r = g(a - delta)/g(a)`. `Shift(delta, cap=u)` on
`[l, u]`: `r = g(a - delta)/g(a) 1{a - delta >= l, a <= u} + 1{a > u - delta}`. This matches Díaz et
al.'s capped-shift display after Eq. (3) (arXiv v4 p. 14). The `l` indicator is this plan's, true
because `g` vanishes below `l` (`sources.md` 1(a)).

EIF `D = r (Y - Q) + Q(d(A, W), W) - psi` (Díaz et al. Theorem 2). For any `P^`,
`psi(P^) - psi0 + P0 D(P^) = E0[(r^ - r0)(Q0 - Q^)]` by the change of variables
`E0 f(d(A, W), W) = E0[r0 f(A, W)]`. This is Díaz et al. Lemma 1, eq. (5), at `tau = 1` up to sign
(`sources.md` 1(c)). Cauchy-Schwarz bounds it by `||r^ - r0|| ||Q^ - Q0||`.

**Which theorem covers which law.** Díaz et al. Theorem 3 gives asymptotic linearity and efficiency
under the product rate `||r^ - r|| ||m~ - m|| = o_P(n^(-1/2))`, cross-fitting, and a **bounded
ratio** (`P{r < c} = P{r^ < c} = 1`). Haneuse-Rotnitzky's C4 is also a bounded-ratio condition. Law
T and every capped shift on a bounded dose satisfy it, so Theorem 3 applies there. Laws G and C have
unbounded `r0` and are outside both. For them this plan keeps the linearisation (Lemma 1 needs no
bound, and Cauchy-Schwarz needs only finite norms) and argues the remaining conditions itself:
`E0 r0² < inf` for a finite bound, and the rate argument of 2.6. That argument is the plan's own
and is labelled so in the docs. Law S has a bounded ratio but an unbounded dose, so as far as the
ratio is concerned it is inside Theorem 3.

**The rate the ratio estimator needs.** With a correctly specified outcome regression, any
consistent `r^` satisfies the product condition. The binding requirement is then that the IC
converges, `||D(P^) - D(P0)|| -> 0`, which the IC gap measures. With `Q^` at `n^(-1/4)`, `r^` needs
`o(n^(-1/4))` (Theorem 3's sufficient pair). Double robustness through the density alone needs
`E0[(r^ - r0)(Q0 - Q_inf)] = o(n^(-1/2))`. Lemma 2 of Díaz et al. gives consistency only, no rate.

### 2.2 Linear-remainder verdict

Not the linear form. No regression is fitted on an estimated index or a generated regressor: the
hazard learner regresses bin-stop indicators on `(W, bin)`, the outcome regression `Y` on `(A, W)`,
and the policy is a declared function. The grid and the occupancy mask depend on the marginal of
`A` only. The remainder is the product above (`guide/linear-remainder-audit.md` rows 72 and 75).
Interval status stays `influence_curve`.

### 2.3 Why the shipped representation fails on an unbounded dose

The cause is equal-mass bins read as a histogram. On a Gaussian conditional law the top bin runs
from about `z_K = sqrt(2 log K)` to `z_n = sqrt(2 log n)` standard units, so its width grows like
`(1 - 1/sqrt(3)) sigma sqrt(2 log n)`. Inside it the histogram reads `r^ = 1` where `a` and
`a - delta` share the bin, while `r0 >= exp(delta z_K/sigma - delta²/(2 sigma²))`. Measured: the
error does not fall over 2,000 to 128,000 (Table 1). This is the failure Díaz-van der Laan relay from
Denby and Mallows: equal-area bins oversmooth the tails (Section 2.2, pp. 5-6). On law C the
shipped top bin reaches from the main tail to the far component, and the error is 2.3 to 2.9
efficiency SDs. On S the isolated extreme doses do the same (0.43 to 0.72).

### 2.4 The reading

For row `i`, take bin probabilities `p_b`, widths `w_b`, centres `m_b`, and levels
`l_b = log(p_b / w_b)`, with probabilities floored at the smallest positive double. `occupied` marks
the bins that hold an observation of the grid sample.

1. **Segments.** An empty bin reads `p_b / w_b` and breaks the grid. A *segment* is a maximal run of
   occupied bins. A one-bin segment reads `p_b / w_b`.
2. **Knots.** In a segment of two or more bins, knot `b` sits at `m_b` with value
   `c_b = l_b - phi(s_b w_b)`. Here `phi(x) = log(sinh(x/2)/(x/2))` is the log-average of
   `exp(s (a - m_b))` over the bin, so `c_b` estimates `log g(m_b)` rather than the log of the bin
   average (finding 2). The slope `s_b` is the central secant `(t_{b-1} + t_b)/2` of the knot values
   themselves, with `t_b = (c_{b+1} - c_b)/(m_{b+1} - m_b)`. A segment's end bins take the nearest
   inner secant, and a two-bin segment its one secant. The knots are the fixed point of this map,
   iterated from `s = 0` to a relative tolerance of 1e-12, at most 100 passes.
3. **Interpolation.** `log g^` is linear between adjacent knots of a segment. In the segment's two
   end half-bins it continues the end secant: a linear log tail, which is the form Kooperberg and
   Stone give their log density beyond the extreme knots (Section 2).
4. **Segment masses.** Each segment of two or more bins is rescaled so that its integral equals the
   sum of its `p_b`. The integral is closed form, a sum of `int exp(linear)` over the pieces.

Every step is a function of the row's own `p_b` and the sample's grid, so the reading is the same
in every reader (`density_at`, `_lookup`, `mass_between`, the collapse paths).

**Properties, each tested in 4.1.**

- *Segment masses are preserved.* So are the total mass, `integrated()` and a mixed density's
  continuous mass. The mass of an individual bin inside a multi-bin segment is not preserved; it
  moves by the interpolation (W3a).
- *Exact for exponential pieces on any widths.* For `g ∝ exp(s a)` on a segment, `c_b = log g(m_b)`
  at the fixed point, the interpolant is exactly linear, and the rescale factor is 1 (W3b:
  1.3e-15 relative on the review's unequal widths; the uncorrected polygon errs by 0.24).
- *Flanked bins are exact.* A support bin flanked by empty bins reads `p_b / w_b` exactly, which
  keeps the discrete exact-law fixtures exact once their support bins are flanked (3.5).
- *No new extremum inside a segment.* Between two knots `log g^` lies between their values. Only
  the end half-bins extrapolate, and by at most half a bin's secant.
- *The fixed point exists and is unique.* `phi` is even and smooth, with `|phi'| < 1/2`. A
  change of `s` moves `t_b` by at most `(w_b + w_{b+1}) max|phi'| / (m_{b+1} - m_b)`, which is
  `2 max|phi'|` times the change, because `m_{b+1} - m_b = (w_b + w_{b+1})/2`. The central average
  and the end rules are 1-Lipschitz in the sup norm. The map is therefore a contraction with factor
  `2 max_b |phi'(s_b w_b)| < 1`. The factor is about `|s w|/6` for flat bins and approaches 1 only
  when `|s_b w_b|` is large. Measured on W3b: 9.6e-5 after 4 passes, 4.3e-9 after 10, 2e-15 after
  20 (`w3b.jsonl`). With exact masses on G, C and S at 20,000, 4 and 50 passes give the same error
  to five digits (`iters.jsonl`). This argument is the plan's own; no source read covers it.
- *Local accuracy.* Where `log g` is `C²` and the widths are at most `h`, the knot error is
  `O(h² sup |(log g)''|)` (the correction removes the first-order term), and so is the
  interpolation error between knots.

**Why the plan stops preserving bin masses.** Rev 1 and the rev 2 draft preserved each bin's mass.
That bought three things, and segments keep all three. Discrete fixtures stay exact (one-bin
segments). Interval masses stay closed form, because the polygon is piecewise exponential.
`integrated()` and a mixed density's total mass stay exact, because segment masses are kept. What
preservation costs is accuracy with learned bins, which the shipped package always has. A
mass-preserving reading must reproduce each bin's estimated level, error included. The polygon's
value at fraction `t` between two centres is `(1 - t) c_b + t c_{b+1}`. With independent level
errors of equal variance, its error variance is `((1 - t)² + t²)` times one level's: half at the
midpoint. Table 2 measures the gain on every law and learner, and Table 1 shows no loss with exact
masses.

**What changes for the hazard model.** Nothing in the fit. The Super Learner still selects bin
masses by the pooled negative log-likelihood, and the targeted fit fluctuates `Q`, not `g`. The
density in the ratio is the reading of those masses, not their histogram. Inside a multi-bin
segment its bin masses differ from the fitted ones by the interpolation, `O(h²)` with exact masses.

### 2.5 The grid

Inputs: dose values `a` (the rows the grid is read from), core count `K`, `TAIL_ROWS = 20`, width
factor 1, gap factor 2.

1. Core: the current equal-mass edges `e_0 < ... < e_K` (quantiles, duplicates dropped, outer edges
   padded by 1e-9 of the span; `K` here is the count that survives).
2. Width cap: `h = (e_{K-1} - e_1) / (K - 2)`, the mean width of the `K - 2` interior core bins. One
   extreme dose moves only `e_0` or `e_K`, so it cannot coarsen the grid (finding 1, remediation 2).
3. Split: a core bin wider than `h` is cut into `ceil(w/h)` equal pieces.
4. Gap bins: inside a split core bin, a maximal run of pieces that holds no observation and spans
   more than `2h` becomes one empty bin.
5. Floor: each remaining maximal stretch of pieces inside the core bin holds some number `m` of
   observations. It is merged from its outer end (farther from the sample median) inward, closing a
   bin once it holds at least `min(TAIL_ROWS, m)` observations. A short remainder at the inner end
   joins the last closed bin.

Consequences, stated exactly (finding 3). Core edges are never removed, so `B >= K`, and a core bin
that is not split keeps its `n/K` rows whatever `n/K` is. Every non-gap bin created by a split
holds at least `min(TAIL_ROWS, m)` rows of its stretch. Splits happen only in core bins wider than
`h`, which on a unimodal law are the outer ones. Two bounds hold, and the preflight computes the
actual grid:

- `B <= sum_b ceil(w_b / h)` over the core bins;
- `B <= K + sum_{split b} (2 floor(m_b / min(TAIL_ROWS, m_b)) + 1)`.

Measured (`gridcheck3.jsonl`):

- law G, n = 200, `K` = 20 (10 rows per core bin): `B` = 20, nothing split;
- n = 2,000, `K` = 26: `B` = 38, every bin at least 20 rows;
- n = 2,000 at `oracle_bins` (`K` = 320, 6 rows per core bin): `B` = 340, core kept, pieces of at
  least 6 rows, 10 gap bins;
- n = 20,000, `K` = 55: `B` = 94; at `K` = 1,486: `B` = 1,569.

On C and S the gap rule creates 1 to 9 gap bins at the default count. An isolated extreme dose forms
its own one-row bin, read flat as a one-bin segment, which protects every other row. The price is
paid at that row alone. On S the largest dose's own ratio is read at a median 0.10 of the truth at
2,000 and 0.05 at 20,000, because the empty gap bin below it carries little mass
(`witness2.jsonl`). That row's weight is
lost rather than inflated, and with a bounded ratio its effect on the estimate is `O(1/n)`.

`density_bins` keeps meaning the core count. `oracle_density_bins.py:1-15` is restated:
`K = 320 (n/2,000)^(2/3)` sets the core, and the tail refinement adds at most the pieces the floor
allows.

`TAIL_ROWS = 20` (finding 17): a bin probability estimated from `m` rows has a relative standard
error of about `1/sqrt(m)`, 22% at 20 rows. The floor bounds that error in the outer bins, where
`r0` weights it most. The default boosting learner's `min_samples_leaf = 20` counts long-table
records, not rows in a bin, so it is an analogy only. Floor 40 is worse with exact masses on every
law at 2,000 and better only with the logistic learners (Tables 1 and 2).

### 2.6 Rates: what is derived and what is measured (finding 7)

**Derived (the plan's own argument; law G is outside the published theorems, 2.1).** With exact bin
masses, write `psi = log g(. | w)` and split `||r^ - r0||` into two parts.

1. *Width-limited bins.* The interior widths are at most `h`. On law G,
   `h = O(n^(-1/3) sqrt(log n))`, because the core interior spans `O(sigma sqrt(log K))`. The
   knot and interpolation errors are `O(h² |psi''|) = O(h²/sigma²)` (2.4). So the contribution is
   `O(h² ||r0||) = O(n^(-2/3) log n)`. The rev 2 draft had a third part, an `O(h^(3/2))` term from
   the limiter's flat bin at each row's mode. The polygon has no such bin, so that term is gone.
2. *Segment ends.* The last bin of the top segment holds about `TAIL_ROWS` rows. Its width is about
   `sigma log(TAIL_ROWS) / z_n`, the Gaussian order-statistic spacing, with `z_n = sqrt(2 log n)`.
   Its end half-bin is extrapolated along the end secant, with error `O(w²/sigma²)`, that is
   `O((log TAIL_ROWS)² / log n)` in `psi`, on mass `TAIL_ROWS/n`, where
   `r0 <= exp(delta z_n/sigma)`. The contribution is `n^(-1/2) exp(O(sqrt(log n)))`, which is
   `n^(-1/2 + o(1))`.

So `||r^ - r0|| = n^(-1/2 + o(1))` on law G under these conditions: bounded `psi''` where `r0` has
mass, outer bins whose width shrinks with the order-statistic spacing, and isolated doses split off
by gap bins. It is not a uniform statement over a class: the `o(1)` is `O(1/sqrt(log n))` times
constants of the law.

The general statement in the docs is conditional. Suppose `log g(. | w)` has a bounded second
derivative where `r0` has mass and the outer bins' relative error is bounded. Then
`E0[r0² 1{outer bins}] <= (E0 r0^4)^(1/2) P(outer)^(1/2) = O(n^(-1/2))` when `E0 r0^4 < inf`, so the
representation contributes `O(n^(-1/4))`. Law C satisfies the moment condition. `Scale(1.25)` on a
Gaussian does not (`E r0^4 = inf`) and stays a reported stress case.

**Measured.** With exact masses on G (`rep5_G_*.jsonl`), the error of (a) is 0.044, 0.030, 0.0196,
0.0152 and 0.0100 at n = 2,000, 8,000, 20,000, 32,000 and 128,000. The least-squares exponent is
0.37 (0.36 end to end), a fall of 0.44 per decade. The derived segment-end term predicts this. Over
2,000 to 128,000, `n^(-1/2)` falls by a factor of 8 while `exp(delta z_n/sigma)` grows by 1.88
(`z_n` from 3.90 to 4.85), an exponent of 0.35. In this range the `o(1)` is therefore worth about
0.15 in the exponent, and the plan does not claim `n^(-1/2)` at practical sizes. At the TMLE level
with the oracle hazard (Table 4), the gap falls by 0.38 per decade on G, 0.33 on T, 0.39 on C and
0.38 on S.

**Learned hazards (assumption, not derived).** The reading is a smooth function of each row's log
bin probabilities over a bin and its two neighbours on each side. The interpolation is linear in
the knots, and the knots are a contraction's fixed point. So the estimation part of `||r^ - r0||` is
bounded by a constant times the `r0²`-weighted `L2(P0)` error of `log p^_b(W)` over the bins at `A`
and `A - delta` and their neighbours. The plan assumes this error is `o_P(n^(-1/4))`. No rate for
any hazard learner is claimed, and none of the sources gives one.

**Fall-rule margin.** The rate the plan can defend, `n^(-1/2) exp(delta z_n/sigma)`, gives a fall of
about 0.45 per decade on G between 2,000 and 20,000. That is too close to X70's 0.5 to gate on. The
measured oracle-hazard falls are 0.33 to 0.39, below the defended rate because the IC gap also
carries the outcome residual. The study therefore gates the fall at **0.6**, which leaves a margin
of 1.33 over the defended rate and 1.5 over the measured fall. The pre-fix controls still fail it
(G 1.39, C 1.02). At the planned 80 and 30 draws, the pilot bootstrap gives the fall clause a pass
probability of 1.0 on G, T and C. At 0.5 it would be 0.961 on G (`icboot4.jsonl`). The design test
recomputes it from the study's own pilot (5.1). The uncorrected polygon falls by 0.46, and would
pass a 0.5 rule with probability only 0.82 on G and 0.75 on C (`icboot2.py`).

### 2.7 Where intervals ship

Unchanged: point, continuous, longitudinal (`LTMLE`, `SDR`) and vector MTPs, the continuous MSM and
dose-response readers ship `influence_curve` intervals on the density route. Support rows keep their
kind, and verdicts are recomputed from the regenerated studies.

## 3. Code

### 3.1 `src/cleverly/learners/density.py`

- Module docstring 1-53: replace "What the bins cost" (35-42) with the grid (2.5), the reading
  (2.4), segment-mass preservation and the conditional rate statement in words, labelled as the
  package's own argument. Lines 27-29 (finding 18): the Super Learner's negative log-likelihood
  selects bin masses, and the reading derives the density from them.
- 86-93: delete `_CROSSING_WARNING`. Add `TAIL_ROWS = 20` and `_FLAT_WARNING = 0.5` with the
  rationale of 2.5 and 1.3.
- `bin_edges` (220-252): the grid of 2.5, signature unchanged (`n_bins` is the core count). The
  current body becomes the private `_equal_mass_edges`. Reference implementation:
  `probes/rev2/grids3.py:gap_edges` with `floor = TAIL_ROWS`, `width_factor = 1`, `gap_factor = 2`.
- `ConditionalDensity` (283-457):
  - a new required field `occupied: BoolArray` of shape `(B,)`, validated in `__post_init__` and
    kept by `subset`;
  - `density_at` (372-396) evaluates the reading through a private
    `_reconstructed(probabilities, edges, occupied, values)`;
  - knots and segment scales come from `_knots(probabilities, edges, occupied)` on each call and
    are never cached on the instance (finding 11: a cached `(n, B)` array would be pickled with
    every saved result, `serialize.py:81`). Callers that read one density at several dose arrays
    pass them in one call, so the knots are computed once;
  - a new `mass_between(lower, upper)`, the closed form: the scale times
    `sum over pieces of (x1 - x0)(exp(y1) - exp(y0))/(y1 - y0)` on the overlapped pieces, with the
    `y = const` limit;
  - a new `flat_fraction(shifted, observed)` (1.3), and `crossing_fraction` (412-432) deleted;
  - `integrated()` (398-410) is unchanged and documented as the segment-mass sum.
  Reference implementation: `probes/rev2/recon.py:cpoly` with its defaults (`segment_slopes` with
  `limiter="central"`, which is the plain central secant of 2.4 and clips nothing, and `phi`).
- `MixedDensity.mass_between` (553-580): delegates to the continuous part's closed form.
- `_lookup` (890-900): the same reading, taking `occupied`. A new `_lookup_mean(probabilities,
  edges, occupied, lower, upper)` serves the collapse paths.
- `fit_conditional_density` (940-1110), `predicted_at` (1036-1048): compute `occupied` from the grid
  sample once, and pass it to the `ConditionalDensity` and to every `_lookup`. `predict_designs`
  accepts interval requests `(design, (lower, upper))`.
- `_grid` (737-758), `_table_size` (760-771), `hazard_design_bytes` (122-150),
  `_refuse_unaffordable` (152-218), `preflight_conditional_densities` (821-888): every size reads the
  refined `B`. The refusal's advice (`density_bins=k`) computes the refined grid for each candidate
  `k` before quoting its memory (finding 11).
- `warn_if_unresolved` (1112-1160) becomes `warn_if_flat(density, shifted, observed,
  component=None)`, with the same call sites and message structure, reading `flat_fraction`.
  `__all__` (80) is updated.

### 3.2 `src/cleverly/interventions/policy.py`

- 131 and the calls at 4636 (vector, inside 4628-4641) and 5220 (point, 5212-5220): call
  `warn_if_flat` in place of `warn_if_unresolved`, and keep the natural-course exemption comment.
- `mixed_ratio` (1582-1650): unchanged code; `mass_between` (1633) is now the closed form.
- Branch ratios (1712-1960), `PolicySupport` (5682, 5721), `_refuse_undeclared_atoms` and its
  callers (2867, 3005, 5101): unchanged. The ratio's numerator and denominator are read in one
  `density_at` call.

### 3.3 `src/cleverly/interventions/joint_density.py`

- `_collapse_paths` (1150-1199): a path carries its overlap interval
  `[max(lower, e_m), min(upper, e_{m+1})]` and is read by `_lookup_mean`, so `mean * overlap` is the
  exact integral of the reading. Delete `_bin_point` (1201-1208).
- Docstrings 1-95 (76), 938 and the comment at 1376-1382: the reading replaces "constant on each
  bin". The zero-outside-the-edges contract stays.

### 3.4 Other readers

- `src/cleverly/dose_response.py` 357-388: the docstring's "a density that is constant in the dose"
  becomes "log-linear between bin centres". The doubling diagnostic (`refine=2`) reports the
  quadrature error, and `nodes_per_piece` is raised if the dose-response studies' laws exceed its
  threshold.
- `estimators/targeting.py` 443-449, `estimators/dose_response.py` 643-644 and 763-766,
  `validation/longitudinal.py` 1180 and 1199, `estimators/_nuisance.py` 2085-2089,
  `longitudinal/sequential.py` 2185-2186: no code change beyond passing `occupied` where they build
  a `ConditionalDensity`.
- `methods.py` 450-459, `estimators/tmle.py` 1536, `longitudinal/estimator.py` 4401: the
  `density_bins` docstrings say it sets the core count and that outer bins are refined.

### 3.5 Test fixtures (no estimator semantics change)

Under a reading-only patch 54 tests fail. 38 are in six files: `test_policy_point_exact.py`,
`test_influence_gateaux_shift.py`, `test_shift_submodel.py`, `test_density.py`,
`test_density_bins_consistency.py` and `test_mtp_atoms.py`. The other 16 are:

- `test_influence_gateaux_shift_cde.py`, 9 tests;
- `test_remainder_shift_cde.py`, 5 tests;
- `test_rm18_comparator_density_diagnostic.py::test_one_refit_reproduces_its_committed_rows`;
- `test_vector_density_mutations.py::test_b1_...`, a probe artefact that W3e covers.

The patch did not touch `_lookup`, `mass_between` or the grid, so the list is a lower bound. The
implementer runs the fast suite on the real change.

The fix is to the fixtures, not the tolerances. Every support point gets its own bin flanked by
empty bins, keeping each support bin's width so the exactness condition
(`discrete_law_policy_point.py` 11-19) holds. Each support bin is then a one-bin segment and reads
`p_b / w_b` exactly. Fixtures to edit:

- `discrete_law_shift.EDGES` (84-87) and `discrete_law_shift_cde.EDGES` (166);
- the `discrete_law_policy_point` grids `UNIT`, `MULTIPLICATIVE`, `BINARY`, `THREE_LEVEL`, and the
  unflanked bins of `PIECEWISE`;
- `discrete_law_vector_density.EDGES` (48);
- the laws in `tests/longitudinal_mtp.py` and `test_mtp_atoms.py`;
- the CDE laws behind `test_influence_gateaux_shift_cde.py` and `test_remainder_shift_cde.py`.

`check_exactness` (264) asserts that no support bin has an occupied neighbour.

## 4. Tests

A test-side law module `tests/mtp_density_tails_law.py` holds laws G, T, C, S (closed-form `r0`,
EIF, truth by quadrature), the oracle hazard, the correct and wrong outcome regressions, and the
shipped grid and histogram as a study-local reference reading. It shares no code with `src/`.

### 4.1 Witnesses (`tests/unit/test_density_reconstruction.py`, new; fast tier)

| id | witness | measured | mutation that must fail |
| --- | --- | --- | --- |
| W1 | IC gap falls with n. Oracle hazard, correct Q, seeds 0-4 at 2,000 and 0-1 at 20,000 per law (the `ictm.py` seeds). G and C: the 2,000 median is at most 0.10, each 20,000 gap is at most 0.05, and the 20,000 median is at most 0.6 times the 2,000 median. T: the 2,000 median is at most 0.05 and each 20,000 gap at most 0.02 | G 0.046; 0.019, 0.012; ratio 0.33. C 0.031; 0.012, 0.013; 0.40. T 0.034; 0.004, 0.007 (`ictm_poly.jsonl`) | equal-mass grid restored; histogram restored; rev 1 grid on C. Each fails at least one clause, and the design of the test records which. The shipped reading gives G 0.36, then 0.42 and 0.61 |
| W2 | Tail weight at the maximum. Exact masses into a `ConditionalDensity`, five seeds. G at 20,000: the median over seeds of `r_n/r0` at the largest dose is at least 0.4, and `r_n != 1` there. G at 2,000: the median of `r_n/r0` over the top 1% is in [0.8, 1.25] for every seed. C and S: the top-1% clause on the main component | G 20,000: 0.605 at the maximum, `r_n` 2.0 to 7.4. G 2,000: top 1% 0.84 to 0.98. C: 0.87 to 1.00; S: 1.00 to 1.05 (`witness2.jsonl`) | equal-mass grid (0.33 at the maximum); histogram on the rev 2 grid (0.30); shipped (0.12, `r_n = 1`) |
| W3a | Segment masses: `mass_between` over each segment equals its `sum p_b` to 1e-12; quadrature of `density_at` over each segment to 1e-6; random probabilities with an empty bin and a one-bin segment | quadrature 6e-6 at 200,000 trapezoid nodes (`w3poly.py`) | no rescale |
| W3b | Exponential exactness on unequal widths (edges `0, .3, .5, 1.2, 1.4, 2.5, 2.7, 4`, slope -1.3), every point of every bin, to 1e-12 relative; and the same edges at slope -16 (`|s w|` up to 21) within the pass cap | 1.3e-15; steep case 8e-13 after 20 passes and 3e-15 after 50 (`w3poly.jsonl`) | uncorrected knots (0.24); a 4-pass cap (9.6e-5, `w3b.jsonl`) |
| W3c | No new extremum: inside a segment, `log g^` between two centres lies between the two knots | exact | per-bin unlimited secant slopes with bin-mass preservation (the draft without its limiter) |
| W3d | Segments: a support bin flanked by empty bins reads `p_b / w_b` everywhere in the bin; an isolated outer bin likewise | exact | empty bins treated as ordinary bins |
| W3e | One representation: `_lookup` equals `density_at`, and `_lookup_mean * length = mass_between` | exact | a histogram `_lookup` |
| W3f | `MixedDensity.mass_between` equals the closed form on a partial bin inside a multi-bin segment | exact | linear share |
| W4a | Grid on G at (n, K) = (200, 20), (2,000, 26), (2,000, 320), (20,000, 55): every core edge present; every non-gap split bin holds at least `min(20, m)` rows of its stretch; `B` within the bounds of 2.5 | `gridcheck3.jsonl` | dropping the floor; letting the floor remove a core edge (fails at `K` = 320) |
| W4b | Robust cap: adding one dose at `c + 25` changes the count of bins starting between the 99th percentile and the clean maximum by at most one | rev 2 grid: 0 to 1, 6 to 7, 7 to 7, 6 to 6 (`outlier2_v4.jsonl`, 3 seeds at each n) | range-based `h`: 5 to 2, 5 to 3, 4 to 2 |
| W4c | Gap bins: on law C at 20,000 no non-gap bin spans the empty stretch between the main tail and the far component | `diagC` check | gap rule removed (the probe's bin [6.7, 20.0]) |
| W4d | Explicit `edges=` used verbatim; whole-sample edges identical across folds | contract | |
| W4e | The preflight and its advice read the refined `B` | | preflight on `n_bins` |
| W5 | The vector collapse path on `discrete_law_vector_density`, with a multi-bin segment, equals the closed-form integral | exact | a point read at the bin centre times the overlap |
| W6 | Remainder with wrong Q: law G, n = 8,000, fixed seed, oracle masses: `sqrt(n) E_n[(r_n - r0)(Q0 - Q_n)] / SD(D0)` within ±0.3 | 0.11 (mean of 8 draws, SD 0.05; `drproxy2.jsonl`) | shipped: -2.1 (mean of 8 draws) |
| W7 | `LTMLE` and `SDR` one-node MTPs read the same ratio array as the point fit | identity | |
| W8 | `flat_fraction`: 1 on a grid where a sub-bin shift lands in flat bins; 0 on law G's exact masses with the rev 2 reading | exact | `crossing_fraction` semantics |

W1 costs about 75 s per run with the probe's reading (two 20,000 fits per law at 8 s). If PR 1's
reading is no faster, W1's 20,000 fits move to n = 8,000, with bounds re-derived from the same
probe before the test is written.

### 4.2 Rewritten and updated tests

- `tests/unit/test_density_bins_consistency.py`: the tail error shrinks with n on the rev 2 grid and
  reading. Keep the fixed-20 mutation, and add the equal-mass and range-cap mutations.
- `tests/unit/test_density.py`: remove the constant-within-a-bin test (100) and the crossing tests
  (196-209); W3 and W8 replace them.
- `tests/unit/test_vector_density_route.py` 1012 and 1033, `tests/e2e/test_oracle_shift.py` 278,
  and `tests/unit/test_vector_density_mutations.py` b1: re-derive from the reading or move the law
  onto a flanked grid. Never loosen a tolerance.
- The fixture tests of 3.5 pass unchanged in tolerance after the fixture edit.
- `tests/unit/test_rm18_comparator_density_diagnostic.py`: regenerate the diagnostic's committed
  rows (`tests/diagnostics/rm18_comparator_density/run.py`, about 4 CPU-hours per its README), and
  update its `crossing_fraction` stub (`run.py:69-96`) and README.
- `tests/studies/oracle_density_bins.py` 1-15: restate the docstring (2.5).

### 4.3 Checks before handoff

Fast suite, `ruff`, `mypy`, `nox -s docs`, the prose procedure for every doc change, and
`tests/unit/test_study_provenance.py` for the new study.

## 5. Studies

### 5.1 New registered study `mtp-density-tails` (point TMLE, gated)

Laws G, T, C, S come from `tests/mtp_density_tails_law.py`. Unless stated otherwise, cells use the
oracle hazard at the default core count, the correct outcome regression, and no cross-fitting.
Primaries run at n = 2,000, the study record's one n. The gap sizes and the DR size are
property-only sizes, as X70's `ic_gap` cells are. Every family and every control has its own seed
stream.

| family | laws (gated) | n | R per law | rule | control, own seeds, and the clause it must fail |
| --- | --- | --- | --- | --- | --- |
| primary | G, T, C, S | 2,000 | 1,000 | reported | none |
| `ic_gap` | G, T, C gated; S reported | 2,000 and 20,000 | 80 and 30 | median at 20,000 at most 0.6 x median at 2,000; median at 2,000 at most 0.10 (G), 0.05 (T), 0.10 (C); each 20,000 gap at most 0.10 (G), 0.04 (T), 0.10 (C) | pre-fix reading (equal-mass grid, histogram, same masses and `Q*`, study-local). G: must fail the fall clause (shipped fall 1.39) and the 2,000 bound (0.35). T: its shipped fall is 0.45, so it must fail the 2,000 bound only (shipped 0.077 against 0.05). C: must fail both (2.61, fall 1.02) |
| `interval_calibration` | G, T, C gated; S reported | 2,000 | 2,800 | SE-ratio 99% bootstrap interval inside [0.93, 1.07]; coverage in [0.92, 0.98] | shrunken SE x 0.70, R = 1,000: fails both clauses |
| `double_robustness` | G, T gated | 8,000 | 2,800 | as calibration, wrong Q (OLS on `[1, A, W1, W2]`), oracle density | (a) both wrong (density ignoring W1), R = 1,000: TMLE-limit bias 2.18 SE on G and 1.85 on T, coverage 0.41 and 0.54, must fail coverage. (b) wrong Q with the pre-fix reading (one-step, study-local), R = 1,000: remainder -2.1 SE on G, must fail coverage. On T the pre-fix remainder is -0.015 SE, so (b) runs on G only |
| reported | | | | declared readings below | |

DR is not gated on C. With exact masses, rev 2's remainder under the wrong Q is 0.51 and 0.54 SE at
2,000 and 8,000, and 0.35 at 32,000 (`drproxy2.jsonl`). The far
component sits where OLS misses `Q0` by tens of units, so any ratio error there is amplified. It is
reported.

Reported cells, each with its declared reading:

- `ic_gap` on law S with the oracle hazard, and `Scale(1.25)` on law G: report the gaps; no rule.
- Learned hazards at 2,000 (20 draws) and 20,000 (10): boosting (default-library settings,
  cross-fitted), the pooled logistic and the per-bin-slope logistic, rev 2 and the pre-fix
  representation on the same fits. Declared reading: boosting on G and C falls by at least a third
  from 2,000 to 20,000. The logistic learners are misspecified and are reported without a rule,
  with the expectation from Table 2 that at 20,000 the rev 2 grid raises their error over the
  equal-mass grid.
- The default stacked density library at 2,000, 5 draws per law, rev 2 and pre-fix readings on the
  same fits: reported, no rule. One fit took over 45 minutes in the probe, so 20,000 is not run.
- The classifier route (default stacked library) on all four laws at the same sizes: report the
  ratio error and the IC gap beside rev 2. It feeds OQ1. Declared reading from Table 3: the
  classifier beats every density cell on G, its error on T does not fall from 2,000 to 20,000, and
  it loses on C.

**Pass probabilities, computed in the design test (finding 8).** There are five gated
calibration-type arms: calibration on G, T and C, and DR on G and T. At target an arm passes with
probability `2 Phi(0.07 sqrt(2R) - 2.576) - 1`: 0.9922 at R = 2,800. Five pass together with
probability 0.962, at least the 0.95 the arm-pooled rule targets. The design test uses the pilot's
kurtosis and raises R in multiples of 400 if the family falls below 0.95. Coverage at R = 2,800 has
SD 0.0041.

The controls fail with high probability. The shrunken-SE control fails with probability 1 to
machine precision. The DR controls read coverage of 0.41 and 0.54 (biases 2.18 and 1.85 SE), and
about 0.44 for the pre-fix remainder. Against 0.92 at R = 1,000 (coverage SD 0.016) the power is
above 0.999. The design test computes each from the exact law, with the TMLE-limit bias
(finding 10).

For `ic_gap`, the pilot (80 and 30 draws per law on the `diagnostic` stream) fixes the pass
probability of each clause, and the design test requires at least 0.90 per gated law. From the rev 2
probe (`icboot3_pc.jsonl`, `icmax.jsonl`), the planned counts give:

- G: 1.0 for the fall, 1.0 for the 2,000 bound, 0.996 for the 20,000 bound;
- T: 1.0, 1.0 and 0.982;
- C: 1.0, 1.0 and 1.0.

The 20,000 clause uses a lognormal fitted to the pilot's gaps, because a bootstrap cannot exceed the
sample maximum (`icmax.jsonl`). The fall clause at 0.6 passes with probability 0.998 on G even at 40
and 20 draws. The counts stay at 80 and 30 for the 20,000 bound and because the fits are cheap.

**Red-cell reading, declared before the run.** A red `ic_gap` row on G, T or C is a defect suspect:
diagnose it with paired fits and the exact-mass harness before any rerun. A red calibration or DR
row is a finite-sample red only when three things hold: its SE-ratio 99% interval contains 1, its
coverage is consistent with 0.95, and the diagnosis finds no defect. It then goes to `reporting`
with an owner row. A control that passes the clause it must fail is a design bug and blocks the
declaration.

**Budget (4-core cloud runner).** Per-fit times were measured with the probe implementation
(`ictm_poly.jsonl`, `lrn.jsonl` `sec` fields):

- oracle hazard: 0.15 s at 2,000 and 8 s at 20,000; budgeted at 1 s at 2,000 and 3 s at 8,000 with
  the IC computations;
- boosting, per law mean: 18 to 23 s at 2,000 and 690 to 1,600 s at 20,000 on the rev 2 grid
  (law S the slowest), against 10 s and 310 s on the equal-mass grid;
- per-bin logistic: 1 s at 2,000 and 30 to 80 s at 20,000;
- stacked classifier: 66 s at 2,000 and 610 s at 20,000;
- default stacked density: over 45 minutes at 2,000 (one fit, unfinished); budgeted at 1 hour.

| part | CPU-h |
| --- | --- |
| primaries, 4 laws x 1,000 | 1.1 |
| calibration, 4 laws x 2,800, and 3 controls x 1,000 | 3.9 |
| double robustness, 2 laws x 2,800 at 8,000, and 3 controls x 1,000 | 7.2 |
| `ic_gap`, oracle, 4 laws x (80 + 30), and its controls | 0.6 |
| reported boosting cells (rev 2 and equal-mass fits; 20k dominates: 10 draws x (1,245 + 996 + 1,352 + 1,909) s over G, T, C, S) | 16.0 |
| reported logistic cells | 1.0 |
| reported default stacked density cells (4 laws x 5 x 1 h) | 20.0 |
| reported classifier cells (2,000: 80 x 66 s; 20,000: 40 x 610 s) | 8.3 |
| calibration pilots, 5 arms x 400 | 0.8 |
| total | 58.9 |
| with a 25% margin | **73.6** |

### 5.2 Validation grid and evidence

New validation-grid rows cover the point-MTP density route on laws G, T and C. A new evidence page,
`docs/technical-reference/method-evidence/mtp-density-tails.md`, gives the laws, cells, controls
and verdicts, the theorem coverage of 2.1, and the conditional rate statement of 2.6.

### 5.3 Existing registered studies the change moves (regenerate once, last)

Every study whose fits read a binned density moves through the reading. It also moves through the
grid where it uses the default or `bin_edges`: studies that pass `edges_of` at `oracle_bins` get the
rev 2 grid at that core count, because `bin_edges` changes. The budgets below are the studies'
own pre-fix figures. Two measured cost factors apply on top:

- boosting fits cost 1.6 to 2.7 times as much on the rev 2 grid at 2,000 and 2.1 to 5.2 times at
  20,000, per draw (law means: 18 to 23 against 10 s; 690 to 1,600 against 310 s; law S the
  highest). The logistic learners pay 1.8 to 12 times at 20,000, on fits of seconds;
- the probe's reading costs 8 s per oracle fit at 20,000, against 0.2 s shipped and 2.6 s for the
  draft reading.

PR 1 must vectorise the reading: closed form per piece, at most 100 vectorised fixed-point passes,
and one call per density. Each study is then re-timed under PR 1 before it is queued (finding 12),
and the queue entry carries the re-measured figure.

| study | why it moves | pre-fix budget (CPU-h) | source |
| --- | --- | --- | --- |
| `vector-mtp` | density cells (`T33.density`, `T34`) | 124 | `canonical_vector_mtp.py:160-215` |
| `mtp-boundaries` | `G10.*` density cells | 70 | study `BUDGET` |
| `mtp-pricing` | learned density (`G40`) and oracle-hazard cells | 148 | study `BUDGET` |
| `mtp-tuning` | oracle density at `oracle_bins` | 26 | study `BUDGET` |
| `mtp-policy-variance` (Fix-5) | the law-B density-route cells only: the `p5` calibration twins (13.7), and any law-B primary or default-pseudo-learner cells left on `ratio="density"` (at most `sdr_default_pseudo` 5.7 and the primary twins 9.0). The law-P cells and the law-B `p4` cells use the classifier route or `OracleRatio` and do not move. Twin sizes come from exact-law moments and do not move | at most 28.4 | `rows/Fix-5/plan.md` 6.5; coordinator |
| `dose-response` | `density_at` at fixed doses, quadrature | 50 | evidence page |
| `dose-response-npcausal` | Python side only | 3 | evidence page 256 |
| `policy-point-mtp` | `T22` | 4 | rev 1 timing, primary 0.34 to 0.40 s |
| `longitudinal-mtp` | `G10` continuous scenarios | 6 | rev 1 timing |
| `longitudinal-sdr` | continuous SDR scenarios | 5 | rev 1 timing |
| `shift-policies` | `T21`, RM18 comparator row | 4 | rev 1 timing |
| `stratified-incremental-msm` | continuous MSM dose cells | 1.5 | rev 1 timing |
| RM18 comparator density diagnostic | committed rows (`test_rm18_comparator_density_diagnostic.py`) | 4 | its README |

The total is **473.9 CPU-h** at pre-fix rates, or 592 with a 25% margin, before the learned-hazard
factor. That factor applies mainly to the learned cells of `mtp-pricing` and `vector-mtp`. If both
studies paid the worst 20,000 factor of 5.2 in full, the total would be 473.9 + 4.2 x (148 + 124) =
1,616 CPU-h. That is a loose upper bound, and the per-study re-timing replaces it. Two studies do
not move: `ovb_limit_coverage` declares every dose an atom and fits no continuous density, and
`refuter_calibration_band` uses the classifier route only (review). After the `shift-policies`
regeneration, re-read the RM18 owner row (`docs/roadmap.md` 510) and close it if the gap closes.

## 6. Docs

- `docs/technical-reference/point-treatment-tmle.md` 2334-2440 and
  `docs/technical-reference/longitudinal-tmle.md` 756, 766-806, 1933-1935: grid, reading, theorem
  coverage and measured gaps, with numbers from the new study. Theorem 3 covers bounded ratios
  such as a capped shift on a bounded dose; unbounded ratios rest on the plan's own conditional
  argument.
- `docs/technical-reference/dose-response.md` 135-140 ("`1/g^` is constant there") and the
  quadrature description.
- `docs/user-guide/estimands.md` 461-476 and 610: what the density route does, and that it needs a
  flexible hazard learner. A parametric hazard learner can lose under the tail refinement. When
  the classifier route is the better choice follows from OQ1's outcome, and on contaminated doses
  it is not (Table 3).
- `docs/examples/interventions.ipynb` (bin and crossing-warning cells) and
  `docs/examples/dose-response.ipynb:364` ("cut into 12 bins"); rerun the slow refit cells.
- `docs/references.md` 707: Scott's eq. (5) locator and its scope (fixed-width histogram, two
  bounded derivatives). Add Díaz-van der Laan Section 2 and Kooperberg-Stone Section 2 (linear log
  tails, prior art only). No van Leer entry: the shipped reading has no limiter.
- A note that the density route's weights are unnormalised (Haneuse-Rotnitzky's self-normalised
  `mu_Q` is a different estimator).
- Method-evidence pages after each regeneration: `point-modified-treatment-policies`,
  `longitudinal-modified-treatment-policies`, `continuous-modified-treatment-policies`,
  `vector-modified-treatment-policies`, `mtp-boundaries`, `mtp-pricing`, `mtp-tuning`,
  `sequentially-doubly-robust-estimation`, `dose-response`, `dose-response-npcausal`,
  `stratified-incremental-msm` and `validation-grid`. Also Fix-5's `mtp-policy-variance` page for
  its regenerated cells, and the new `mtp-density-tails`.
- `docs/technical-reference/index.md` and `evidence.md`: the new study's rows.
- `docs/roadmap.md` 510 if the RM18 row closes.
- `tests/diagnostics/rm18_comparator_density/README.md`.
- Docstrings of 3.1 to 3.4 and `tests/discrete_law_policy_point.py` 11-19.

## 7. Order of work and dependencies

1. **PR 1, code and tests**: sections 3 and 4, the docstrings and the representation pages, with no
   study numbers. Gate: fast suite, docs build, prose.
2. **PR 2, new study** `mtp-density-tails` (5.1). Depends on PR 1.
3. **Fix-5** runs `mtp-policy-variance` now on the shipped code (coordinator, C1). There is no order
   dependency. Its law-B density-route cells join Fix-9's regeneration list (5.3), and nothing
   else in that study is touched by Fix-9.
4. **X70.** Its density cells read `ConditionalDensity` and inherit the fix. This is a prediction,
   not a measurement: `TestTheInfluenceCurveGap::test_the_untruncated_density_route_does_not`
   (`origin/claude/x70-part-c`, `tests/unit/test_hazard_mtp_study_design.py:513-518`) should flip.
   With exact masses the rev 2 grid at `oracle_bins` reads law G well (the review's `oraclek.py`
   gives 0.067 and 0.090 at 2,000 and 0.018 and 0.036 at 20,000 on rev 1's grid). But X70's cell
   is a hazard MTP with `GaussianDoseHazard` on that grid, with one draw at 20,000, and its `g^d`
   is built from modified hazards read by the same polygon. X70 re-runs its `ic_gap` pilot on
   rebase and decides its untruncated row from the result.
5. **PR 3, regenerations** (5.3): queued once, last, after PR 1, PR 2 and any row that moves their
   inputs, each re-timed under PR 1 first.

## 8. Open questions

1. **Default `ratio` (decision for Eric).** The default is `"density"` (`tmle.py:1303`). The
   question is whether point and longitudinal MTP fits, where the classifier route applies, should
   default to `"classifier"`. That changes the public API, so it is Eric's call. PR 1 does not depend
   on it.

   The classifier route wins plainly on law G, by a factor of 7 to 15 at both sizes. It also wins
   on T and S at 2,000. It does not win overall. On T its error stops falling, so it is level with
   the density route at 20,000 and on course to lose beyond. On C it loses at both sizes. Ratio error in efficiency
   SDs: the classifier (Table 3) against the best fixed density route and against boosting read by
   (a) (Table 2).

   | law | 2,000: classifier / best density / boosting | 20,000: classifier / boosting | classifier IC gap, 2,000 and 20,000 |
   | --- | --- | --- | --- |
   | G (Gaussian shift) | 0.026 / 0.18 / 0.39 | 0.009 / 0.14 | 0.041, 0.012 |
   | T (bounded, capped) | 0.081 / 0.15 / 0.36 | 0.090 / 0.093 | 0.084, 0.094 |
   | S (t5) | 0.12 / 0.11 / 0.19 | 0.059 / 0.073 | 0.12, 0.061 |
   | C (contaminated) | 0.73 / 0.14 / 0.28 | 0.16 / 0.11 | 0.57, 0.16 |

   Cost per fit: 66 to 69 s at 2,000 against 19 s for boosting on the rev 2 grid, and about 610 s
   at 20,000 against 690 to 1,600 s (law means, rev 2 grid). On G the log ratio is linear in `(A, W)`, so the library's
   lasso-logistic member is correctly specified there, which flatters the classifier. On C the
   ratio is very large on the near side of the far cluster. The classifier's smooth log-odds miss
   it, while the density route's gap bins isolate the cluster.

   **Recommendation: keep `"density"` for now (option C), and open a row to diagnose the classifier
   route on capped shifts.** A default should converge on every law the package claims. After PR
   1 the density route does so on all four laws with a flexible hazard learner. The classifier route
   stalls on the capped shift and is worse under contamination. The docs should say plainly that
   for an uncapped shift on a smooth dose without isolated values, `ratio="classifier"` is far more
   accurate. If the capped-shift row finds a fixable defect, option A becomes the better default.
   The options for Eric:

   - (A) switch to `"classifier"` where it applies, with a warning when the grid's gap rule (2.5)
     finds an isolated cluster of doses, naming `ratio="density"`;
   - (B) switch without a warning;
   - (C, recommended) keep `"density"`, document when `"classifier"` is better, and revisit after
     the capped-shift diagnosis.

   The numbers rest on 10 draws at 2,000 and 2 at 20,000 per law. The study's reported classifier
   cells (20 and 10 draws, 5.1) firm them up before any switch.
2. **Fixed-dose readers share the reading.** Recommend yes (the review agrees), with the quadrature
   check of 3.4.
3. **`TAIL_ROWS` and width factor.** Recommend floor 20 and width 1. Floor 40 loses with exact
   masses on every law at 2,000 (G 0.082 against 0.044) and wins only with the misspecified
   logistic learners. Width 2 is within 10% with exact masses (G 0.045 and 0.018 against 0.044 and
   0.0196; C 0.041 and 0.019 against 0.038 and 0.016). It is 5 to 20% better with the logistic
   learners at 2,000, and level with boosting on S. Width 2 is a defensible alternative if the
   reviewer weighs parametric learners more. Rev 1's OQ3 attributed 0.073 to "dyadic tails with
   minmod"; it was the log frequency polygon at floor 10 (finding 6).
4. **`oracle_bins` studies.** Keep `bin_edges(a, oracle_bins(n))`. The core keeps its `K` bins and
   `n/K` rows each (2.5), and the refinement adds outer pieces only where the floor allows.
5. **Order with Fix-5.** Settled: no dependency (7.3).
6. **Core count.** Keep `default_density_bins`.
7. **Crossing warning.** Replaced by `flat_fraction` (1.3).
8. **Correction against noise.** The corrected polygon is 1 to 25% worse than the uncorrected one
   with noisy learned bins at 2,000, and better with exact masses and at the TMLE level with the
   oracle hazard (Tables 1, 2 and 4). Recommend the corrected polygon, because it is the one whose
   gaps halve with margin. A reviewer could ask for a damped correction. Minmod-limited slopes in
   `phi` were measured and change nothing (`dread_mm_*.jsonl`).

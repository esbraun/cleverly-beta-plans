# Fix-2 plan: a per-coordinate Student t reference for the simultaneous band

Rev 3.3, 2026-11-13 (rev 3.1 2026-11-12). Code read at cleverly-tmle `1702164b` (main, the merge of #630). Every
`file:line` below is at that commit; rev 2 read `11367449`, and the anchors that moved are
re-read. The diagnosis this plan rests on is
`rows/Fix-2/diagnosis.md` (same directory; scripts in `diag/`). Sources are only those read
first-hand in `rows/Fix-2/sources.md` (plans #568), `rows/Fix-3/sources.md` and
`band-finite-sample-sources.md`; anything else is marked **unread**. Fix-3's plan is read at rev 2, plans
branch `claude/project-thread-ehxpx0`, commit `f2f73f1`, `rows/Fix-3/plan.md`. **[derivation]** marks this plan's own reasoning, **[guess]** a guess, **[estimate]** a
number not yet measured.

## Rev 3.3 (gate coverage only, 2026-11-13)

Eric chose "gate coverage only" at 03:28Z on 2026-11-13, after the pilot (b5feea18). Implemented in a11bcf62. The card said R 5,200; the coverage-only rule gives 5,600 (5,200 reaches 0.94998), and the thread said so before the choice.

Why. On the committed pilot (b5feea18) the rev 3.1 sizing with the paired-gain clauses sizes no
R up to 8,000 (family pass 0.920). The red-cell gains are small against their spread:
`categorical_ltmle` reads gain 0.005 with SD 0.0706, so its witness clause alone passes about
0.91. Coverage is what licenses a row, and a gain clause that cannot be sized blocks the study
without testing the rule.

What changes.

- The paired gain of each normal-reference control (red magnitude/witness, second-group and
  held-out witness) is a reported reading. The summary carries its 99% interval and the row
  passes. `band_t_reference_properties.reference_readings` sets the interval beside the
  declared value. The declared values are still the rev 3.1 formulas on the pilot, committed as
  `REFERENCE_THRESHOLDS` in both study modules and recomputed by the design test. At R = 5,600
  every red `m*` is below the witness floor, so the three red cells declare the witness value
  1e-4. No second-group cell and not the held-out cell carries the witness.
- `PROPERTY_RULES` in both studies is `simultaneous_rule()` with no `S7r` clause.
- Still gated: the joint CP rule on each `t` band (inside (0.92, 0.98)), the pointwise joint
  control (upper limit below 0.95), and the deterministic checks inside `t_band_rows` (package
  `c_j` and df against the rule, the expansion bound, the widening witness).
- Sizing (5.3) is coverage only: the larger of the arm-pooled rule over the eleven licensing
  cells (2,400, pass 0.950) and over the three red cells (5,600, pass 0.957; 0.94998 at
  5,200). `DECLARED_REPLICATES = 5_600`. The held-out cell's unpooled pass at 5,600 is 0.990.
- Red-cell reading (5.5): a cell whose joint rule and pointwise control pass licenses the
  triple on its rows. A gain reading below its declared value is reported and diagnosed, and
  licenses or blocks nothing.

What this gives up. The study no longer shows, as a gate, that the `t` reference does work
over the normal band on the red cells; that evidence is the reported gain interval and the
deterministic widening witness. Coverage inside (0.92, 0.98) is the licensing claim.

## Rev 3.2 (implementation and design review, 2026-11-13)

Implemented on cleverly-tmle branch `claude/project-thread-obrtl5` (b80a8749 to 2ae81881). The
implementation's deviations are listed in `implementation-notes.md`, and the design review
accepted each one. The review changed the declaration in three ways before the pilot:

- **The held-out cell is its own study.** Under the gated policy, a red `strata_n1000__t_band`
  would have stopped the declared run and failed the red-cell ledger: `REPORTING_ROWS` changes
  only the text. The cell, its two controls and the floor-2 and floor-10 arms move to
  `band-t-reference-held-out` (policy `reporting`, its own seeds and its own pilot stream
  `band-t-reference-held-out/pilot`, run at `band-t-reference`'s R). The main study keeps the
  eleven licensing cells, and its seeds and sizing family are unchanged. If the companion reads
  red, it gets a Fix-2 owner entry when it is published.
- **A deterministic widening witness.** At the planning gains the declared magnitude formula
  gives `m*` < 0 on all three red cells (-0.0052, -0.0015, -0.0050), so they fall to the 1e-4
  witness, and no second-group cell carries a witness. R = 5,200 is therefore driven by the power
  of the witness, not by magnitude clauses (this corrects 5.3). The row module now asserts
  `max_j(c_j/c - 1) > 0` from the package's own `c_j` on every replicate with a finite Kish
  count, and checks the package's `c_j` against its own copy at a relative tolerance of 1e-12.
  The clause formulas are unchanged.
- **R is committed by hand.** After the pilot, `DECLARED_REPLICATES` gets
  `declared_replicates(read_pilot())`, and the design test recomputes it.

Eric chose D1 (a), option first, at 23:30Z on 2026-11-12, and D2 (b), keep the owner until the
default flips, at 23:20Z.

## Rev 3.1

The re-review of rev 3 found two majors and four minors. Fix-3 agreed at 22:38Z to split its
withheld status.

| finding | verdict | what changed | sections |
| --- | --- | --- | --- |
| A: `"constant_arm_cell_plugin"` also covered out-of-bounds estimates, so the refusal text and name were wrong for them and their identity band would have been refused | adopted, with Fix-3's split | the band refuses only on `"constant_arm_cell_plugin"`. An `"out_of_range_plugin"` estimate stays a member through `band_member`, read on `_band_std_error` (the same arithmetic as `std_error`), so the logit band refuses it as today and the identity band still builds. New test 13. Section 7 records the split, with a one-line fallback | 1.2, 2.5, 3, 4, 7 |
| B: the 11-cell pooled 2,400 rests on pooling with guesses; "cell-only rows are lower bounds" was false; no clause draws behind the family claim | adopted | `diag/sizing.py` gains clause draws (`--plan`) and reproduces the reviewer's 2,400 (0.986), 4,000 and 19,200. Declared R is the larger of the pooled rule over the eleven licensing cells and over the three red shapes, each with clauses: 3,600 and **5,200**, so 5,200 on the planning values. The false sentence is withdrawn; the budget becomes about 19 CPU-h | 5.3, 5.4, Summary |
| minor 1: T14's default licence | adopted | it comes from the committed `crossfit_strata__simultaneous_band` (0.9500, passed) and its pointwise joint control (0.626, passed), and does not depend on `crossfit_strata__t_band` | 1.1 |
| minor 2: `BAND_CELLS` check and the held-out cell | adopted | the `BAND_CELLS` checks skip `__t_band` cells; the held-out cell has an explicit "licenses no row" entry | 4 (test 9) |
| minor 3: old missing-kind wording | checked | no test or doc pins it for the affected rows; two `_support_rows.py` texts about T30 (`:2617`, `:5669`) change in the same PR | 1.1 |
| minor 4: the held-out cell's role | adopted | positive role with its own verdict, listed in `REPORTING_ROWS`, so a red verdict cannot turn the study's grid row red; `diagnostic` rejected because it drops the verdict | 5.2 |

## Rev 3

The re-review of rev 2 found no blocker, three majors and thirteen minors. After it, Fix-3
accepted D7 (22:10Z) and then wrote its rev 2 (plans `f2f73f1`), which withholds nothing on its df.
Each finding, what this revision does, and where.

| finding | verdict | what changed | sections |
| --- | --- | --- | --- |
| Major 1: the green-cell upper bound was misassigned and could not pass at the planned R; whether a failing clause blocks a licence | adopted | the two cross-fitted shapes join the nonzero-witness group (their expected gain is about 0.009 to 0.010); the 0.005 upper bound is dropped, and high-Kish cells rely on their own 0.98 ceiling, with paired gain against a predicted gain `sum_j 2 phi(c)(c_j - c)` reported; 1.1 item 4, 5.5 and test 9 state that a licence needs the cell and every clause of its paired controls | 1.1, 4, 5.2, 5.5 |
| Major 2: keeping withheld estimates in the band conflicted with the band code; no concrete code | adopted, and shrunk by Fix-3 rev 2 | multiplier.py re-read on main `1702164b`. With nothing withheld on its df, the band's SE path is unchanged: `_band_endpoints` keeps its body and the `t` path calls it per estimate. The code rows name `CONSTANT_ARM_BAND_REFUSAL`, `constant_arm_members` (reading the status `"constant_arm_cell_plugin"`; no stored field), the check in `_checked_items` ahead of `refuse_inference`, the skip at each call site ahead of the member filter, the summary text in `_band_settings`, and the constant-cell check per shape | 1.1, 1.2, 3, 5.1 |
| Major 3: the held-out cell may be designed to fail | adopted | `diag/heldout.py` fitted the strata law at n = 1,000 and 1,500 (2,000 planning draws each). n = 1,000: constant cells 1.95%, gated `t` coverage 0.9345 (0.953 on fits with no constant cell), unpooled pass probability 0.70 at R = 4,000. n = 1,500: 0.9565, but the default band already reads 0.945. **The cell stays at n = 1,000, declared at risk**, out of the sizing family and licensing no row, with a declared reading of a red verdict. No planning fit's coverage moves between floors 2, 5 and 10, so the floor arms carry a declared D4 rule but are not expected to move it | 1.1, 5.2, 5.3, 8, 11 |
| D7 caveat: Fix-3's `K` is over carrying rows, the band's over all rows | moot | Fix-3 rev 2 withholds nothing on its df, so the df-floored case is gone | 2.5 |
| minor 1: Kish cannot exceed n | adopted | test 4 tests the mapping at `nu = 1e11` and the infinite branch, and the band at n = 1,000,000 against the expansion | 4 |
| minor 2: cell count; gain clauses outside the sizing family | adopted | eleven licensing cells; every gated clause enters the family pass probability | 5.3 |
| minor 3: the expansion check is deterministic but ungated | adopted | asserted in the row module and in a fast-tier test on committed rows (test 12) | 4, 5.2 |
| minor 4: the pilot could retune thresholds | adopted | magnitude threshold and witness assignment are declared formulas of pilot quantities | 5.1, 5.2 |
| minor 5: `sparse.influence_row` duplicates the count | adopted | it calls `kish_count` | 1.1, 3 |
| minor 6: no guard makes clustered, weighted or repeated `t` bands experimental | adopted | new `band_support` keyword `shape`, passed by each call site | 1.1, 3, 4 |
| minor 7: T13 and T14 have no band kind; key form | adopted | the eight rows' changes are tabulated: two add the triple, six add the `band` kind; T14 also licenses its passing default cell (Q5); `strata__simultaneous_band` joins `UNMAPPED_BAND_CELLS`; keys use `_t_band` | 1.1, 3, 4, 11 |
| minor 8: anchors | adopted | re-anchored at `1702164b` | throughout |
| minor 9: `u` needs the infinite branch | adopted | stated | 2.2 |
| minor 10: "conservative under shared SE noise" is heuristic | adopted | marked a guess, with the Slepian-type direction named and no result claimed | 2.3 |
| minor 11: 0.96% against Fix-3's 1.2% | moot | the measurement was of the df-floored case, withdrawn with `diag/withheld.py` | 2.5 |
| minor 12: make Fix-3's amendment a precondition | adopted, then met | Fix-3 accepted at 22:10Z and its rev 2 states the band rule, so step 3 has no remaining precondition | 7 |
| minor 13: diagnosis.md stale | adopted | a paragraph says where the plan supersedes it (study name, control name, pointwise route, F28); the Kish-near-1 row is corrected (finite, about 48 times `c` at Kish 1 unfloored) | `diagnosis.md` |
| review note: Kauermann-Carroll matching | adopted | 2.6 says display (9) is a one-sided quantile shift and checks `nu = 2/v` against their Example 5 | 2.6 |
| Fix-3 rev 2 (plans `f2f73f1`) | adopted | 2.5, 2.6, 5.7, 7, D4, D6, D7 rewritten: no df withholding; the band refuses only for `"constant_arm_cell_plugin"`; bounded pointwise intervals move to the band's range-logit scale, so 5.7's containment is restated by target kind (exact on both kinds for the `t` band when `c >= 1.96`; the default band can invert only on unbounded targets) | 2.5, 2.6, 5.7, 7, 8 |

## Rev 2

The plan review of rev 1 found no blocker. Each finding, what this revision does, and where.
Majors are M1 to M6 and minors m1 to m14, in the review's order.

| finding | verdict | what changed | sections |
| --- | --- | --- | --- |
| M1 a held-out under-covering low-Kish cell, declared before the pilot; no cell discriminates D4 | adopted | `strata_n1000__t_band` (the strata law at n = 1,000) is declared now, before the pilot, and no rule, floor or cell may change after the pilot reads it. The floor binds there more often than at n = 2,000, and the floors 2 and 10 are read on its fits as declared diagnostic arms, so the study can see D4 | 5.2, 5.3, 8 |
| M2 high-Kish cells are not inert: the excess is about `(c^2 + 1)/(4 nu)` | adopted | "equals the normal band to rounding" is gone. Every band row records `max_j (c_j/c - 1)` per replicate, read by code against `(c^2 + 1)/(4 nu_j)`. Green cells carry a paired-gain upper bound (99% upper limit at most 0.005). The n = 8,000 to n = 2,000 gain ratio is a declared diagnostic | 2.3, 5.2 |
| M3 no clustered cell | adopted | clustered, weighted and repeated (`median_bands`) `t` bands stay experimental, and no licensed row covers them | 1.1, 1.3, 5.6 |
| M4 "a wrong-column df gains exactly 0" is false; gain magnitude | adopted | the false claim is removed. A wrong-coordinate df is caught by unit test 3 and by the joint row's own Kish copy, which forms cluster sums and uses the same curve and floor. The red shapes at n = 2,000 carry a gain-magnitude clause (99% lower limit of the paired gain at least 0.003) beside the 1e-4 nonzero witness | 2.2, 4, 5.2 |
| M5 licensing | adopted | a separate mapping `T_BAND_CELLS` (row to `t` cells). The rows it would license are named. Each licence covers the whole row key, as `BAND_CELLS` does. `tests/unit/test_band_cell_mapping.py` gains the mirror checks and mutation controls | 1.1, 3, 4, 5.6 |
| M6 what D1(a) with D2(b) means; a failed study; the shared `kish_df` | adopted | 8 states that Fix-2 then ends with the red default cells still red unless a Wave-3 re-read (about 175 CPU-h) or a re-declaration at larger n follows. New D5 (a failed study) and D6 (the shared function with Fix-3; R1 makes it `kish_count` with no floor) | 7, 8 |
| m1 explicit `nu == inf` branch | adopted | `c_j = c` when `nu_j` is infinite, without calling scipy | 2.1, 4 |
| m2 the coverage argument | adopted | stated as a derivation: exact when the marginals are `t_nu` and the multiplier's Gaussian copula joins them; conservative under shared SE noise | 2.3 |
| m3 plug-in Kish against a moment-matched df | adopted | stated plainly: plug-in Kish is `n/kappa_hat` (n/3 under normal terms), the moment-matched Satterthwaite df is `2n/(kappa - 1)` (n under normal terms), so the rule is a Satterthwaite df shrunk 2 to 3 times, a tuning choice | 2.3, 9 |
| m4 k = 1 | adopted | documented: the band becomes a t interval wider than the pointwise interval | 2.1, 6 |
| m5 what the pilot may change | adopted | only R and the declared gain controls; never the rule, the floor or the cells | 5.1 |
| m6 more unit-test mutations | adopted | inverted map (`c_j < c`), Kish of an uncentred curve with a nonzero-mean witness, floor applied after the quantile | 4 |
| m7 test tolerances | adopted | test 4 at Kish 1e11 (or tolerance 1e-6); test 3 compares against the expansion and uses Kish above 2,200 where it asserts less than 1e-3 | 4 |
| m8 sizing reproduction | adopted | rerun with 40,000 planning draws: the post hoc row needs **3,200** (2,800 reads 0.947). Rev 1's numbers came from 20,000 draws and one seed. Every row is updated, and the design review reruns the rule | 5.3 |
| m9 a ceiling for the brief | adopted | 30 CPU-h | 5.4 |
| m10 the default path keeps the shipped code | adopted | `_band_endpoints` keeps its body; the `t` path calls it per estimate with `c_j`. Test 8 replays the default bit for bit | 3, 4 |
| m11 D4 wording | adopted | the sources call a Satterthwaite test below about 5 df conservative, not misbehaving | 2.4 |
| m12 keep the band claim narrow | adopted | the claim is joint coverage only. Over-coverage of sparse coordinates can offset an SE that is low elsewhere, so per-coordinate tails are recorded and reported, not gated | 2.3, 5.2, 9 |
| m13 Eric's card for D1 | noted | the plan proceeds on the option | 8 |
| m14 the review's other wording points | adopted in place | | |
| R1 reconcile with Fix-3's plan: one function, not one value or floor | adopted | the shared function is `kish_count(curve, *, rows=None, centered=True)` in `src/cleverly/inference/influence.py`, with Fix-3's signature; whichever row lands first adds it. The band applies its own floor `max(K, 5)`; Fix-3's pointwise interval reads `2K / (1 - K/m)` and withholds below 5. Fix-3's df is a declared diagnostic arm. Why the two uses differ is stated | 1.1, 2.1, 2.6, 3, 5.2, 5.7, 8 |
| R2 a withheld pointwise estimate must not leave the band | adopted | new 2.5 and D7: an estimate Fix-3 withholds on its df floor stays in the band on its plug-in SE and the band's own floor; an estimate withheld for a constant arm cell makes the fit's band refused with a named status, counted not covered. Fix-3's PR 2 must keep the band family; the study is declared on code before that PR | 2.5, 4, 5.1, 5.2, 7, 8 |
| R3 the df source read (`rows/Fix-2/sources.md`) | adopted | section 0 cites it. The per-coordinate mapping is Pallmann, Ritz and Hothorn's normal copula on univariate t margins; the Kish rule is Fay and Graubard's realised-term df; Kauermann and Carroll's display (8) bears on why the band and the pointwise rules differ. A common-df multivariate t arm (`nu = max(min_j Kish_j, 5)`) is weighed and added as a diagnostic; D3 and D4 say what the reading changes | 0, 2.3, 2.4, 2.6, 5.2, 8, 10 |

## Summary

| item | content |
| --- | --- |
| the cells | `default-simultaneous-bands`: `categorical_ltmle__simultaneous_band` (0.9333, 99% CP 0.9191 to 0.9458) and `cde_z0__simultaneous_band` (0.9267, 0.9119 to 0.9397); `canonical-stratified-tmle`: `strata__simultaneous_band` (0.9337, 0.9196 to 0.9462), carried for Fix-3. The other cells TRACKER row 46 lists passed in Wave 2 and left the owner |
| why they are red | not the error-SE coupling of the six-regimen cell, which the logit scale already removed. In every cell each coordinate's tail beyond the band's critical value is 1.3 to 1.5 times its nominal mass. Two of the cells are driven mostly by an SE level 2.6 to 2.8% low, and `strata` by heavy tails of the estimates themselves on its low-Kish coordinates. No defect was found (diagnosis section 2) |
| what ships | an opt-in band option `band_reference="t"`. The multiplier critical value `c` is unchanged. Estimate `j` is banded at `c_j = F_{t, nu_j}^{-1}(Phi(c))`, with `nu_j = max(Kish_j, 5)` and `Kish_j = (sum_i d_ij^2)^2 / sum_i d_ij^4` of the centred curve the multiplier draws from. The default stays `band_reference="normal"`. Support licenses the option only on the rows whose `band-t-reference` cells pass |
| what it does on the red cells (post hoc, diagnostic) | 0.9421, 0.9458 and 0.9437 on the committed seeds (diagnosis section 4). The rule was chosen on those seeds |
| registered study | `band-t-reference`, its own seed stream, declared on code before Fix-3's PR 2. A held-out strata cell at n = 1,000 is declared before a salted 800-replicate pilot, **at risk** (planning reading 0.9345, pass probability 0.76 at the planned R, the shortfall being constant-cell refusals), licensing no row and listed as a reporting row that blocks nothing. Cells: the three shapes at n = 2,000 and 8,000, the held-out cell, two cross-fitted shapes, two high-Kish shapes (one unbounded), and the `longitudinal-sdr` six-regimen fit as the other law. Paired normal-reference controls carry a 1e-4 nonzero witness and, on the red shapes, a gain-magnitude clause at a threshold set by a declared formula of the pilot (at most 0.003); high-Kish cells rely on the 0.98 ceiling. R is the larger of the arm-pooled rule over the eleven licensing cells and over the three red shapes, each with its control clauses, planned at 5,200 a cell [estimate]. About 19 CPU-h [estimate], ceiling 30 |
| pointwise intervals (Fix-3) | unchanged by this row. The rows share `kish_count` and the cap at 5, not a df value: the band reads `max(K, 5)` on every coordinate; Fix-3's rev 2 puts bounded binary-outcome targets on the band's range-logit scale with no df, and every other unclustered target on a t at `max(2K / (1 - K/m), 5)` (2.6, 5.7). Fix-3 withholds only a constant-cell estimate, and such an estimate refuses the band under `"constant_arm_cell"`, counted not covered (2.5, D7, agreed with Fix-3) |
| decisions for Eric | D1 option or default (card open; the plan proceeds on the option); D2 whether the red-cell owner closes on the option's study; D3 the df rule; D4 the floor; D5 a failed study; D6 the shared df function; D7 the band and Fix-3's withheld estimates (section 8) |

## 0. Sources read

| source | locator | what it gives | read how |
| --- | --- | --- | --- |
| cleverly-tmle code and tests | the anchors in section 3 | current band, SE and support behaviour | read here |
| committed artifacts | `tests/canonical/default_bands/`, `tests/canonical/tmle3_stratified/` (`property-replicates.parquet`, `properties.csv`), `tests/canonical/band-rerun-plan.json`, `tests/canonical/band-rerun-decision.json` | every committed number quoted | read here |
| `rows/Fix-2/diagnosis.md` | sections 1 to 5 | the decomposition, the screening, the sizing inputs | written here |
| `rows/Fix-3/sources.md` | Verdict; sections 2, 5a, 5b, 6, 7, 11 | Satterthwaite t references with a working-model df (Bell and McCaffrey 2002, published; Imbens and Kolesar 2016, NBER WP; Fay and Graubard 2001, author copy; Pustejovsky and Tipton 2018, arXiv v2); "feasible Welch" df from realised terms is noisy and conservative (Bell and McCaffrey §4; Imbens and Kolesar §2-3); conservative below about 5 df (Bell and McCaffrey, Discussion; Pustejovsky and Tipton §3.1); coverage set by the count of contributing units (Rothe 2017, IZA DP 8758); CCK bounds vacuous at this size (§11) | first-hand by the local research thread |
| `band-finite-sample-sources.md` | sections 1 to 7 | CCK 2013 Theorems 3.1 and 3.2, CCK 2017 Corollary 4.2: first-order validity of multiplier critical values for a max over a fixed family; BCD 2001/2002 on the logit and arcsine intervals; Hall (1986, 1988) on two-sided percentile-t orders; no source analyses a max with the SE re-estimated per resample | first-hand by the local research thread |
| `rows/Fix-2/sources.md` (plans #568) | Verdict 1 to 4; table of corrections; sections 1, 2, 4, 7; "Not read" | Pallmann, Ritz and Hothorn 2018 (author version) §2.3, §2.4, §3 and Figure 3: multivariate t with `nu_min = min_j (n_j - q_j)` held size in small Gaussian samples, the average df over-rejected even at `n_k >= 10`, comparison-specific critical values worked unless `n_k < 5`, and a normal or t copula on univariate t margins kept control below that, conservatively. Hothorn, Bretz and Westfall 2008 (LMU TR 19) §3: one df for every component, exact only for normal linear models (`nu = n - p - 1`), normal otherwise. Fay and Graubard 2001 (author copy) App. A: moment-matched `d`; App. B: the realised-term df `d_hat = R / (1 + (R - 1)/(K - 1)^2)` with `R` a Kish count of the squared centred terms, conservative in their simulations (size 0.034 against 0.055 at K = 20). Kauermann and Carroll (SFB 386 DP 189, 2000, the earlier version) Theorem 2, display (8): coverage deficit `phi(z_p) var(sigma_hat^2)(z_p^3 + z_p)/(8 sigma^4)`, under independence of `sigma_hat^2` and `theta_hat - theta`; display (9), the adjusted quantile | first-hand by the local research thread; the versions read are those named |
| `rows/Fix-3/plan.md` rev 2 (plans branch `claude/project-thread-ehxpx0`, `f2f73f1`) | Rev 2 table; Decision summary; sections 1.2, 2.6, 2.7, 2.9, 3.1, 3.2, 7 | bounded binary-outcome means and differences take the range-logit Wald interval with the normal reference; every other unclustered interval takes a t at `max(2K / (1 - K/m), 5)`; nothing is withheld on its df; the one withheld status `"constant_arm_cell_plugin"` (a constant arm cell, or an estimate on or outside its bounds) refuses the band under this plan's `"constant_arm_cell"`; `kish_count(curve, *, rows=None, centered=True)` with no floor | read here |
| Pipper, Ritz and Bisgaard (2012), *JRSS C* 61(2):315-326 | none; only through Pallmann et al. §2.1 and the `multcomp` `mmm` entry (`rows/Fix-2/sources.md` section 2) | stacked-IC covariance for a max over marginal models | **not read** |
| Hall (1988), *JRSS B* 50(1):35-45; Hall (1992) §2.6, §3.6; Kish (1965) | none | symmetric percentile-t orders; the effective count | **not read** |
| van der Laan (2017), arXiv:1708.09502 v1; Tran et al. (2023) Appendix B | `rows/Fix-2/sources.md` section 6 | no df or t-reference rule; Tran et al.'s Theorem 1 is bootstrap consistency for a fixed initial estimator | read; nothing here rests on them |

No source derives a df for an influence-curve estimator, and no source gives a t-calibrated
simultaneous band for one. The only df rules for a max-t that a source tested are Pallmann et
al.'s, built on residual df of Gaussian marginal models and checked on Gaussian data with 3 to 20
units an arm (`rows/Fix-2/sources.md` Verdict 1). The plan claims only first-order validity on
theory (2.3). Its finite-sample claim rests on the registered study alone, and says so.

## 1. Scope

### 1.1 What ships

1. **`band_reference`**, a new keyword with values `"normal"` (default, the shipped band) and
   `"t"`, on `simultaneous_bands`, `median_bands` and every estimator that already takes
   `band_scale` and `multiplier_kind`: `TMLE` (`src/cleverly/estimators/tmle.py:1150-1152`,
   `:1217-1219`, used at `:2351-2370`), `LTMLE` (`src/cleverly/longitudinal/estimator.py:6333-6350`,
   and the repeated path at `:5879`), the structural fits (`src/cleverly/longitudinal/structural.py:1869-1885`),
   the dose-response band (`src/cleverly/estimators/dose_response.py:687`) and `CausalStudy`
   re-banding (`src/cleverly/study.py:2998`).
2. **The `t` band.** For a band over estimates `1..k` the critical value `c` is computed as now
   (`multiplier_critical_value`, `src/cleverly/inference/multiplier.py:429`). Each estimate gets
   `c_j = F_{t, nu_j}^{-1}(Phi(c))`: the same two-sided tail `2(1 - Phi(c))` on its own Student t
   reference. Its band is the shipped band with `c_j` in place of `c`, on the same scale. Section
   2.1 defines `nu_j`.
3. **What a band reports.** `SimultaneousBands` (`multiplier.py:266-305`) gains `reference`
   (`"normal"` or `"t"`), `reference_df` (estimand to `nu_j`; empty for `"normal"`) and
   `critical_values` (estimand to `c_j`). `critical_value` keeps meaning `c`. The summary prints
   the df column and marks a df the floor raised.
4. **Support.** `BandOption` (`src/cleverly/_support.py:123`) becomes a triple
   `(multiplier_kind, band_scale, band_reference)`, and `DEFAULT_BAND_OPTION`
   (`_support.py:127`) becomes `("mammen", "logit", "normal")`. A new mapping
   `T_BAND_CELLS: Mapping[str, tuple[str, ...]]` in `src/cleverly/_support_rows.py`, beside
   `BAND_CELLS` (`:5543`, which maps default-band cells), names for each row the `band-t-reference`
   cells that measure the `t` band on that row's key. Keys are row ids; cells are written by a
   helper `_t_band(study, setting)` returning `"<study>:simultaneous_coverage/<setting>__t_band"`,
   the form `_band` (`:5534`) gives a default cell, with `study = "band_t_reference"`. **A row
   lists `("mammen", "logit", "t")` in its `band_options` only when every cell `T_BAND_CELLS` maps
   to it passed and every clause of that cell's paired controls passed** (5.2, 5.5), and the row
   cites `band-t-reference`. **Each licence covers the whole row key**, as a `BAND_CELLS` licence
   does: for example `G08.in_sample` would license the `t` band for every in-sample categorical
   LTMLE fit that row classifies, not only the law measured.

   `band_support` licenses an option only on a row whose `kinds` include `band`
   (`_support.py:1428-1431`), and six of the eight rows have no `band` kind today. So the rows
   change in three ways:

   | row | `band` kind today | `T_BAND_CELLS` | change if its cells pass |
   | --- | --- | --- | --- |
   | `G08.in_sample` | yes (`BAND_CELLS`, with a band shortfall) | `categorical_ltmle__t_band`, `categorical_ltmle_n8000__t_band` | add the `t` triple to `band_options`; the default keeps its shortfall |
   | `G23.cross_fitted` | yes (`BAND_CELLS`) | `six_regimens__t_band` | add the `t` triple |
   | `G08.cross_fitted` | no | `categorical_ltmle_crossfit__t_band` | add `band` to `kinds`, `band_options = (t triple,)` |
   | `T30` | no | `cde_z0__t_band`, `cde_z0_n8000__t_band` | the same |
   | `T01.binary` | no | `ordinary_binary__t_band` | the same |
   | `T18` | no | `point_msm__t_band` | the same |
   | `T13` (`_support_rows.py:546-555`) | no (`kinds=_WALD`) | `strata__t_band`, `strata_n8000__t_band` (the held-out `strata_n1000__t_band` licenses nothing, 5.2) | the same; `canonical-stratified-tmle`'s `strata__simultaneous_band` (red) joins `UNMAPPED_BAND_CELLS` with a reason |
   | `T14` (`:556-565`) | no (`kinds=_WALD`) | `crossfit_strata__t_band` | add `band` with the default triple now, from `canonical-stratified-tmle`'s committed `crossfit_strata__simultaneous_band` (0.9500, 99% CP 0.9374 to 0.9608, passed) and its `crossfit_strata__pointwise_joint_control` (0.626, passed), through a `BAND_CELLS` entry; add the `t` triple only if `crossfit_strata__t_band` passes. The default licence does not depend on the `t` cell: it rests on evidence already committed. The default band on T14 then reads supported, a change this row declares |

   On the five rows that gain only the `t` triple, the default band reads experimental through the
   existing unlisted-option path of `band_support` (`:1434-1442`), as it does today through the
   missing kind, so its reason text changes from "Row {id} licenses no simultaneous band for this
   estimate." (`_support.py:1318`, and `:191` in `combine_support`) to the unlisted-option sentence. What pins the old wording:
   no test or doc names one of these rows with it (`tests/unit/test_structural_support.py:88`
   pins it for G42.two_nodes and `tests/unit/test_support_key.py:489` for a synthetic row R1,
   neither touched). Two texts in `_support_rows.py` state it for T30 and must change in the same
   PR: the `BAND_OPTION_DRAWS` comment (`:2617`, "licenses no band") and the `cde_z0` reason in
   `UNMAPPED_BAND_CELLS` (`:5669`, "row T30, which licenses no band"). The generated support
   pages are regenerated (6). Their default cells in `default-simultaneous-bands` stay in
   `UNMAPPED_BAND_CELLS` under `_DEFAULT_BANDS_REASON` (`:5632`), which still holds: those rows
   cite `band-t-reference`, not that study. On every other row the `t` band reads experimental by the same unlisted-option path.
   **Clustered, weighted and repeated `t` bands** read experimental on every row, licensed or
   not, through a new `band_support` keyword `shape: Literal["plain", "clustered", "weighted",
   "repeated"] = "plain"`: with the `t` triple and any other shape, `band_support` adds the
   reason "no band-t-reference cell measures a {shape} t band". Each call site passes it:
   `"clustered"` when `data.cluster` is set, `"weighted"` when the fit carries observation
   weights, `"repeated"` on the `median_bands` path.
5. **A shared df function, not a shared df.** `kish_count(curve, *, rows=None, centered=True) ->
   float` in `src/cleverly/inference/influence.py`, exported from `cleverly.inference`, with the
   signature of Fix-3's plan (3.1). It moves the existing
   `kish_count` (`tests/studies/evidence/simultaneous.py:333`) into the package; whichever of
   Fix-2 and Fix-3 lands first adds it and the other imports it. `cleverly.inference.sparse.
   influence_row` (`src/cleverly/inference/sparse.py:248-318`) already computes the same count
   as `n / kurtosis` of the centred cluster sums (`:310`); it is changed to call `kish_count`, so
   the package holds one formula. The band applies its own floor,
   `BAND_DF_FLOOR = 5.0` in `multiplier.py`, as `max(K, 5)`. Fix-3 reads the same `K` into
   `max(2K / (1 - K/m), 5)` on unbounded targets and reads no df on bounded ones. Section 2.6 says
   why the two uses differ (D6).
6. **A constant-cell estimate refuses the band, and does not leave it** (2.5, D7). This changes the
   default band's membership rule at `tmle.py:2323-2329` for Fix-3's one new status, not its
   studentization.

### 1.2 What is refused, and with which text

- **Estimates with a Student t reference (few clusters).** `T_REFERENCE_BAND_REFUSAL`
  (`multiplier.py:194`, raised at `:691`) **stays**, under either reference. The cluster-count df
  of F28 and the Kish df answer different questions, and no source read gives a band at a few
  clusters. The diagnosis (section 3) suggested replacing the refusal; this plan does not,
  because Fix-4 owns F28 and changes `reference_df` for fold-evaluated fits (`rows/Fix-4/plan.md`
  1.1).
- **A band member withheld for a constant arm cell** (after Fix-3's PR 2; 2.5). Under either
  reference no band is built. A direct `simultaneous_bands()` or `median_bands()` call raises
  `CapabilityError.from_refusal(CONSTANT_ARM_BAND_REFUSAL)` (a new `Refusal` beside
  `T_REFERENCE_BAND_REFUSAL`, `multiplier.py:194`, code `INFERENCE_GAP`) from `_checked_items`
  (`:675-714`). A fit's default band is skipped, and `summary()` prints the same text through
  `_band_settings` (`src/cleverly/estimators/_point_summary.py:1056-1083`), as it does for the
  t-reference and out-of-range skips. Text: "No simultaneous band is reported: the estimate
  {name} reads a treatment arm whose observed outcomes in its stratum take a single value, so its
  standard error leaves that arm's variance out and no critical value can cover it. A band over
  the remaining estimates would be a statement about a different family." The status name is
  `"constant_arm_cell"`. An estimate with Fix-3's other status, `"out_of_range_plugin"`, does not
  trigger it: it keeps today's logit refusal and its identity band (2.5). **Where it lives:** nowhere stored. Like `out_of_range` and
  `has_t_reference`, it is derived from the estimates by a new public helper
  `constant_arm_members(estimates) -> tuple[str, ...]` in `multiplier.py`, the names whose
  `inference` is Fix-3's `"constant_arm_cell_plugin"` (7). The summary, the fit's band gate
  and the study's joint row all call it, so no result class gains a field. The joint row counts
  such a fit as not covered, through the refused-band sentinel (2.5).
- **A value other than `"normal"` or `"t"`**: `ValueError("band_reference must be 'normal' or
  't'; got ...")`, beside `_check_band_scale` (`multiplier.py:740-743`).
- **`band_reference="t"` with `kind="normal"`** is allowed: the df reads the curve, not the
  multiplier. The Gaussian closed form (`_normal_statistics`, `multiplier.py:539`) is unaffected.

### 1.3 Out of scope

- Changing the default band (D1). If Eric chooses it, it is a Wave-3 re-read (section 7).
- Pointwise intervals, which are Fix-3's (5.7).
- The low multiplier critical value in `cde_z0` (0.020 below the oracle value, about 0.005 of
  coverage), which the t mapping does not touch.
- A variance correction (bootstrap of the targeting step; Tran et al. robust variance), which
  would address the SE level in `categorical_ltmle` (D5, section 9).
- A licensed `t` band on clustered, weighted or repeated fits. The study has no cell of any of
  them (5.6).

## 2. Theory

### 2.1 The definition

For estimate `j` with influence curve column `D_j` (length n, the reported curve on the
estimate's inference scale):

1. The curve the band reads: `d_j = D_j - mean(D_j)`. On a clustered fit, `d_j` is the centred
   cluster sums of `D_j`, as `multiplier_critical_value` forms them (`multiplier.py:482-483`). So
   the df counts the units the multiplier draws.
2. `Kish_j = (sum_i d_ij^2)^2 / sum_i d_ij^4`: n (or the cluster count) divided by the sample
   kurtosis of `d_j`. This is the shared `kish_count` (1.1 item 5), called on the centred column,
   or on the centred cluster sums on a clustered fit. A zero curve gives `inf`. Rows whose curve
   is zero leave `K` unchanged, so the band reads it over all `n` rows and needs no `rows=`
   argument. It equals Fay and Graubard's realised-term df `d_hat = R / (1 + (R - 1)/(n - 1)^2)`
   up to a relative `O(R/n^2)` (App. B, `rows/Fix-2/sources.md` section 7) **[derivation]**.
3. `nu_j = max(Kish_j, BAND_DF_FLOOR)`, with `BAND_DF_FLOOR = 5.0`.
4. `c_j = c` when `nu_j` is infinite (an explicit branch; scipy is not relied on for `df=inf`),
   else `c_j = t.isf(norm.sf(c), nu_j)`, so the tail is computed as a tail, not as `1 - small`.

**Weights.** A weighted fit's reported curve already carries its observation weights, so steps 1
and 2 read it as it is, with no separate weight term **[derivation]**. No cell measures a weighted
fit, so the `t` band of one is experimental.

**Scale invariance.** The delta method multiplies a column of the curve by a constant, and
`Kish_j` is unchanged by that. So `nu_j` is the same on the identity, logit, range-logit and log
scales, and the rule acts the same on bounded estimates (logit or range-logit band), on ratios
(log band) and on unbounded estimates (identity band) **[derivation]**. Only the band's scale
differs, as shipped.

**Zero SE.** An estimate with SE 0 keeps the point band (`_band_endpoints`, `multiplier.py:827`);
its `nu_j` is reported as `inf`.

**One estimate (k = 1).** `multiplier_critical_value` returns the normal quantile 1.96 for one
column (`multiplier.py:474-477`). The `t` band is then a t interval at `nu_1`, wider than the
pointwise interval the estimate reports, which keeps the normal reference. That is the rule
applied consistently, and the docs say so.

**Repeated longitudinal fits.** `median_bands` takes the median of the per-draw `c_r`; the `t`
band maps that median with `nu_j` from the combined curve. No cell measures it, so it is
experimental.

### 2.2 The statistic, and why covered equals statistic inside c

The joint row of a study (`joint_coverage_rows`, `simultaneous.py:367`) records one statistic and
one critical value per replicate and asserts `covered == (statistic <= critical)` (`_checked`,
`simultaneous.py:204`). For the `t` band it records

`u = max_j Phi^{-1}(F_{t, nu_j}(|T_j|))`, computed in the tail as `max_j norm.isf(t.sf(|T_j|, nu_j))`,

where `T_j` is the standardized deviation on the band's scale (`standardized_deviation`,
`simultaneous.py:155`). Where `nu_j` is infinite the term is `|T_j|` itself, by the same explicit
branch as `c_j` (2.1 step 4), not `norm.isf(t.sf(|T_j|, inf))`. The critical value stays `c`. Because `x -> norm.isf(t.sf(x, nu))` is
strictly increasing, `u <= c` if and only if `|T_j| <= t.isf(norm.sf(c), nu_j) = c_j` for every
`j`, which is exactly "every truth inside its `t` band" **[derivation]**.

The row module computes `nu_j` with its own copy of the formula, not the package's: the same
curve, the cluster sums on a clustered fit, the same centring and the same floor. A package that
computed the df from another coordinate, from the uncentred curve, or without the floor then
fails the row's identity, as a wrong range-logit slope already does (`simultaneous.py:189-190`).
The joint row is one of two places that catch a wrong-coordinate df. The other is unit test 3. A
paired gain cannot: a wrong df still widens some band and still gains.

### 2.3 What theory supports

- **First-order validity.** Under a fixed law with a finite fourth curve moment, the sample
  kurtosis converges, so `Kish_j = n / kappa_hat_j -> infinity` and `c_j / c -> 1` in
  probability. The `t` band is asymptotically the shipped band, and it inherits the shipped
  band's first-order justification (CCK 2013 Theorems 3.1 and 3.2; CCK 2017 Corollary 4.2) and
  nothing more **[derivation]**. The floor does not affect the limit.
- **Size of the change at moderate df.** From the Cornish-Fisher expansion of the t quantile,
  `c_j / c - 1 = (c^2 + 1)/(4 nu_j) + O(nu_j^-2)` **[derivation]**. At `c = 2.83` that is 1.1% at
  `nu = 200` and 0.3% at `nu = 800`. A high-Kish cell is therefore widened a little, not left
  unchanged, and the study records it (5.2).
- **The coverage argument** **[derivation]**. Suppose each `|T_j|` has exactly the `|t_{nu_j}|`
  law and the joint law of `(Phi^{-1}(F_{t,nu_j}(|T_j|)))_j` is the Gaussian max-t law the
  multiplier approximates (a Gaussian copula with the multiplier's correlation). Then
  `P(u <= c) = P(max_j |Z_j| <= c)`, the multiplier's own target, so the `t` band is exact up to
  the error of `c`. If the coordinates share SE noise (for example a marginal parameter and its
  stratum parameters, whose curves overlap), the copula has more positive tail dependence than
  the Gaussian one, and the rectangle probability is larger, so the band would be conservative
  there **[guess]**: the direction is that of Slepian-type comparisons of rectangle probabilities
  under positive dependence, but no comparison result was read for this case, and the common-df
  arm below is the only numerical check.
  Neither premise holds exactly for a TMLE, and the study is the evidence.
- **The df is a tuning choice, said plainly.** Plug-in Kish is `n / kappa_hat`, which is `n/3`
  under normal terms. The moment-matched Satterthwaite df for the variance of a mean,
  `2 (sum s_i^2)^2 / sum Var(d_i^2)`, is `2n/(kappa - 1)`, which is `n` under normal terms. So the
  rule is a Satterthwaite df shrunk by a factor of 2 to 3. The source read's model-assisted
  normal-working df and the moment-matched one read 0.934 to 0.940 on the red cells; the shrunk
  one reads 0.942 to 0.946 (diagnosis section 4). The shrinkage is chosen, not derived. The source
  read gives the rule a name and a known bias, not a derivation: it is Fay and Graubard's
  realised-term df (App. B), which they found conservative for a single interval, and which Fix-3
  found over-covering for a single interval here (0.974; Fix-3 rev 1, 2.8).
- **The per-coordinate mapping** (the same marginal tail on each coordinate's own reference,
  joined by the multiplier's Gaussian dependence) is the "normal copula on univariate t margins
  with comparison-specific df" of Pallmann, Ritz and Hothorn (2018, §2.4; `rows/Fix-2/sources.md`
  section 2). In their Gaussian simulations (§3, Figure 3) the copula kept family-wise control at
  `n_k < 5`, conservatively, where comparison-specific multivariate t critical values failed.
  Their df are residual df of Gaussian linear models; ours are plug-in counts of an influence
  curve, so the citation is for the construction, not its calibration. Pipper, Ritz and Bisgaard
  (2012) is **not read**.
- **A common df, weighed.** Hothorn, Bretz and Westfall (2008, §3) use one df for every
  component, exact only for normal linear models, and Pallmann et al. found `nu_min = min_j nu_j`
  "slightly conservative" and the average df over-rejecting (§3, Figure 3). The common-df analogue
  here is `nu = max(min_j Kish_j, 5)` for every coordinate. Read post hoc on the committed fits
  (`diag/commondf.py`; R = 2,400; diagnostic, not a verdict):

  | arm | `categorical_ltmle` | `cde_z0` | `strata` |
  | --- | ---: | ---: | ---: |
  | normal (shipped) | 0.9333 | 0.9267 | 0.9337 |
  | per-coordinate `max(Kish_j, 5)` (declared) | 0.9421 | 0.9458 | 0.9437 |
  | common df, normal copula, `max(min_j Kish_j, 5)` | 0.9483 | 0.9617 | 0.9912 (99% CP 0.9851 to 0.9954) |
  | common df, exact multivariate t (shared denominator, oracle correlation) | 0.9475 | 0.9583 | 0.9879 (0.9809 to 0.9929) |

  The common df is closest to 0.95 where the family's Kish counts are alike (`categorical_ltmle`,
  lowest-coordinate Kish 64) and fails the 0.98 ceiling where they are not (`strata`, 24
  coordinates, the lowest median 8.8, others in the hundreds): one sparse stratum sets every
  coordinate's width, the imbalance case Pallmann et al. flag. **[derivation]** The exact
  multivariate t with one shared chi-square denominator is narrower than the copula at the same
  df, as 2.3's coverage argument predicts for shared SE noise. The per-coordinate mapping stays
  the declared rule; the common df becomes a declared diagnostic arm (5.2, D3 (d)).
- **What is claimed.** Joint coverage of the band, cell by cell. Not per-coordinate calibration:
  on the committed fits a sparse coordinate can over-cover under its `t` band (`v2_ey1` logit plus
  t pointwise 0.970) while others stay a little short, and the joint figure nets the two. The
  study records each coordinate's tail beyond `c_j` and reports it without a gate.
- **Linear-remainder check.** Not applicable: the row changes no estimator, nuisance or curve.
  The band's membership rule changes for one status only (2.5).
- **Natural extension.** A calibration choice on an existing band, needing no new limit theorem
  for the first-order claim. The finite-sample claim is a measured claim (`guide/science.md`,
  "Theory and comparators": missing theory blocks only the claim it affects).

### 2.4 Why the floor is 5

- Bell and McCaffrey (Discussion) find a Satterthwaite test conservative ("may overcompensate")
  once its df drops below about 5; Pustejovsky and Tipton (§3.1) report Type I error at or below
  nominal above 4 or 5 df (`rows/Fix-3/sources.md` 5a, 6). Below 5 the t widening grows fast and
  the sources expect it to overshoot.
- It bounds the widening: `c_j / c` is at most 1.75 on `strata` (c about 2.83) and 1.45 on
  `cde_z0` (c about 2.32) on the committed fits.
- On the committed fits floors of 2 and 5 give the same coverage on all three cells, and 10 and
  20 lower `cde_z0` to 0.9421 and 0.9396. On `strata` at n = 2,000 the floor binds on some
  coordinate in 11.5% of replicates, and Kish is below 2 in 0.5%. So the n = 2,000 cells cannot
  tell 2 from 5; the held-out n = 1,000 cell, where the floor binds more often, reads floors 2, 5
  and 10 on the same fits (5.2).
- A floor rather than a refusal: a refusal at Kish below 5 would withhold about one `strata` band
  in nine, and the sparse coordinate's band is still informative at `nu = 5`.
- What the df source read adds. Pallmann et al.'s copula held family-wise size, conservatively,
  down to `n_k = 3` (residual df 2) on Gaussian data (§3), so the sources do not rule out a floor
  of 2 for the construction this plan uses. They do not support it either: their df is a known
  residual df, and ours is a plug-in count, itself noisy when small. Fix-3's fresh draws show a t
  interval at its own df below 5 covering 0.114, 0.819 and 1.000 across n on one law (Fix-3
  rev 1, 2.6), and Fix-3's rev 2 caps its pointwise df at 5 for the same reason. The floor stays
  5. The held-out cell's floor arms are read, but on planning draws they do not move coverage
  (5.2).

### 2.5 Withheld estimates and the band family

A band is one joint statement over a family the fit fixes, and the joint row of a study asserts
that family exactly (`joint_coverage_rows`, `simultaneous.py:367`, raises on "a band over a
different family"). Under the existing rule (`tmle.py:2323-2329`) a withheld estimate leaves the
band, which would make the band a statement over a family chosen by the data.

Fix-3's plan rev 2 (plans `f2f73f1`, sections 1.2, 2.9, 7) withholds no estimate on its df. As
agreed at 22:38Z for its rev 3, it has two withheld statuses, each inherited by the contrasts and
ratios that read such an estimate:

- `"constant_arm_cell_plugin"`: a treatment arm the estimate reads holds a single observed
  outcome value in its stratum;
- `"out_of_range_plugin"`: the estimate lies on or outside its `bounds`, where the range-logit
  interval is undefined.

Under either, `std_error` raises, `plugin_std_error` returns the plug-in number and
`plugin_interval` returns `(nan, nan)`. Every other estimate keeps `std_error`.

**A fit whose band family holds a constant-cell estimate builds no band,** under either
reference, with the named band status `"constant_arm_cell"` (1.2). No df sees a constant cell: its
SE is about 1e-4 while its df reads 35 to 130, and Fix-3's 215 such intervals covered 0 times
(Fix-3 rev 1, 2.6). A band that kept the member would be shown and would miss; a band that dropped
it would change the family. The joint row counts the refusal as not covered through the
refused-band sentinel (`REFUSED_MARGIN`, `simultaneous.py:62-64`), which a fit with such a member
would almost always have missed anyway: on the planning draws of `diag/heldout.py` at n = 1,000,
all 39 fits with a constant cell were missed by the `t` band before the rule was applied (5.2).
Fix-3 accepted this rule (7).

**An out-of-range estimate keeps today's band behaviour exactly.** Today it supplies inference:
the logit band refuses it (`_refuse_out_of_range`, `multiplier.py:789`, and the fit's skip on
`out_of_range`, `:756`), the joint row counts that refusal not covered (`refused_scale`,
`simultaneous.py:295`), and the identity band (`band_scale="identity"`) builds over it. Under
`"out_of_range_plugin"` it would leave every band by the existing withheld rule and make a direct
call raise, an undeclared change. So the band treats `"out_of_range_plugin"` as a member: the
logit band still refuses through `out_of_range`, and the identity band still builds, reading the
estimate's plug-in SE (the same arithmetic `std_error` returns today). Test 13 pins it. Every
other withheld status keeps the existing rule.

The two statuses carry the information the band needs, so no trigger field is required.

Rev 2's df-floored case (an estimate withheld below 5 moment df kept in the band on its plug-in SE)
no longer arises, and rev 2's measurement of it (`diag/withheld.py`) is withdrawn.

### 2.6 One function, two uses: why the band and the pointwise interval read different df

Fix-2 and Fix-3 share `kish_count` and the cap at 5, and nothing else. Fix-3's rev 2 reads no df on
a bounded binary-outcome target, whose pointwise interval moves to the range-logit scale with the
normal reference, and reads `max(2K / (1 - K/m), 5)` on every other unclustered target. The band
reads `max(K, 5)` on every coordinate, bounded ones included. **[derivation]** With `K` over the
`m` carrying rows, `kappa_hat = m / K`, so Fix-3's df is about twice the band's. Three reasons for
the difference:

1. **Each rule calibrates its own interval, on the evidence.** On a bounded target the
   range-logit pointwise interval alone covers (0.955 on the boundary arm mean, Fix-3 rev 2 2.8),
   and adding any t over-covers (0.966 to 0.974 there; logit plus t(Kish) 0.970 on `v2_ey1` here,
   5.7). The band is already on that scale by default, and it is the shipped logit band that reads
   0.9333 to 0.9337 on the red cells, so the band needs a widening the pointwise interval does
   not. On the band, the moment df under-covers (0.937 to 0.940, diagnosis section 4) and Kish
   reads 0.942 to 0.946.
2. **What the band claims is joint.** A pointwise over-coverage on one sparse coordinate is a
   miscalibration of that interval; inside a band it nets against coordinates that are a little
   short (2.3, "What is claimed"), and only the joint figure is gated.
3. **Why the band needs a smaller df is not derived.** Fix-3's rev 1 attributed it to tail depth:
   the band's critical value near 2.3 to 2.9 reads a farther quantile than 1.96. The source read
   qualifies that. **[derivation]** Kauermann and Carroll's adjustment (display (9)) moves the
   one-sided quantile by `z_p_tilde - z_p = v (z^3 + z)/8` to first order, with
   `v = var(sigma_hat^2)/sigma^4 = (kappa - 1)/n`, and the t quantile is
   `z + (z^3 + z)/(4 nu) + O(nu^-2)`. Matching the two gives `nu = 2/v = 2n/(kappa - 1)` at every
   depth `z`. Their Example 5 checks the scaling: with `v = 2/(n - 1)` the adjusted quantile
   reproduces `t_{n-1}` (Table 1), which is `nu = 2/v`. (Display (8) states the coverage deficit
   per tail; read as a two-sided deficit the matching would give `4/v`, which Example 5 rules out.)
   So under their assumption (the variance estimate independent of the estimate) the moment df
   corrects the variance-of-the-variance term at the band's depth as well. The band's extra need
   must come from what display (8) leaves out: the dependence of `sigma_hat^2` on `theta_hat`
   through the curve's skewness (`rows/Fix-2/sources.md` section 4, "Limits"), and higher-order
   terms. That those weigh more at the band's depth is a **[guess]**; the plan rests the band rule
   on its study, not on this account.

The Kauermann-Carroll adjusted quantile is not a separate arm: by the matching above it equals
the moment df to first order, which is arm (c) (5.2).

## 3. Code

Anchors at cleverly-tmle `1702164b`. "After Fix-3's PR 2" marks a row that needs Fix-3's status
`"constant_arm_cell_plugin"` or `"out_of_range_plugin"`; it lands in whichever of Fix-2's PR and
Fix-3's PR 2 merges second (7). Only the out-of-range status touches the SE path, and only so
that the identity band of such an estimate is still built (2.5).

**`src/cleverly/inference/multiplier.py`**

| file:line | change |
| --- | --- |
| `:194-215` | new `CONSTANT_ARM_BAND_REFUSAL = Refusal(RefusalReason.INFERENCE_GAP, <1.2 text>, alternative=...)` beside `T_REFERENCE_BAND_REFUSAL` and `KNOWN_REGIME_BAND_REFUSAL` (after Fix-3's PR 2) |
| `:229-242` | `BandReference = Literal["normal", "t"]`, `DEFAULT_BAND_REFERENCE: BandReference = "normal"`, `BAND_DF_FLOOR: float = 5.0`, beside `DEFAULT_BAND_SCALE` (`:240`) |
| `:266-305` | `SimultaneousBands` gains fields `reference: str = "normal"`, `reference_df: dict[str, float] = {}` (estimand to `nu_j`, `inf` for a zero curve, empty under `"normal"`) and `critical_values: dict[str, float] = {}` (estimand to `c_j`, empty under `"normal"`), each documented under `Parameters` (the frozen-dataclass rule in `CLAUDE.md`). `critical_value` keeps meaning `c` |
| new | `t_critical_values(c, curves, cluster) -> tuple[FloatArray, FloatArray]`: per column `nu_j = max(kish_count(d_j), BAND_DF_FLOOR)` on the centred column or the centred cluster sums (as `:483-484` forms them), and `c_j = c` when `nu_j` is infinite, else `t.isf(norm.sf(c), nu_j)` |
| new | `constant_arm_members(estimates) -> tuple[str, ...]`, public: the names whose `inference` is `"constant_arm_cell_plugin"` (after Fix-3's PR 2; always empty before) |
| new | `band_member(estimate) -> bool`: `supplies_inference`, or `inference == "out_of_range_plugin"`; and `_band_std_error(estimate) -> float`, which returns `estimate._plugin_std_error()` (`influence.py:803-812`), the body `std_error` returns (`:949-960`), so every value is unchanged for an estimate that supplies inference |
| `:652`, `:784`, `:821`, `:827`, `:927` | the five reads of `estimate.std_error` (the multiplier's SE array, `out_of_range`, the half-width, the zero-SE test, `median_bands`' draws) read `_band_std_error(estimate)`. A one-token change at each; the arithmetic is the same, so the default band replays bit for bit (test 8) |
| `:576-672` `simultaneous_bands` | new keyword `band_reference: BandReference = DEFAULT_BAND_REFERENCE`, checked by `_check_band_reference` beside `_check_band_scale` (`:740-743`). `ic`, `se` and `critical` as at `:650-662`. Under `"normal"`: `_band_endpoints(items, critical, band_scale)` as at `:663`, unchanged. Under `"t"`: `nus, cs = t_critical_values(critical, ic, cluster)`, then `_band_endpoints([(name, estimate)], cs[j], band_scale)` once per estimate, merged in order; the result carries `reference="t"`, `reference_df`, `critical_values` |
| `:675-714` `_checked_items` | before the `refuse_inference` loop (`:689-690`), a non-empty `constant_arm_members(items)` raises `CONSTANT_ARM_BAND_REFUSAL`, so the band names the band status rather than the estimate's own refusal; the loop then skips `refuse_inference` for a `band_member` (after Fix-3's PR 2) |
| `:809-858` `_band_endpoints` | unchanged but for the SE read above. The `t` path calls it once per estimate with that estimate's `c_j`, so the default path is the shipped code (test 8) |
| `:861-948` `median_bands` | the same keyword; the band maps the median `c` with `nu_j` from `combined`'s curves; `_checked_items` refuses a constant-cell draw as above (`with_precedent_status`, `:920`, carries the status from any draw). Repeated `t` bands read experimental (`shape="repeated"`) |
| module docstring, beside "Why no bootstrap-t" (`:66`) | a "Why a t reference is an option" paragraph (6) |

**Shared df function and the sparse report**

| file:line | change |
| --- | --- |
| `src/cleverly/inference/influence.py`, beside `minimum_reference_df` (`:648`) | `kish_count(curve, *, rows=None, centered=True) -> float`, exported from `cleverly.inference`, with Fix-3's signature; no floor. Added by whichever of Fix-2 and Fix-3 lands first |
| `src/cleverly/inference/sparse.py:248-318` `influence_row` | `kish=n / kurtosis` (`:310`) becomes `kish_count(values)` on the cluster sums it already forms (`:290`); the value is the same up to rounding |
| `influence.py:524, 615` | unchanged. The `t` band does **not** set `ParameterEstimate.reference_df`, so pointwise intervals, p-values and `has_t_reference` do not move |

**Band call sites** (each gains `band_reference`, skips the band when `constant_arm_members` of the family is non-empty, chooses members by `band_member` instead of `supplies_inference`, and passes `options=(kind, scale, reference)` and `shape` to `band_support`)

| file:line | change |
| --- | --- |
| `src/cleverly/estimators/tmle.py:1150-1152`, `:1217-1219` | `band_reference: str = DEFAULT_BAND_REFERENCE` keyword and attribute beside `band_scale` |
| `tmle.py:2311-2370` | the comment at `:2323-2326` states the two exceptions; `banded` (`:2327-2329`) uses `band_member`; the gate (`:2330-2337`) adds `and not constant_arm_members(estimates)`, read on the whole family before the filter; the call at `:2350-2358` passes `band_reference`; `band_support` at `:2363-2369` gets the triple and `shape="clustered"` when `data.cluster` is set, `"weighted"` when the fit is weighted |
| `src/cleverly/longitudinal/estimator.py:6275-6350` `LTMLE._bands` | the constant-cell skip before `:6309`; `band_reference` through `:6322-6341`; support at `:6344`, with `shape="repeated"` on the `median_bands` path. Fix-3's status is set by point-treatment builders only (Fix-3 1.2), so this skip is empty today and kept for a later builder |
| `estimator.py:5866-5884` (bootstrap sup-t band) | the constant-cell skip; no `band_reference` (a bootstrap band has no multiplier critical value) |
| `src/cleverly/longitudinal/structural.py:1847-1885` | the constant-cell skip before `:1863`; `band_reference` through `:1869` |
| `src/cleverly/estimators/dose_response.py:687` | `band_reference` through the call |
| `src/cleverly/study.py:2981-3009` | the constant-cell skip before `:2981`; `band_reference` through `:2987` and `:2998` |
| `src/cleverly/estimators/_point_summary.py:1056-1083` `_band_settings` | prints the `CONSTANT_ARM_BAND_REFUSAL` text when `constant_arm_members(estimates)` is non-empty, ahead of the out-of-range and `withheld` messages; the out-of-range check (`:1071-1074`) and the `withheld` list (`:1077`) choose members by `band_member`, so an out-of-range estimate keeps today's logit message and is not reported as left out |
| `docs/architecture-invariants.md`, row "a band" | the one exception to "a withheld estimate leaves the band", and why |

**Support**

| file:line | change |
| --- | --- |
| `src/cleverly/_support.py:123, 127` | `BandOption = tuple[str, str, str]`; `DEFAULT_BAND_OPTION = ("mammen", "logit", "normal")` |
| `_support.py:1062-1086` | `band_options`, `band_option_shortfalls`, `band_option_draws` hold triples; their docstrings say so |
| `_support.py:1379-1458` `band_support` | `options` is the triple; the message at `:1435-1442` names the reference; new keyword `shape` (1.1 item 4) adds an experimental reason for a `t` band of any shape but `"plain"` |
| `src/cleverly/_support_rows.py:546-565` (T13, T14) | `kinds=_WALD | {"band"}` and `band_options` per 1.1 item 4, only after the cells pass |
| `_support_rows.py` rows G08.in_sample, G08.cross_fitted, G23.cross_fitted, T01.binary, T18, T30 | the same, per 1.1 item 4 |
| `_support_rows.py:5534-5680` | `_t_band` helper; `T_BAND_CELLS`; `BAND_CELLS` gains T14's `crossfit_strata__simultaneous_band`; `UNMAPPED_BAND_CELLS` gains `canonical-stratified-tmle`'s `strata__simultaneous_band` with its reason (T13 licenses only the `t` band, and the default cell is red); every existing `band_options` literal becomes a triple; `BAND_OPTION_DRAWS` (`:2619`) keys become triples |

**Studies and tests**

| file:line | change |
| --- | --- |
| `tests/studies/evidence/simultaneous.py:155, 268, 333, 367` | the row module reads the `t` band: statistic `u` (2.2, with the infinite branch), its own Kish copy (same curve, cluster sums, centring and floor; the local `kish_count` at `:333` stays as the independent copy), the per-replicate record `max_j (c_j/c - 1)`, and the refused-band sentinel (`:62-64`), which also takes a fit with a constant-cell member by the row module's own check (5.1) |
| `tests/studies/evidence/property_verdicts.py:860-910` | the paired-gain rule, reused for the reference controls, with the magnitude clause and the nonzero witness, at the thresholds of 5.2's formulas |
| `tests/unit/test_band_cell_mapping.py` | the checks of test 9 |
## 4. Tests

Fast tier, `tests/unit/test_band_reference.py` (new) unless named otherwise:

1. **Definition.** `kish_count` on a constructed curve equals `(sum d^2)^2 / sum d^4` of the
   centred curve, and is unchanged by appending zero rows; the band's df on a clustered fit is
   that of the centred cluster sums; `BAND_DF_FLOOR` raises a small value to 5; a zero curve gives
   `inf`, and the band then uses `c` through the explicit branch.
2. **Scale invariance.** `kish_count(a * D) == kish_count(D)` for `a` in {-3, 0.01, 7}; the `t` band of
   a bounded estimate reads the same `nu_j` under `band_scale="logit"` and `"identity"`.
3. **Nonzero witness for the mapping.** A family of three curves at n = 10,000: one heavy (one term
   carries most of the square mass, Kish about 8) and two Gaussian (Kish about 3,300). Pins:
   `c_j / c == t.isf(norm.sf(c), nu_j) / c` to 1e-12 for every column; the heavy column's
   `c_j / c` above 1.2; each Gaussian column's `c_j / c - 1` within 10% of `(c^2 + 1)/(4 nu_j)` and
   below 1e-3. **Mutation controls**, each of which must fail this test: df pooled over columns;
   df from the first column for all; `nu = inf` for all; the one-sided tail
   (`t.isf(2 * norm.sf(c), nu)`); the inverted map (`norm.isf(t.sf(c, nu))`, which gives
   `c_j < c`); Kish of the uncentred curve, with a witness column whose mean is far from zero so
   the two Kish counts differ by more than a factor of 2; the floor applied after the quantile
   (`max(c_j, t.isf(norm.sf(c), 5))`, which differs whenever Kish is below 5); the floor not
   applied.
4. **Limit.** Kish cannot exceed `n` (Cauchy-Schwarz), so the limit is tested in two parts. The
   mapping: `t_critical_values` at `nu = 1e11` gives `c_j - c` below 1e-9, and at `nu = inf` it
   returns `c` exactly through the explicit branch, without calling scipy. The band: Gaussian
   curves at n = 1,000,000 (Kish about 333,000) give a `t` band whose half-widths exceed the
   normal band's by a relative amount within 10% of `(c^2 + 1)/(4 nu_j)` (about 6.8e-6 at
   `c = 2.83`), and never fall below it, so the test pins the limit, the sign and the order.
5. **Identity of the row.** On fitted results, `joint_coverage_rows` for a `t` band satisfies
   `covered == (u <= c)`. A patched package that takes the df from the wrong column, from the
   uncentred curve, or without cluster sums on a clustered fit fails the row's assertion.
6. **Refusals.** A `t`-reference estimate under either `band_reference` still raises
   `T_REFERENCE_BAND_REFUSAL`; an unknown `band_reference` raises the `ValueError`.
7. **Support.** A fit with `band_reference="t"` on a row that does not list the triple reads
   experimental; on a row that lists it, reads the row's support; with `shape` "clustered",
   "weighted" or "repeated" it reads experimental on every row, with the reason naming the shape
   (mutation control: dropping the `shape` check fails); the default reads as today. On a row that
   lists only the `t` triple (for example T30 after licensing), the default band reads
   experimental.
8. **Unchanged default.** `tests/unit/test_band_defaults.py` gains `band_reference == "normal"`,
   and committed default-band rows replay bit for bit through `band_reference="normal"`, which
   runs the shipped `simultaneous_bands` and `_band_endpoints` bodies with the SE read through
   `_band_std_error`, the same arithmetic as `std_error`. A mutation that passes `c_j` under
   `"normal"`, or reads the SE through a different body, fails.
9. **Mapping** (`tests/unit/test_band_cell_mapping.py`). Every row that lists the `t` triple has a
   `T_BAND_CELLS` entry, written in the `_t_band` form; every mapped cell is a positive
   `__t_band` row of `band-t-reference` that passed **and whose paired controls passed every
   clause** (5.2); every positive `__t_band` cell maps to a row or is listed in
   `UNMAPPED_BAND_CELLS` with a reason; a `T_BAND_CELLS` cell counts as mapped in the existing
   "mapped or named unmapped" check (`:108-112`). The `BAND_CELLS` checks themselves skip
   `__t_band` cells (a `__t_band` cell in `BAND_CELLS` fails the cell-form check), and the
   `T_BAND_CELLS` mirror checks cover them. The held-out `strata_n1000__t_band` has an explicit
   `UNMAPPED_BAND_CELLS` entry: "Held out and declared at risk: it tests the rule out of sample on
   the strata law at n = 1,000 and licenses no row (band-t-reference, plan 5.2)." The existing "every band row has a cell" check
   (`:94-95`) accepts a row whose `band` kind rests on `T_BAND_CELLS` alone. The check that the
   committed verdicts move every row and the rows list the default (`:148-162`) becomes: a row in
   `BAND_CELLS` lists the default triple, and a row only in `T_BAND_CELLS` lists the `t` triple
   and not the default. `canonical-stratified-tmle`'s `strata__simultaneous_band` and
   `crossfit_strata__simultaneous_band` are now cells of a study a band row cites; the first is
   unmapped with a reason, the second maps to T14. Mutation controls: delete or redirect one
   `T_BAND_CELLS` entry; mark one control clause failed; list the default triple on a row that is
   only in `T_BAND_CELLS`. Each must fail a check.
10. **k = 1.** One estimate: `c = 1.96` and the `t` band equals the `t_{nu}` interval, wider than
    the pointwise interval.
11. **Constant-cell refusal** (lands with whichever of Fix-2's PR and Fix-3's PR 2 is second; 7).
    A stratified fit with a constant arm cell in stratum 2 (all treated outcomes 1): no band,
    `constant_arm_members` names the estimate and every contrast that inherits the status,
    `summary()` prints the text of 1.2, a direct `simultaneous_bands()` or `median_bands()` call
    raises `CONSTANT_ARM_BAND_REFUSAL`, and the joint row records the refused-band sentinel. The
    same fit without the constant cell builds the band over the full family, equal at
    `band_reference="normal"` to the base commit's band. **Mutation controls:** dropping the
    constant-cell member and banding the rest, or keeping it on `plugin_std_error`, each fails.
    This is the test Fix-3's rev 2 T6 and T10 cite.
12. **Expansion gate on committed rows** (`tests/unit/test_band_t_reference_rows.py`, fast tier,
    once the study's rows are committed). From each committed `__t_band` row it recomputes
    `max_j (c_j/c - 1)` and asserts the 10% agreement with `(c^2 + 1)/(4 nu_j)` wherever
    `nu_j >= 50`. Mutation control: a row with one `c_j` replaced by `c` fails.
13. **Out-of-range estimate, band unchanged** (lands with whichever of Fix-2's PR and Fix-3's PR 2
    is second). A fit with one estimate on its bound (status `"out_of_range_plugin"` after Fix-3's
    PR 2): under `band_scale="logit"` the fit's band is skipped with today's out-of-range message
    and a direct call raises today's refusal (not `CONSTANT_ARM_BAND_REFUSAL`); under
    `band_scale="identity"` the band is built over the full family, equal bit for bit to the base
    commit's band, and a contrast that inherits the status is banded too. Mutation controls:
    dropping the out-of-range member from the identity band, or refusing it as a constant cell,
    each fails.

## 5. Studies

### 5.1 `band-t-reference`

- **Record.** `tests/studies/band_t_reference.py` (`StudyRecord`, slug `band-t-reference`, its own
  `seed` and `resampling_seed`) and `tests/studies/band_t_reference_properties.py`. Seeds:
  `stream_seed(STUDY, "property_sample", "simultaneous_coverage", label, r)`, so no draw is
  shared with `default-simultaneous-bands`, `canonical-stratified-tmle` or `longitudinal-sdr`.
- **Reuse.** The fit sources of `tests/studies/default_band_properties.py` (`SOURCES`: the
  `categorical_ltmle`, `categorical_ltmle_crossfit`, `cde_z0`, `ordinary_binary` and `point_msm`
  shapes); the strata fits of `tests/studies/stratified_tmle_properties.py` (`_calibration`,
  `:273`) and `tests/studies/stratified_law.py`; the six-regimen fit of
  `tests/studies/longitudinal_sdr_properties.py`; the joint rows of
  `tests/studies/evidence/simultaneous.py`. Each fit runs once with the default band and reads the
  `t` band from the same curves and the same `c`, so the two bands are paired by construction.
- **Declared before the pilot:** the rule (2.1), the floor, every cell of 5.2 including the
  held-out `strata_n1000__t_band`, the band-family rule of 2.5, and the red-cell reading (5.5).
- **Declared on code before Fix-3's PR 2.** The declaration pins a cleverly-tmle commit that
  carries Fix-2's implementation and not Fix-3's PR 2, so every band in the run is over the full
  family. The row module applies 2.5 itself: it computes each band member's constant-cell
  indicator with its own copy of Fix-3's check and gives such a replicate the refused-band
  sentinel, not covered, whatever band the fit shows. The copy follows Fix-3's definition (rev 2,
  1.2) shape by shape: on the point-treatment shapes with a discrete treatment (`strata`,
  `crossfit_strata`, `ordinary_binary`, `point_msm`, `cde_z0`), an arm, within the estimate's
  stratum where the shape has strata, whose observed outcomes over rows with positive weight take
  one value; a contrast inherits from its inputs. On the longitudinal shapes
  (`categorical_ltmle`, `categorical_ltmle_crossfit`, `six_regimens`) Fix-3 sets no status, and
  the copy is empty. An estimate on or outside its bounds already gets the sentinel through
  `refused_scale` (`simultaneous.py:295`). Once Fix-3's PR 1 adds `constant_outcome_cells`, the
  design test asserts that the copy agrees with it on fixtures of each shape. The verdicts then hold for the code after
  Fix-3's PR 2 as long as that PR keeps the band family (7, D7).
- **Pilot.** 800 replicates per positive cell on the salted stream `band-t-reference/pilot`. It
  reads each cell's `t` band coverage, the paired gains and their SDs, the refused and
  constant-cell shares and seconds per fit. **Its role is mechanical:** R is the sizing rule's
  output (5.3), and the magnitude threshold and which cells carry the nonzero witness are the
  declared formulas of 5.2 evaluated on the pilot. Nothing else is chosen from it: not the rule,
  the floor, the cells, or any threshold outside those formulas. Pilot draws never enter a
  verdict. The pilot replaces the post hoc planning values, which were selected on the committed
  seeds.

### 5.2 Cells

All positive band cells read the joint rule: the 99% Clopper-Pearson interval inside
`calibration_coverage` (0.92, 0.98) (`tests/studies/evidence/registry.py:59`). Every band row also
records `max_j (c_j/c - 1)`, `min_j nu_j`, whether the floor bound, each coordinate's two-sided
tail beyond `c_j`, each member's moment df `2K / (1 - K/m)` over its carrying rows (Fix-3's
pointwise df), and whether some member reads a constant arm cell (the refused-band sentinel,
2.5).

| cell | n | role | what it shows | Kish of the lowest coordinate (median, committed fits) |
| --- | ---: | --- | --- | --- |
| `categorical_ltmle__t_band` | 2,000 | positive | a red default cell, SE-level driver | 64 |
| `cde_z0__t_band` | 2,000 | positive | a red default cell, heavy `ey0`, oracle nuisances | 18.6 |
| `strata__t_band` | 2,000 | positive | the heavy-tail driver, 24 bounded coordinates | 8.8 |
| `strata_n1000__t_band` | 1,000 | positive, **held out, at risk**; licenses no row | the same law at half the size: stratum 2 holds about 200 rows, and the rule was not chosen on it. Planning read below: 0.9345 predicted, pass probability 0.76 at the planned R = 5,200; a reporting row (blocks nothing) | 4.4 (planning draws) |
| `categorical_ltmle_n8000__t_band`, `cde_z0_n8000__t_band`, `strata_n8000__t_band` | 8,000 | positive | the correction shrinks toward the normal band and does not over-cover as Kish grows | about 4 times the n = 2,000 values [derivation] |
| `categorical_ltmle_crossfit__t_band` | 2,000 | positive | a cross-fitted shape that passed Wave 2 (0.9421): no push above 0.98 | read in the pilot |
| `crossfit_strata__t_band` | 2,000 | positive | the cross-fitted strata shape that passed (0.9500) | read in the pilot |
| `ordinary_binary__t_band` | 1,000 | positive | a green high-Kish bounded shape | read in the pilot |
| `point_msm__t_band` | 2,000 | positive | a green unbounded identity-scale shape | read in the pilot |
| `six_regimens__t_band` | 2,000 | positive | the other law: the `longitudinal-sdr` six-regimen fit, heavy `always` path (Kish 37 to 52), passed at 0.9419 on the logit Mammen band | 37 |
| `<label>__normal_reference_control` | as its cell | control | the paired coverage gain of the `t` band over the normal band on the same fits, by cell group below | |
| `<label>__pointwise_joint_control` | as its cell | control | the existing pointwise joint control (joint pointwise coverage below 0.95): the band's wider critical value does work | |

The reference controls, by group. Every clause of a cell's paired controls must pass for the
cell to license a row (1.1 item 4, 5.5, test 9).

| group | clause | why |
| --- | --- | --- |
| the three red shapes at n = 2,000 | the 99% lower limit of the mean paired gain is at least the **magnitude threshold** `m*` (formula below, at most 0.003) and at least `SCALE_GAIN_FLOOR = 1e-4` (`simultaneous.py:60`, the nonzero witness of `property_verdicts.py:883-904`) | expected gains on the committed fits are 0.009 (categorical), 0.019 (cde) and 0.010 (strata); a `t` band with `nu = inf` gains exactly 0 and fails the witness; a band that widens too little fails the magnitude clause |
| the held-out cell, the n = 8,000 cells, `six_regimens`, and the two cross-fitted shapes (`categorical_ltmle_crossfit`, the `categorical_ltmle` law with lowest-coordinate Kish 64; `crossfit_strata`, the strata law with lowest Kish 8.8) | the nonzero witness, on the cells the formula below selects | the expected gain is smaller at n = 8,000 (about a quarter **[derivation]**); on the cross-fitted shapes it is about the n = 2,000 in-sample gain (0.009 to 0.010), which an upper bound of 0.005 would have failed by design (rev 2's error) |
| `ordinary_binary`, `point_msm` (high Kish) | **no gain bound.** Over-coverage is guarded by the cell's own 0.98 ceiling | at `nu` 200 to 300, `k = 5` and `c` about 2.3, the predicted gain is 0.003 to 0.005, and at R = 4,000 the 99% upper limit sits about 0.002 above it, so a fixed bound of 0.005 could not pass reliably |

**The held-out cell: n = 1,000, declared at risk** (review rev 2, major 3). `diag/heldout.py`
fitted the strata law at n = 1,000 and n = 1,500, 2,000 planning draws each, on a stream disjoint
from every study, after the rule and the floor were fixed; it could choose only the cell's n.
A fit with a constant arm cell counts not covered (2.5).

| reading (planning draws, R = 2,000) | n = 1,000 | n = 1,500 |
| --- | ---: | ---: |
| fits with a constant arm cell (any arm and stratum) | 1.95% | 0.15% |
| median lowest-coordinate Kish; share below 5 | 4.4; 58% | 6.5; 28.5% |
| normal (default) band | 0.9245 | 0.9450 |
| `t` band, constant cells not covered (the gated reading) | **0.9345** | 0.9565 |
| `t` band on fits with no constant cell | 0.953 (1,869 of 1,961) | 0.958 |
| unpooled pass probability of the gated reading at R = 4,000 / 5,200 / 6,000 | 0.70 / **0.76** / 0.80 | 1.00 / 1.00 / 1.00 |
| fits whose coverage differs between floors 2, 5 and 10 | 0 | 0 |

The cell stays at **n = 1,000**. At n = 1,500 the default band already passes (0.945, pass
probability 0.98), so the cell would no longer be an under-covering cell and could not show that
the correction is needed or sufficient; it would pass whatever the rule. At n = 1,000 the
default band is short (0.9245) and the `t` band on the fits it can band covers 0.953; the whole
gap between that and the gated 0.9345 is the constant-cell refusal (all 39 such fits were missed
anyway), which no band rule can repair. So the cell is declared **at risk**: about a one-in-four
chance of a red verdict at the planned R that would measure the law's empty-cell rate at n = 1,000, not the rule.
It is therefore not in the sizing family (5.3) and licenses no row; T13 rests on `strata__t_band`
and `strata_n8000__t_band`. **Its role is reporting.** Its row keeps role `positive`, so it is
judged by the same CP rule and shows its own verdict, and it is listed in
`tests/studies/evidence/red_cells.py`'s `REPORTING_ROWS` (`:145`), the mechanism by which a row
"reads red on its own verdict, and it blocks nothing". A red held-out verdict therefore cannot
turn `band-t-reference`'s grid row red. That is the right role for a cell that licenses nothing
and whose predicted pass probability (0.70) is below what a gated cell needs: gating it would
make the study's verdict hinge on the law's empty-cell rate. Role `diagnostic` was rejected
because it drops the verdict, and the out-of-sample reading is the cell's purpose. The design
review checks that the grid row's aggregation honours `REPORTING_ROWS` for property cells, as
`tests/unit/test_longitudinal_sdr_design.py` does for `longitudinal-sdr`. Its declared reading: green, the rule holds out of sample; red with
the shown-band reading (fits with no constant cell, reported) inside (0.92, 0.98), the shortfall is
the refusal rate, reported to Eric with the measured constant-cell share against its exact
probability; red with the shown-band reading also outside, a finding against the rule (D5).

**The floor arms cannot move D4.** No planning fit at either n changes coverage between floors 2,
5 and 10: the coordinates the floor touches are already covered, and the misses fall on
coordinates with Kish 43 to 365 (10th to 90th percentile of the worst coordinate at n = 1,000).
The floor-2 and floor-10 arms are still read and reported; D4 moves only if, on the held-out
cell, floor 5 reads above 0.98 at its upper CP limit while floor 2 lies inside (0.92, 0.98) (to
2), or floor 5 fails its lower limit while floor 10 passes (to 10). Neither is predicted, so D4
rests on 2.4.

**Control thresholds as formulas of pilot quantities**, declared before the pilot so its role is
mechanical. For a cell with pilot mean paired gain `g_p` and per-replicate gain SD `s_p` (800
replicates), at the declared R: `sigma_R = s_p / sqrt(R)` and `sigma_p = s_p / sqrt(800)`.

- The magnitude threshold is `m* = min(0.003, g_p - 2.326 sigma_p - 4.902 sigma_R)`, the largest
  value at most 0.003 that the clause passes with probability at least 0.99 if the true gain is
  at its one-sided 99% lower pilot bound (`4.902 = 2.576 + 2.326`). If `m*` falls below
  `SCALE_GAIN_FLOOR`, the cell carries the nonzero witness only, and the design review is told.
- A cell in the second group carries the nonzero witness when
  `g_p - 2.326 sigma_p - 2.576 sigma_R >= 2.326 sigma_R + SCALE_GAIN_FLOOR`, its predicted power
  at least 0.99 on the same footing; otherwise it carries no gain clause.
- These clauses enter the family-wise pass probability that sizes R (5.3).

**A code-read gate, not a diagnostic:** the per-replicate record `max_j (c_j/c - 1)` against
`(c^2 + 1)/(4 nu_j)`. It is deterministic given the fit, so it is asserted where it is computed:
the row module raises if any coordinate with `nu_j >= 50` departs from the expansion by more than
10% (`_checked`, `simultaneous.py:204`, gains this assertion beside its statistic identity), and
the fast tier recomputes it from the committed rows of `band-t-reference` (test 12). A failure is
an implementation defect, not a finite-sample reading.

Declared diagnostics, read by code and reported without a verdict: the paired gain of each cell
against its predicted gain, the replicate mean of `sum_j 2 phi(c)(c_j - c)` (a first-order union
bound on the coverage a widening of `c_j - c` buys); the ratio of
each shape's n = 8,000 gain to its n = 2,000 gain; the floor-2 and floor-10 arms of the held-out
cell; the secondary df rules on every cell's fits, each read through the same per-coordinate
mapping unless named otherwise: D3 (b) the model-assisted df; D3 (c) **Fix-3's df**,
`2K / (1 - K/m)` over each coordinate's carrying rows, floored at 5 for the band (no withholding,
2.5), predicted at or below the 0.937 to 0.940 the all-rows version read post hoc; D3 (d) the
**common df** `max(min_j Kish_j, 5)` for every coordinate, read both through the normal copula
and as an exact multivariate t with one shared denominator (2.3; predicted to over-cover
`strata`); each cell's coverage on the fits with no constant cell, beside the gated reading;
each coordinate's tail beyond `c_j`.

### 5.3 Sizing

The arm-pooled predictive rule (`guide/studies.md`, "Sizing"): normal-normal pooling of the
positive band cells' planning coverages, tau at its one-sided 80% Q-profile upper bound, the
study's Monte Carlo noise drawn, family-wise pass of the CP rule, smallest multiple of 400 with
pass probability at least 0.95 (`rows/Fix-2/diag/sizing.py`, 40,000 planning draws):

| planning values | family | R (pass probability) |
| --- | --- | ---: |
| the three red shapes, post hoc (0.9421, 0.9458, 0.9437), R_pilot 2,400 | 3 cells | 3,200 (0.970); 2,800 reads 0.947 |
| the same, deflated 0.003 for selection | 3 cells | 4,400 (0.964) |
| the same, deflated 0.005 | 3 cells | 5,600 (0.966) |
| the same means from an 800-replicate pilot | 3 cells | 4,000 (0.961) |
| deflated 0.003, from an 800-replicate pilot | 3 cells | 6,000 (0.957) |
| the eleven licensing cells, the eight others guessed at 0.948 to 0.955, pilot 800, pooled, cells only | 11 cells | 2,400 (0.986) [guess] |
| the same, unpooled, cells only | 11 cells | 19,200 (0.951) [guess] |
| the three red shapes, pilot 800, pooled, **with their magnitude clauses** | 3 cells, 3 clauses | **5,200 (0.958)** |
| the eleven licensing cells, pilot 800, pooled, **with every clause the formulas assign** | 11 cells, up to 9 clauses | 3,600 (0.960) [guess] |
| the same, unpooled, with clauses | 11 cells | 24,800 (0.951) [guess] |
| the realised-moment Satterthwaite df instead (0.937 to 0.940) | 3 cells | 5,600 (0.956); pass at 2,400 only 0.54 |

Rev 1 quoted 2,800, 4,000 and 5,200 for the first three rows. Those came from 20,000 planning
draws and one seed, and the rule's pass probability at 2,800 sits within that noise of 0.95; the
design review reruns the rule. `diag/sizing.py --plan` prints the clause rows: each gated clause is
drawn with its gain's planning uncertainty (true gain from the pilot mean and SD, observed mean
gain at R, the 99% lower limit against the threshold the 5.2 formula gives; the per-replicate gain
is 0 or 1 because the `t` band is wider on every coordinate), independently of the coverage
draws, which is an assumption the design test states. Planning gains: 0.009, 0.019 and 0.010 for
the red shapes (committed fits); a quarter of those at n = 8,000; about the in-sample gain for the
cross-fitted shapes; 0.005 for `six_regimens` [guess].

**The declared R** is the larger of two outputs of the rule on the pilot, each with its clauses:
the eleven licensing cells pooled, and the three red shapes pooled on their own. Pooling the
eleven alone would let eight guessed or high-Kish cells near 0.95 shrink the three red shapes'
planning values toward them, which is why it reads only 2,400 cells-only; the red shapes are the
like cells, and their own rule binds. Unpooled sizing (19,200 cells-only) is not used: it treats
every planning value as independent with an 800-replicate SE, which the arm-pooled rule exists to
avoid. The held-out cell is outside the family and its pass probability at the declared R is
stated beside it (5.2). On the planning values the declared R is **5,200**, driven by the
magnitude clauses on the red shapes: at an 800-replicate pilot the gain's own uncertainty
(SD about 0.003) is as large as the gain, so a clause that holds at 4,000 on the cells alone
needs more replicates. Rev 2's sentence that the cell-only rows bound R from below was false and
is withdrawn. If no R up to 8,000 sizes the family, the shortfall goes to Eric before any main
run; the margins are never widened.

### 5.4 Budget

Measured on the committed fits at n = 2,000: about 0.4 s a replicate for `categorical_ltmle`,
0.55 s for `cde_z0` and 0.25 s for `strata`, including the band. The multiplier cost scales with
n, so an n = 8,000 fit costs about 4 times as much [estimate]. At R = 5,200: the three shapes at
both n about 8.7 CPU-h; the held-out cell about 0.2 (0.12 s a fit, measured by
`diag/heldout.py`); the four other shapes about 3.9; the six-regimen fit about 2.6 [guess, to be
timed]; the pilot about 2.7; about **19 CPU-h** in all.
`--timing` measures it before the brief. **The brief's ceiling is 30 CPU-h**; a run that would
pass it stops and reports.

### 5.5 Declared red-cell reading

Policy `gated` for the option's support: a cell that passes, with every clause of its paired
controls, licenses `("mammen", "logit", "t")` on the rows `T_BAND_CELLS` maps it to. A cell whose
own coverage passes but whose control clause fails licenses nothing. A red positive cell keeps the option experimental on its
rows and is diagnosed as usual (D5). Neither outcome changes the default band. A failing
nonzero witness or magnitude clause is a design or implementation failure: the cell cannot see
the correction, or the correction does less than declared, and it is diagnosed before any
reading. A high-Kish cell whose upper CP limit passes 0.98 is a finding against the rule: the
correction widens high-Kish bands more than it should.

### 5.6 What no cell covers

Clustered fits (the df would read cluster sums), weighted fits, repeated longitudinal fits
(`median_bands`), fold-evaluated CV-TMLE, few-cluster fits (refused) and every shape not in 5.2.
Their `t` bands are experimental, and no licensed row covers them. A later row adds cells if a
user needs them.

### 5.7 Fix-3 and the pointwise intervals

Fix-2 does not change pointwise intervals. On the same fits, the diagnosis read (section 4):

| coordinate | identity Wald | logit Wald | logit, t(Kish) |
| --- | --- | --- | --- |
| strata `ey[1][V=2]` (`v2_ey1`, the `strata-boundary-mean` cell) | 0.9208 | **0.9496** | 0.9696 |
| cde `ey0` | 0.9138 | 0.9258 | **0.9488** |

Fix-3's plan rev 2 (plans `f2f73f1`) has since settled the pointwise rule, and the reading above
agrees with it. A bounded binary-outcome mean or difference takes the range-logit Wald interval
with the normal reference, the same map as the default band (Fix-3 2.6), because on those targets
logit alone calibrates and logit plus any t over-covers (0.966 to 0.974 there; 0.9696 here).
Every other unclustered target takes a t at `max(2K / (1 - K/m), 5)`, and nothing is withheld on
its df. This plan proposes no df for pointwise intervals. The rows share `kish_count` and the cap
at 5 (2.6, D6). Each row's registered study decides its own interval's calibration, so no
`rule=` argument is needed. Fix-3's df is read on the band's fits as a diagnostic arm (D3 (c)),
and Fix-3's study reads Kish on its fits, so either owner can revisit the split on registered
numbers.

**The pointwise interval inside the band, after Fix-3's PR 2.** **[derivation]** Both cases
reduce to the band's critical value against the pointwise quantile on one scale, with the same
centre and the same SE.

| target | pointwise interval | default band (`"normal"`) | `t` band |
| --- | --- | --- | --- |
| bounded binary-outcome mean or difference, `band_scale="logit"` (the default) | range-logit, `z = 1.96` | range-logit, `c`: contains the pointwise interval exactly when `c >= 1.96` | range-logit, `c_j >= c`: contains it exactly when `c >= 1.96` |
| unbounded (identity, log for a ratio, or a user transform) | its scale, `t_{0.975, max(nu, 5)}` with `nu = 2K / (1 - K/m)` | `c` can fall below the pointwise quantile where `nu` is small (`t_{0.975, 5} = 2.57` against `c` about 2.3 to 2.7 for 5 to 11 estimates): the band's slice can be narrower than the pointwise interval | `c_j = t.isf(norm.sf(c), max(K, 5))`, and `max(K, 5) <= max(nu, 5)` because `nu >= 2K`, so `c_j >= t_{0.975, max(nu, 5)}` whenever `c >= 1.96`: it contains the pointwise interval |
| bounded, `band_scale="identity"` | range-logit | identity scale: not nested | not nested |

`c >= 1.96` is not guaranteed for a multiplier quantile, but every band measured here met it with
room: the smallest `c` over the committed red-cell fits is 2.25 (`cde_z0`, 5 estimates), 2.64
(`categorical_ltmle`) and 2.78 (`strata`), and 2.74 on the n = 1,000 planning fits. The docs
state the unbounded inversion under the default band and the containment under the `t` band (6).
Rev 2's caveat that the two intervals sit on different scales no longer applies to bounded
targets, since Fix-3's PR 2 moves their pointwise interval to the band's scale.

## 6. Docs

- `docs/technical-reference/inference.md`, the simultaneous band section: the `t` reference, its
  definition, the floor, the k = 1 case, what is and is not claimed (joint coverage only), the
  experimental cases of 5.6, the evidence link; how the band treats an estimate Fix-3 withholds
  (2.5), and the containment table of 5.7: on unbounded targets the default band's slice can be
  narrower than a small-df pointwise t interval, while the `t` band's contains it; on bounded
  targets both bands contain the range-logit pointwise interval when `c >= 1.96`.
- `docs/architecture-invariants.md`, row "a band": the one exception to the withheld-estimate
  rule (2.5).
- `src/cleverly/inference/multiplier.py` module docstring: a "Why a t reference is an option"
  paragraph next to "Why no bootstrap-t" (`:66`).
- A new method-evidence page for `band-t-reference`, registered in the evidence index and the
  implementation validation grid.
- `docs/roadmap.md`, the `band-finite-sample` and `strata-boundary-mean` owner rows: the
  correction and its study, worded per D2.
- The support table pages generated from `_support_rows.py` (regenerated).
- `python -m tests.prose` and the ledger for every changed page (`CLAUDE.md`, "Documentation
  writing").

## 7. Order of work and dependencies

1. Plan review of rev 3, then remediation.
2. D6 and D7 with Fix-3: **agreed, and settled in Fix-3's rev 2.** Fix-3 accepted D7 as written
   at 22:10Z on 2026-11-12. Its plan rev 2 (plans `f2f73f1`, sections 1.2, 2.9, 7) then changed
   shape: it withholds no estimate on its df, so D7's df-floored case is moot. Its one withheld
   status, `"constant_arm_cell_plugin"`, refuses the band under `"constant_arm_cell"` with this
   plan's text and test 11, carried by whichever of Fix-2's PR and Fix-3's PR 2 lands second. It
   takes `kish_count` with no floor, added by whichever row lands first. Bounded pointwise
   intervals move to the band's range-logit scale (5.7). At 22:38Z Fix-3 agreed, for its rev 3,
   to split its withheld status: `"constant_arm_cell_plugin"` for the constant cell alone (and
   contrasts that inherit it), and `"out_of_range_plugin"` for an estimate on or outside its
   bounds. The band refuses only on the first; the second keeps today's band behaviour (2.5,
   test 13). Step 3 has no remaining precondition on Fix-3's text.
3. Implementation of sections 1 to 4 on the row's cleverly-tmle branch; implementation review.
4. Study declaration and design test (pass probabilities, gain-control power, the floor), with the
   held-out cell declared; then the salted pilot, sizing, and the design review (`guide/studies.md`).
5. Runner brief (ceiling 30 CPU-h) and the main run; read and register; support rows; docs.
6. PR and merge.
7. Only if Eric chooses the default (D1 (b), now or later): a Wave-3 re-read with
   `tests/studies/evidence/band_rerun.py` (`targeted_band_rerun`) of every band cell. It needs
   refits because the committed rows carry no Kish count. That is the scale of Wave 2 (32
   studies, 339,800 band fits, about 175 CPU-h) under its own declaration.

Dependencies:

- **Fix-3, the band family (D7; settled).** (i) This study is declared on a cleverly-tmle commit
  before Fix-3's PR 2 merges, as Fix-3's rev 2 section 7 records, and the row module applies the
  constant-cell rule itself (5.1). (ii) Fix-3's PR 2 drops no estimate from a band: a
  constant-cell estimate refuses it, an out-of-range estimate stays a member (refused on the logit
  scale as today, banded on the identity scale), and no other estimate is withheld on Fix-3's
  account. So the study's verdicts hold for the code after Fix-3's PR 2.
- **Fix-3, the status split (agreed 22:38Z; Fix-3 rev 3).** `constant_arm_members` reads
  `"constant_arm_cell_plugin"` and `band_member` admits `"out_of_range_plugin"`. Fallback, if
  Fix-3 kept one status: the band reads a recorded trigger on the estimate, or the fit's band gate
  calls `constant_outcome_cells` on its data and refuses only for a constant cell. If that PR changed this, the `t` band cells and the
  committed default `strata__simultaneous_band` would be re-read on the post-PR-2 code before any
  licence.
- **Fix-3, pointwise scale.** After Fix-3's PR 2 the pointwise interval of a bounded target is on
  the band's own range-logit scale; 5.7 states what that does to containment.
- **Fix-3, the shared function** (D6): whichever row lands first adds `kish_count`.
- **Fix-4** (F28 and `reference_df`; this plan leaves both alone).

## 8. Decisions for Eric

| id | question | options | recommendation |
| --- | --- | --- | --- |
| D1 | Ship the `t` reference as an option first, or as the new default band? (decision card open; the plan proceeds on the option) | (a) option, licensed only where its cells pass; default later through a Wave-3 re-read if it holds. (b) default now, with the Wave-3 re-read in this row | **(a)**: the df rule was chosen on the red cells' own seeds, has no derivation, and would change every band in the library. An option keeps the default's evidence intact while the study tests the rule on fresh seeds |
| D2 | Does the red-cell owner close when the option's study passes? | (a) close: the roadmap's closing text says "a small-sample interval correction with its own registered study passes"; the committed default cells stay published as the default band's reading, with the option named. (b) keep the owner until the default flips, because the red cells measure the default | **(b)**: the cells measure the default band, and a red default cell keeps an owner; the owner's text names the option as the available correction |
| D3 | The df rule | (a) per-coordinate Kish count (Fay and Graubard's realised-term df, a Satterthwaite df shrunk 2 to 3 times) through the normal copula on t margins (Pallmann et al.'s copula). (b) the model-assisted normal-working df. (c) Fix-3's moment df `2K / (1 - K/m)`, per coordinate. (d) a common df `max(min_j Kish_j, 5)` for every coordinate (Pallmann et al.'s `nu_min`; Hothorn et al.'s one-df multivariate t) | **(a)** as the declared rule, with (b), (c) and (d) read on the same fits as diagnostic arms (5.2). **What the reading changed:** (a) now has a source for its construction (Pallmann §2.4) and a name and known bias for its df (Fay and Graubard App. B, conservative for one interval), but still no derivation for an influence curve; (c) is now Fix-3's exact function, so the band's arm and Fix-3's interval read one number; (d) is new, and on the committed fits it is closest to 0.95 on a family of alike coordinates (0.948 `categorical_ltmle`) but over-covers a heterogeneous one (0.988 to 0.991 `strata`, above the 0.98 ceiling), which rules it out as a library default. Kauermann and Carroll's display (8) removes tail depth as a sufficient explanation for preferring (a) over (c) (2.6) |
| D4 | The floor | 5, 2, 10 | **5** (2.4); the held-out cell reads 2 and 10 as diagnostics, with a declared rule for moving D4 (5.2). **What the reading changed:** nothing in the recommendation. Pallmann et al.'s copula held size, conservatively, down to residual df 2 on Gaussian data, so a floor of 2 is not ruled out by a source; but their df was known, ours is a noisy plug-in count. On planning draws at n = 1,000 and 1,500 no fit's coverage differs between floors 2, 5 and 10, so the study is not expected to discriminate, and D4 rests on 2.4. Fix-3's rev 2 caps its pointwise df at 5 too, without withholding |
| D5 | If the study fails (a positive cell red, or a control clause failed) | (a) the option stays experimental on the affected rows, and the owner rows stay; Eric then chooses (b) a re-declaration of the red cells at larger n, which the owner rows allow, or (c) a new row for a variance correction (bootstrap of the targeting step) aimed at the SE-level component | **(a)** at once; between (b) and (c), decide on the failing cell's diagnosis: (c) if its loss is the SE level, (b) if it is the tails |
| D6 | What Fix-2 and Fix-3 share | (a) the function `kish_count(curve, *, rows=None, centered=True)`, with no floor, and the cap at 5; each row applies its own df (band `max(K, 5)` on every coordinate; pointwise `max(2K / (1 - K/m), 5)` on unbounded targets and none on bounded ones). (b) one df value for both | **(a)**, settled with Fix-3 (its rev 2 2.9). Each rule calibrates its own interval on the evidence (2.6). If Eric prefers one rule, both studies already read the other's df on their own fits |
| D7 | What the band does with a constant-cell estimate (Fix-3's only withheld status) | (a) the fit's band is refused with band status `"constant_arm_cell"`, counted not covered. (b) the existing rule: the member leaves the band | **(a)**, accepted by Fix-3 and written into its rev 2. (b) makes the family depend on the data, and the joint rows would have to accept a band over a different family. A constant-cell estimate cannot be covered by any band (2.5), so (a) reports a refusal where (b) or keeping it would show a band that misses. Rev 2's df-floored case no longer arises, because Fix-3 withholds nothing on its df |

**What D1 (a) with D2 (b) means.** Fix-2 then ends with the option shipped and licensed where its
cells pass, and with `categorical_ltmle__simultaneous_band`, `cde_z0__simultaneous_band` and
`strata__simultaneous_band` still red as readings of the default band, still owned. They turn
green only through a Wave-3 re-read under a default flip (about 175 CPU-h, its own declaration),
or through a re-declaration of the cells at a larger n, which the owner rows allow.

## 9. What this row cannot claim

- **The df rule was chosen on these seeds.** The three post hoc readings are selected. The pilot
  removes that bias from planning; only the main run, and the held-out cell above all, tests the
  rule.
- **No source derives a df for an influence-curve estimator,** or gives a t-calibrated
  simultaneous band. The shrinkage of the Satterthwaite df by 2 to 3 times is a tuning choice.
  The finite-sample claim is the study's, cell by cell.
- **Joint coverage only.** A passing cell can combine over-covered sparse coordinates with
  slightly short ones.
- **The `cde_z0` low critical value** (multiplier `c` 0.020 below the oracle value, about 0.005
  of coverage) is not addressed. The `t` band passes there, if it does, by widening.
- **The `categorical_ltmle` SE level** (2.8% low on every coordinate, a guessed second-order
  nuisance term) is repaired only because its df is moderate. A law with large Kish counts and
  the same SE shortfall would not be helped.
- **Even post hoc, no cell reaches 0.95** (0.942 to 0.946). The rule targets the CP band
  (0.92, 0.98), not nominal coverage.
- **No clustered, weighted or repeated fit** is measured (5.6).
- **The band-family rule assumes Fix-3's PR 2 as written in its rev 2** (2.5, 7): only a
  constant-cell estimate is withheld, and it refuses the band. The study's verdicts describe code
  before that PR plus the row module's own constant-cell rule.

## 10. The requested papers: what was read and what it changed

`rows/Fix-2/sources.md` (plans #568) answers the rev 1 requests.

| source | read? (version) | what it says | what changed here |
| --- | --- | --- | --- |
| Pipper, Ritz and Bisgaard (2012) | **not read**; Pallmann, Ritz and Hothorn (2018, author version) stands in | Pallmann §2.1 re-derives the stacked-IC covariance; §2.3, §2.4 give `nu_min`, average, comparison-specific df and a copula on t margins; §3 and Figure 3 test them on Gaussian data, 3 to 20 an arm | the per-coordinate mapping is cited as Pallmann's copula (2.3); the common-df arm (d) is added and read post hoc (2.3, D3) |
| Hothorn, Bretz and Westfall (2008) | read (LMU TR 19) | §3: one df for all components, exact for normal linear models; normal reference for every other model | supports (d) only in the exact-normal case; no change to the declared rule |
| Fay and Graubard (2001) Appendices A, B | read (author copy) | App. A: moment-matched `d`; App. B: the realised-term df is a Kish count of squared centred terms, conservative in their simulations | the band's df is named as their realised-term df (2.1, 2.3); it is not a derivation of its calibration for a band, which stays the study's |
| Kauermann and Carroll (2001) | read as SFB 386 DP 189 (2000) | Theorem 2, display (8): the coverage deficit is linear in the variance of the variance estimate, with factor `(z^3 + z)/8`; display (9) adjusts the quantile; independence of `sigma_hat^2` and `theta_hat` assumed | the tail-depth explanation is qualified (2.6); the adjusted quantile equals the moment df to first order, so it is not a separate arm |
| Hall (1988), Hall (1992) §2.6, §3.6 | **not read** | | nothing; no Cornish-Fisher or restudentized arm is added |
| van der Laan (2017); Tran et al. (2023) App. B | read | no df or t-reference rule; Tran et al.'s Theorem 1 is bootstrap consistency for a fixed initial estimator | nothing in this row; D5 (c) would need its own reading |
| Kish (1965) | **not read** | | the count is named for its formula only |

## 11. Open questions

| question | recommended answer |
| --- | --- |
| Q1 Should `band_reference="t"` also be offered on the `CurveBand` and `effect_curve` path (Rademacher, 1,000 draws)? | No: that path has its own evidence and no red cell; leave it for a later row |
| Q2 Does the summary flag the floor? | Yes: the df column prints `5 (floor)` where the floor binds |
| Q3 The n = 8,000 cells cost about half the budget. Keep them? | Yes: they are the only cells that show the correction shrinking on the same laws, and a correction that over-covers at larger n would otherwise go unseen |
| Q4 Is the held-out cell the strata law at n = 1,000, at n = 1,500, or the multi-arm MAR DR-TMLE shape? | The strata law at n = 1,000, declared at risk (5.2): it is low-Kish by construction and its default band is short (0.9245 on planning draws), while at n = 1,500 the default band already passes. No planning fit had a refused logit band; 1.95% had a constant arm cell |
| Q5 Should T14 license the default band, since it gains the `band` kind here and its default cell passed? | Yes, in the same PR (1.1 item 4): the evidence exists, and leaving the row's default band experimental while it licenses the `t` band would read the default as unmeasured when it is measured |

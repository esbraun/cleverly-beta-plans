# X54 (j) and (k) plan review, rev 1

**Verdict: amend then implement.** Part (j) is sound in diagnosis and fix, with gaps that are cheap
to close. Part (k) cannot answer roadmap (k) on the declared laws: the IID control of `ey0` cannot
pass at any count or R, so the per-family arm-mean floor is fixed at the default before any run.

Counts: 1 blocker, 4 major, 8 minor, 2 nit.

Reviewer: plan-review subagent, 2026-11-28, code at `415fca9`. Scratch kept for F1:
`/tmp/claude-0/x54-review/armiid.py` and `armiid.txt`.

## Verified plan claims

| claim (plan section) | verdict |
| --- | --- |
| `G_BOUNDS = (1e-9, 1 - 1e-9)` at `few_cluster_floor_tmle.py:150`, comment at 148 cites `clustered-unequal-cvtmle` (1.1) | true |
| `fit_point` (518-569) passes `G_BOUNDS` to estimated configurations with `GLM(family="binomial")` (1.1) | true (`"g_bounds": G_BOUNDS` at 536; DR-TMLE overrides with `DRTMLE_G_BOUNDS`) |
| `clustered_unequal_cvtmle.py` docstring calls the 1e-9 + fitted-regression pairing a study defect (1.1) | true (lines 24-28) |
| tail_repro: rep 4650 J10 SE 83.8 / 2.56 / 0.345; rep 1193 J6 1.66e7 / 1.83 / 0.256 (1.1) | true (rerun below) |
| committed d5 estimated J10 median SE/SD 1.03, max 438 (1.1) | true (1.029, 437.9) |
| committed mean SE ratios 472, 104, 11,393, 1.31, 1.22, 5.42, 1.16 at J4-J10 (1.1) | J5 and J6 wrong: 131.4 and 11,377 (N1) |
| bounds pilot table (1.1) | true (`diag/bounds-pilot-output.txt`) |
| `"auto"` binds 5.0% / 0.66% / 0.13% / none of true-propensity rows at J4 / J6 / J10 / J20 (1.1) | understated: 6.8% / 1.5% / 0.19% / 0.008% at the realized row count (m1) |
| "coverage does not move: the tail is conservative" (1.1) | true for coverage; the excess under `(0.01, 0.99)` is in the bulk, not the tail (M3) |
| `CLUSTER_INTERVAL_FLOORS` at `_inference_status.py:173-182`, comment 169-171 | true |
| `floor_table()` at 322-350 | starts at 318 (N2) |
| `JACKKNIFE_FAMILY_REFUSALS` at `cluster_jackknife.py:132-157` | true |
| `SHIPPED_JACKKNIFE`, `JACKKNIFE_DEPARTURES` at `few_cluster_floor.py:1591-1609`; owner and `REDECLARED_REDS` at 1610-1625 | true |
| `unmeasured_estimand_status` at `cluster.py:751` takes only status, labels, strata, weights | true |
| `measured_contrast` / `measured_design` at `estimator.py:5087-5140` | true (5087, 5111) |
| callers to update: `results.py:1566`, `sensitivity/marginal.py:544`, `assessment.py:6870` docstrings | incomplete: `results.py:1592` needs a code change (M4) |
| `resolve_g_bounds` at `bounds.py:123`, `5/(sqrt(n) log n)` | true |
| `"auto"` is the TMLE default | true (`tmle.py:1500`) |
| a known mechanism with `"auto"` raises the bound refusal (4, guard test) | only when a known value falls outside the bound: 17% of J10 draws (m6) |
| the arm-mean anchor counterpart is `clustered-few-cluster-tmle`, "it fits `ey0`, `ey1` and the ATE, `clustered_unequal_cvtmle.py:86`" (5.2) | false: line 86 is a different study at 200 clusters; `clustered-few-cluster-tmle`'s property cells read the ATE only (M1) |
| budget: 0.03 CPU-s per stacked fit, 36,000 fits in 263 s on 4 processes (5.1) | true (`pilot1.log`: 262.8 s); DR-TMLE about 0.75 s per fit (`pilot-timing.csv`), so about 8 CPU-h for S-k's DR-TMLE (5.2) holds |
| `tmle_jackknife_refit_withheld` kind exists (6) | false: `_capability_sweep_support.py` has only `ltmle_jackknife*` kinds (m7) |
| `docs/examples/cross-fitting.ipynb:1146` links the floor page (7) | true |
| truncation bias is charged to the estimator by the bias gate (2) | true in total, below the gate's resolution: paired shift 0.03 SD at J6 against a margin of 0.25 (m1) |

Commands behind the numbers:

```
$ PYTHONPATH=. .venv/bin/python rows/X54/diag/tail_repro.py
10 4650 (1e-09, 0.999999999) 0.3403 83.7786
10 4650 (0.01, 0.99) 0.2887 2.5577
10 4650 auto 0.3899 0.3449
6 1193 (1e-09, 0.999999999) -0.1303 16600763.35
6 1193 (0.01, 0.99) -0.2429 1.8264
6 1193 auto -0.3877 0.2564
```

```
# committed property-replicates.parquet, d5 estimated unequal_informative t_reference: mean SE / SD(estimate)
j4 472.577  j5 131.377  j6 11377.353  j7 1.311  j8 1.217  j9 5.416  j10 1.158 (median 1.029, max 437.9)
```

## Findings

### F1 (blocker): the IID control of `ey0` cannot pass on either law, so no point-family arm-mean floor can move

Evidence. In both laws the cluster latent `w3` enters the outcome logit as `0.6 * w3 +
effect_modifier * a * w3` (`clustered_unequal_laws.py:110-111`). `equal10` sets
`effect_modifier = 8` with no size terms (`clustered_few_cluster_properties.py:129-130`), so the
untreated arm carries almost no cluster dependence. I measured the paired IID-to-cluster mean SE
ratio (clause 1 needs its 99% upper end below 0.80) on 150 `pilot`-stream draws per cell, using
in-sample TMLE with `estimands=("ey0", "ey1", "ate")` (`/tmp/claude-0/x54-review/armiid.py 150`):

```
equal10 6 known   ey0 0.897 ey1 0.477 ate 0.761
equal10 6 est     ey0 0.903 ey1 0.484 ate 0.769
equal10 10 known  ey0 0.939 ey1 0.480 ate 0.733
equal10 10 est    ey0 0.947 ey1 0.486 ate 0.744
unequal_informative 6 known  ey0 0.796 ey1 0.651 ate 0.620
unequal_informative 6 est    ey0 0.802 ey1 0.655 ate 0.631
unequal_informative 10 known ey0 0.799 ey1 0.625 ate 0.605
unequal_informative 10 est   ey0 0.796 ey1 0.632 ate 0.609
```

On `equal10` the `ey0` point ratio is 0.90 to 0.95. On `unequal_informative` it is at the
threshold, so the upper end exceeds 0.80 at any R. `count_passes` needs the positive *and* the
control (`few_cluster_floor.py:620-640`, `declared_route` 1806-1809), and 5.2 sets one floor for
both arms. Every count therefore fails for every point family, and S-j's stacked arm means use the
same laws. At the anchor (10) a red control is not held under `control power`. The reading holds
only below the floor (`declared_route` 1834-1845), so an `ey0` anchor red becomes a defect suspect.
Under 5.2 the default floor would then "lose its support" for an interval that is not wrong: the
law gives the control nothing to detect. In-sample `LTMLE` reads the same draws, and its
`ey_regimen[never]` is `ey0`. The plan's "power ... is unknown" (5.2, Controls) defers this to a
pilot, but the law decides it already.

Remediation. Declare, before any pilot, an arm-mean law in which each arm carries a cluster effect
of the size the ATE cells have. For example, add a declared main-latent coefficient so that the
untreated arm's ICC matches the treated arm's on `equal10`, with exact truths from the same
`logistic_normal_mean` integral. Keep the current laws as reported cells. Compute clause-1 and
clause-2 power per arm and per law in the design test from the pilot, and reach 0.90 before the
declaration. Do the same for S-k2's `equal40`/`unequal40` law, which I did not measure. If no such
law is wanted, the only consistent alternative is per-arm floors (open question 3) with `ey0`
declared "not measurable on this law". That ships nothing for `ey0`. It must not withdraw the
default floor's support for it.

### F2 (major): the arm-mean anchor-hold route cites a counterpart that does not exist, and S-k has no declared consequence for an anchor red

Evidence. 5.2 holds an anchor red as `finite-sample (plug-in sizing)` only on agreement with "the
committed arm-mean cell of `clustered-few-cluster-tmle` ... (it fits `ey0`, `ey1` and the ATE,
`clustered_unequal_cvtmle.py:86`)". `clustered_unequal_cvtmle.py:86` is `ESTIMANDS` of
`clustered-unequal-cvtmle`, a 200-cluster study. `clustered-few-cluster-tmle`'s property cells
read the ATE only (`clustered_few_cluster_properties.py:113-118`, `TARGET`; fits at 219-240 pass
`estimands=("ate",)`). Its arm means exist only on its primary: in-sample `LTMLE`,
`unequal_informative`, J20 (`clustered_few_cluster_tmle.py:11-14, 84-88`). So no point-family
arm-mean anchor at 10 has a counterpart, and only the `ltmle_in_sample` `unequal_informative`
J20 anchor does. `declared_route` sends an uncompared red at or above the anchor to
`redeclaration` (1810-1823), the route 5.1 rules out for S-j. Table 5.4 gives no S-k row for an
anchor red. Arm means at 10 to 19 (point) and 20 or more (`LTMLE`) carry no label today, although
no study has measured them there. S-k's anchor is their first measurement.

Remediation. State in 5.2 that the point anchors and the `equal10` `LTMLE` anchor have no
counterpart, so a red there can never read as chance. Add a 5.4 row for "S-k anchor red, no defect
found" that names what ships. The consistent answer with 5.1 and plan A 5.8 is that the arm mean of
that family takes `few_cluster_estimand_plugin` up to the next passing count, through
`ESTIMAND_INTERVAL_FLOORS` set above the default. Alternatively, docs alone may state the
withdrawal, but then say why a measured failure ships no label. Also say how S-k/S-k2 call
`declared_route` (a variant with no `redeclaration` branch).

### F3 (major): the `ey_regimen[never]` hard cell is asserted, not computed, and the primary and property readings can disagree with no declared reading

Evidence. 5.2 says "the design expects a red there, and the floor ... may stay 20". G1 pass
probabilities at the S-a reading of 0.914 (`few_cluster_floor.g1_pass_probability`):

```
0.914 [(1000, 0.117), (4000, 0.666), (6000, 0.87)]
0.92  [(1000, 0.304), (4000, 0.965), (6000, 0.998)]
```

At R = 6,000 the property cell passes with probability 0.87. The 1,000-draw primary at the same
cell (5.2 Primary) fails with probability 0.88. The likely outcome is a passing property ladder
with a red primary at the same count. If the floor comes out at or below 10, that primary red sits
at or above its estimand's floor, which `primary_owners` reads as a defect suspect.
`few_cluster_floor.estimand_floor` (1664-1677) hard-codes the default for every estimate except
the measured contrast. The plan does not update it. If it is updated to read
`ESTIMAND_INTERVAL_FLOORS`, S-a's committed red primary row
`cleverly/floor_unequal_informative_j10/ey_regimen[never]` (`red_cells.py:632-636`, held as
"below the arm-mean floor of 20") loses its reading and the S-a post-run test raises.

Remediation. Compute the cell's G1 and G2 pass probabilities at the declared R from S-k's pilot,
and record the prediction (red or not) in the design test. Declare the reading for a primary red
at or above a property-set floor: the primary is the 1,000-draw cell, sized by the primaries rule,
not the floor. Either hold it under a named reading with its pass probability, or move the primary
to a cell that is expected to pass. Make `estimand_floor` read the new map, and declare in 5.5 how
S-a's committed primary row is held once the map moves (for example under the same
`superseded` mechanism as F-d, naming S-k).

### F4 (major): the fixed-bounds arm is ungated, though the stacked floor ships for every `g_bounds`

Evidence. The floor (`CLUSTER_INTERVAL_FLOORS["tmle_stacked"]`) is read by
`point_interval_floor` (`_support.py:1134-1164`) whatever `g_bounds` the user passes. 5.1 justifies
putting d5 in the rule because "the floor is a claim about every stacked fit". By the same
argument, a user who passes `(0.01, 0.99)` falls under the floor, but that arm is "reported, not
gated". The pilot also shows that the excess under `(0.01, 0.99)` is in the bulk, not a tail.
Medians of SE/SD for d5 estimated are 1.109, 1.124, 1.083, 1.082 at J6 to J9 under
`(0.01, 0.99)`, against 1.041, 1.068, 1.050, 1.064 under `"auto"`. Max SE/SD is 24.6, 18.3, 8.9,
10.6 (`diag/bounds-pilot-output.txt`). So Q1's "a conservative tail at J6 to J8" mis-states it.
`"auto"` changes the estimator's bulk variance, not just its tail. That is legitimate, because
`"auto"` ships (`tmle.py:1500`), but it should be stated as such. Under `(0.01, 0.99)` clause 2
would fail J6 to J9 (upper ends 1.53, 1.45, 1.26, 1.22), so the bound choice decides a floor of 10
against about 7. Coverage under `(0.01, 0.99)` is 0.955 to 0.968, so G1 would pass.

Remediation. Gate G1 and G2 on the fixed-bounds arm (`stacked_estimated_fixed_bounds`,
`stacked_d5_estimated_fixed_bounds`) at every count. Clause 2 does not apply there, because it
reads the instrument, not the interval. Declare that a G1 or G2 red there withdraws the lowered
floor for user-set bounds, or that the floor docs scope the claim to the default truncation.
Rewrite 9.1 to say the difference is bulk slack that `"auto"` reduces, with the medians above. Under
the never-game rule the justification is "measure the shipped default", not "remove a defect",
because below 10 clusters `(0.01, 0.99)` has no defect.

### F5 (major): the per-estimand floor touches code the plan lists as docstring-only, and the LTMLE path needs a per-level status

Evidence. `results.py:1588-1594` sets `default_floor = cluster_interval_floor(None, ...)`, and
1615-1633 stamps `cluster_floor=default_floor` on the bootstrap summary of any estimate that
carries `few_cluster_estimand_plugin`. With arm-mean floors, an arm mean labelled below an
arm-mean floor of 7 would report a floor of 10, so the code must read the per-estimand floor. In
point TMLE, `tmle.py:6821-6830` computes one `general` status for all non-ATE names. That needs the
family (computed today only inside `point_interval_floor`) and the name. In LTMLE,
`estimator.py:4931-4936` computes one `general` per fit, used for every level (5006-5008). The
measured contrast reads its levels at `inference` (5039-5052). The `_policy_estimates` branch
(4937-4947) takes `general`, and the plan's exclusions list curves but not the policy-weighted
variance. `few_cluster_floor.estimand_floor` (F3) is a fourth reader. The change is feasible:
each site has the family or `measured` in hand.

Remediation. List as code changes in 3.1: `results.py:1588-1633` (per-estimand
`cluster_floor`), `tmle.py:6821` (per-name status from family and name), `estimator.py:4931-5008`
(a per-level status for the always and never static levels when `measured` and not `curve`), and
`few_cluster_floor.estimand_floor`. State that the policy-weighted branch keeps the default. Add a
test that a bootstrap summary of a labelled arm mean names the arm-mean floor, with a mutation
reading the default.

### m1 (minor): the binding shares are understated, and the bias gate cannot resolve truncation bias

Evidence. I drew 3,000 draws per J at the realized row count of each draw
(`5/(sqrt(n) log n)` with n per draw):

```
4 rows-share 0.06759 draws with a bound true g 0.845
6 rows-share 0.01474 draws with a bound true g 0.54
10 rows-share 0.00191 draws with a bound true g 0.171
20 rows-share 8e-05 draws with a bound true g 0.016
```

The plan gives 5.0%, 0.66%, 0.13% and none. Paired on the pilot draws, the shift of `"auto"` from
`(0.01, 0.99)` is -0.030 SD (se 0.006) at J6 and -0.019 SD at J7 for d5, against G2's margin of
0.25. The total standardized bias is 0.15 to 0.21 SD at every bound (pilot1.csv against
`law_truth`). The gate sees total bias, not the truncation part.

Remediation. Correct 1.1 and 9.1. Add a reported column, the paired `"auto"` minus fixed-bounds
estimate in SD units per cell, so the truncation part is published. Note in the design test that
the stacked bias of about 0.2 SD sits near G2's margin at small J.

### m2 (minor): S-j needs a `declared_route` variant

`declared_route` routes an uncompared red at or above the anchor to `redeclaration`
(`few_cluster_floor.py:1810-1823`). 5.1 says S-j has no such route and withdraws support instead.
Name the code change (a flag or a new route string) in 3.2, with a constructed-summary test.

### m3 (minor): rule 4 is cited without rule 2

5.1 applies plan A 5.7 "rules 1, 4 and 5" but says "Admissible: option". Rule 4 needs rule 2's
winner. State that rule 2 is not re-run, so S-a's stacked winner (A) stands, and that rule 4 thus
reduces to "option".

### m4 (minor): the stacked jackknife under `"auto"` re-resolves the bound in every refit

`TMLE._jackknife` refits a copy of the estimator on `data.subset(keep)` (`tmle.py:3910-3923`). The
bound is resolved from the subset's row count (`resolve_g_bounds(self.g_bounds,
self._bounds_n(data))`), so each pseudo-value reads a different δ (at J10, n 100 to 90 moves δ from
0.109 to 0.117). S-a's (C) ran at a fixed bound. Say so in section 2. Then either freeze the full
fit's resolved bound in refits, a package change with its own test, or report (C) as measured with
re-resolved bounds.

### m5 (minor): the docs and registry list is incomplete

Not in section 7 or 3:

- `tests/studies/evidence/red_cells.py:626-636, 714-719` (owner keys)
- `docs/technical-reference/method-evidence/red-cells.md:144-145`
- `docs/technical-reference/method-evidence/few-cluster-floor-tmle.md:15, 1556`
- `tests/canonical/few_cluster_floor_tmle/README.md:25`
- `src/cleverly/_support_rows.py:7218-7225` (the S-a `EXEMPT_STUDIES` text names
  `X54-stacked-d5-redeclaration`)
- `docs/user-guide/data-design.md:65-70` and `docs/user-guide/longitudinal.md:371-383` (both state
  floors)
- the roadmap F28 measured-limit row (`roadmap.md:224`)
- the owner prose at `roadmap.md:501-523`

`docs/user-guide/inference.md` has no "Few clusters" heading. Its floor text is at 190-200. Add them.

### m6 (minor): the known-mechanism guard test is draw-dependent

`_refuse_moved_known_values` raises only when a known value lies outside the bound
(`tmle.py:3553-3573`). Under `"auto"` that holds on 17% of J10 draws and 1.6% of J20 draws (m1).
Pin a draw on which it binds, or construct one, and assert the refusal there.

### m7 (minor): section 6 names a sweep kind that does not exist

There is no `tmle_jackknife_refit_withheld`. `_capability_sweep_support.py:3275-3288` has only
`ltmle_jackknife*` kinds. If (C) is refused, name the test that covers the stacked refusal
(`tests/unit/test_cluster_jackknife.py`) rather than a kind.

### m8 (minor): the transfer of the other families' floors to the default truncation is unread

1.4 keeps the shipped in-sample (6) and fold-evaluated (8) floors, which were measured with
estimated mechanisms at 1e-9, not at the shipped `"auto"`. S-k refits those families with
`"auto"` and reports their ATE rows. Declare those rows as the transfer check. If one is red at or
above the shipped floor, that is a defect suspect for the shipped floor, read as 5.1 reads one.

### N1 (nit)

1.1's committed mean SE ratios at J5 and J6 are 131.4 and 11,377, not 104 and 11,393.

### N2 (nit)

`floor_table()` starts at `_inference_status.py:318`, not 322.

## Checks with no finding

- **Check 2, theory.** Estimands, identification and the cluster IC are those of the shipped
  estimators. The slack remark (an IC variance with g treated as known is conservative under an
  estimated g and a misspecified Q̄) is right. The arm-mean remainder is the arm's term of the ATE
  remainder.
- **Check a, diagnosis.** At J10 the red is the 1e-9 tail. The pilot reads 1e-9 equal to
  `(0.01, 0.99)` (SE ratio 1.104 [1.042, 1.175], max SE/SD 3.9), while the committed 6,000 draws
  read max 438 and upper end 1.390. Below 10 see F4.
- **Check b, d5 inside the floor rule.** Right: it is the harder case and the package reads a d5
  fit as `tmle_stacked`. The cost is that a d5 red at or above 10 has no counterpart, which 5.1
  handles (subject to m2).
- **Check d, S-a red handling.** Keeping the cell as a standing record and replacing
  `REDECLARED_REDS` with `SUPERSEDED_REDS` under `X54-cluster-floor` fits `red_owners`
  (1626-1661), which still raises on any other unowned red. The new reading must be written into
  the roadmap owner row and `red_cells.py` before S-j runs (m5), and F3 adds S-a's primary row.
- **Check 6, plots and assessment.** Covered, apart from m7.
- **Budgets.** Recomputed. They hold.

## Open questions

1. Recommend `"auto"` gated, as the plan does. Gate G1 and G2 on the fixed-bounds arm too (F4), and
   correct the characterization and numbers (F4, m1).
2. d5 inside the rule: yes.
3. One floor per family is defensible only once each arm has a powered control (F1). On the
   current laws it locks every family at the default, and per-arm floors would at least let `ey1`
   ship.
4. Do not rerun the other families, but read S-k's `"auto"` ATE rows as the transfer check (m8).
5. A `superseded (study defect)` reading under `X54-cluster-floor`: yes. Declare it before the S-j
   run, and extend it to S-a's primary row if F3's map change lands.
6. One PR: yes.

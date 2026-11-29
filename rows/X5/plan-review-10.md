# X5 plan review 10 (rev 8.2, narrow repeat of review 9)

**Verdict: amend then implement.** Rev 8.2 fixes review 9's two majors and five minors correctly
for the static family. The new IPSI calibration R rule of 5.4 is the one significant problem
(major 1). It refuses the declaration on a between-row spread that the run would read without a
defect suspect, including spreads on the conservative side, which 5.1 accepts. Its sizing also
leaves out the coverage leg, and the plan's own S evidence shows that leg binds at R = 4,000. The
fix stays inside the route Eric picked: size IPSI from its own figures, without a refusal the
static family does not have. A narrow repeat review of that rule follows (`guide/process.md`,
"Repeating a review"). The static part of 8 PR 1 step 5 does not depend on it and can proceed.

Plan read: `rows/X5/plan.md` rev 8.2 at plans commit `a8ae3d89` (branch
`claude/project-thread-6opwy9`, pushed but not on `main`; see minor 4), with
`git diff a44d1bcc a8ae3d89 -- rows/X5/plan.md`. I also read `plan-review-9.md` and its
remediation table, the new `scripts/plan/` files (`screen_exact82.py`/`.txt`,
`ipsi_r_size.py`/`.txt`, `route_predict_review9.txt`), `scripts/review9/` (`r8000_c`, `pool_state`,
`paired_read`, `review9_state.json`), and `guide/studies.md` ("Red cells", "Sizing"). Code read at
cleverly-tmle `3dbe7311b`: `mediation_static_pilot.py:680-719` (`ready`), `mediation_static.py:140-156`
and `:305-318`, and `tests/studies/evidence/property_verdicts.py:370-385` and `:440-470`. The
cleverly-tmle worktree has uncommitted edits to four study modules. I did not read them, and
nothing here depends on them.

Counts: blocker 0, major 1, minor 4, nit 5.

## Scratch scripts

The scripts are in `rows/X5/scripts/review10/`. Run them with
`/home/user/cleverly-tmle/.venv/bin/python`. They are closed-form or Monte Carlo on the plan's
normal model and use no engine fits. Under 0.01 CPU-h was used in all.

- `ipsi_rule_check.py` (`ipsi_rule_check.txt`) gives the IPSI R rule's operating characteristic:
  P(refuse), the R it picks, and the run's reading at that R, for fixed true row ratios.
- `static_proxy.py` (`static_proxy.txt`) applies the IPSI rule to the static gated readings of
  `review9_state.json`, which are the nearest proxy, since no IPSI pilot exists. It does this for
  the 27-row family and for two-law 22-row families, with the readings taken as the truth and also
  halfway to 1.
- `coverage_leg.py` (`coverage_leg.txt`) gives the coverage leg's pass by R for rows covering
  0.936, which is S iie's documented reading.
- `boundaries.py` (`boundaries.txt`) independently checks the exact boundaries and computes the
  conservative reading's designed chances at R = 4,000 to 12,000.

## Review 9 findings: remediation checked

| finding | verdict | check |
| --- | --- | --- |
| Major 1 (spline-arm evidence) | fixed | All three deleted phrases are gone. Header result 5 and 5.1 "What is known of the spline arm" state the claim in three parts: theory, measured and not established. The figures match `paired_read.txt` and `route_predict_review9.txt`: −0.022 (0.018), 1.024/1.020, 1.009/1.004, 1.017/1.022 and SD/eff 0.91/0.97; routes C and B at R = 4,000 give 0.796–0.823 and 0.249–0.343; B8 gives 0.908–0.919. Each family's arm is named in 5.3. The rate rows do come from the `root_n_and_efficiency` ladder (`property_verdicts.py:453-466`), so gating the rate family on correct h/r follows from the code. The type-I and power reason holds against their gates. See minor 1 on precision. |
| Major 2 (S under-coverage) | fixed | The 0.936/0.940/0.937/0.940 figures on 3,500 draws, the pooled SE ratios 0.974/0.990, and the tail figures (7.9 SD, 0.886/0.987, 0.930 → 0.944) all match `pool_state.txt` and `tail_check.txt`. The "withdrawn" sentence is gone. The prediction is rebuilt on `review9_state.json`. The run's pass of a row at 0.974/0.936 at R = 8,000 checks: SE leg 0.996, coverage leg 0.998 (`coverage_leg.txt`). Stage-1 volatility is declared. |
| Minor 3 (oracle-feature wording) | fixed | The wording, the CDE anchors and the claim "consistent at a parametric rate" are in 5.1, 5.3 and 7. |
| Minor 4 (screen OC, DIAGNOSED) | fixed | The OC table matches `screen_exact82.txt`. The 0.909 boundary checks: 0.952 − 3.56·√(0.572/4000) = 0.9094. `ready()` now requires a `DIAGNOSED` entry for each confirmed calibration departure. The anchors `mediation_static_pilot.py:693-719` and `mediation_static.py:312` are right: today a calibration key is always stale, and a confirmed departure refuses outright. The rejection of optional stage-2 routing is argued and sound. |
| Minor 5 (IPSI R copied) | the R is no longer copied, but the new rule is wrong | `ipsi_r_size.txt` reproduces the plan's figures. The rule that replaces the copied R is major 1 below. |
| Minor 6 (stale text) | fixed | R_max has one rule. On the plan's pilots it gives 5,600 and 4,000, as before; see nit 3 on its reason. The 1.21 coverage of ĉ checks (`r8000_c.txt`). The arm of the screen's truth cell and of the engine pilot is named. Step 5 lists `mediation_static_properties.py`, `property_verdicts.py` and `red_cells.py`, all of which exist at 3dbe7311b. The IPSI engine pilot is 47,000 × 2.5 s = 32.6 h. |
| Minor 7 (exact boundaries) | fixed | Independent check (`boundaries.txt`): the first k/R with a Clopper-Pearson lower end ≥ 0.92 at R = 8,000 is 0.9279, and P(suspect) = 0.5 falls at 0.9278. 1.07 + 2.5758·√(0.572/8000) = 1.0918. |
| Nits 1–4 | fixed | Nit 1's width figure is slightly off (nit 1 below). The superseded-route text is gone. The review-8 nit 3 row is corrected. The nit 4 wording is in. |
| Open question (Eric's pick) | closed | Question 14 records the decision. TRACKER and `progress.md` say the same. |

Costs: the central IPSI figure is 8,000 + 8,000 + 154,800 + 8,000 + 4,000 + 20,500 + 2,000 + 2,000 +
8,000 = 215,300 equivalents = 149.5 h. At R_max, 27 × 1,200 more gives 247,700 equivalents = 172 h.
The worst case adds 16,000, 108,000 and 24,000, for 395,700 equivalents = 274.8 h, inside the
280 h budget.

## Findings

### 1. major: the IPSI calibration R rule refuses families the route accepts, and it sizes without the coverage leg

Locators: 5.4 `interval_calibration` (plan.md:1565-1584), in particular "A family that needs more
than 12,000 refuses the declaration"; 5.4 Cost (1746-1757); 8 PR 2 step 4.

The rule models the 22 rows' true SE ratios as N(1, τ²). It sets τ̂² = mean(r̂ᵢ − 1)² − mean sᵢ²,
which measures every departure from 1 as symmetric spread, whatever its sign or pattern. It
refuses when the need exceeds 12,000. The admitted τ̂ is at most 0.0156 at c = 0.572, 0.0144 at
0.73 and 0.0121 at 1.0 (`ipsi_rule_check.txt`).

- **It refuses families with no defect suspect, against 5.1's route.** The SE-leg chance that the
  run reads no row a defect suspect is shown at a fixed R = 8,000:

  | true rows (c = 0.572) | P(rule refuses) | no suspect at R = 8,000 |
  | --- | --- | --- |
  | all at 0.985 | 0.39 | 0.999 |
  | all at 0.98 | 0.93 | 0.991 |
  | all at 1.02 (conservative side) | 0.93 | 1.000 |
  | all at 1.03 | 1.00 | 1.000 |
  | 4 rows at 1.04 | 0.67 | 1.000 |
  | 6 rows at 1.05 (S0/Sv-like) | 1.00 | 1.000 |
  | 1 row at 1.075 (reads conservative) | 0.52 | 0.976 |

  At c = 0.73 or 1.0 every refusal rate is higher. For example, all rows at 0.985 refuse with 0.54
  and 0.72.
  - 5.1 accepts conservative-side departures: the conservative reading applies "to every gated
    row alike". The static route refuses only a row confirmed in the run's defect-suspect region,
    and 5.4 says the IPSI screen does the same. The R rule adds a refusal path for departures that
    both rules accept.
  - Its exit, "diagnosed …, and a diagnosis that finds no defect goes back to the coordinator", is
    the unplanned stop that the route was chosen to remove.
- **Plausible IPSI families land on it.** No IPSI pilot exists, so the static gated readings
  (`review9_state.json`, `static_proxy.txt`) are the nearest evidence.
  - Two-law, 22-row families built from them and taken as the truth refuse with 0.06 (S + S0, the
    IPSI laws), 0.31 to 0.38 (with Sv) and 0.81 to 0.96 (with S-cont).
  - Halfway to 1, they refuse with 0.00 to 0.03.
  - The plan states no designed refusal chance for the rule. `guide/studies.md` asks the
    declaration for the designed chance of each reading. The plan's own route analysis already
    showed this class of rule refusing: route P, a data-driven R capped at 12,000, is ready only
    0.21 to 0.26 on the central static state (`route_predict_review9.txt`). That is why 5.1 fixed
    the static R.
- **The rule sizes on the SE leg only.** `ipsi_r_size.py` and the rule's text compute the 22-row
  pass from `row_pass` (the SE band) alone. Every coverage failure below the floor is a defect
  suspect (5.1, nit 1 of review 9). S iie and iie_rr cover about 0.936 at n = 2000 (5.1). IPSI law S
  shares S's density ratio, so its rows may well cover alike. A row at 0.936 passes the coverage
  leg with 0.906 at R = 4,000 and 0.998 at 8,000 (`coverage_leg.txt`). With 2, 4 or 6 such rows,
  the 22-row coverage-leg pass is 0.82, 0.67 or 0.55 at R = 4,000, the R the rule picks at τ̂ = 0,
  where it claims at least 0.95.
- **Cost.** The central case assumes τ̂ = 0, so R = 4,000. On the static proxy the rule picks 7,200
  for the 27 gated rows and 6,000 for S + S0, which adds about 4 CPU-h. The worst case is unchanged.

Fix, within the chosen route:
- Size IPSI from its own figures, as the static family is sized, with no refusal from the R rule.
  For example, R = 8,000 prospectively. `ipsi_r_size.txt` gives 22 rows 1.000 at τ = 0.005, 0.995
  at 0.01 and 0.894 at 0.015 (c = 0.572). Raise R only when a row's ĉᵢ needs it (22 rows cover
  ĉ ≤ 1.24 at 8,000, `r8000_c.txt`), as max(8,000, the need at the rows' c). The coverage leg
  passes at least 0.99 there with six rows at 0.936.
- If a data-driven rule is kept:
  - include the coverage leg at each row's reading;
  - do not count conservative-side departures, which the run reads and 5.1 accepts, as spread to
    be sized away;
  - replace the refusal above 12,000 with running at the ceiling and letting the run read the
    rows;
  - state the rule's designed distribution of R and its refusal chance at the static proxy states
    in the design test.
- Recost the central case at the R the fix gives.

### 2. minor: the arm-difference figures are published as point bounds without their Monte Carlo error

Locators: header result 5 (plan.md:75-81); 5.1 "What is known of the spline arm" (1045-1059); the
evidence-page bullet (1079-1085); 7, the static evidence page.

- "Within 0.005 at n = 8000" rests on paired differences of −0.004 to −0.005 with paired SD 0.009
  to 0.011 (`paired_read.txt`, 600 draws), so its 99% interval runs to about ±0.03.
- "Within 0.03 at n = 2000" rests on −0.022 (SD 0.018) and −0.025, which are consistent with
  differences up to about 0.07.
- The plan does not use these figures in any gate. The evidence page publishes them as bounds.

Fix: publish each as a measured difference with its SD, for example "−0.022 (paired SD 0.018) at
n = 2000 and −0.004 (0.011) at n = 8000, so no difference is resolved". Or say "no difference
resolved at this precision".

### 3. minor: IPSI's reading rules are stated only at R = 8,000

Locators: 5.1 "At the run a row reads" (982-990) and the conservative-reading bullet (1086-1097);
5.4 `interval_calibration`.

Under rev 8.2 the IPSI R ranges from 4,000 to 12,000. Several things are stated at 8,000 only.

- **The conservative reading.** `guide/studies.md` (Red cells) asks for the reading's designed
  chances and for how often a true ratio of 1.10 reads conservative, both at the study's R. These
  move a lot with R (`boundaries.txt`, c = 0.572):

  | R | calibrated at 1.03 | conservative at 1.05 | conservative at 1.10 |
  | --- | --- | --- | --- |
  | 4,000 | 0.78 | 0.82 | 0.53 |
  | 8,000 | 0.984 | 0.58 | 0.17 |
  | 12,000 | 0.999 | 0.37 | 0.04 |

- **The argument for "no anti-conservative finite-sample red".** It holds at every R ≥ 4,000. At
  R = 4,000 the SE interval's half-width is 0.031, twice that is 0.062 < 0.07, and the coverage
  interval just below the floor is [0.920, 0.941]. The plan states it only "At R = 8,000".
- **The region values.** At R = 4,000 they are 0.961, 1.101 and 0.9310.

Fix: state the reading's designed chances, and the argument, at IPSI's R as major 1's fix sets it.
Or have the design test compute and record them at the R chosen.

### 4. minor: process state in the remediation table is stale, and rev 8.2 is not on main

Locators: `plan-review-9.md`, remediation, nit 2 row.

- The row says rev 8.2 "is not pushed" and that rev 8.1's landing is "still owed".
  - `origin/claude/project-thread-6opwy9` holds `a8ae3d89`.
  - Rev 8.1 (`a44d1bcc`, PR #1072) is on `origin/main`.
- Rev 8.2 itself is not on `main`. `guide/process.md` ("One revision, one commit on main") asks
  for that before its review. This review therefore pins a branch commit.

Fix: correct the row, and land rev 8.2 (with this review) through a plans PR. The commit for the
amendment of major 1 should then land on `main` before its repeat review.

### Nits

1. **5.1 "At the run a row reads" (987).** "About 0.013 wide": the 99% Clopper-Pearson interval
   just below the floor at R = 8,000 is [0.9200, 0.9350], so it is 0.015 wide. The conclusion
   stands.
2. **5.1 opening (935-938).**
   - "Neither family runs at that R" contradicts 5.4, whose rule gives IPSI R = 4,000 at τ̂ = 0, and
     whose central cost uses it. Major 1's fix may settle this.
   - "A pilot ĉᵢ above 1.21 raises R to the smallest multiple of 400 at which the family passes":
     with mixed c that can be below 8,000. Write R = max(8,000, the need at the rows' c).
3. **R_max floor (1164-1167).** The reason for the 4,000 floor is weak: a ceiling below R_p
   breaks nothing in the fixed path. The value is unchanged and harmless. Say plainly that 4,000
   is a declared floor equal to R_p, or drop the reason.
4. **Operating-characteristic paragraph (5.1).** "0.57 to 0.84 halfway to nominal" mixes the two
   arms. The gated arm reads 0.75 to 0.84 (`screen_exact82.txt`). Quote the gated arm.
5. **Rate and efficiency at n = 500.** The gated arm with correct h/r has no reading at n = 500
   (paired draws exist only at 2000 and 8000). Its heavy tail may be worse there. The engine pilot
   reads it, and `mediation_static.py:155` already reads a lone red n = 500 rung as a
   finite-sample limit. Say that the engine pilot gives the prediction for that rung.

## Not re-reviewed

Unchanged work outside the areas listed in review 9's remediation table, and Eric's route choice
itself.

## Remediation (rev 8.3)

The static family is unchanged. New script: `scripts/plan/ipsi_r83.py` (`ipsi_r83.txt`), which
gives the row c that each IPSI calibration R covers and the worst-case cost at that R.

| finding | decision | section changed | reason |
| --- | --- | --- | --- |
| Major 1 | adopted (the first fix) | 5.4 `interval_calibration`, Cost; 5.1 opening | IPSI R = max(8,000, the need at the rows' c). The need is the smallest multiple of 400 with a 22-row pass of at least 0.95 at each row's max(0.572, ĉᵢ) from IPSI's own screen. The R rule never refuses. The τ̂ rule, its 12,000 ceiling and the refusal are deleted. Basis in IPSI's own figures: the SE leg passes 1.000, 0.995 and 0.894 at τ = 0.005, 0.01 and 0.015; 8,000 covers c ≤ 1.24; the coverage leg passes ≥ 0.99 with six rows at 0.936. Cost: central 223,300 equivalents (155 h), worst 387,700 (269 h) at R = 8,000. The 280 h budget covers R up to 15,600, which is c ≤ 2.42 (`ipsi_r83.txt`). A larger need still runs at the need, and its cost is restated at declaration. |
| Minor 2 | adopted | header result 5; 5.1 "What is known of the spline arm", evidence-page bullet; 5.3 learner paragraph; 7 | Each figure is now the paired difference (correct − spline) with its paired SD: −0.022 (0.018) and −0.029 (0.014) at n = 2000; −0.004 (0.011), −0.004 (0.009) and −0.005 (0.011) at n = 8000. The text says that no difference is resolved at this precision (up to about 0.07 and 0.03). The type-I and power reason now uses the same figure. |
| Minor 3 | adopted | 5.1 "At the run a row reads"; 5.4 `interval_calibration` | The no-anti-conservative-red argument is stated for every R ≥ 4,000, with the 4,000 and 8,000 intervals. IPSI's reading rules apply at its R: at 8,000 they are 5.1's figures. At a larger R the design test computes and records the regions and chances, with 12,000 given as an example (`boundaries.txt`). |
| Minor 4 | adopted | `plan-review-9.md` remediation, nit 2 row | The row now records rev 8.1 on `main` as `a44d1bcc` (PR #1072) and rev 8.2 as merge `85747b62` (PR #1076). Rev 8.3 is committed on `claude/project-thread-6opwy9` and is not pushed. It has to land on `main` through a plans PR before its repeat review. |
| Nit 1 | adopted | 5.1 "At the run a row reads" | Exact interval [0.9200, 0.9350], 15 thousandths wide. |
| Nit 2 | adopted | 5.1 opening | Static R written as max(8,000, the need at the rows' c), the same as before. "Neither family runs at that R" is now true for IPSI too. |
| Nit 3 | adopted | 5.1 R_max paragraph | The 4,000 floor is now stated plainly as a declared floor equal to R_p, with the weak reason dropped. The value is unchanged. |
| Nit 4 | adopted | 5.1 operating-characteristic paragraph | The text now quotes the gated arm, 0.75 to 0.84. |
| Nit 5 | adopted | 5.3 `root_n_rate` | The engine pilot's n = 500 reading gives that rung's prediction, and a lone red n = 500 rung reads as a finite-sample limit (`mediation_static.py:155`). |

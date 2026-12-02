# X130 plan review 6 (rev 6)

**Verdict: amend then implement.** Plan read at plans main `dc6069f7` (`rows/X130/plan.md`
rev 6), against rev 5 at `f09c60a2`; code at cleverly-tmle `69f2ff1e`. Reviewer: Opus repeat plan
review, 2026-11-30. Narrow scope: review 5's findings, its remediation table, and what the rev 6
diff touched. That includes the new TMLE-only scope (`guide/decisions.md`, the first 2026-11-30
line, applying the 2026-11-14 line), read across scope, refusals, the capability table, the
per-method sections, tests, study and docs.

Counts: **0 blockers, 1 major, 3 minors, 5 nits.**

Rev 6's numbers mostly recompute. The cell 3 pass counts are 161 and 19 (Clopper-Pearson,
two-sided). With 200 disjoint tuning sets, a P-slow target of 174 gives a red cell 2.0% of the time
in review 5's sequential model. A P-ok target of 10 gives 4.2% in that model, and 4.3% when `tau`
is chosen continuously on the tuning refits. The budget is 916,000 fits and about 284 CPU-h. All
nine review 5 findings are addressed. One stated rate is wrong: the SE-ratio-only rate cannot be
0.963, below the 0.967 of SE ratio plus coverage (m3). The TMLE-only change is applied to the two
tool columns of the capability table, but not to the third, and not to every non-TMLE method:

- The subset ladder, the row's tool 2, stays "supported where `subset` is today" on
  `AdaptiveIPTW`, the SNMM and the sequential baselines. That extends a new validation tool to
  non-TMLE fits, against the decision, and no cell of the study validates it there (M1).

`RefusalReason.API_REDIRECTION` exists (`src/cleverly/_refusal.py:44-53`): "The feature exists
through another argument or object. The message points to a working call. This code does not mark
a missing capability." A redirect to a TMLE refit fits that, and it matches the existing redirects
of the 2026-11-14 line, such as `baseline_cross_fit_refusal` and the g-formula records in
`longitudinal/estimator.py:630-712`, and `AdaptiveIPTW`'s `OPERATION_REFUSALS`
(`estimators/iptw.py:266`). How the record reaches the capability row is not yet stated (m1).

Scratch scripts are in `/tmp/claude-0/x130-review6/`.

## Verified rev 6 claims

| claim (plan section) | verdict |
| --- | --- |
| cell 3 rules: at least 161 of 200 (P-slow), at most 19 (P-ok), two-sided 95% Clopper-Pearson against 0.74 and 0.15 | correct (`tune6.py`: lower bound 0.7378 at 160, 0.7432 at 161; upper bound 0.1444 at 19, 0.1502 at 20) |
| tuning targets 174/200 (P-slow) and 10/200 (P-ok) put the cell's red rate at about 2% and 4% | correct in review 5's model (`tune6.py`): P-slow at steps of 0.03 from 0.62, 0.020; P-ok at steps of 0.01, 0.042. `tau` is a threshold read on the same refits, so its tuning is continuous. With the smallest `tau` that flags at most 10, the true rate is `Beta(11, 190)` (mean 0.055) and the cell is red 0.043 of the time (`tau_cont.py`). P-slow's figure depends on the step (N2) |
| tuning sets disjoint from the cell's 200 | stated (5, P-slow bullet; cell 3). P-ok's 20,000 and P-slow's 2000 direct-simulation data sets at L1, `n = 1000`, hold 400 disjoint sets each |
| 0.967 printed for SE ratio plus coverage | correct (`rates.py`: 0.967-0.968 at `V_T` = 0, the stop and `0.01 s^2`) |
| 0.963 printed for the SE ratio alone (2.1 "Readings"; test 4) | wrong. Dropping a reading cannot lower the pass rate. The rate is 0.968 (`rates.py`, MC SE 0.001) (m3) |
| budget: cell 3 `(200 + 200 + 50) x 80 + 2 x 200 x 80` = 68,000 fits, about 10 CPU-h; total about 916,000 fits and 284 CPU-h | correct: 36,000 + 32,000 = 68,000; 887,200 + 28,800 = 916,000; at review 5's 4.4 CPU-h per 32,000 cell 3 fits, 280.3 + 4.0 = 284.3 |
| a P-slow retune costs about 8,000 fits and 3 CPU-h | understated: the plan reruns the direct simulation (8,000 fits, about 2.8 CPU-h) and the tuning set (16,000 fits, about 2.2), so 24,000 fits and about 5 CPU-h (N1) |
| L1's four cells need 1.12 to 1.28 `h_Scott` at `n = 1000`, about 1.0 at 4000 | correct for the Gaussian cells of review 5's `sib5.py` (log-normal needs less: 0.79-0.95, 0.59-0.72), so it is an upper range |
| the cap almost never binds (share at `2 h_Scott` at most 0.056 up to 30 covariates, four cells) | correct (review 5's `sib_cap.py`; `cap_eps.py` gives 0.004 to 0.055 on test 8's laws at `n = 1000`) |
| test 8: a test-only `epsilon = 0.01` reaches the cap | true for every four-cell law (0.020-0.055), seed-dependent for one cell (0.004-0.029) (N3) |
| predictive rule within three counts; `O = 80` power 0.84 or more inside the admitted region, 0.80 at its edge | correct (review 5, `pred.py`, `pok_adm.py`) |
| `RefusalReason.API_REDIRECTION` exists and fits the redirect | correct (`_refusal.py:44-53`); a `Refusal` needs a non-empty `alternative` for it (`:96-100`), so the plan's one-string text splits into condition and alternative (N5) |
| TMLE-only scope: Part A list, refusals, table, 2.3 per-method, study, docs | Part A list (`:78-79`), the refusal bullet (`:126-131`) and the table's two tool columns (`:882`, `:884`) are updated. 2.3 drops `AdaptiveIPTW`'s IPW drift. No test, study pipeline or docs bullet names a non-TMLE method. Remaining gaps: the ladder column (M1), and refusal timing, the g-formula, EP and the row record (m1) |
| rev 6 on plans main | correct (`dc6069f7`, commit `8b1d2825`) |

## Findings

### M1 (major). The subset ladder, a new validation tool, still runs on non-TMLE fits

Location: section 1, "What is refused" first bullet ("The existing `subset` test keeps running
where it runs today"); section 6 table, column "subset ladder", rows `AdaptiveIPTW`, `structural`
and `longitudinal`; section 1, Part A item 3.

The ladder (`subset_fraction` as a tuple, with one reading and interval per rung, section 2.2) is
new X130 work. Section 1 lists it as tool 2 ("Resampling the data itself (tools 2 and 3)"). The
decision says the X130 tools "cover TMLE estimators only" and "On a non-TMLE fit (`AdaptiveIPTW`,
the SNMM, sequential g-computation, IPW) they refuse with `API_REDIRECTION`". The 2026-11-14 line
says no new work extends a non-TMLE estimator. The table still gives the ladder as "supported where
`subset` is today" on `AdaptiveIPTW` and `structural`, and on the whole `longitudinal` family,
whose `_FAMILY_METHODS` include `gcomp`, `ipw` and `parametric_gformula` (`assessment.py:353`).
Built as written, Part A ships the ladder on exactly the fits the decision refuses.

Nothing in the plan validates it there either. Cell 2's pipelines are P-ok and P-ins, both TMLE.
The ladder compares the subsample scatter with the reported SE. A sequential g-computation or
g-formula fit with an adaptive learner withholds its interval (`ParametricGFormula` docstring,
`longitudinal/estimator.py:11822-11826`, the `"adaptive_baseline_plugin"` status). On that fit the
ladder has no SE to read.

Fix:
- Keep the scalar `subset` test unchanged where it runs today. Refuse a tuple `subset_fraction` on a
  non-TMLE fit with the same `API_REDIRECTION` record as the other tools.
- Make the table's ladder column read "scalar `subset` unchanged; ladder refused `API_REDIRECTION`"
  on the non-TMLE rows. Say the same in the refusal bullet.
- Add the case to test 17, and to the `refutation.md` per-family table and `scope-and-refusals.md`
  in section 7.

### m1 (minor). The redirect's timing, its reach and its capability row are not pinned

Location: section 1, "What is refused" first and fourth bullets (`:126-131`, `:139-141`); Part C
(`:110-113`) and Part D (`:115-122`); section 6 table.

- **Structural.** The bullet says "the SNMM of the `structural` family in Part D", but rev 6
  removed `structural` from Part D. The table row names no part. Since test 18 adds `learners` to
  every family's capability rows in Part A, the record ships in Part A. Say so.
- **Sequential baselines before Part C.** Both the redirect bullet ("... `longitudinal` family in
  Part C") and the fourth bullet ("On a longitudinal fit before Part C: `IMPLEMENTATION_GAP` ...
  the learner tools for <family> are Part C of X130") apply to a `SequentialGComputation` or
  `SequentialIPW` fit in Parts A and B. The second tells that user the tools are coming, which the
  decision rules out. The table's `longitudinal` row, a single `IMPLEMENTATION_GAP` row, says the
  same. Give these methods `API_REDIRECTION` from Part A, gated on `fitted_method`, and split the
  table row (`LTMLE`, `SDR`, `IPSI`: gap until Part C; `gcomp`, `ipw`, `parametric_gformula`:
  redirect). Part C's paragraph should also say that `learners()` runs on `LTMLE`, `SDR` and
  `IPSI` only.
- **Parametric g-formula.** "The parametric g-formula takes only fixed nuisances" states no
  refusal. It is a `longitudinal` method, and it accepts arbitrary `covariate_learner`,
  `outcome_learner` and `hazard_learner` templates (`estimator.py:11848-11855`), so the tools will
  meet such fits. Name its refusal. A redirect to `LTMLE` or `SDR`, as its other records do, fits
  the 2026-11-14 line.
- **EP learner.** `effect_modification` admits `"ep"` (`assessment.py:358`), the EP learner. It is
  in neither of the decision's lists. Part D's paragraph should name it as a question for that
  part's plan revision.
- **The row record.** For a method a row does not declare, `_method_gated` (`assessment.py:2468`)
  substitutes `INVALID_DECLARATION`, "the fitted method 'adaptive_iptw' does not support this
  operation". The row would then disagree with the `API_REDIRECTION` the call raises. That breaks
  the rule that "a capability row stores the same record before any call" (`_refusal.py:6-7`).
  The precedent is `AdaptiveIPTW`'s `OPERATION_REFUSALS` (`estimators/iptw.py:266`), which
  `assessment.py:1416-1430` copies into the `truncation_curve` row. Add `learners` there, and give
  the same treatment to the structural and baseline rows. Section 3's file table should name both
  places.

### m2 (minor). The realism sentence misstates what smoothing does and when it matters

Location: section 2.1, "Bandwidth" ("at `h` near or above `h_Scott` the smoothing visibly widens
the covariate law, which the two-sample test on `W` reads, and the docs say so").

The construction keeps each cell's mean and sets the within-cell covariance to
`(S_c + h^2 Sigma)/(1 + h^2)`, equal to `S_c` when cell covariances are equal (2.1, "Covariates").
Test 8 checks that. So the law is not widened. What changes is shape. A share `h^2/(1 + h^2)` of
the within-cell variance becomes Gaussian jitter, which blurs marginal shapes and thresholds.
Review 5 m2 named that cost, at `h` near 1. The threshold "near or above `h_Scott`" is also off.
L1's own rule picks 1.0 to 1.28 `h_Scott` (about 0.5 at `d_c = 4`, `n = 1000`, a jitter share of
0.2), so the docs would tell every L1-like user that their law is visibly distorted. Fix: state
the cost as the jitter share `h^2/(1 + h^2)`, print it beside `h`, and have the docs say that a
large share (for example above 0.3, about `h = 0.65`) blurs shapes and thresholds and calls for a
closer reading of the two-sample test on `W`.

### m3 (minor). The SE-ratio-only rate 0.963 is impossible

Location: section 2.1, "Readings" (`:348`); test 4 (`:661-662`).

The rate with the SE ratio alone cannot fall below the rate with SE ratio and coverage, 0.967,
because a draw that passes both passes one. In review 4's ideal model it is 0.968 at every `V_T`
(`rates.py`, Monte Carlo SE 0.001). It does not depend on `V_T`, because the ratio does not read
the truth. Test 4 pins the printed rate, so a test written to 0.963 fails against a correct
implementation. Fix: 0.968, or "computed the same way, about 0.97".

### N1 (nit). The per-retune cost omits the tuning set

Location: budget, total row ("about 8,000 fits and 3 CPU-h each"); section 5, P-slow bullet.

The plan says each retune "reruns its direct simulation and its tuning set": 8,000 + 16,000 =
24,000 fits, about 5 CPU-h. Sequential tuning steps can run on a fresh tuning set alone (200 data
sets and their share refits, about 16,200 fits), with the full direct simulation run once at the
chosen setting. Say which, and count it.

### N2 (nit). P-slow's 2% red rate holds for one tuning step

Location: section 5, P-slow bullet ("about 2% (P-slow) and 4% (P-ok)").

In review 5's model, stopping at the first setting with at least 174 of 200 flagged gives 0.020 at
steps of 0.03 in flag rate and 0.052 at steps of 0.01 (`tune6.py`). A finer search stops closer to
a lucky pass. Fix: say "2% to 5%, depending on the step", or confirm the stopping setting on a
second tuning set.

### N3 (nit). Test 8's cap case should name its law

Location: section 4, test 8 ("A test-only `epsilon = 0.01` reaches the cap").

At `n = 1000`, the share at `2 h_Scott` is 0.020 to 0.055 on test 8's four-cell laws. On one-cell
laws it is 0.004 to 0.029, and it depends on the seed (`cap_eps.py`). Fix: name a four-cell law,
for example Gaussian `d_c = 8`.

### N4 (nit). Section 8 still says the X129 and X130 docs edits are in different sections

Location: section 8, "Dependencies"; section 7, first paragraph and `methods-learners.md` bullet.

X129's plan (`guide/x129-plan.md:330-332`) creates the same `methods-learners.md` section, "Choosing
and checking learners", in which rev 6 states the three principles. Review 5 m3 asked for an agreed
owner, and rev 6 resolved that only for `nuisance-learners.md`. Fix: state which row creates the
section and which adds to it, and correct section 8.

### N5 (nit). The redirect text should be written as a `Refusal`

Location: section 1, first refusal bullet.

An `API_REDIRECTION` `Refusal` needs an `alternative` (`_refusal.py:96-100`). Split the quoted string
into a condition ("the learner tools cover TMLE estimators only.") and a method-specific
alternative: `TMLE` for `AdaptiveIPTW`; `LTMLE` or `SDR` for `StructuralNestedMean`, whose static
levels and contrasts they fit; `LTMLE`, `SDR` or `IPSI` for the sequential baselines. That
matches the existing records ("Fit the regimen with LTMLE or SDR.", `structural.py:161`).

## Review 5 findings: status

| finding | status in rev 6 |
| --- | --- |
| M1 cell 3 margin | resolved: 200 disjoint tuning sets per pipeline, targets 174 and 10 (red 0.020 and 0.042-0.043, verified), budget counts the sets. The retune cost is understated (N1), and P-slow's rate depends on the tuning step (N2) |
| m1 predictive power figures | resolved (three counts; predictive `O = 80` figures) |
| m2 cap and docs | resolved for the cap, the L1 range and test 8 (N3 on the law). The new realism sentence is wrong (m2) |
| m3 framing rule | resolved for scope: the principles are stated once and linked elsewhere. The section ownership with X129 is open (N4) |
| m4 P-slow status from the tool | resolved: the status is the direct-simulation bias drop, the mean drift comes from study code, and the scaled-drift mutation is in test 14 |
| N1 20,000 for P-ok | resolved |
| N2 counts, Clopper-Pearson | resolved |
| N3 test 4 cases | resolved in structure. The SE-ratio-only rate is wrong (m3) |
| N4 fail-probability margin | resolved |

## Commands

```
git -C /home/user/cleverly-beta-plans diff f09c60a2 dc6069f7 -- rows/X130/plan.md

cd /home/user/cleverly-tmle
.venv/bin/python -I /tmp/claude-0/x130-review6/tune6.py      # cell 3 counts; sequential tuning at 174 and 10 of 200, two step sizes; budget arithmetic (M1 of review 5, N1, N2)
.venv/bin/python -I /tmp/claude-0/x130-review6/tau_cont.py   # P-ok red rate with tau chosen continuously on the tuning refits
.venv/bin/python -I /tmp/claude-0/x130-review6/rates.py      # ideal rates: SE ratio alone, SE ratio plus coverage (m3)
.venv/bin/python -I /tmp/claude-0/x130-review6/cap_eps.py    # share at 2 h_Scott on test 8's laws, n = 1000 (N3)
```

Every script ran in under 15 seconds.

## Remediation (plan rev 7, 2026-11-30)

| finding | outcome | where |
| --- | --- | --- |
| M1 | tuple `subset_fraction` refused on non-TMLE fits; scalar `subset` unchanged | 1 refusals; 6 table |
| m1 | redirect from Part A for every non-TMLE method incl. `ParametricGFormula`; method-specific alternatives; capability row copies the reason as `OPERATION_REFUSALS` does; EP learner assigned in Part D's plan | 1 refusals; 6 table |
| m2 | realism cost stated as the jitter share `h^2/(1 + h^2)`, printed | 2.1 "Bandwidth" |
| m3 | 0.968 | 2.1 "Readings"; test 4 |
| N1 | retune about 24,000 fits and 5 CPU-h | 5 budget |
| N2 | step-size dependence stated | 5 P-slow |
| N3 | cap case on a four-cell law at `d_c = 8` | test 8 |
| N4 | shared `methods-learners.md` section stated | 8 |
| N5 | `Refusal` condition and alternative split | 1 refusals |

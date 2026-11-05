# P1 plan review 2 (plan rev 2, code `b7e799cb`)

**Verdict: amend then implement.** All 34 rev 1 findings are fixed or properly answered, and both
rev 1 blockers are closed. What is left are three study-design and environment defects introduced
by rev 2's own changes, and one gate that rev 2 lets fall back to reporting. Each is a local fix
and none touches the theory.

Counts: **0 blockers, 4 majors, 7 minors, 2 nits.**

Same checks and severity scale as review 1. All code was opened at the working tree (identical to
`b7e799cb` outside `docs/roadmap.md`). Scratch probes are in
`/tmp/claude-0/-home-user/b1a57f55-acf2-574c-a239-db51ada81161/scratchpad/p1review2/`
(`ipw_ladder.py`, `tctrl.py`, `lockprobe/`, `lockprobe2/`, `rerun.log`), run with
`.venv/bin/python -I`.

## The rev 1 findings

| rev 1 finding | rev 2 fix | verdict |
| --- | --- | --- |
| 1 `assess_score` IC | CATE `IC = s^2 - 2 s Dtilde - R(s) + 2 ATE (Dtilde - ATE)`. log-CRR `[L(s)+Dlt(s)-R(s)] - [L(c)+Dlt(c)-R(c)]` with `c = log(E mu1/E mu0)` held fixed. Gâteaux tests with the rev 1 formula as mutation, cell `assess_score_2k` | **closed.** The derivation is right: `Dlt` carries `log(1+e^t) - t` for arm 1 and `log(1+e^t)` for arm 0, and the envelope argument holds because `c` minimizes the risk over constants. Re-run of `probes.py crr_score` gives 4.81e-5, 4.81e-6, 4.83e-7 at eps 1e-5, 1e-6, 1e-7 (first order, so the curve is the derivative). `probes.py` recomputes `c` inside the functional, so the check covers the estimated constant |
| 2 detecting cell | `slow_both` ladder at 1k, 4k, 16k: both nuisances correct-family plus a `5 n^{-1/3} h(W)` logit offset; bias bound and calibration per rung; T-learner control | **closed** (minor m1 adds a second control). Re-run of `probes.py ctrl 5`: EP bias/SD 0.0541, 0.0459, 0.0382, inside the bound with probability 1.000. T-learner 1.737, 2.294, 2.975, failing with probability 1.000 |
| 2, bias-rate gate (not adopted) | slope reported, not gated | **ruling: agree.** The EP bias is about 0.05 SD, and its MC SE at R = 2,400 is 0.020 SD, so `log|bias|` is noise-dominated. The probe's 0.030 pass probability for "99% upper end < -0.45" is what that implies. A gate that fails a correct estimator 97% of the time cannot be declared. The per-rung bias bound with controls that fail is the right instrument |
| 3 controls | `no_weight` on its own law (unit-weight bias 4.14 SE, coverage 0.015; weighted bias at most 0.07 SE); `t_learner` on the ladder; `naive_se` moved to the unit tier | closed (`noweight.log`, `ctrl_c5.log`) |
| 4 null and power | shipped `type_i` and `power` families, `Linear(W1, W3)`, df 2 | **closed.** Re-run of `probes.py hetero`: lambda 14.25, power 0.932, pass 1.000 at n = 4,000 (n = 2,000 would give power 0.664 and pass 0.000). Type-I pass 1.000 (`calib.log`). Slope SD 1.68 matches `sqrt(3 x 0.95)` |
| 5 oracle | `oracle_dr` gated as "against the oracle-nuisance fit"; `oracle_plugin` reported; CRR gated against the plug-in oracle; Q9 to the owner | closed for labelling. Major N1 below concerns the control, not the label |
| 6 d = 20 pole | `W = Z/2`, domains `[-1, 1]`; Q10 | closed |
| 7 learned-rule calibration | 4k `interval_calibration` at R = 4,800; 2k primary; 1k diagnostic | **closed**, with minor m3. `calib2.log`/`calib4.log`: 0.997 at a ratio of 0.98 and 0.930 at 0.97 for R = 4,800; 0.995 at 0.97 for R = 7,200 |
| 8 rate | gate dropped, slope reported beside its prediction | closed |
| 9 non-increase | one-sided independent-samples bound below `log 1.25` | closed (but see N2) |
| 10 assessment control | stretched curve, slope exactly `1/1.5` | closed. It is a resolution check by identity: a least-squares slope scales by `1/b` when the predictor scales by `b` (nit n2) |
| 11 `OptimalRuleValue` | R12 | closed; the text is correct |
| 12 back door | R13 (i) in-sample match or the `to_frame()` prefix, (ii) `computed_from` within the adjustment set | closed, with minor m6 |
| 13 missing outcomes (Q5) | implemented on both scales with the `Delta/(pi Pi)` covariate; `obs_missing_4k`; `1/Pi` mutation; R7 text corrected | **closed.** The IC and the remainder `(pi0 Pi0 - pin Pin)/(pin Pin) (mu0 - mu*)` are right. MAR is stated as `Y` independent of `Delta` given `A, W`. The R7 text now names the missing-treatment route correctly (`tmle.py:1465-1469`) |
| 14 fixed-size claims | fixed `k`: the projection only; Thms 4, 5 only for a declared schedule | closed (wording in m1) |
| 15 to 34 | as listed in the change log | verified: `T49` and `P13`/`P14` are free (`grep -o 'T4[0-9]'` shows T40 to T48 only); `_support.py:579`, `:693`; `super_learner.py:308-316`; `_fitting.py:85-101`; `library.py:55-100`; `methods.py:462`; docs list complete |

The linear-remainder verdicts are unchanged and pass the audit test. One clarification of my
rev 1 framing: when both nuisances are consistent, the audit's term
`P0[(F0 - E[F0|index0])(index0 - index_n)/index_n]` is itself a product, because `F0` is the other
nuisance's residual. So the ladder cannot reveal it, and does not need to: the projection's
interval claims only the both-consistent, product-rate case. What the ladder shows is that no
term first order in either error survives. That is correct as long as no doc claims a one-wrong
("doubly robust") interval (m1).

## Findings

### Majors

**N1. major: the `ep-cate` T-learner control cannot fail with the new nuisance learner, so the oracle gate cannot separate debiasing from no debiasing.**
Rev 2 swapped bare HGB for the ensemble, whose spline-GLM candidate is, by the plan's own C2
argument (5.0), "the right additive family" for EPL's laws. With that candidate alone, the
T-learner's error is close to the oracle's.

```text
$ python -I tctrl.py   # d3_complex, moderate, n = 4,000, per-arm SplineTransformer(5 knots)+LinearRegression; oracle_dr = LS of true Dtilde on cosine k = 5
mean log(ISE_T / ISE_oracle_dr) = 0.397 (ratio 1.49), SD 0.177, 40 reps; control needs 99% lower bound > log 2 = 0.693
```

So the declared control (99% lower bound above `log 2`) fails with near certainty, and the design
test refuses the declaration. The EP gate (upper bound below `log 1.5`) would also be passed by
the T-learner itself (1.49), so a broken debiasing would pass it. The same rules are copied to
`ep-crr` (5.3).
*Remediation:* give the gate something to fix. Add a declared misspecified outcome learner (for
example per-arm main-terms linear `mu`, with its exact bias computed by quadrature) beside the
ensemble, keeping the correct `pi`. Gate EP on that learner against `oracle_dr` (the DR rescue
EPL's oracle claim is about), with the T-learner on the same learner as the control; compute its
power in the design test. Keep the ensemble cells as the measured oracle comparison under the
pick X90 made. Apply the same change to `ep-crr`.

**N2. major: an underpowered gate falls back to `reporting`, while the schedule row reads supported.**
5.2: "If a gate is underpowered at R = 300, it becomes `reporting` under the declaration; no
margin moves." 5.3 copies it. Then `ep-cate` and `ep-crr` can pass with no gated oracle claim,
and 2.6 still labels the declared-schedule EP curve "supported once `ep-cate` / `ep-crr` pass",
which is a pass for the wrong reason. Sizing R from the pilot before declaration is allowed
(AGENT-BRIEF "Calibration cells need R sized for pass probability"); downgrading a gate is not.
*Remediation:* size R in the declaration so that each gate and its control reach 0.90. If the
budget cannot carry that, the schedule row stays experimental and its text says why. Never
downgrade a gate.

**N3. major: R14's adapter rule refuses every hapc fit, weighted or not.**
3.8 says `fit(X, y, sample_weight=None)` "raises R14 when weights are given". But the shipped
`SuperLearner` builds `weights = np.ones(n)` when `sample_weight is None`
(`super_learner.py:251-255`) and passes it to every member that accepts `sample_weight`
(`:308-314`, through `fit_learner`, `_fitting.py:173-176`). The shipped nuisance fit passes
`weights[rows]` unconditionally (`_nuisance.py:1306-1310`). So an unweighted study hands the
adapter a vector of ones, and the planned "nuisance, ensemble member, final learner" uses all
refuse. The fast-tier refusal tests would not see this, because they test only the weighted case.
*Remediation:* raise R14 at identification when the design declares `weights=`, and keep
R14 for fits that hand the adapter a non-constant weight vector (`np.ptp(sample_weight) > 0`),
accepting constant weights. Add a test that an unweighted ensemble with the adapter (a spy
standing in for hapc in the fast tier) fits.

**N4. major: the uv conflict set caps numpy for more than the hapc environments, and the planned check would not notice.**
3.8 claims "the `dev` and `docs` environments keep the current numpy, and only the hapc
environments resolve below 2.3", and checks only that "the `dev` fork's numpy is unchanged". I
applied the plan's extras and conflicts to a scratch copy of `pyproject.toml` and `uv.lock` and
ran `uv lock` (exit 0: "Added hapc v2.7.1; Updated numpy v2.4.6 -> v2.2.6, v2.4.6"). Then
`uv export --frozen --python 3.12`:

```text
plan's conflicts:   [] numpy==2.2.6 | --extra pandas numpy==2.2.6 | --extra all numpy==2.2.6 | --extra dev numpy==2.4.6 | --extra docs numpy==2.4.6 | --extra hapc-test numpy==2.2.6, hapc==2.7.1
original lock:      [] / pandas / dev / docs all numpy==2.4.6
conflicts vs every extra (dev, docs, pandas, polars, plot, all): [] numpy==2.2.6 | pandas 2.4.6 | dev 2.4.6 | hapc-test 2.2.6
```

So `pandas`, `polars` and `all` move to numpy 2.2.6, and so do CI's backend smoke jobs, which
install `extra: pandas` / `polars` (`ci.yml:180`). The no-extras fork moves in either set.
*Remediation:* declare `hapc` and `hapc-test` as conflicting with every other extra (`dev`,
`docs`, `pandas`, `polars`, `plot`, `all`; verified above). Have the PR check numpy in every
fork, not only `dev`. Either show that no job or documented command syncs the no-extras fork, or
state in the PR that it moves to 2.2.6. The resolution itself works: hapc 2.7.1 locks on 3.12
with scikit-learn 1.9.0 and scipy 1.18.0.

### Minors

**m1. Ladder: add a pi-side control, and fix the "root-n and doubly robust" wording.** The only
ladder control is first order in the `mu` error. An estimator first order in the `pi` error fails
the bound on the same fits:

```text
$ python -I ipw_ladder.py   # IPW projection (no outcome fit), exact arm sum, c = 5
n=1000: IPW-projection bias/SD = [ 0.002 -0.652 -0.644]
n=4000: IPW-projection bias/SD = [ 0.029 -0.782 -0.777]
n=16000: IPW-projection bias/SD = [ 0.05  -0.96  -0.956]
```

Add it as `ipw` (R = 500, shared fits; bias/SD at least 0.65 against the ±0.25 bound). 2.5 and
2.6 row 7 say "root-n, doubly robust". Write "consistent if either nuisance is consistent;
root-n with an interval only when both converge at the product rate", so no reader takes it as
a one-wrong interval claim.

**m2. Compute the ladder's design numbers with the shipped Method 1.** `probes.py`'s
`exact_debiased` uses the linear Method 2 (5.0 table). The package fluctuates on the logit scale.
The order of the remainder is the same, but the design test should predict with the logistic
fluctuation it will run.

**m3. Make the `learned-rule-ep` 4k sizing rule executable.**
- The pilot size that decides "ratio below 0.97, so R = 7,200" is not stated. Resolving 0.97
  against 0.98 needs about 2,000 pilot replicates (ratio SE about 0.016).
- Nothing is declared for a pilot ratio below 0.965, where even R = 7,200 fails.
- The 61 CPU-hour, 15-hour wall figure rests on my unmeasured 7 s per replicate. Pre-plan a
  split into two runs (the 4k cells alone) if the smoke run measures more than 1.5 times that.

**m4. Decide the C2 fallback before declaration.** 5.0's fallback (the spline GLM with a growing
knot schedule) is triggered by the run's own L2-error report, which turns a result into a
re-run. Read the nuisance-error slope from the pilot at 1k, 2k and 4k, and fix the learner in the
declaration.

**m5. Give `clustered_4k` a control.** With `u ~ N(0, 0.5^2)` on the logit and clusters of 5, the
outcome intraclass correlation is about 0.06 (design effect about 1.2), so an implementation that
ignored the clusters might still pass the band. Add an iid-SE control on the same fits that must
leave `[0.93, 1.07]`, with its power computed, or raise the cluster SD until it does.

**m6. R13 catches only cleverly's own curves.** The common marketing case, an uplift score fitted
by the user's own model on these rows, passes `computed_from`. Add a required declaration, as
`design_kind` does for the MSM (`msm.py:80-90`): for example `score_kind="external"`, meaning not
fitted on this study's outcomes or treatments. Have the docs say the interval rests on it.

**m7. The fixed-size EP row rests on a different targeting form.** 4.3 equates EP fixed-`k`
coefficients with the projection TMLE "in its weighted form". The study cells run the shipped
default `target_weights=False` (`methods.py:734`), the covariate form, which differs at
`o_p(n^{-1/2})`. Run one `conditional-projection` cell in the weighted form, or fit the EP
fixed-`k` curve on `obs_4k`'s replicates, so the supported row's estimator is the one measured.

### Nits

**n1.** `logit Pi = 1.5 + 0.6 W1 - 0.5 a` gives `Pi` in [0.60, 0.89], not "about [0.7, 0.9]".

**n2.** Label the stretched-curve control a deterministic resolution check (a mutation), not an
independent failure.

## New since rev 1

- **hapc extra.** The pin, the marker, the 3.12 CI job (`setup-env` takes `extra:`,
  `.github/actions/setup-env/action.yml`), the mypy override and the importorskip split are sound,
  and `tests/conftest.py` imports only numpy, sklearn, pytest and cleverly, so the `hapc-test`
  extra is enough to collect. Defects: N3 and N4.
- **Shared SuperLearner library.** Weight and group routing are correct as cited. The C2
  discussion is honest: plausible at the studied n, not proven, and an L2-error report is
  required. Defects: N1 and m4.
- **R12, R13, R14.** The texts are accurate. Defects: m6 for R13 and N3 for R14.
- **Budget.** I rechecked the per-replicate costs against the measured ensemble times
  (`sltime_omp1.log`). `ep-cate` d = 3 is about 15 fits x 2.5 s = 37 s, d = 20 about 15 x 10 s =
  150 s, and `weighted_sl_2k` 2,400 x 37 s = 25 CPU-hours. About 225 CPU-hours in 6 runs, each
  under 24 hours of wall time on 4 vCPU, is consistent. N1's extra learner adds about 10% to
  `ep-cate` and `ep-crr`. `learned-rule-ep` is the one run at risk (m3).

## Rulings and open questions

- **Bias-rate gate (finding 2, not adopted): the planner is right.** It is unpowered (0.030), and
  the per-rung bias bound with failing controls (T-learner, and the `ipw` control of m1) detects
  first-order terms on both sides.
- **`learned-rule-ep` learners (Q12): confirm the RM30 GLMs.**
  - The cells are sized from the blip study's measured SE ratios, which only the same learners
    keep comparable.
  - The ensemble would cost about an hour per replicate.
  - The claim tested (the CV-TMLE value under C1 to C6 with C3 read on the EP curve) does not
    need flexible nuisances. The `misspecified_limit` law already exercises the EP rule with a
    misspecified outcome GLM (no `W1^2` term) and a correct treatment GLM, the case where EP's
    double robustness of the risk matters.
- **Q9 (`theta_n0`): cannot be answered from `P1-sources.md`.** It states Thm 5's conclusion only.
  The interim labels ("against the oracle-nuisance fit", "against the plug-in oracle") are right.
  Note that with the ensemble, `oracle_plugin` (no `Dtilde` noise) will beat EP by far more than
  1.5, so if the owner's definition is the plug-in oracle, the margin needs re-deriving before
  any switch.
- **Q10 (d = 20 law): `W = Z/2` with `Z` truncated to `[-2, 2]` is the only reading under which
  the law is well posed.** On `[-2, 2]`, `1/(1.5 + w)` has a pole (review 1, check5). The source
  record's phrase "W/2 truncated MVN on [-2, 2]" fits it. The owner should still confirm from the
  LaTeX.
- **Q11 (budget): run as planned,** after N1. Do not take the d = 20 reporting lever, which would
  leave the d = 20 claim ungated. The 3-fold inner ensemble lever changes X90's pick, so it
  belongs to X90.
- **Q12:** confirmed above.

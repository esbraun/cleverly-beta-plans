# Review of plan-f4-j4.md, rev 5

**Verdict: amend then implement.** Blocker 0, major 0, minor 2, nit 0.

A narrow repeat review. It checks the rev 5 fixes (`git -C /home/user/cleverly-beta-plans diff 72d8892 5847364`)
and the code they touch, and nothing else. Everything earlier reviews accepted stays accepted. The
code is cleverly-tmle 415fca9. Probes ran from the cleverly-tmle root with
`PYTHONPATH=. .venv/bin/python` on the `test_learned_rule_intermediate.py` fixtures (`cde_frame`,
`cde_tmle`, `FIT`), always with `cv_evaluation=False, learned_rule=None` plus the keywords named.
"The cut table" below is `cde_frame(800, 0)` without its (A = 0, Z = 1) rows. The scratch scripts
were deleted afterwards, and each probe is described in enough detail to rerun.

## Previous findings

| # | r4 finding | status in rev 5 | evidence |
| --- | --- | --- | --- |
| 1 | major: the "otherwise" branch reads no arm for the CDE projection | resolved for the projection and for every other non-regime target. The default's cost is new finding 1, and its witness gap new finding 2 | 1.2, 2.4 (`:406-415`) and 3.7 (`:613-620`) now give every arm unless every resolved stem is `ey_regime` or `ate_regime`. W-r6-9 is probe 12's table with a mutation control on the rev 4 rule. Probe A below shows a regime-axis fit can hold only regime stems, so the relaxation admits nothing else |
| 2 | major: no TMLE fit reaches a jackknife refit at a level | resolved, no finding | `grep -n jackknife` over the plan finds it only in the rev 4 and rev 5 tables, in 3.7 (`:636-640`, now "unreachable today") and in section 5 (`:974`). W-r6-8, the 6.1 row and the release line no longer mention it |
| 3 | minor: the bootstrap change happens on data R6 admits | resolved, no finding | section 5 (`:968-974`), 6.1 and section 8 (`:1114-1118`) say "on data R6 admits". `test_bootstrap_resolved_estimands.py:46` is the intermediate bootstrap test and `test_planned_fits.py:412-415` sets `n_bootstrap=2` |
| 4 | minor: W-r6-5's seed fallback | resolved, no finding | the fallback is gone (`:880-882`) |
| 5 | minor: the study routing reaches `population-impact.ipynb` | resolved, no finding | 4.8 runs the notebook's `slow` cells in commit 4 and names the two study-level doc examples; section 8 tells the release thread |
| 6 | nit: W-p6 omits the intermediate | resolved, no finding | W-p6 (`:830-834`) carries probe 13's design |

**Does every arm by default catch every non-regime target?** Yes. The stems a fit at a level can
resolve to, apart from the regime ones, are `ey`, `ate`, `att`, `atc`, `ey1`, `ey0`, `rr`, `or`,
the projections, and the learned-rule axis (`ey_learned_rule`, `ey_optimal_rule`,
`ey_known_regime`, `ate_learned_rule`, `ate_optimal_rule`). `ey_obs`, `par`, `paf` and the natural
course are refused beside an intermediate (`tmle.py:3353-3364`). `incremental=` is refused beside
it (`:5513-5526`), and `ey_policy`, `ey_ipsi`, `ey_rr_tilt` and `msm` need a declaration their
axis lacks. All of these read every arm, except `ey1` and `ey0` (new finding 1). On the cut table
at Z = 1 the shipped fit gives `ey0` 0.4487 (0.4418, 0.4557) against 0.5409 (0.474, 0.606) intact,
and `att` -0.2044 against -0.0808. The default refuses all of these.

**Does the known-regime exception admit only fits that read no empty cell?** Yes. Probe A:
`interventions=[Static(1)]` with `estimands=("ey_regime", "ey0")` or `("ey_regime", "ate")`
raises "estimand(s) [...] do not belong to a fit that declares interventions=", and
`estimands="all"` resolves to `ey_regime` only. So a fit that takes the relaxation holds regime
stems only. `ey_regime` and `ate_regime` read the codes of the declared regimes, the reference
being one of them (`targets/builtin.py:683-735`, `RegimeSet.evaluate` `interventions/base.py:1084-1096`).
The arms they read are the arms with positive density on some row. A sample-level cell check
cannot see local positivity, but no R6 case claims to, and r3 accepted that.

## New findings

### 1. minor: every arm by default refuses an identified `ey1` or `ey0` fit

Evidence. 2.4 (`:406-408`) says "the check requires only the arms the targets read". 3.7
(`:613-616`) gives every arm unless every stem is `ey_regime` or `ate_regime`. `ey1` and `ey0` run
beside an intermediate at 415fca9 and read one arm each. Probe B, `estimands=("ey1",)` on the cut
table, gives at Z = 1 `ey1` 0.462274 (0.402247, 0.523415). That is the same value, interval and
bit pattern as `interventions=[Static(1)], estimands=("ey_regime",)` on the same table, which
W-r6-7's rule admits. Under rev 5 the `ey1` fit raises R6 naming arm 0, and its condition says
"the fit at Z = 1 reads E(Y | A = 0, Z = 1, W) ... the value at this level is not identified
there", which is false for this target. Sections 5 and 8 do not list this as a change to shipped
output. This is the same class as r3 finding 4 and is minor for the same reason: it refuses, and
never returns a wrong number.

Remediation. In 3.7, `_intermediate_arms_read` keeps every arm by default and maps three cases to
fewer arms: the regime union when every stem is `ey_regime` or `ate_regime` (as now), the treated
arm when every stem is `ey1`, the control arm when every stem is `ey0`, and their union when the
stems are only `ey1` and `ey0`. The arms are the codes `_ey1` and `_ey0` declare in `reads=` (1.0 and 0.0,
`targets/builtin.py:633-641`). Fix the sentence in 2.4, 1.2 and the section 7 docs line. Add to W-r6-7, on
the cut table: `ey1` at level 1 runs and equals 0.462274 at `abs=1e-12`, and `ey0` at level 1
raises R6 naming arm 0. Add a mutation control: dropping the `ey1` case fails the first assertion.
If the plan prefers to keep `ey1` and `ey0` on every arm, say so in 2.4 with the reason, and name
the new refusal in section 5 and the release note.

### 2. minor: no witness tells "every target is a regime stem" from "regimes are declared"

Evidence. The rule's condition is about the resolved targets, not about `interventions=`. A
learned rule beside `Static(1)` declares a regime but resolves to `ey_learned_rule`,
`ey_known_regime` and `ate_learned_rule`, and reads every arm. W-r6-1 fits that composition only
with strata, where every arm is read whatever the rule. W-r6-7's whole-sample learned rule declares
no intervention. So an implementation that relaxes whenever `self.interventions` holds a regime
with a density passes W-r6-1 to W-r6-9. On W-r6-7's table it would read only arm 1 for the learned
rule beside `Static(1)`, which reads E(Y | A = 0, Z = 1, W) from an empty cell.

Remediation. Add to W-r6-7: the learned rule beside `Static(1)`, no strata, on the same table,
raises R6 at level 1 naming arm 0, before any learner. Add a mutation control: relaxing on declared
regimes instead of on the resolved stems fails it.

# X407: independent review of plan rev 1

**Verdict: implement.** Plan read at `610f776b`. Code read at main `f692d5fe` and at X369's `8e80980f`.
Counts: 0 blockers, 0 majors, 3 minors, 1 nit. The build can take the minors without another round on the plan.

My script is [probes/review_rev1.py](probes/review_rev1.py). Run it from `probes/`, with X369's tree first on
`PYTHONPATH`, as `python review_rev1.py <case>`, where `../x369` is that tree. It patches in the conversion of plan §2,
including the collapse, from `probes/collapse.py`. It does not test the refusal helper of §3, which does not exist yet.

## The rule, derived before reading the plan's

With a declared g, q(a|h) = δₐg(a|h) / Σᵦδᵦg(b|h) is a fixed function of history. The tilt has no mechanism term in the
influence curve, so the regimen is a known stochastic policy at that visit. Fold k's recursion regresses a carry that
integrates over q at the later visits, so each fold's plan needs the same q as the joined plan. Only the fitted visit
differs by fold. No remainder term is added. This is the plan's rule.

## Claims checked

| claim | verdict |
|---|---|
| The pair fails because `fold_plans` never gets the tilt | holds. `_resolve_tilts` converts the joined plan only, and `carry_plan` is `fold_plans[fold]` |
| §2a.1: 1.281607, 1.391920, ten deletions, curve gap 4e-15 | reproduced with `check.py` |
| §2a.3: weighted reverse order, units, three levels, one step, constant outcome | reproduced with `hard.py` |
| §2a.3: deterministic g, 1.079557 without collapse and 1.086081 with it; `point.py` | reproduced |
| Later draws and refits converge on the same conversion | holds, by reading `estimator.py:9311,9969` |
| Deletions hold only the fitted policies and compute q afresh | holds: the held nodes come from the child's regimen, where the tilt is still `Incremental` |
| Support stays `experimental` | holds, same label as the known policy |
| §5: no study module set holds both sides | no single file under `tests/studies` names both. I did not repeat the scan of manifests. 0 reruns is right |

## My own inputs

Each compares the tilt with the explicit known policy.

| input | result |
|---|---|
| Three visits, tilt / fitted / tilt with odds 2 and 0.4, g varying with a time-varying covariate, censoring, survival, 900 rows | equal at all three horizons (0.111976, 0.201603, 0.319412), gap at most 2e-15 |
| The same with 15 clusters and the jackknife | equal, all 15 deletions at three horizons |
| g strictly between 0 and 1 in one cluster only, so that one deletion collapses and the full fit does not | equal, 1.227830, all 10 deletions, same collapse in both encodings |
| Folds that return different kinds of policy (a map to one arm, a risk-ratio tilt) | equal, 1.439166 |
| Degenerate g with varying weights and `mechanism_law="sample"` | equal, 1.017042 |
| 5 and 6 clusters with the jackknife | refused as today, a fold holds one cluster |
| 400 samples of the plan's law, truth 19/15 | bias -0.0003 (Monte Carlo error 0.0045), SD 0.0893, mean SE 0.0883, coverage 0.9325 (Monte Carlo error 0.011 at 0.95) |

The last line is a sanity check and supports no coverage claim.

## Findings

**1. Minor. Other undeclared or unsupported tilts still refuse only after the fitted policy ran.** The guard reads one mixed
regimen, for estimators that use LTMLE's conversion. Two neighbours keep the late refusal (`sep`, `other`):

- `LTMLE([(tilt, 1), (1, fitted)])` with no declaration calls the fit function five times, then raises `LTMLE_TILT_REFUSAL`.
  The public route refuses before that.
- `SDR` and `IPSI` on the mixed regimen call it five times, then raise their own refusals, declared or not.

No number is wrong. For LTMLE, let the same guard refuse the first undeclared tilt of any regimen when some regimen is data
dependent: §2's text for a mixed regimen, `LTMLE_TILT_REFUSAL` otherwise. For SDR and IPSI, raise their existing refusals at
the same point if that is as small, or leave them and say so in the log. I did not build either form.

**2. Minor. State that the collapse applies only with fold plans.** With a deterministic declared g, a tilt beside a fitted policy will match
`Stochastic`, while a tilt beside a known map keeps today's uncollapsed fit (`det`: 1.583620, where `Stochastic` gives 1.583004).
With a population cap the same regimen collapses with five folds and not with one. Both fits target the same parameter,
so neither is wrong. Recursion alone, with no collapse, would be smaller and would agree with today's tilt-only fits.
I would keep the collapse, since the scope asks for equality with the known policy. Put the reason in the code comment.

**3. Minor. Test A's mutation needs the reverse order to test q itself.** With the tilt first and the fitted policy second, a
wrong q in one child changes nothing: swapping its two columns moves the estimate and the standard error by exactly 0 (`mut`). No fold
regression reads the first visit's density. Dropping the conversion still fails there, but through the design width.
With the fitted policy first, the same swap moves the estimate by 1.5e-4 and the standard error by 3.5e-5 (`mut2`), far above the
tolerance of 1e-10. Add the wrong-q mutation in that order. The direct check of each child's q stays needed for the first visit.

**4. Nit. Compare the support label, not the whole `Support`.** The reason text names a `tilt_ratio` option for the tilt and not for the
known policy. §4 already says label, so this only warns the builder.

## Remaining checks

- Smallest repair: yes apart from finding 2. No option, and nothing is taken from an ordinary user, so no question for the owner.
- Plots and assessment: `summary`, `assess`, `validate` and the support, nuisance and score diagnostics run on the mixed fit.
  The longitudinal plasmode refutation refuses declared mechanisms, tilts and fitted policies already.
- Docs: the two pages are the right ones. `docs/` has no other statement about the pair.
- Order: build on merged X369. The held policies of its refits are part of what was tested here.

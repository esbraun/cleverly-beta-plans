# X352 closing read of plan rev 10

Scripts and outputs: [evidence-review/rev10](evidence-review/rev10/). The report calls that folder `scratch`.

**Hold cannot be cleared.**

- Mediation slopes — **closed**.
- Missing-outcome `par` and `paf` — **closed for the estimator**. The study control needs clarification.
- Tilted bounds — **not right**. The derivative is correct. Using it for a large hidden change fails on a `targeted` route.

**1 blocker, 2 major, 2 minor.**

**Blocker — the local slope misses an all-success cut.** Sections 2 and 2a.1, `plan.md:99–105,184–193`, `evidence/ratio_hidden.py:88–91`. High confidence. I fit the pilot’s logistic interaction models at γ = 2 with independent binary A and W, P(A=1) = .40. Risk and response were .05 and .90 except for treated W = 1, with response .01. All solves converged.

| Script and output | n, P(W=1), exceptional risk | Public `targeted` par | Today | Rev 10 | Finite change |
|---|---|---:|---:|---:|---:|
| `edge.py`, `edge.txt`, seed [35213,i] | 2,000, .25, .22 | 799/800 | 266/799 | 714/799 (.894) | 783/799 (.980) |
| `confirm.py`, `confirm.txt`, seed [35214,i] | 1,200, .30, .27 | 750/1,000 | 295/750 | 664/750 (.885) | 736/750 (.981) |

Coverage over all labels was .894 and .891 with rev 10. Among targeted fits the sparse stratum had responders and only successes 72 and 92 times, accounting for 70 and 74 misses. One percent follow-up is severe but possible with subgroup-specific loss of linkage. It is at the default response floor and gives 2 and 1.44 expected responders.

Near Q = 1, κ ≈ .144 at π = .01. Moving Q from 1 to .22 changes tilted risk by .329, versus .112 by linearization. For an all-success cut of m responders set q = 1−.025^(1/m). The exact drop from 1 is q[π+(1−π)/(1+(exp(γ)−1)(1−q))]. I kept the larger of rev 10’s T and this cut’s supplement after the same outcome credit. The confirmation required the stratum to be an upper prediction cut. Test this endpoint change and its all-zero counterpart before retaining support.

**Major — the paired control needs a precise definition.** Sections 2, 3 item 3, T12 and 5, `plan.md:90–97,274,305,341,348–355`, `evidence/paf_tilt.py:57–60`. High confidence. The missing-outcome formula is fixed. The study says “one residual” but the pilot also substitutes the joint probability for g, drops inverse response weighting on the natural course and uses an initial prediction. T12’s one-residual mutation leaves the probabilities alone.

`gate.py 500` (seed [35210,i], `gate.txt`) gave these counts for **each** of `par` and `paf` on the proposed law.

| Record | Covered / 500 | Upper endpoint below truth |
|---|---:|---:|
| Today | 449 | 47 |
| Rev 9 control in pilot | 478 | 18 |
| Only reuse arm residual | 494 | 2 |
| Rev 10 | 494 | 2 |

The isolated mutation changed T in 109 fits per estimand. Its paired gap was zero, so the stated >.01 gate would reject the repair if implemented literally. This affects routine separate fluctuations, especially with saturated binary regressions where their differences can be small. The smallest fix is to name the full rev 9 control explicitly and leave isolation to T12. That restores a .032 gap here. At 4,000 draws the supplied pilot rates project conservative 99% lower ends .0242 and .0230 against .01, and .0545 against .03 for no addition at gamma 2, allowing discordance in both directions. Across all five gated reads the pilot’s .856–.885 today fails .931, .9935–.996 repaired passes, and the largest repaired tail .0065 passes .04825. The old record alone can pass the coverage floor. Neither that floor nor the paired control proves which residual was used.

**Major — the stress cell carries the wrong support labels.** Sections 2, 2a.1 and 5, `plan.md:105,177–179,350`. High confidence. `evidence/paf_tilt.py:39,53–60` discards the public report and scores internal estimates. `labels.py` and `status.py` (`narrow.txt`, `licensed.txt`, first 80 seeds [3535,k,i] per law) found 80/80 `experimental` for each untilted estimand at `paf_missing`, and 240/240 `targeted_descriptive` for tilted `par`. At +2 the pilot calculation covered .800 today and 1.000 after repair in this subset. The first fit had five effective treated events for one column, below 12.5. This is typical at this law, with 3.42 expected observed treated events and P(≥13) = .000060. Keep the stress gates and report actual label counts. Use the existing fourth law as a supported check. It gave 80/80 supported for each point estimate and 240/240 targeted for tilted `par`, with coverage .9625, .9625, .975 today and .975 throughout after repair at −1, 1, 2. Tilted `paf` stayed descriptive.

**Minor — shared coefficients approximate the observed credit.** Section 2 and T12, `plan.md:99–105,305`, `sensitivity/_tilt_targeting.py:124–143,321–327,387–391,521–525`. High confidence in the algebra. Write t = exp(γ), h = tQ/[1+(t−1)Q]. Then dm = κ dQ + (Q−h) dπ, with κ = π+(1−π)t/[1+(t−1)Q]². The outcome score uses R(Y−Q)/π and the response score uses R−π. At a common population regression the proposed mass follows by multiplying the signed coefficients by κ. Using arm predictions throughout the cuts avoids ordering by the received arm. The response score is orthogonal to the outcome score conditionally in expectation. Keeping it in the curve and omitting it from hidden-outcome credit is defensible.

On observed followers the fitted outcome contribution is w[b₁ 1{reference} κ₁ e₁/G₁ + b₀ κ₀ e₀/π₀], each solve evaluated at the received arm. The natural solve’s unused entries never enter this sum. In `licensed.py 500` (seed [35212,365], γ = 2, `licensed.txt`) today’s variance was .00009235. Rev 10 added .00000404, using each solve for credit added .00000936, and also crediting response gave .00000625. Across 500 fits coverage was .700 today, .946, .944 and .942 respectively. I found no systematic coverage loss from sharing. Describe it as an approximation or use each solve only in its own credit term, preserving the arm ordering.

**Minor — coverage outside the licensed range.** Sections 2 and 2a.1, `plan.md:105,184–193`. High confidence for this law. In `fits.py` with `cells.py` (seed [381,i], 500 in-sample tree fits, `fits.txt`), W was uniform on 40 equally spaced levels x in [−1,1], n = 12,000, P(A=1) = .25, risks (.05+.01x, .06+.012x), response (.85−.06x, .40+.14x). All solves converged. Every public interval was `targeted_descriptive`. Such cells arise with sites or age categories and flexible regressions. The checkout gives no prevalence estimate.

| Gamma | par today → rev 10 → sensitivity check | paf today → rev 10 → sensitivity check |
|---|---|---|
| −3 | .956 → .958 → .960 | .944 → .950 → .952 |
| 2 | .746 → .828 → .932 | .828 → .892 → .946 |
| 3 | .322 → .866 → .980 | .492 → .944 → .998 |

At +2, 85 of 86 remaining `par` misses had the upper limit below truth. The tilt is concave there. I extended the interval to include a copy shifted by minus the estimated bias, summing ½ m″(Q) Q(1−Q) / responder count with the signed population coefficients by cell. This diagnostic uses saturated cells and has no general guarantee. Smallest plan fix is to qualify line 105 and retain existing restrictions on gamma, model width and adaptive fits (`sensitivity/missingness.py:545–554`, `validation/_interpretation.py:4091–4114`).

## What checked out

**Mediation differences — closed, no finding.** High confidence. Section 3 item 5 and T9 (`plan.md:283,303`) agree with `estimators/mediation.py:1406–1426,1455–1473`. Each ordered pair gives f(x,y) = x − y, so df = dx − dy. The outcome mass is |H₁ − H₀|. T9’s final (1, 1) is the identical-policy ratio interval. `slopes.py` (seed 352, 100 pairs, central step 10⁻⁶) printed `max error 8.2e-11, H=(2,1) mass 1.000000000`.

**Missing-outcome algebra — no finding.** With reference x and natural mean y, differentiate y−x and 1−x/y to get (−1,1) and (−1/y,x/y²). The arm divides by bounded treatment times response, the natural course by response alone. Sum their separate residual products before squaring (`targets/base.py:612–631`, `targets/builtin.py:662–698`, `estimators/tmle.py:12842–12850`). T12 gives −.80 and −4.16, versus −.40 and −2.88. `derivative.py` gave T .01391 vs .01871 and .44671 vs .53682 on ten rows. `observed_mean.py` matched 800 equal-residual parts to 5.2×10⁻¹⁵, 80 under active bounds. The ten-fold spot check rebuilt the curve and residuals within .00082.

**Tilt derivative — no finding.** `derivative.py` (`gate.txt`, 1,000 entries) matched κ to 3.9×10⁻⁸ and today’s full residual block to 1.5×10⁻⁷ by central differences.

**Five-level checks.** Both used 500 logistic fits with arm-by-covariate response. In `licensed.py` (n = 3,000), half had at most two treated responders at the last level. All `par` solves converged and were targeted. Coverage at −1 and +2 rose from .664 and .700 to .982 and .946. In `narrow.py` (n = 2,000, seed [35211,i], rare outcome), that sparse pattern occurred in 79.8%. Across −3, −1, +2 and +3, both descriptive reads covered .614–.816 today and .974–1 after repair, including 10% with incomplete convergence.

## Limits and commands

These are seeded checks of the reference on X334. No X352 implementation exists. I ran no suite or registered study. The checkout omits `tests/canonical/missingness_tilt_inference/{property-replicates,replicates}.parquet` (S), so I could not recheck the original calibration draws. Coverage estimates are empirical.

I used PowerShell, `Get-Content`, `Select-String` and `rg -n` for the scoped reads. Equivalent reproduction commands follow. Python ran serially with bytecode disabled and one BLAS thread.

```powershell
git -C plans rev-parse HEAD
git -C tmle rev-parse HEAD
git -C plans diff d906dc4cdb3f 11b4980b8db1 -- rows/X352/plan.md
git -C tmle ls-files -t | Select-String 'missingness_tilt_inference.*parquet'
$env:PYTHONPATH="$(Resolve-Path tmle/src);$(Resolve-Path tmle)"
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS='1'
$env:TEMP=$env:TMP="$(Resolve-Path tmp)"
$py='env/Scripts/python.exe'
& $py scratch/slopes.py
& $py plans/rows/X352/evidence/observed_mean.py
& $py scratch/derivative.py
& $py scratch/gate.py 500
& $py scratch/labels.py
& $py scratch/status.py
& $py scratch/cells.py
& $py scratch/fits.py 500 .06 -3 2 3
& $py scratch/narrow.py 500
& $py scratch/licensed.py 500
& $py scratch/edge.py 800
& $py scratch/confirm.py 1000
```

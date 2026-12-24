Amend then implement — X316 revision 1. Repeat fresh review after remediation.

Plans 4fe0516ed684d99c7bc5d8f0195d05164fc75cbf, library b8da26d12e79ef2aeb272c4f4359bf7341aab83f.
One blocker, three majors, one minor, no nits. Static review of scope, appendix, plan and cited source ranges. No study or test runs. No permission to launch follows from this review.

| Check and claim | Verdict |
| --- | --- |
| 1, 4. Inventory and existing evidence | No scope omission found. Compared the appendix against _support_rows.py 9368–9510, inventory test mappings and the study laws, plan orders, folds and horizon calls. All 41 groups appear. The single endpoint, G24 and repeated prefixes, G29 cause asymmetry, G31 projection laws, G11/12 Wald versus percentile, G50 scenarios and all G65 point variants are accounted for. G34's existing red is a difference. |
| 2. Truth and inference | Fixed-plan integration, all-cause survival, normalization, independent cluster unit, tilt and shift distinctions, simulation component, point-only restrictions and no new index reduction are sound. The transverse perturbation varies with the residual along the true treatment level sets. Keep the non-H1 stress descriptive. See finding 1. |
| 3. Locators | Source laws and registration anchors support the proposed reuse. No outside paper claim needed. See findings 1, 3 and 5. Old artifact availability cannot license a new gate. |
| 4, 5. Scope and mutations | No finding on preserving numerical output or on the explicit allow-list including aliases, point views, different references, derived targets and neighboring configurations. Keep the independent truth mutants, active and inactive witnesses and exact checks of interiors. See finding 2 on reverse coverage. |
| 6. Design | Agreement with primary margins, directional controls in principle, exact coverage counts and provisional normal approximations. The union bound needs no independence. Neither fitted pass probabilities nor full costs are established yet. See findings 3 and 4. Keep per-design review, separate run-only GCP work and the shared cap and slot checks before any measurements. |
| 7. Plots and assessment | No finding. No new method, key, result, family, option or operation. Annotation-only changes and existing matrix checks suffice. |
| 8. Docs | No additional X316 page found. Keep the complete reference partition, generated pages, owner pages and roadmap red owners. Include the theorem qualification in finding 1. |
| 9. Decisions | Retain differences as inventory only. Reproduce refusals and name holds. Freeze counts only after reviewed sizing and measured costs. |
| 10. Nuisances | No new public learner or tracking. Cell means, Markov and saturated regressions, pooled fits and convex CV serve fitted baselines and adaptive comparisons. Logistic hazard, treatment and retention fits, classifier ratio, fixed NICE models, selection, DR kernel reductions and the perturbed or wrong regressions serve their respective routes or witnesses. Integrated continuation, the trained network and polynomial recursion serve the stack. Keep owner arms, require demonstrated rate-regime suitability before declaration, report errors separately, name learners in limits and link user validation tools. No learner verdict. |

## Findings

1. **Blocker — the known-mechanism identity needs a floor condition.** Plan 74–83, 180–190. The ideal cancellation in docs/technical-reference/dr-tmle/theorem.md 751–771 does not prove zero drift with the implemented weights. For the randomized law in tests/studies/survival_dr_tmle_law.py 56–98 the visit-four probability is half the cube of retention. At both covariates equal to four this falls below the bound set at tests/studies/survival_dr_tmle.py 78, 221 on an open set of positive probability. src/cleverly/longitudinal/drift.py 290–292, 654, 877–882 uses the bounded product. The conditional residual is then weighted by raw probability divided by bounded probability, which need not equal one with a wrong hazard. This is a counterexample to automatic cancellation, not evidence of a material calibration error. State the ideal identity conditionally. Audit the existing theorem wording before proceeding, keep bounds unchanged, add an independent wrong-hazard witness localized to a binding region and an inactive comparison, record hits by coordinate and distinguish fixed-size evidence from theory. Require justification of negligible clipping remainder or withhold the unsupported inference claim. Apply the same distinction to the estimated and diagnostic paths.

2. **Major — mixed evidence cannot be registered as written.** Plan 109–116, 355–361 versus tests/unit/test_measured_target_inventory.py 688–751. A passing primary with a failed control or an unlicensed calibration miss still appears in the reverse check. Exempting just the failed check leaves a passing sibling demanding the forbidden declaration. This also occurs across rungs, aliases and horizon variants. Freeze a mapping of every evidence ID to a target disposition. A withheld group must retain every individual verdict, a specific live blocking check or reproduced structural reason, an owner and absence from covering ranges. Test a green primary paired with a red property, a failed control with green positives, and a stale hold after repair. Never relabel a green sibling red or suppress it.

3. **Major — shifted coverage has no matching shared dispatch.** Plan 95, 242–249. tests/studies/evidence/property_verdicts.py 1043–1108 creates shrunken and noise arms only. Lines 1256–1268, 1547–1560 and 3196–3204 use a closed list of named coverage mechanisms in both verdicts and failure clauses. A fresh suffix fails dispatch and the existing shifted-read control denotes a broken network seam. Specify a study-local family with its own matching failure clause, or explicitly review a narrow shared addition. Keep widths and truth fixed, shift the interval relative to its estimate as declared, verify artifact consistency and require the directional upper bound. Pin agreement between summary, clause, regeneration and expected cells. An unchanged interval mutant must fail the control.

4. **Major — size the sizing computation before committing to the procedure.** Plan 281–299, 311–335. Literal nested replay at the illustrative scale below requires hundreds of trillions of resampled observations for a single ratio pass before validation, alternatives and extra arms. The fit arithmetic explicitly excludes this cost. The whole-program probability also depends on later waves while §8 proposes certifying A first. Specify a feasible staged method before coding. For example preallocate simultaneous miss budgets across waves, preserve paired vectors within a fit, validate a conservative endpoint approximation against exact bootstrap replay near both boundaries and charge approximation uncertainty to the budget, or benchmark and budget full replay. Include sizing, repeated looks at candidate sizes, independent validation and memory in the shard estimate. Require a frozen reconciliation demonstrating the global bounds before first certification without resizing a completed gate after seeing results.

5. **Minor — locator overrun.** Inventory, “What counts as the same target”, last bullet. End the second _target_descriptors.py range at the actual end of the file.

## Reproduction notes

PowerShell from the plans checkout, then the pinned library. The arithmetic is deterministic and reads no replicate data.

~~~powershell
((Select-String -CaseSensitive -Path rows/X316/inventory.md -Pattern '`(G[\w.]+)`' -AllMatches).Matches.Value | Sort-Object -Unique).Count
# 41
[math]::Pow(1/(1+[math]::Exp(1.5)),3)/2
# 0.0030354760466167
10000L*10000*4800*800
# 384000000000000
Set-Location ../x316-lib
(Get-Content src/cleverly/longitudinal/_target_descriptors.py).Count
# 300
git grep -niw X316 -- docs tests
# no matches
~~~

Exact tail cross-check with Python, using the plan's primary and calibration bands.

~~~python
import math as m
from statistics import NormalDist
F = NormalDist().cdf
for n in [1600, 3200, 3600, 4000, 4800]:
    def law(p):
        return [m.exp(m.lgamma(n+1)-m.lgamma(k+1)-m.lgamma(n-k+1)
                      +k*m.log(p)+(n-k)*m.log(1-p)) for k in range(n+1)]
    def count(p, upper=False):
        x, s = law(p), 0
        for k in (range(n,-1,-1) if upper else range(n+1)):
            s += x[k]
            if s > .005:
                return k+1 if upper else k-1
    a = count(.9 if n == 1600 else .92, True)
    b = n if n == 1600 else count(.98)
    y = law(.95)
    l,u = (.8,1.2) if n == 1600 else (.93,1.07)
    miss = F(m.log(l)*m.sqrt(2*(n-1))+2.576)+F(-m.log(u)*m.sqrt(2*(n-1))+2.576)
    print(n, a, b, sum(y[:a])+sum(y[b+1:]), miss)
# 1600 1471 1600 7.685596435937591e-08 5.218048215738236e-15
# 3200 2984 3114 6.191617246126087e-06 0.002906889889383313
# 3600 3354 3504 6.553102679035292e-07 0.0009486303004359598
# 4000 3724 3895 6.827267073879918e-08 0.0003009703660219465
# 4800 4465 4677 1.0389664759474453e-09 2.8237091699079286e-05
~~~

## Remediation

| Finding | Decision | Revision 2 resolution |
| --- | --- | --- |
| 1 | Adopted | §§2, 4, 5.1, 5.5, 7–8. Separate held correction blocks from clipped residual drift. Audit theorem and support before implementation, test a localized wrong hazard inside and outside the binding region, measure clipping on all paths and hold any interval lacking the needed remainder argument. |
| 2 | Adopted | §§3–4, 5.5. Group the full evidence graph by resolved target, retain individual verdicts, require live blockers and owners, and test green siblings, aliases, failed controls and stale holds. |
| 3 | Adopted | §5.3. Use a local displaced-interval family with matching S2 failure clause and exact coverage cutoff. Pin endpoint arithmetic, artifacts, regeneration and unchanged-interval control. |
| 4 | Adopted | §§5.3–5.4, 8. Charge search and every full validation attempt, benchmark resources, validate exact bootstrap decisions in joint program trials, account for repeated looks and freeze the complete reconciliation before any certification. |
| 5 | Adopted | Inventory, “What counts as the same target”. The second descriptor range now ends at line 300. |

# X415 amendment

**Verdict — Rev 2 is ready for review before implementation.** No Google run is needed. The 145 prototype pairs and shared setup took 60.275 seconds. The slowest item took 5.047 seconds against a 1,500-second limit. No library change, build, label work or push.

## Findings

1. Confirmed. All 28 casts preserved learner inputs. Rev 2 covers 29 routes, including direct Riesz, and keeps six container casts.
2. Confirmed. Dose points moved on 8/8 seeds. X421 gets a strict expected failure that fails CI when fixed.
3. Confirmed. Two of eight X410 shuffles narrowed intervals. All eight agreeing now fails the exception.
4. Confirmed. Removing the logistic penalty reduced one zero-weight gap from 6.45e-5 to 4.48e-15 SE.
5. Confirmed. Fractional weights kept the count warning at zero on both sides.
6. Confirmed. Tightening AdaptiveIPTW to 1e-12 left an ATE shift of 0.000313135. Scaling alone gave zero.
7. Confirmed. Eight collaborative tags lack direct coverage. The plan names each and why.

## Routes and changes

B casts binary values, S shuffles, W scales weights, Z adds zero-weight rows, U changes covariate units, Y changes outcome units, A renames arms and T changes time units. The plan gives each omission and pair time.

| Routes | Changes |
|---|---|
| ordinary | BSWZUYA |
| ctmle_ordered, iptw | SWZUYA |
| drtmle, analytic_ate, direct_ate | SWZUA |
| ltmle | BSWZU |
| sdr, ipsi, gcomp, ipw, survival_ctmle, snmm, blip_projection, dose_response | SWZU |
| gformula | WZU |
| analytic_regimen, curve_ep | SWZ |
| survival_drtmle | SU |
| atmle | BSUYA |
| mediation_interventional | BSU |
| continuous_survival | BSUT |
| continuous_longitudinal | BST |
| curve_projection, curve_projection_drtmle, curve_projection_ctmle_oat | SWZU |
| exposure_ranking, exposure_ranking_drtmle, exposure_ranking_ctmle | SWZU |

## New mismatches and limits

Three **proposed S3 rows** share the replay below. AdaptiveIPTW shifts under translation. DR-TMLE moves 0.000134 SE when padding changes its stopping threshold. Direct Riesz moves 0.01885 SE even after matching the penalty level. Holding the training ranks fixed reduced that gap to 4.33e-15 SE. I assigned no row IDs and made no repairs.

I checked one locked interpreter. The timing prototype paired translated keys positionally. The build must verify keyed comparisons, strict failure behavior, mutations and CI across interpreters. No absent study file prevented a requested count. The initial shell closed after checkout and lost its storage. I restored both checkouts in one replacement shell and kept it open.

## Commands and last results

- Start, `date -u` — Fri Jan  1 19:08:47 UTC 2027
- `git clone --filter=blob:none --no-checkout`, sparse checkout, detached checkout and `git rev-parse HEAD` — library ab7b9df6ae9d323ca24831803b1a2ad1e06a211b, plans 8644ee4d080aa2e10a15dc8441b22b3a5d8e4c24.
- `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` — + wcwidth==0.9.4. Import resolved to the checkout.
- `python inert.py` over 28 routes — exposure_ranking_ctmle 2 learner fits, identical inputs True.
- `python weight_zero_edges.py` — seed 7, 0.0533 SE and 11.1%. `python sdr.py` — Z 1.823978704569032e-15. `python clt.py` — time x8, 16 pairs, zero gap.
- `python check.py edges` — unmatched control 0.15 SE. `python iptw_shift.py` — scale 0.01 mapped ATE 1.61009931998479.
- Scratch checks `python minor.py`, `python guard.py` — fractional unpenalized gap -4.48e-15 SE, eight missing engines.
- `time python -u run.py` — 61.309 s wall, 59.211 s user, 2.066 s system. Separate direct and survival Z checks added 0.2304 and 5.0468 s of pair time.
- `python probes/amend.py` — fixed dictionary, matched level, absolute gap 2.7755575615628914e-16.
- `git diff --check` on the plan — clean. Three changed or new row files. Plans status fetched one 193-byte Git object.
- Sites used for checkout and packages — github.com, pypi.org, files.pythonhosted.org.
- End, `date -u` — Fri Jan  1 19:25:45 UTC 2027


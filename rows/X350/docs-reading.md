# X350: independent reading of the documentation change

Scripts and outputs: [docs-reading](docs-reading/). The report calls that folder `scratch`.

Do not merge as written.

**0 blockers · 2 major · 0 minor**

## Findings

1. **Major — The guide misses zero-weight survivors.** In `docs/user-guide/survival-competing-events.md:18–22`, “everyone” would let readers dismiss the warning if any follower remained event-free. In `check.py` (`check.out`), five did, all with zero weight. The hazard sum was 0.999859 with SE 0.0000075 and interval [0.999844, 0.999874]. Count only positive-weight followers who were event-free entering the visit and remained observed and on plan through it. The reference includes the weight condition. See `src/cleverly/longitudinal/data.py:4943–4961` and `hazard.py:743–754`.

2. **Major — The reference overstates when inference fails.** `docs/technical-reference/longitudinal-tmle.md:571–579` says the SE collapses, no status intervenes and the interval misses every truth below 1. Two causes over follow-up do not guarantee this. A common exception is a rare cause seen only earlier. With only the other cause at the final visit, the iterated mean gave 1 with SE 0.0130 and interval [0.9745, 1.0255] (`rows/X350/probes/routes-main.out:79–84`). A constant node can add variance or withhold inference even for an interior incidence (`src/cleverly/longitudinal/sequential.py:5344–5349`, `estimator.py:7177–7182`). An unobserved third declared cause can also be at zero. Describe the failure as possible when the component estimates retain inference and their curves nearly cancel. Say the interval can miss lower risks. Even the narrow hazard interval above contains values below 1.

## Other checks

- **Both survival models and static hazard — no finding.** The recorded iterated mean gave 1 with SE 6.0e-18 (`rows/X350/probes/routes-main.out:107–111`). In the seeded hazard fit, the dynamic sum retained `influence_curve` despite near cancellation. The static sum was 1 with SE 0.01155. Full treatment cells can add variance (`src/cleverly/longitudinal/hazard.py:1082–1092`).
- **Derived results — no finding.** `incidence_total()` prints an SE. The summed `contrast()` exposes the interval. RMST through visit 3 uses the visit-2 total. Earlier visits and the comparison regimen can still contribute uncertainty (`src/cleverly/longitudinal/estimator.py:3596–3616,3931–3963`).
- **Combined outcome and labels — no finding.** Both combined risks printed 1 and refused intervals, with `separated_score_plugin` for the rule and `out_of_range_plugin` for the static arm. All checked results printed `experimental`.
- **Proportion, action and links — no finding.** The short warning and combined-event refit are actionable. Both links resolve to the intended headings in `longitudinal-tmle.md:534` and `inference.md:1826`.

## Limits and commands

Both seeded fits warned of nonconvergence. I checked reported behavior, not repeated-sample coverage. I used the recorded X350 results for competing-risk iterated means. No suite or documentation build ran.

```powershell
git -C tmle rev-parse HEAD
git -C tmle merge-base e2bec434 origin/main
git -C tmle diff 32bbb935 e2bec434
git -C tmle diff --check 32bbb935 e2bec434
Get-Content plans/rows/X350/scope.md,plans/rows/X350/probes/routes-main.out
rg -n 'follower_limits|boundary_loadings|def incidence_total|def rmst|def contrast' tmle/src/cleverly/longitudinal
rg -n '^##.*(Survival and competing risks|Inference status)' tmle/docs/technical-reference
$env:PYTHONDONTWRITEBYTECODE="1"
$env:PYTHONPATH="$(Resolve-Path tmle/src);$(Resolve-Path tmle)"
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS=$env:NUMEXPR_NUM_THREADS="1"
env/Scripts/python.exe scratch/check.py | Tee-Object -FilePath scratch/check.out
```

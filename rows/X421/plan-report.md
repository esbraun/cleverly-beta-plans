# X421 — stopped

**Owner decision required.** In three samples of 980 normalized doses, only the minimum had weight zero. BASE returned all nine points and intervals without warning. The repair lost all nine. I stopped at step 5 before the study count and plan.

## Rule tested

Use only eligible observations with strictly positive weight to choose the default bin count, quantiles, tail merges and occupancy. Keep equal counts among those observations because weighting positive doses by magnitude would also change fits without zeros. Use the same grid for quadrature and density fitting, retaining all prediction rows and existing inference safeguards.

## Evidence and user impact

- With 500 observations and 60 added zeros, 8/8 fits moved by 0.014–0.169 SE at the most affected point. The largest relative SE change per fit was 4.2–14.2%.
- With 980 observations and 60 added zeros, 8/8 fits moved by 0.022–0.131 SE and 0.61–11.38% in SE. All 24 intervals remained available. Four fits per arm emitted DataWarning. In case 8 at dose 2.5, 0.43933 [0.40010, 0.47893] became 0.43871 [0.39924, 0.47853], experimental both times, without warning. These are paired examples, not population frequencies. I retain S3 for the original defect.
- The oracle knew which rows were added and deleted them before fitting. All 16 positive grids matched deletion exactly. The worst remaining point gap was 0.00000998 SE and the worst relative SE gap was 0.0113%. This checks grid invariance only. The prototype leaves memory advice and other estimators unmodified.
- The scope's withholding claim is incorrect at BASE. Even low_dose_support_plugin supplies an experimental interval (src/cleverly/_inference_status.py:1953, src/cleverly/inference/influence.py:3934). In case 9 at dose 4, node Kish was 57.70 on BASE, 60.26 repaired and 55.67 after deletion. The repair removed the warning because the diagnostic still counts zero rows (src/cleverly/estimators/dose_response.py:294,2298). X413 meets this at thin_data/few_rows (rows/X413/mapping.md:81). No label work started.

## Hardest inputs and options

| Case | First positive dose | BASE at dose 1 with 95% interval | Repaired curve |
|---|---:|---|---|
| 16 | 1.004293 | 0.26582 [0.14838, 0.38568] | refused |
| 17 | 1.001761 | 0.27126 [0.14719, 0.39827] | refused |
| 18 | 1.001600 | 0.30186 [0.19100, 0.41600] | refused |

The declared interval was [1, 4]. The first error wrongly calls the excluded row positive because src/cleverly/estimators/dose_response.py:2219 checks the kernel weight. Neutralizing that observation still left eight zero-density quadrature nodes in case 18, from 1.000032 to 1.001568 (src/cleverly/learners/density.py:964, src/cleverly/estimators/dose_response.py:2264). Deletion fails the range check at src/cleverly/estimators/dose_response.py:1106.

**Recommendation.** Authorize the positive-range preflight refusal, accepting 0/3 curves here, with the actual positive range in the error. Keeping BASE preserves 3/3 curves but leaves the 8/8 interior discrepancies. Extending the density to the declared endpoints could preserve results, but would require justification beyond this deletion rule. Do not silently narrow the target.

## Studies and limits

No registered draws or Google runs. The timed oracle check used 0.0053 CPU-hours and the final endpoint probe 0.0026. Reruns and study budgets remain undecided. I traced grid callers and checked the open branch logs, but stopped before completing other routes, refits, saved results, contrasts and the committed-row audit. The X382 folder was absent. No claim relies on it. No library changes, commit or push.

## Commands and last lines

Sites reached for setup were GitHub and the Python package index and its file service. Git status also automatically retrieved one 193-byte Git object from the plans repository.

- Start, date -u — Fri Jan  1 19:09:49 UTC 2027
- git clone --filter=blob:none --no-checkout for both repositories — Cloning into 'tmle'... and Cloning into 'plans'...
- git sparse-checkout set --no-cone --stdin and git checkout --detach — HEAD is now at ab7b9df6a and HEAD is now at 8644ee4d0
- uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project — + wcwidth==0.9.4
- Python 3.13 import check — cleverly.__file__ resolved to the pinned source checkout.
- python probes/check.py — 7 0.16869710697525936 0.04905146062536514 low_dose_support_plugin experimental ['DataWarning']
- python probes/ordinary.py — 15 0.07269356169579247 0.028397625009240368 3 3 [] []
- python probes/repair.py — case 8, 0.03099523 SE, 0.00605929 relative SE change, all three influence_curve
- python probes/oracle.py — 15 3.1628380251534678e-06 2.984144547479861e-05 0
- python probes/boundary.py — fixed 21, dose 4, Kish 61.06453, estimate 0.36361, influence_curve experimental
- python probes/range.py — node guard, eight zero-density doses inside the kernel's support, narrow the dose interval
- python -m py_compile probes/*.py — no output
- End, date -u — Fri Jan  1 19:16:05 UTC 2027


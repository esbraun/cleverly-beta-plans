# A-1 bounded batch for learned treatment rules

This is a selection for the [existing A-1 runner](A-1.md). Its protocol and [script](A-1.py) are unchanged. Do not run the unfiltered queue concurrently. The lead should allocate both indices together to one runner. If either index is already assigned, leave it to its current owner. Existing JSON files, including failed outcomes, must stand. Resolve any partial output with the lead before restarting.

| Index | Page | Per install | What to check |
| --- | --- | ---: | --- |
| 8 | `docs/user-guide/learned-rules.md` | 3 fences | The 200-row guide fixture, fold-specific arm shares, EP loss and the in-sample example execute in sequence. |
| 66 | `docs/examples/two-decision-rules.ipynb` | 12 cells | The 2,000-row generator, protocol and ten-fold learned regimen run in order. Check stored text against the emitted notebook text. |

These historical Windows paths assume the plans root. Use the cloud allocation in the [handoff](../handoff.md) for pending pages. Verify the pin and free RAM before starting each page. Keep at least 2 GiB available across tasks and run the four page processes sequentially. Allow a short initial allocation of 15 minutes based on the A-1 pilot. If it expires, finish the current page under A-1's existing watchdogs and defer unstarted pages. The actual runtime of these pages is unknown. This is an example replay with seed 72113 plus the documented seeds. No Monte Carlo judgement.

```powershell
$root = '../efa-src'
$runner = 'external-review/external-follow-up-audit/briefs/A-1.py'
$source = '../efa-env/Scripts/python.exe'
$wheel = '../efa-wheel/Scripts/python.exe'
if ((git -C $root rev-parse HEAD) -ne 'e42b72ba6b8aea7dde178f4c02ab8eb85654a62e') { throw 'Wrong library checkout' }
$env:OMP_NUM_THREADS = $env:OPENBLAS_NUM_THREADS = $env:MKL_NUM_THREADS = '1'
$env:BLIS_NUM_THREADS = $env:NUMEXPR_NUM_THREADS = $env:POLARS_MAX_THREADS = '1'
$env:MPLBACKEND = 'Agg'
$env:PYTHONUTF8 = $env:PYTHONDONTWRITEBYTECODE = '1'
& $source -B $runner source $root --only 8
& $wheel -B $runner wheel $root --only 8
& $source -B $runner source $root --only 66
& $wheel -B $runner wheel $root --only 66
```

Use unpadded `8` in the command. The checkpoint name is padded. Verify each record in `runs/A-1/{source,wheel}/{08,66}.json` for the intended package path (`src` or `site-packages`), page, count, status, stderr, errors and moves. A missing final page event is not a pass. Record all deviations for human review. Follow A-1's commit procedure for each completed checkpoint with explicit paths on `external/follow-up-audit-2026-12-19`. After each commit push `git push origin HEAD`. No changes to the runner or library.

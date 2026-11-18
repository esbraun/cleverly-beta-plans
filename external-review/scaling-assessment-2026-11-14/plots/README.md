# Reproducing the external plotting probes

Use Python from the parent-created `/workspace/scaling-venv` with Cleverly's locked `all`
extra plus pytest and psutil. The exact versions are in `environment.json`. The harness sets
one thread for BLAS/OpenMP/NumExpr, forces Agg, reads the source from
`/workspace/cleverly-tmle`, and writes only in this external `plots` directory and `/tmp`.
Set `PYTHONDONTWRITEBYTECODE=1`; do not run compilation or pytest against the source checkout.

`run.py case:rows ...` executes cases **sequentially** in fresh child interpreters and appends
JSON to `results.jsonl`. It polls child RSS every25ms and terminates at4GiB RSS or180s wall.
`probe.py` records import, fixture, estimation, prepared-summary, construction, actual Agg draw
and PNG/SVG serialization times separately. Stage RSS is sampled every 5ms; the raw record also
includes Linux kernel ru_maxrss inKiB and the outer monitored process peak inbytes. Absolute
RSS includes the existing input fit. Figures are closed; image outputs are measured in memory
and byte counts recorded rather than depositing dozens of redundant pictures.

A global heavy-run token is coordinated by the parent assessment. Historical100k/300k cases
ran before the1m chunk; no other large benchmark ran concurrently with them. Small public-call
smokes overlapped other families. `stop-after-current.flag`, if present, makes the runner stop
between cases. A former `defer-million.flag` gate was used only to hand off the global slot;
scheduling-only stubs were removed and are not benchmark attempts. Neither flag is present
in the completed artifact.

Examples, from this directory:

```sh
PYTHONDONTWRITEBYTECODE=1 /workspace/scaling-venv/bin/python run.py influence:100000 overlap:100000
PYTHONDONTWRITEBYTECODE=1 /workspace/scaling-venv/bin/python run.py weights_no_simultaneous:1000000 curve_effect_no_simultaneous:1000000
PYTHONDONTWRITEBYTECODE=1 /workspace/scaling-venv/bin/python run.py auc_compare:1000000
PYTHONDONTWRITEBYTECODE=1 /workspace/scaling-venv/bin/python annotate.py
PYTHONDONTWRITEBYTECODE=1 /workspace/scaling-venv/bin/python summarize.py
```

Repeated attempts get separate log names. The original targeting smoke reused a repository
fixture that left half-sample RNG unspecified; its raw attempt is preserved and a corrected
attempt supplies seed721. The fixture data themselves retain the repository fixture seed3.
Other reused repository smoke fixture seeds and dimensions are annotated explicitly.

The `*_no_simultaneous` cases create genuine fitted results with simultaneous=False.
This disables an additional multiplier-band output and isolates plotting; it is not the
same inference configuration as the default100k/300k conditional and longitudinal fixtures.
No fit growth ratio is computed across that configuration change. No stored estimate,
confidence interval, diagnostic or target is approximated to make a display faster.

`compiled_candidates.py` compares the existing weighted-AUC helper with scikit-learn on
identical weighted binary inputs with unique predictions and ties. It also checks a small
weighted-tie/zero-weight case and the zero-total-class-weight NaN guard. One observation per
implementation/distribution is not a stable speedup estimate or proof of complete semantic
interchangeability. It is evidence for investigating a library replacement before custom
C++/Rust.

`inventory.md` and `coverage.tsv` separate public calls measured from source-inspected routes.
The result-family JSON matrix is copied from pinned test declarations; that matrix was not
executed by this performance assessment. No source implementation, tests or support labels
were changed, and no commits or publications were made.

Historical timeout limitation: the original probe emitted timing data only in its final JSON. The 1m TMLE conditional timeout therefore has no stage checkpoint. The completed harness now flushes stage-start/end events for future runs and retains the last checkpoint on failure; this update was syntax checked without another heavy rerun.

# Independent review of C

Reviewed on 2026-12-19 against the editable checkout of `cleverly-tmle` at
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, on the Windows machine described in
[C](../../C.md). Python 3.13.18 ran with `-B` and one thread each for OMP, MKL and OpenBLAS.
These are deterministic same-data comparisons. They do not measure coverage.

## C-001 · S2 confirmed

I reran [centring.py](../../probes/C/centring.py) both [without arguments](centring.txt)
and [with `--balanced`](balanced.txt). Every returned ATT and ATC interval read
`experimental`. Holding rows, reference membership and seed fixed gave these lower endpoints.

| Probe | Target | 0/1 | 10/20 |
| --- | --- | ---: | ---: |
| 80 clusters | ATT | 0.0690546371 | 0.0691569678 |
| 80 clusters | ATC | 0.0690994475 | 0.0690604381 |
| 120 clusters, balanced assignment probability | ATT | 0.0921878985 | 0.0921848375 |
| 120 clusters, balanced assignment probability | ATC | 0.0923205952 | 0.0923227942 |

Numeric strings matched their corresponding numeric results exactly. The point estimates
and effective counts stayed identical within each row. The letter reference `'a'` raised
`ValueError` throughout. This rules out assignment imbalance as a necessary cause.

The contrast resolves the original label in `src/cleverly/estimators/tmle.py:7385-7391,7414-7419`.
The cluster calculation at lines 8965 and 10704–10714 casts it directly to a number.
No encoded row equals 10. Consequently ATT takes all rows and ATC takes none as centring
mass. This violates the explicit rule in `docs/technical-reference/inference.md:694-696`.
The cluster variance uses this mass in `src/cleverly/inference/influence.py:766-767,794-810`.
The guide's multivalued label example alone is weaker evidence than the reference resolver
and this variance contract.

X157-F4 concerns a specific tilt requiring 0/1 coding. X151-F4 and X151-F15 concern
coverage under difficult cluster mixtures. None describes a change on relabelling the
same units. The scope, hard-stop, extension, evidence, few-cluster point estimands and
runtime pages give no exception for explicit arm labels here.

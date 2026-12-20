# X158 dosecheck independent gate review

**Eligible for coordinator release of the six 3k dose pilots only.** Reviewed
the ten gate packets at plans e0b291b4e17 against the [brief](../briefs/R-res-early.md),
driver and shell at 418d5715d59ff8f35f7aecdbc266e605ee5564fc, historical
dose routes at e1bc7d417b8c and library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e.
The [environment](../runs/wave-res-early-dosecheck.txt) records both run pins,
8 CPUs, Python 3.13.18 and thread limits of one. Retain those pins.

| 100k stem before gate | Default bins | 17 core bins (insert 17 before mem or auto) |
| --- | --- | --- |
| directmem | fit0 DataError | first fit0 entry |
| curveauto, curvemem | plan DataError | exact 20 planned, first fit0 entry |
| msmauto, msmmem | plan MethodConfigurationError | exact 20 planned, first fit0 entry |

All ten used the same continuous point input, binary outcome, p=100, L0,
one job, 59,911,122 frame bytes and 284,800,000 design bytes. Each refusal
preceded any wrapped attempt. Each entry stopped on attempt one. Zero
completed calls and warnings throughout. No truncated stages or sampler
failure. All ten finished with empty stderr and zero shell and GNU exits
in 5.73–7.81 s each under 105 s. Initial available RAM exceeded 25 GiB
and sampled minima exceeded 24 GiB. Maximum sampled VMS stayed below
8.73 GB under the 12 GiB process cap. No sampled children or shared
memory use. Packet integrity in storage and VM cleanup remain coordinator
checks outside this review.

- Curve density predicted 40.41 GiB at 93 core bins against 30.10 GiB
  available or 12.11 GiB explicit (13e9 bytes). The advice to reduce
  density bins is actionable. Fewer pairs or quadrature nodes change
  the other term only in estimators/dose_response.py, lines 1861–1893.
  Raising a budget cannot supply physical RAM.
- MSM's pooled design alone required 32.6 GiB for 8,386,643 by 521 doubles
  against 30.1 GiB available. Its check in learners/density.py uses
  available memory independently of the explicit budget and suggests
  at most 43 core bins. Tail refinement explains the 167 effective bins.
  The admitted 17 setting does not validate every suggested count.
- Across the five entry stops sampled whole-process PSS peaks spanned
  6.63–6.84 GB absolute, 6.30–6.52 GB above data exit and 5.96–6.48 GB
  above fit0 start (outward rounded). RSS peaks were 6.63–6.86 GB.
  These partial peaks cannot validate full-fit forecasts or completion.

The brief requires corresponding preflights. Each refusal ends its 100k
request. The separate smaller inputs can test admission and actual cost at
3k. Release scope is directmemsmall, direct17memsmall, curveautosmall,
curve17autosmall, msmautosmall and msm17autosmall at 270 s each on a fresh
worker. Inspect any new refusal separately and compare completed fits to
20 on success. Hold explicit study pilots, ladders and all expansions.

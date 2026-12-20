# X158-F6 public replay and finding review

**Retain one confirmed S1 finding about the supported pointwise interval.** A user reading the prespecified smoothed mean at bandwidth 1 and dose 0.1 on the contrast law gets an ordinary 95% interval. Its fresh coverage was 93.28%. The fitted curve warns about other points and labels its band experimental. Neither caution addresses this pointwise interval. This distinction is decisive under [audit §§4, 6 and 9](../../external-follow-up-audit.md).

## Public reproduction

The [fixed-input brief](../briefs/R-dose-witness.md) selects indices 0, R/2 and R−1 by position in each stage. The [probe](../probes/R/dose_witness.py) uses the archived A1 law and learners with the public estimator, without nuisance capture. The coordinator ran `bash briefs/short.sh dose-witness 9abc6a760f86144b096f6cb4e98fab2e972b76de` against library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. The three preflight blobs match that checkout. The [worker](../runs/wave-dose-witness.txt) returned status zero, empty stderr, [25.75 s and 407,548 KiB peak RSS](../runs/R-dose/witness.time).

I checked all 19 lines of the [output](../runs/R-dose/witness.jsonl) at plans `8747c6d204a7d2dcb291d89ab59dc104038de76e`. All 204 public pair records matched the archived values exactly after JSON decoding, including both endpoints. The frame comparisons passed. All 18 fits rejected each of the three planted changes to endpoint, label and warning. I also checked the printed pair names, estimates, SEs, rounded intervals, experimental flags and names in the caution against the pair records.

| Six curves per cell | Supported | Experimental | Pairs named by the low-support note, zero-based |
| --- | ---: | ---: | --- |
| contrast | 84 | 24 | 0, 5, 6, 11 on each curve |
| a2 | 24 | 24 | 2, 3, 6, 7 on each curve |
| a4 | 35 | 13 | 3, 7 on five curves and 3, 6, 7 on seed 8,235,999 |

Each fit emitted one `DataWarning` counting the low pairs. The summary identified exactly those pairs by name, showed `experimental` beside them and separately flagged the band. All 143 supported rows had **blank** support cells in the printed table. The point objects and frame explicitly said `supported`. For example, [seed 8,240,000](../runs/R-dose/witness.jsonl#L10) at (1, 0.1) had 251 window rows, node Kish 74.151, `influence_curve`, estimate 0.29904, SE 0.05609 and interval [0.18910, 0.40898]. The summary caution named dose 0.1 at **other bandwidths** 0.4 and 0.5.

## Refutation and scope

The 18 fits verify the reporting path only. The independent [recount](../runs/R-dose/recount.jsonl#L25-L28) at `aef1cf23ddee6b7dcd73594e6c999c842bedc691` reports agreement across 8,400 chunks. Contrast index 12 had 3,762/4,000 historical hits (MCSE .003740, exact 99% upper endpoint .949730), triggering one fresh confirmation under the [declared rule](../briefs/R-dose-main.md). It had **14,925/16,000** fresh hits (MCSE .001979, exact 99% interval [.927553, .937812]). All were supported and issued, none capped. Quarter-width coverage was .363688 with upper endpoint .373554. The upper limit fell short of truth 743 times and the lower limit exceeded truth 332 times. Overreliance on the upper limit can exclude a genuinely higher risk. These are per-pair findings. Keep both stages separate and preserve the [other decisions](X158-final-challenge.md).

The [old defect](../../library-audit-2026-12-06/findings/X158-F6.md) was substantially repaired. Its [acceptance study](../../library-audit-2026-12-06/evidence/X158/fixes/F6/acceptance/results-reading.txt#L114) already saw .935 (MCSE .0032) at this pair on a wider grid, acceptable under its [rules](../../library-audit-2026-12-06/evidence/X158/fixes/F6/acceptance/declaration.md#L125-L149). The new observation agrees with that reading. It establishes neither deterioration nor the old causal mechanism.

The technical reference (`docs/technical-reference/dose-response.md:87–91,323–345,395–397`) discloses heavy-tail coverage around .925–.94 near the floor. Contrast has a bounded normal location in [1.4,3.6] and SD 1.5, hence a uniformly positive density on [0,5]. The numerical shortfall occurs even here. The a2 and a4 locations are unbounded, so those alarms provide qualified context outside the uniform positivity assumption.

The [user guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/policies.md#L343-L365) directs readers to the individual interval and flag. The point reason says “The registered dose-response study measures this configuration (scenario binary, tail).” Its limits mention sieve learners and 1,000–8,000 rows. The registered binary and tail scenarios omit this pair and n = 2,000 (`tests/studies/dose_response.py:12–42`). The study page explicitly limits smaller sizes and cautions about above-floor coverage (`docs/technical-reference/method-evidence/dose-response.md:265–267`). That caution is missing at use. See `src/cleverly/estimators/dose_response.py:1274–1290,1327–1331,1786–1793,2013–2039` and `src/cleverly/_summary/_estimates.py:351–365,402–442`. Qualify support and show the relevant coverage risk alongside the affected interval. These data do not identify a replacement floor.

# X6 plan review 4 (rev 4)

Reviewer: adversarial statistical review, 2026-11-14. Plan read: `rows/X6/plan.md` rev 4 (commit
`e815556`): the "Rev 4 changes" table, 1.1, 2.1.4, 3.1, 3.3, 4.1, 5.1, 5.2, 6, 7, 8.1. Evidence
read: `exploratory/r4_read.py` and `.out`, `r4_harm_pv115.py` and `.out`. I re-ran no fits, and
every number below is read from `r4_read.out`. Accepted items are not re-raised.

## 1. Is N5 resolved honestly?

**The measurement is honest. The decision drawn from it is not supported.** The check is the one
review 3 asked for: the same 1,637 fits regenerated with per-draw IC and PV, plus review 1's 193
draws, each candidate against IC × k_row, with paired 99% intervals. Its result is reported without
spin. S beats the width-matched control by 0.001 to 0.010 at the first quartile, and the lower
bounds run from -0.003 to 0.001. PV beats its control by 0.020 at treated cause 2. The harm
clause's operating characteristic and the near-band mutation (PV × 1.15 fires with probability
0.908) are now stated for any future rule. N5 as a finding about the rule is resolved, because the
rule is gone.

### Major

#### R4-1. Keeping the IC rests on an oracle comparison and leaves out the supported rows where S helps

N5 said the rule could not tell S from a blanket inflation. It did not say that a gain bought
through width is illegitimate. IC × k_row is not an alternative a user can have: k_row is S's own
mean SE over IC's, read from the study's draws, so the control borrows from S where to widen and by
how much. The width-matched reading explains how S gains (row-adaptive width, little per-draw
information). It does not compare the implementable choices, which are S and IC.

The plan also justifies the choice with "no first-quartile `supported` label depends on the choice"
(8.1, Rev 4 table). That is true, but it leaves out the median and upper-quartile rows, which are
`supported` and where the two differ. On the same 1,637 fits (`r4_read.out`, median and upper
quartile, IC against S coverage, with S's mean-SE factor k):

| row | IC | S | k |
| --- | --- | --- | --- |
| treated cause 2 @ 1.12 | 0.916 | 0.930 | 1.047 |
| treated cause 2 @ 2.32 | 0.935 | 0.944 | 1.027 |
| RD cause 2 @ 1.12 | 0.926 | 0.933 | 1.026 |
| control cause 1 @ 1.12 | 0.939 | 0.942 | 1.010 |
| the six best-covered rows | 0.941 to 0.962 | +0.000 to +0.002 | 1.001 to 1.008 |

At treated cause 2 by the median, the gain of 0.014 is about 4.8 paired SEs (√(0.014/1637) ≈
0.0029). So S lifts the lowest-covering supported rows by 0.7 to 1.4 points, widens them by 2.6% to
4.7%, and barely changes the others. S is consistent, and it equals the IC asymptotically. One
caveat: this run's spread is high, and the registered run reads 0.923 at treated cause 2 by the
median. That shrinks the gap but does not reverse it. Under "choose on statistical merit, never a
cheaper weaker option", these rows are the merit case, and 8.1 does not show them.

**Fix.** Restate 8.1 and 2.1.4 so that Eric decides between the two implementable choices on the
rows that carry labels:

- S against IC at the gated rows: the paired coverage gains, the width costs, and the caveat about
  the registered spread.
- The width-matched reading, marked as the mechanism, not the comparison.
- That the first quartile reads experimental either way.

Keep (a1) as written in either case. If Eric chooses S, rev 3's 3.1 design (PV covariance,
S on contrasts) and 5.2's regeneration come back. Any ship rule then compares S with IC on the gated
rows, using the point-ratio harm reading and the near-band control already stated in the Rev 4 table.
If Eric keeps the IC with these numbers in front of him, R4-1 is closed.

## 2. Are the floors fully specified, and can they fail?

**Yes for the measure, the computation and both readings. No finding on the rule.** Every floor
reads the IC rows. r*_prim is the largest median rung at or below which every primary row passes, so
a red primary row in V1 to V4 or V7 lowers it. If every row passes, r*_prim is the largest measured
rung, which is a real guard against extrapolation. Rule 2 is declared to fail with probability about
1. That is harmless and stated. `MEASURED_N` falls only if every V3 primary row passes. T-a9 tests
each floor with a fit just below and just above it, and its monotone-cap mutation can fail. One gap
(m9): which estimate kinds the `variance_rel_sd` floor applies to.

## 3. What the drop of S left behind

- **Study cells.** V7 keeps a gated role (r*_prim) and a PV reading that (a2) needs. That is sound.
  V6 now decides nothing (m10). V6's "why" column still says "at 4,000 S should mostly equal the
  IC", and 2.1.6 says "(V6 reads it)". Both are stale (m11).
- **PR A scope and tests.** 3.1 is consistent: a private diagonal `_predictable_variance`, the floors,
  no change to `build_estimates`, `CovarianceRule`, `_support.py` or the band. T-a1 to T-a6 and T-a9
  remain, and the dropped tests are exactly the ones that tested S and its keyword. 7.3's PR A row
  (the support test reads the three floors) still holds. Stale: 3.3 still says "PR A later adds
  `variance` to `MEASURED_DEFAULTS`" (m11).
- **Dependencies.** Fix-5 and the regeneration are dropped consistently (5.2, 7.1, 7.2, 5.8). F now
  depends on nothing open. That is correct.
- **Docs and the roadmap edit (m8's routing).** Routing the work to (a2) in the X6 table, then to a
  main-roadmap row if X6 closes first, and never to an owner row (no gated cell is red), is right
  and resolves m8. Two problems with the text (m12):
  - The (a2) roadmap entry cites `r4_read.out`. Plans never enter cleverly-tmle, so the public
    roadmap must cite 5.1's committed declared readings, which reproduce the same comparisons on
    fresh cells.
  - "A skewness shift gains nothing" rests on the HALL candidate. `r4_read.py` marks its formula as
    "[derivation, source not read in this project]". The formula and sign agree with the
    studentized-mean Edgeworth correction as I derive it (shift = SE·γ̂(2z²+1)/(6√n)). Under
    "never cite unread material" the docs must state it as a derivation, without a Hall citation,
    or wait until the source is read.

## 4. Is part A's study still worth its budget?

**Mostly yes, though about half of it decides nothing.** V1 to V4 and V7's primary rows set r*_prim
and `MEASURED_N`, which are the whole of (a1), and the held-out laws are the right evidence for them.
The first-quartile calibration sizing (R = 3,600, the at-target branch) and V6 serve only rule 2,
which is predicted to fail with probability about 1 whatever V6 reads, and the (a2) readings.

### Minors

- **m9.** State which estimate kinds the `variance_rel_sd` floor labels: risks and RDs, which are
  what 5.1 measures. The RR, RMTL and RMST of PR C keep the functionals study's labels and are not
  read against an r* that no RR or RMTL row measured.
- **m10.** V6 (60 CPU-h at 3,600 and 120 at the cap, about 45% of the 133) has no primary rows,
  cannot change rule 2, and feeds only the (a2) readings. Either move V6 to (a2), to run when a
  candidate exists, or keep it as a reading at a stated smaller R. Size V1 to V4 and V7 by the
  primary rule (at least 1,000 primaries, family rule), unless the (a2) readings are declared to
  need the first-quartile precision of 3,600, in which case say so in 5.1. This removes cost that
  buys no decision. It weakens no gate.
- **m11.** Stale S text: 3.3 (`variance` into `MEASURED_DEFAULTS`), V6's "why" column, and 2.1.6's
  "(V6 reads it)".
- **m12.** The roadmap entry's evidence (cite 5.1's committed readings, not a plans file) and the
  skewness-shift lead's provenance, as in section 3.

### Checks that pass (no finding)

- **The width-matched reading itself.** `r4_read.py` uses the shipped scales (range-logit for
  levels, identity for differences) and a paired normal interval. The review's draws enter as
  S = MAX, since they carry no `variance_rel_sd`, and 93% to 100% of first-quartile draws switch, so
  that is fair.
- **The near-band harm control.** PV × 1.15 gives S ratios of 1.065 to 1.112 and fires with
  probability 0.908 in one cell, which reproduces review 3's operating characteristic.
- **Part (c)** is unchanged.

Part (a1)'s code (the floors, `_predictable_variance`, T-a1 to T-a6, T-a9) may proceed. 5.1's
declaration waits for R4-1 (8.1's comparison stated, and Eric's call) and m10's sizing decision.

Verdict: amend then implement

# X315 advisory design review, eleven other registrations

Queue after fixes. One blocker and one should-fix. Independent static
review at 01e82ac28be against plans f6d4955a2062 for both band studies,
trial, three cross-fit comparisons, two nested assessments, sparse and
both Wald studies. No draws or fits.

- B1 blocker. bands.py:143–147,179–182,238–273 and bands_reader.py:164–195,
  295–340 skip replication.py:637–647 systematic failure veto. Twenty
  shared initial losses followed by 220 identical successes can project
  a pass. Enforce it per route and side, including resume, on bands and
  trial. Test later success.
- B2 should-fix, forecast only. Eight S6 pairs plus one archive and
  reserve take 8 × 807 + 403.5 + 600 = 7,459.5 CPU seconds before setup
  against 7,200. Forecast seven and retain measured admission. Perfect
  seven leaves 7–30 possible successes and a 95% zero-switch upper
  limit .4096. For eight these are 8–30 and .3694. Neither establishes
  21/30.

Independent truth and influence variance checks give H1 EY1 and ATE
.891320 and .452176 with variances 2.538052 and 2.789765. D2 EY0 and
ATE are .923855 and −.285734 with variances 1.224057 and 1.460536.
Expected minority counts 84.55 and 109.79. Retain full Wald count census.

At 240 pairs, zero switches give a 99% upper limit 2.183%, wider than
the nearest default-band and sparse margins of 1.3335 and 1.8932 percentage
points. The t-band and K1 margins are 2.2597 and 3.6785 points.
At a .01 switch probability, detection chances are .9104/.7006/.4528/.1821
at 240/120/60/20 pairs. No fresh joint certification probability applies.

## Remediation

| Finding | Change | Check |
| --- | --- | --- |
| B1 | 9d470997f50 enforces first-20 veto by route and side during replay and summary. | Later-success case including 220 subsequent successes. |
| B2 | 43b5e3d5f4a and plans 98f649a70c6d forecast seven sets with archive and summary. | No change to measurement admission or reading. |

Both adopted. Twenty targeted tests passed.

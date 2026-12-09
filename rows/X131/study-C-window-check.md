# Part C (`longitudinal-calibration`): design check after Fix-21 and P0

Worktree `/tmp/claude-0/x131c/wt`, branch `claude/x131c-on21`, HEAD 63cffbec. Read: the driver, laws,
pilot, the P0 summary, the design test and `regenerate.py`. Also recomputed from the P0 chunks
(`/tmp/claude-0/x131c/p0run/chunks`, `archive-n2000/`, `archive-n4000/`) and from the CO2 probe
(`/tmp/claude-0/x131c/probe/co2.csv`). Design test: `tests/unit/test_longitudinal_calibration_design.py`,
30 passed. Nothing in the repository was changed.

**Verdict: no blocker.** Before `DECLARATION_PENDING` is cleared, three should-fix items need a decision
or a small change: the primary's bias (finding D1), the family pass probability that P0 implies
(B2), and stale text (E1 to E4).

---

## (a) Drift cells CF5d and CF5c at a larger n

**A1. Moving n is a sound response (note).** After Fix-21 the window is [0, 20] and the switch is at
day 10, the middle of the window. The shift is +d before the switch and -d after it, so a
proportional fit lands near the time-averaged coefficient. The global PIT then sees the misfit only
through timing inside the window. That gives a weak signal by construction, and a larger n is the
natural fix for a weak signal. The data are consistent with a small non-centrality that grows with
n. For CTn-c at 1.5, the rejection rate went 0.21 → 0.62 → 0.98 as n went 2000 → 4000 → 8000. For
CTn-d at 0.7 it went 0.51 → 0.925 as n went 2000 → 4000.

Moving n keeps the reviewed law and its P0 trail, and each selected rate has room to spare:

- CTn-d: 185/200, Wilson lower 0.88.
- CTn-c: 196/200, Wilson lower 0.95.

Even a true rate of 0.80 passes the gate at 1,000 keys with probability 0.97. Redesigning the law
would bring the signal back to first order at n = 2000. One example is a one-sided change
(β → β + d after day 10); another is a switch day off the window's centre. But a redesign needs a
new P0 and a new review, and it does not make the claim more valid. Demoting the cells to readings
would throw away a passable gate. Keep the move.

One wording issue. The driver docstring (line 74) and the `DRIFT_N` comment speak of "a coefficient
that changes sign at the switch day". At CTn-d 0.7, cause 1's coefficient of L goes 1.5 → 0.1 and
does not change sign. What changes sign is the shift (+d, then -d). Say "whose shift changes sign".

**A2. Non-monotone CTn-c power is a property of the alternative, not a defect (note, plus a
should-fix on the claim).** At n = 2000 the rates by drift were 0.21 / 0.12 / 0.08 / 0.05 (1.5 / 2.0
/ 2.5 / 3.0). At n = 4000 they were 0.43 / 0.62 / 0.61 / 0.30 (1.0 / 1.5 / 2.0 / 2.5).

- No reading is withheld in any group (`nan0` everywhere), so the drop is not an artefact of
  counting withheld readings as non-rejections.
- The censored share climbs from 0.22 at d = 1.5 to 0.36 at 2.5 and 0.44 at 3.0. That fits the
  docstring's mechanism: high-L units are censored before day 10, so fewer are left to show the
  misfit after it, and the proportional fit's average moves toward the early epoch.
- The null clocks of the n = 8000 cell stay at size: survival_step 5/200, visit_step 4/200. The
  misspecified clock's per-step reading is censoring_step at 15/200; it is a recorded reading, not
  a null.

The gated cell is not misleading as a test. It is misleading only if the claim generalises.

Remedy: the claim and the evidence page should say "detects this drift (d = 1.5 on the censoring
coefficient of L, switch at day 10) at n = 8000". They should not say "detects a time-varying
censoring effect", and nothing should be inferred about larger drifts. Publish the
n = 2000/4000/8000 curve as a P0 reading beside the cell.

## (b) The CO2 stop rule, and the pass probabilities

**B1. The diagnosis meets "diagnose before declaring" (note, plus a should-fix on wording).** The
probe re-read 130 of CO2's draws on the true curves, CO1-style:

- The engine and direct p-values have correlation 0.9993.
- The crosstab is 64/1/0/65: no non-rejection flips to a rejection.
- The median difference is -5e-5, and a Wilcoxon test of the paired differences gives p = 0.96.

So the engine's clock pass adds nothing, and the alarm belongs to the oracle statistic. Two
calibrations of the conclusion are needed:

1. The oracle global survival PIT on law CT is slightly liberal, not just "a high-rate sample". The
   pooled estimate is 233/4000 = 0.058, Wilson interval [0.0514, 0.0659], and its lower limit is
   above 0.05. CO1 alone is 169/3000 = 0.056, [0.049, 0.065]. CO1 is the unselected estimate,
   because the pool includes the 1,000 draws that triggered the alarm. Cite CO1 alone first.
2. At a true rate of 0.058, the screen's 1,000-key stop rule fires with probability 0.47. A firing
   was close to a coin flip, so it is no evidence of a mis-sized statistic above the gate.

Remedy: in the pilot docstring, replace "CO2 drew a high-rate sample of the oracle statistic" with
something like: "the oracle statistic's rate on law CT is about 0.056 to 0.058, above nominal but
within the gate (CO1 alone 0.056, Wilson upper 0.065); at that rate the 1,000-key screen fires with
probability about 0.47". Carry this into the evidence page as a reading of the global reading's size
on CT.

**B2. Pass probabilities at P0's rates (should-fix: record them and decide).** The CO2 global
survival reading at 3,000 keys passes with probability 0.959 at a true rate of 0.058 (0.953 at the
pooled 0.0583). I put P0's point rates into all 62 gated readings, using the selected candidates for
power and M4, and 0.995 for M1 to M3; the mutations read 100/100 on the windowed CF1 and LF1
screens. The family pass probability is then **0.89**. It is 0.888 if each power rate is replaced by
its Wilson lower limit. The readings that drive it:

| reading | rate | pass probability |
| --- | --- | --- |
| CO2 survival_global | 0.058 | 0.953 |
| LC survival_global | 0.057 | 0.971 |
| CO1 survival_global | 0.056 | 0.984 |
| CO1 visit_global | 0.056 | 0.989 |
| LO1 censoring_step | 0.055 | 0.991 |

Every power cell and M4 control passes with probability ≥ 0.9999.

The design docstrings and `test_the_family_wise_pass_probability` (> 0.95) quote nominal rates. At
the rates P0 actually shows, the chance that some oracle size cell goes red is about 11%, and under
the declared red-cell rule that red cell is a blocker for its statistic.

Remedy: the owner chooses one of two options before declaring.

- **Option A.** Accept and record about 0.89 in the driver docstring and the declaration.
- **Option B.** Raise the oracle cells' replicates before the declaration:
  - LO1, CO1 and LC to 6,000 costs about 1.2 CPU-h.
  - CO2 to 6,000 costs about 6.2 CPU-h.
  - Each oracle reading's pass probability at its P0 rate then rises to ≥ 0.9995.

Option B improves precision in both directions and leaves every gate where it is. But the pilot
docstring declared "no gate, count or law moves to make it pass", so Option B needs the owner's
explicit decision. It must not be taken silently.

## (c) The window's effect on other cells

**C1. CF2 to CF4, M2, M3C and M4 on the CT cells still show their target failures (note).** On the
windowed fits:

- CF2 (CT-d 1.0) 179/200, CF3 (CT-c 1.0) 176/200, CF4 (CT-v 0.4) 181/200.
- M2 and all three M3C clocks: 100/100 on the windowed CF1 screen.
- M3L and M1: 100/100.
- M4 on CF2 to CF4: baseline ≤ 3/200, permuted ≤ 12/200. The control gate's pass probability is
  ≈ 1.

Every CT key has visit cap 3 (3000/3000 across the CT groups), and the visit clock fires on 0.53
of the gaps inside the window, so M2 has plenty of reset gaps. Incidental: CT-d = 1.0 and CT-v = 0.4
are the registered law's own values, so CF2's and CF4's laws are law CT. Their misfit is purely the
omitted L. That is fine, but the evidence page should say it.

**C2. Follow-up past day 20 no longer matters (note).**

- CO1 truncates every clock at min(stop, 20) and fires only for stop ≤ 20.
- The engine fires a censoring only short of 20.
- With `end = inf` a tie at 20 has probability zero, so CO1, CO2 and CF1 agree.
- Rows per unit are bounded by VISITS + 1 = 4, so the unbounded follow-up costs nothing.

Keep `end = inf`. Restoring day 30 would change draws, though not readings, after P0.

## (d) The primary pilot's bias

**D1. Bias of -0.0028 (2 SE) at 200 keys (should-fix before declaring).** On the standardized scale
the gate actually reads, the empirical SD is 0.0193, so the bias is -0.144 SD with a 95% interval of
[-0.28, -0.006]. The margin is 0.25 SD, and with 1,000 replicates the 99% t interval has a half-width
of about 0.082 SD. So the primary passes the bias-equivalence gate only if the |standardized bias|
it observes is ≤ 0.168.

If the true bias is -0.144, the pass probability is **0.78**. At -0.12 it is 0.94; at -0.16 it is
0.61. Coverage (0.94 against a 99% Clopper-Pearson floor of 0.90) and the SE ratio (0.98 inside
[0.8, 1.2]) are not at risk.

A plausible source is the `LinearRegression` pseudo learner. It is a misspecified sequential
regression of survival on the history; the hazards and g are correctly specified. The estimate is
therefore consistent through g, but finite-sample remainder bias at n = 2000 is plausible. The truth
is not suspect: the design test recomputes it at 2e6 units, and `draw_ld` and `ld_risk` agree.

Remedy:

1. Top up PRIMARY on the pilot stream to 600 to 1,000 keys. That is about 0.5 to 1 CPU-h, at
   roughly 4.5 s per key.
2. If |standardized bias| stays at or above about 0.12, change the primary's (and LF1's)
   `pseudo_learner` to a better-specified one before declaring. A logistic regression on the
   pseudo-outcome, or main terms plus L², are candidates. The readings do not read the pseudo
   regressions, so this does not move any calibration cell.
3. Alternatively, record the expected pass probability with the declaration.

## (e) Stale text

**E1. `CT.end` docstring is stale (should-fix).** In `_longitudinal_calibration_laws.py` (`CT.end`)
it says "The engines fit each nuisance on all follow-up …". That is false since Fix-21. Rewrite it
as history: "Before Fix-21 the engines fit on all follow-up and the day-30 end entered the censoring
fit …; since the window it no longer enters, and the law keeps no end."

**E2. Driver `SIZE_REPLICATES` comment is stale (should-fix).** It says "the 30 size readings";
there are 36. The design test asserts 36. Also add the P0-rate family probability from B2.

**E3. `regenerate.py` "Scope" is stale (should-fix).** It says the readings are "… at n = 2000".
State that CF5d draws 4000, and CF5c, L1LD and L1CT draw 8000. When the declaration is cleared,
update the "Pending" paragraph too.

**E4. Driver docstring line 72 is imprecise (note).** "Every other cell draws n = 2000" reads as if
L1 also draws 2000; say "every cell but L1 and the drift cells". Also add CF5c's selected 0.98 at
n = 8000 (line 76 stops at n = 4000).

**E5. P0 summary gaps (note).**

- `seconds` is averaged per cell over all candidates. CF5d's 12.8 s includes the slower 1.4 and 1.8
  drifts; the selected 0.7 runs at about 9.3 s.
- PRIMARY's seconds are NaN, because `key()` writes NaN.
- The summary does not record each candidate's n.
- The stand-in check ran CF5d and CF5c at `study.N` = 2000, not at their declared n. That is
  harmless, since the equivalence is structural, but the pilot docstring should say so.

Optional: record n per law in `summarize`, and have `test_p0_fixes_the_effects_or_the_run_is_pending`
assert that the selected candidate's n equals the cell's n.

**E6. `DECLARATION_PENDING` (pending).** The text still names P0. It is the item to clear once (d)
and (b) are settled.

## (f) Budget and shards

From P0's per-key seconds, using the selected candidate's time for CF5d:

| cell | estimate |
| --- | --- |
| L1LD (n = 8000) | about 26 s per key, extrapolated: 5.4× LF1, the CT ratio for 4× n. Not timed. |
| L1CT | about 22 s per key, CF5c's time |
| primary | about 4.5 s per key |

Total ≈ **182,000 CPU-s ≈ 51 CPU-h**. The largest cells:

| cell | CPU-h |
| --- | --- |
| CO2 | 6.2 |
| CF5c | 6.0 |
| LF5 | 5.9 |
| LF1 | 4.1 |
| LF6 | 3.8 |
| L1LD | 3.6 |
| CF1 | 3.3 |
| L1CT | 3.0 |
| CF5d | 2.6 |

These timings come from a shared machine, so they probably overstate the cost; the per-key tails
are heavy (CTn-d's mean is about 1.3× its median).

`ShardedRun` gives shard i the i-th contiguous third of every cell, so `--shard 1/3`, `2/3` and
`3/3` are balanced at about 16.5 CPU-h each; shard 3 also carries the primary, about 1.25 CPU-h.
At 16 jobs per shard that is about 1.1 h of wall time; at 8 jobs about 2.1 h.

Remedy (note):

- Time five L1LD keys at n = 8000 first: it is the one unmeasured cell.
- Check the memory of a concurrent CT fit at n = 8000 before setting `--jobs`.
- Option B in B2 would add about 7.4 CPU-h, all of it in shards already balanced by the block split.

## (g) What blocks clearing `DECLARATION_PENDING`

Nothing is a blocker. Clear it after three things:

1. Settle D1: top up the primary and change the pseudo learner if needed.
2. Record the B2 choice: Option A with 0.89 stated, or Option B by the owner's decision.
3. Fix E1 to E3 and the B1 wording.

Then rerun the design test and `nox -s docs` if the evidence page changes.

## Remediation (row thread, 2026-12-07; declared at b07f56f7 on `claude/x131c-declared`)

| finding | action |
| --- | --- |
| A1, A2 | Kept CF5d at n = 4000 and CF5c at n = 8000 (`DRIFT_N`). The driver docstring narrows the drift claim to the window and records CTn-c's non-monotone power as a property of the alternative; P0 picked CTn-c 1.5 from the 1.5/2.0 candidates. |
| B1 | The pilot docstring states the CO2 diagnosis as the oracle statistic's own draw (p-value correlation 0.9993 between the screen and the reading), not an engine defect. |
| B2 | Option B: every oracle cell (LO1, CO1, CO2, LC) draws 6,000 (`ORACLE_REPLICATES`), so the family's pass probability no longer rests on a 0.89 single gate. About 7.4 CPU-h added. |
| C1, C2 | Notes; no change. |
| D1 | The primary was topped up to 1,000 keys in P0: bias 0.00025, coverage 0.951, SE ratio 1.01. The learners stay. |
| E1 to E4 | `CT.end` docstring, the `SIZE_REPLICATES` comment (36 readings), `regenerate.py` Scope and the "every other cell" line are fixed. |
| E5 | P0 summary records the archives, the primary on 1,000 keys and the CTn-c candidates. |
| E6 | `DECLARATION_PENDING` cleared. |
| (f) | Keys per shard: 16,340, 16,331 and 17,329 (shard 3 carries the 1,000 primary fits); about 58 CPU-h with option B. A smoke (`--replicates 2`) ran every cell to the end at about 1.3 GB peak. |

The design test passes (30 tests) at the pin.

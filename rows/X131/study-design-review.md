# X131 study design review (survival-calibration-continuous, declaration beb6c286a)

Opus medium, 2026-12-02. **Verdict: fix then run.**

Confirmed: laws (t80, event/censored/beyond shares of all 9 declared laws match exactly; oracle
uses true all-cause S and G at min(T, u_M)); switch sizes (limit-fit λ 23.4 to 24.2; P0 NPH 0.87,
CW 0.96; at R = 1000 a true power ≥ 0.82 passes the 0.75 floor with probability > 0.9998);
primary truth −0.125039 (2M-row MC −0.12505, sign and label match the engine); primary needed by
`ShardedRun` (X130 precedent), pass probability 0.997 at coverage 0.945, 0.978 at 0.94;
family-wise: F about 1, six O gates 0.980 (0.959 at P0's C rates), power and M1 about 1, record
about 0.94 to 0.98; seeds 2026120231/2026120232 unique, 107,692 sample seeds distinct; no reading
withheld in P0, fewest groups Ch survival (median 5, df 4), CW censoring df 8; M1 smoke p = 0 on
both runs; shards 12,250 / 13,250 keys, checkpoint names match `sharded_run.py`; brief mechanics
match guide/studies.md except m3.

**Major M1.** The gated primary has no declared red-cell reading, and the plan does not declare it.
Fix: plan rev 8 adds it with its own reading; same line in the driver and regenerate docstrings;
brief to the new commit.

**Minor.** m1: D4/D6 no P0 power read (smoke 15/16, 16/16); record it. m2: family-wise figure
pessimistic; print the realistic one. m3: runner B's setup leaves no upstream, so the run guard
refuses; use `--track`.

**Nits.** regenerate.py "per fit on one core" vs brief "4-vCPU at 4 jobs"; 32-bit `fit_seed`
gives about 3% chance of a shared fold seed among 16.5k fits (harmless, data differ); F gates
cannot see a moderate anti-conservative defect (fitted sizes ~0.015), O cells bind; docs say so.

## Remediation

| finding | action |
| --- | --- |
| M1 | adopted: plan rev 8 "Primary phase" with its red reading; driver and regenerate docstrings (cleverly-tmle 703e410d); brief at 703e410d |
| m1 | adopted: plan rev 8 and progress.md cite the smoke |
| m2 | adopted: plan rev 8 "Family-wise pass, realistic" |
| m3 | adopted: the row thread pushed `claude/x131-declared` at 703e410d; both runners `checkout -B ... --track` |
| nit 1 | adopted (regenerate.py wording) |
| nit 2 | no change (harmless; recorded here) |
| nit 3 | adopted in plan rev 8; the docs line lands with registration |

# X395 design review of static-arm-rr-interval

Independent review of `tests/studies/static_arm_rr_interval.py` at `71983abf`, 2026-12-31. **Verdict: queue as is.** 0 blockers, 0 should-fix, 1 nit.

My probe ([design.py](evidence-review/build/design.py)) fits the study's own laws on a fresh root (39570277), recomputes the limits from the plan's formula, and reads the same fits by seven other rules. No draw of root 395701 was made. The library's limits equal my formula within 2e-15 on all 3,162 shown fits, and the switch agrees on every fit.

| law (fits) | today | the rule | limits of the gates |
| --- | --- | --- | --- |
| primary (1,000) | .922, above .071 | .980, above .013, log length +16.3%, rescues .058 | hits ≥ .931, each side ≤ .048, length ≤ +25%, rescues ≥ .0375 |
| median (400) | .908, above .090 | .970, above .028, rescues .063 | same, without length |
| fixed (800) | .860, above .105 | .965, above 0, rescues .105 | same, without length |
| ordinary (1,000) | .964, above .031 | identical, 0 switches, 5 lost | exposure ≤ .023 |

| wrong rule | first gate that fails |
| --- | --- |
| no widening | coverage and above, three laws; rescues |
| other side widened | coverage and above, three laws; rescues |
| switch on the sign of a only | same as no widening |
| a third of the widening | rescues, primary .026 and median .033; above, median .058 |
| both sides widened | length, primary +32.6% |
| wider t of the first plan | length, primary +29.7% |
| always on | ordinary exposure (forced control, 100%) |

- **Law.** The truth is p1/p0 exactly, because W affects neither arm nor outcome. The logistic regressions contain the truth.
- **Pass probability.** I recomputed the design test's bounds: ≥ .9999993 at the pilot rates, ≥ .99979 at the conservative ones. My draws agree with the pilots: rescues .058 against .074 (primary) are the largest gap and still leave the gate far away.
- **Losses** count as misses on both sides of the reading, and a failed fit is a lost row. The scorer refuses missing, repeated and smoke rows.
- **Reds.** Declared in plan section 5: diagnose, never change a gate, seed or size.
- **Learners.** No cell gates or labels a learner.
- **Nit.** The rows hold no standard error and no acceleration, so a later reading of another cutoff needs the fits again, about 1.4 CPU-hours. No change asked.

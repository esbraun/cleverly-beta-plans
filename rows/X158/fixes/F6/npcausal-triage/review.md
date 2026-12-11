# Opus medium review of the npcausal triage plan (Rev 1), 2026-12-11

Verdict: approve the diagnosis; approve with changes; do not approve the fixed 0.999 cap.

1. Asymptotics wrong: a fixed 0.999 quantile trims ~n/1000 rows, the cap tends to the population
   0.999 quantile (a constant), and the estimator solves E[H_c (Y - Q)] = 0, a bias
   E[(H - H_c)(Q0 - Q-hat)] first order in the outcome error at every n. Double robustness on the
   Q side is lost. `longitudinal/ratio_trim.py` already demotes a binding trim to
   `trimmed_ratio_plugin`. The cap moves ordinary fits too (rep 103: 0.010, a third of an SE).
2. Better: a vanishing (Lindeberg-type) cap, c_n = sqrt(tau n E_node[H^2]) with tau = 1, binding
   with probability -> 0 under finite E[H^2]; bias o(1)*o(1). Report binding count and cap per pair.
3. Negative H (local-linear boundary kernel) is not covered: cap |H|, keep sign.
4. SE side not measured: probe SE ratio and coverage with the IC capped before regenerating.
   The linearisation fails in the bad reps; the SE is not simply blind.

Answers: IC uses capped H with centring c = Pn omega H_c r. Apply the same rule to every path with
the same weighted fluctuation; count binding fits on committed MSM and acceptance seeds; if none
bind, declare result-neutral in tests/canonical/provenance-revisions.md. Witnesses: planted row;
no-op bitwise; negative-H boundary row; uncapped-IC must fail; per-cell cap (pooled must fail) and
survey weights; tiles bitwise equal to target_pair. Study: binding share falls with n; paired bias
in the misspecified-Q cell.

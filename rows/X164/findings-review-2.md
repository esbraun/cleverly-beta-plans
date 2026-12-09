# X164 findings review 2 (scale, F6)

Opus 5.5 medium, 2026-12-09, on the uncommitted F6 and rows/X136, rows/X137 audit-evidence-X164.md
against the ladder-A/B/C records. Verdict: approve with fixes. All applied in the same plans PR:

1. Width: 415 columns come from one-hot `category` baseline covariates (355 + 50 + 10), not from
   repeated-outcome nodes; X163's LTMLE route used codes, so the routes are not comparable on
   width.
2. Two parts: about 4.6 copies plus about 0.40 GB that does not scale with p; the fixed part sets
   the p20 breach.
3. Copy counts on warm medians (5.4 to 6.3; p20 8.4; p300 5.0), maxima labelled.
4. Overhead line read at R0 (399 s against 1,585 s); fitted exponents quoted.
5. Peak GB in 10^9 bytes throughout.
6. The `n_jobs=4` memory estimate marked as an estimate; the cell recorded as a coverage gap.
7. tl4's +46% overhead is not explained by the slower host; left unresolved.
8. Default library: not attempted at R1; folded into X163-F10 (owner X138).

Severity major and owner X137 (X136 for `n_jobs`) stand; the guard refusal is not a finding.

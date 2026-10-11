"""Restructure the theorem.md missing-outcome paragraph into STE-sized parts."""

from pathlib import Path

p = Path("docs/technical-reference/dr-tmle/theorem.md")
s = p.read_bytes().decode("utf-8")
start = s.index("The statements above are for complete data. With `delta=`")
end = s.index("bias.\n", start) + len("bias.\n")
new = """The statements above are for complete data. With `delta=`, the declaration supplies the treatment
mechanism `g_A` only, and the fit still estimates the observation mechanism `g_Delta`. The table
gives what follows for the randomized missing-outcome route.

| question | answer |
| --- | --- |
| the remainder with a wrong outcome regression | linear in the error of `g_A g_Delta`, not a product of two errors. The term sits in the step at equation (21) of the proof in Díaz and van der Laan (2017), Appendix A.1. A known `g_A` does not remove it, because `g_Delta` is estimated |
| the measured effect | a project audit simulated a known `g_A`, a wrong outcome regression and a slowly converging `g_Delta`. Coverage fell to 0.85 at n = 16,000, and the bias grew with n |
| when the interval is established | when the outcome regression and `g_Delta` are both consistent |
| what a declared `g_A` alone gives | no established interval. This is a gap in the theory, not in the evidence |
| `n_bootstrap=` | refused on a guarded fit. A full-refit bootstrap resamples the same estimator, so its range would carry the same bias |
"""
s = s[:start] + new + s[end:]
p.write_bytes(s.encode("utf-8"))
print("ok")

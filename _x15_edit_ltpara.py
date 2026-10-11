from pathlib import Path
p = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15/docs/technical-reference/longitudinal-tmle.md")
s = p.read_text(encoding="utf-8")
old = """states the double robustness. Their Section 4, page 19, states the curve at $g_n=g_0$. Petersen et
al. (2014),
Appendix B, Corollary 1, give the identity $-P_0D^*(Q,g_0)=\Psi(Q)-\psi_0$. With the treatment
declared and the censoring estimated, the usual double-robust conditions apply to the censoring
factor alone. That is the common SMART analysis.
"""
new = """states the double robustness. Their Section 4, page 19, states the curve at $g_n=g_0$. Petersen et
al. (2014), Appendix B, Corollary 1, give the identity $-P_0D^*(Q,g_0)=\Psi(Q)-\psi_0$.

With the treatment declared and the censoring estimated, the usual double-robust conditions apply
to the censoring factor alone. That is the common SMART analysis.
"""
assert s.count(old) == 1
s = s.replace(old, new)
p.write_bytes(s.encode("utf-8").replace(b"\r\n", b"\n") if False else s.encode("utf-8"))
print("ok")

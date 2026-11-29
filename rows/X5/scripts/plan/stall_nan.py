"""Replay one IPSI pilot replicate under the engine solver and report the first tilt whose solved
score is not finite, with the failure codes of the solves around it.
Usage: POP_TILT=engine stall_nan.py <law> <cell> <seed> <rep> <passes>"""
import sys, numpy as np, pop, ownsd
v, cell, seed, rep, P = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
F = ownsd.LawF(v); Lg = pop.law_S(v); co = ownsd.glm_coefs(Lg)
tags = cell.split("+"); pk = next((t for t in tags if t.startswith("p")), "pc")
rng = np.random.default_rng(seed)
for r in range(rep + 1):
    dd = F.draw(ownsd.N, rng); nu = F.truth_arrays(dd)
for t in tags:
    if not t.startswith("p"):
        nu = ownsd.apply_version(nu, t, dd, co, F.hasZ)
names = ("g", "ubar", "q", "b") if F.hasZ else ("g", "ubar", "b")
with np.errstate(all="ignore"):
    _, it = ownsd.ipsi_est(dd, nu, pk, F.hasZ, max_pass=P)
S, N, Fl = np.array(pop.TILT_SCORES), pop.TILT_NEWTON, pop.TILT_FAIL
bad = np.flatnonzero(~np.isfinite(S))
print(f"{v} {cell} seed {seed} rep {rep}: {it + 1} passes, {len(S)} solves, {len(names)} per pass")
if bad.size:
    i = bad[0]
    for j in range(max(0, i - 6), min(len(S), i + 3)):
        print(f"  pass {j // len(names)} {names[j % len(names)]}: score {S[j]:.2e}, Newton steps {N[j]}, failure {Fl[j]}")
else:
    print("  every solved score finite; largest over the last pass", S[-len(names):].max())

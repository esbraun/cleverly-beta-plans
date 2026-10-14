"""New finding: the pooled n rule (and clause (d)) under a bias confined to one or two cells.

For each true pattern, report P(rule fires) on a 2,000-draw pilot, and P(the primary bias
gate fails at R = 2,400 | rule does not fire).  Also a candidate per-cell clause: fire when
any cell's pilot |bias| exceeds 0.13 (the per-cell bias at which the family-wise bias share
holds at 2,400), and its zero-bias false-fire rate.
"""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-claude/fcb0e0b2-2b05-54d9-a2f7-87aa224bfcaa/scratchpad/x32b-confirm/scripts")
import numpy as np
import rev2_rules as R

print("bias_pass at R=2400:", {b: round(float(R.bias_pass(np.array(b), 2400)), 4) for b in (0.10, 0.127, 0.15, 0.18, 0.20, 0.22, 0.25)})
# the per-cell bias at which 30 cells pass jointly with 0.99165 at R = 2,400
for cells in (26, 30):
    per = R.PRIMARY_BIAS_PASS ** (1 / cells)
    lo, hi = 0.0, 0.25
    for _ in range(60):
        mid = (lo + hi) / 2
        (lo, hi) = (mid, hi) if R.bias_pass(np.array(mid), 2400) >= per else (lo, mid)
    print(f"{cells} cells: common per-cell bias bound at the share = {lo:.4f}")

def sim(corr, pattern, sims=4000, seed=3, pilot=2000, per_cell=None):
    rng = np.random.default_rng(seed)
    ch = np.linalg.cholesky(corr + 1e-12 * np.eye(len(corr)))
    noise = corr / pilot
    fire = fire_pc = 0
    red_given_quiet = []
    truth = [np.zeros(len(corr)), np.zeros(len(corr))]
    for i, b in pattern:
        truth[0][i] = b
    for _ in range(sims):
        vals = [t + ch @ rng.standard_normal(len(corr)) / np.sqrt(pilot) for t in truth]
        f = R.rule_probability(vals, [noise, noise], 2400) < R.PRIMARY_BIAS_PASS
        fire += f
        if per_cell is not None:
            f2 = f or max(np.max(np.abs(v)) for v in vals) > per_cell
            fire_pc += f2
        if not f:
            red_given_quiet.append(1 - np.prod([np.prod(R.bias_pass(t, 2400)) for t in truth]))
    out = f"P(fire) {fire/sims:.3f}"
    if per_cell is not None:
        out += f"; with per-cell clause |b| > {per_cell}: {fire_pc/sims:.4f}"
    if red_given_quiet:
        out += f"; P(bias gate red at 2,400 | quiet) {np.mean(red_given_quiet):.3f}"
    return out

for name, corr in (("IPSI", R.ipsi_correlations(R.IPSI_PRIMARY)), ("SDR", R.sdr_correlations(R.SDR_PRIMARY))):
    print(f"--- {name} primary, 2 scenarios, pilot 2,000")
    print("  zero bias:", sim(corr, [], sims=20000, per_cell=0.13))
    for pat, label in (([(0, 0.20)], "one cell 0.20"), ([(0, 0.18)], "one cell 0.18"),
                       ([(0, 0.20), (1, 0.20)], "two cells 0.20"), ([(0, 0.15)], "one cell 0.15")):
        print(f"  {label}:", sim(corr, pat, per_cell=0.13))

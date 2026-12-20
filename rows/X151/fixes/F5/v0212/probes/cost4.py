"""Block C re-cost (M3-1) from the measured per-fit times of timing4.txt (this machine).

Main fit (s): in_sample 0.021, stacked / d5 / fixed_bounds 0.035, fold 0.043, drtmle_known 0.75 on a
plain law; on a strata law per option: in_sample 0.050 / 0.066 (known / estimated), stacked 0.075 /
0.105, drtmle_known 3.56. A variant replay re-runs targeting, calibration and the interval: taken
as 0.6 x the main fit (measured targeting share 0.09-0.31 plain, 0.46-0.62 strata). Known-g
families take no replay (known_check.py: the calibration does not touch a declared mechanism), so
drtmle_known costs one fit a draw. Estimated families replay raw, k1, k5 and k10 (k20 is the fit).
Point-estimands share3 and share/crd laws: the study's pilot-timing.csv per-draw medians (2.0 and
1.1 s over every family), times 1.36 for this machine (strata: 3.87 s measured against 2.85 s in the
pilot), plus replays.
"""
R = 1200; REP = 4; RF = 0.6
def fam(main, est): return main + (REP * RF * main if est else 0.0)
def arm(J):  # nine arm families on a plain law, by the arm-means ladders
    s = 0.0
    if J >= 6: s += fam(0.021, 1) + fam(0.021, 0)          # in_sample
    s += fam(0.035, 1) * 2 + fam(0.035, 0) * 2             # stacked, stacked_d5
    if J >= 8: s += fam(0.043, 1) + fam(0.043, 0) + 0.75   # fold, drtmle_known
    return s
def stacked6(fb=True):
    return fam(0.035, 1) * 2 + fam(0.035, 0) * 2 + (fam(0.035, 1) * 2 if fb else 0.0)
JS = (4, 6, 8, 9, 10, 15, 20, 30)
Ca = 2 * R * sum(arm(J) + stacked6() for J in JS) / 3600
Cb = 2 * R * sum(arm(J) for J in JS) / 3600
strata_tmle = 2 * (fam(0.050, 0) + fam(0.066, 1) + fam(0.075, 0) + fam(0.105, 1))   # both options
JC = (6, 8, 10, 15, 20, 30, 39)
C_strata_tmle = 2 * R * len(JC) * strata_tmle / 3600
C_strata_dr = 2 * 600 * 4 * 2 * 3.56 / 3600          # dev only, J in {8, 10, 20, 39}, both options
C_share3 = 2 * R * len(JC) * (2.0 * 1.36 + 0.3) / 3600
C_sharecrd = 3 * R * len(JC) * (1.1 * 1.36 + 0.3) / 3600
Cc = C_strata_tmle + C_strata_dr + C_share3 + C_sharecrd
Ce = R * (sum(arm(J) for J in (6, 10, 20, 36, 39, 40, 44)) + 1800 / R * arm(6)) / 3600
Cd, Cf = 1.0, 0.2
print(f"C-a {Ca:.1f}  C-b {Cb:.1f}  C-c {Cc:.1f} (strata TMLE {C_strata_tmle:.1f}, strata DRTMLE {C_strata_dr:.1f}, share3 {C_share3:.1f}, share/crd {C_sharecrd:.1f})  C-d {Cd}  C-e {Ce:.1f}  C-f {Cf}")
C = Ca + Cb + Cc + Cd + Ce + Cf
print(f"C total {C:.1f}")
fb = 2 * R * len(JS) * (stacked6() - stacked6(False)) / 3600
j30 = 2 * R * (arm(30) + stacked6()) / 3600 + 2 * R * arm(30) / 3600
j39 = 2 * R * (strata_tmle + 2.0 * 1.36 + 0.3) / 3600 + 2 * 600 * 2 * 3.56 / 3600
sh3 = 2 * R * (len(JC) - 1) * (2.0 * 1.36 + 0.3) / 3600
steps = [("share/crd laws", C_sharecrd), ("fixed_bounds", fb), ("J=30 in C-a/C-b, J=39 in C-c", j30 + j39), ("share3 laws", sh3)]
left = C
for n, v in steps:
    left -= v; print(f"descope {n}: -{v:.1f} -> C {left:.1f}")

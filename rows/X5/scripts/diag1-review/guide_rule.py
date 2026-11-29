"""The guide's finite-sample-red condition on the 4,000-draw extended calibration pilot rows:
99% interval of the SE ratio contains 1, and coverage consistent with 0.95 (99% binomial)."""
import csv, math
z = 2.5758
for r in csv.DictReader(open("pilots/static-1/mediation_static_pilot_calibration_extended.csv")):
    R, rho, sd, cov = int(r["draws"]), float(r["se_ratio"]), float(r["se_ratio_bootstrap_sd"]), float(r["coverage"])
    ci = (rho - z * sd, rho + z * sd); cz = (cov - 0.95) / math.sqrt(0.95 * 0.05 / R)
    ok_rho = ci[0] <= 1 <= ci[1]; ok_cov = abs(cz) <= z
    run_pass = 0.93 < ci[0] and ci[1] < 1.07 and 0.92 < cov - z * math.sqrt(cov*(1-cov)/R) and cov + z * math.sqrt(cov*(1-cov)/R) < 0.98
    if not (ok_rho and ok_cov) or not run_pass:
        print(f"{r['law']:6s} {r['label']:8s} ratio {rho:.3f} 99% [{ci[0]:.3f},{ci[1]:.3f}] contains1={ok_rho} cov {cov:.4f} z {cz:+.1f} consistent={ok_cov} | would pass the run's bands at this reading={run_pass}")

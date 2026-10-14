"""Section 5.8: compute budget of rev 2.1, from timing_rev2.out and the rev 2.1 planning sizes.

Times are single-thread seconds for one fit of every cell (timing_rev2.py).  Sizes are the
planning sizes of allocation.py (X32a pilots as proxies); the rules set the final counts.
Fits per replicate follow section 5: one fit per arm; a necessity control written without
cleverly costs nothing; an end-of-study control of the absorbing reading costs one fit per
horizon.  Each family draws its own stream, so no fit is shared between families.
"""
T = {}
for line in open(__file__.rsplit("/", 1)[0] + "/timing_rev2.out"):
    kind, n, folds, q, sec = line.split()
    T[(kind, int(n), int(folds), q)] = float(sec.rstrip("s"))

sdr = lambda n, f=1, q="backoff": T[("sdr", n, f, q)]
ipsi = lambda n, f=1, q="backoff": T[("ipsi", n, f, q)]

PRIMARY_R = 2_400
SDR_CAL_R, IPSI_CAL_R = 7_200, 8_800
PILOT = 2_000
CAL_PILOT = 8_000  # P2 and P5, rev 2.1: calibration_cap.py
SDR_FAMILIES = {  # family: (planning size, seconds per replicate)
    "C2 double_robustness": (1_800, 3 * sdr(2000)),
    "correction_necessity": (2_200, sdr(2000)),
    "C7 rule_necessity": (3_200, 2 * sdr(2000)),
    "N1 (n = 8,000)": (4_000, 3 * sdr(8000)),
    "N2": (1_600, 2 * sdr(2000)),
    "N3 (n = 8,000)": (1_600, 2 * sdr(8000)),
}
IPSI_FAMILIES = {
    "single_robustness": (2_200, ipsi(2000)),
    "N1 (n = 8,000)": (4_000, 3 * ipsi(8000)),
    "N2 (n = 8,000)": (1_600, 2 * ipsi(8000)),
}
h = lambda seconds: seconds / 3600.0

rows = []
# SDR
prim = sdr(12000, 1) + sdr(12000, 5)
cal = sdr(8000, 1) + sdr(8000, 5) + sdr(8000, 5, "boosted") + sdr(8000, 1)  # C1, C3, C5, C6
small = 2 * sdr(2000)
fam = sum(c for _, c in SDR_FAMILIES.values())
rows += [
    ("SDR", "P1 cleverly side, 2 scenarios", h(PILOT * prim)),
    ("SDR", f"P2 calibration arms C1, C3, C5, C6, {CAL_PILOT} draws", h(CAL_PILOT * cal)),
    ("SDR", "P3 every property family", h(PILOT * fam)),
    ("SDR", f"primary, cleverly side, R = {PRIMARY_R}, n = 12,000", h(PRIMARY_R * prim)),
    ("SDR", f"C1, C3, C5, C6 at R = {SDR_CAL_R}", h(SDR_CAL_R * cal)),
    ("SDR", "small_sample_calibration, 2,000", h(2000 * small)),
    ("SDR", "property families at planning sizes", h(sum(r * c for r, c in SDR_FAMILIES.values()))),
]
# IPSI
iprim = ipsi(8000, 1) + ipsi(8000, 5)
ical = ipsi(8000, 1) + ipsi(8000, 5) + ipsi(8000, 1)  # C1, C3, C6
ifam = sum(c for _, c in IPSI_FAMILIES.values())
rows += [
    ("IPSI", "P4 primary, 2 scenarios", h(PILOT * iprim)),
    ("IPSI", f"P5 calibration arms C1, C3, C6, {CAL_PILOT} draws", h(CAL_PILOT * ical)),
    ("IPSI", "P6 every property family", h(PILOT * ifam)),
    ("IPSI", f"primary, R = {PRIMARY_R}, n = 8,000", h(PRIMARY_R * iprim)),
    ("IPSI", f"C1, C3, C6 at R = {IPSI_CAL_R}", h(IPSI_CAL_R * ical)),
    ("IPSI", "C5 (reported) and small_sample_calibration, 2,000 each", h(2000 * (ipsi(8000, 5, "boosted") + 2 * ipsi(2000)))),
    ("IPSI", "property families at planning sizes", h(sum(r * c for r, c in IPSI_FAMILIES.values()))),
]
for study in ("SDR", "IPSI"):
    total = 0.0
    for s, item, cpu in rows:
        if s == study:
            print(f"{study} | {item} | {cpu:.1f} CPU-h")
            total += cpu
    print(f"{study} total | {total:.1f} CPU-h")
print(f"contingency: IPSI primary n rule fires once (n = 16,000): P4 repeat + primary = "
      f"{h((PILOT + PRIMARY_R) * (ipsi(16000, 1) + ipsi(16000, 5))):.1f} CPU-h in place of {h((PILOT + PRIMARY_R) * iprim):.1f}")
print(f"contingency: SDR primary n rule fires once (n = 24,000, linear in n from 12,000): "
      f"{h((PILOT + PRIMARY_R) * 2 * prim):.1f} CPU-h in place of {h((PILOT + PRIMARY_R) * prim):.1f}")
print(f"contingency: the calibration rule reaches its cap (R = 50,000): IPSI C1, C3, C6 "
      f"{h(50_000 * ical):.1f} CPU-h in place of {h(IPSI_CAL_R * ical):.1f}; SDR C1, C3, C5, C6 {h(50_000 * cal):.1f} in place of {h(SDR_CAL_R * cal):.1f}")
print(f"fallback (section 10): PR C re-runs the SDR primary Python phase, {h(PRIMARY_R * prim):.1f} CPU-h")
print(f"registration (PR C), owner's machine: {PRIMARY_R} replicates x 18 lmtp calls x 1 to 3 s = "
      f"{h(PRIMARY_R * 18 * 1):.0f} to {h(PRIMARY_R * 18 * 3):.0f} CPU-h, plus P0 (5 replicates) and G1r (20 per scenario)")
print("rev 1 for comparison: about 69 CPU-h of Python (rev 1 section 5.8)")

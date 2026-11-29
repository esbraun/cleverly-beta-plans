"""Plan rev 7, 5.1 fixed path: does it terminate within R_max when the extended pilot raises s?

s = max(0.003, largest per-cell refused share in the design test's pilots, extended pilots
included).  The path picks drivers at the engine-pilot s, extends them, then reads only drivers
(step 3).  This script takes family7.py's functions, picks drivers at s0, and asks whether the
family with *every* driver read still passes at R_max when the extended pilot moves s to s1.
Scenarios shift some IPSI h-cell ie rows (engine pilot reads them higher than the plan's pilots).
Usage (from rows/X5/scripts/plan): python ../review7/r7_share_update.py"""
import os
src = open("family7.py").read().split("IPSI_RMAX, STATIC_RMAX")[0]
exec(src)
ipsi, nc = ipsi_rows()
RMAX = 5600
CLIFF = ("S", "h1+r1", 4)
vals = dict((k, b) for k, b, _ in ipsi)
# the five h-cell ie rows of the plan's pilots with the largest |mean|
top = sorted(((abs(b), k) for k, b, _ in ipsi), reverse=True)[:6]
print("largest |mean| rows:", [(k, round(vals[k], 3)) for _, k in top])

def scenario(name, shift, s0, s1):
    rows = [(k, (vals[k] - shift[k] if vals[k] < 0 else vals[k] + shift[k]) if k in shift else vals[k], 1000)
            for k, _, _ in ipsi]
    d = declared(rows)
    R0 = smallest_R([(b, rp) for _, b, rp in d], nc, s0, RMAX)
    if R0 is not None:
        print(f"{name}: passes at s0={s0} with R {R0}, no path"); return
    drivers, ok = greedy(d, {k for k, *_ in d}, nc, RMAX, s0)
    rest = [(b, rp) for k, b, rp in d if k not in drivers]
    print(f"{name}: s0={s0} drivers {drivers}; family without every driver at R_max:"
          f" {family(rest, nc, RMAX, s0):.4f} at s0, {family(rest, nc, RMAX, s1):.4f} at s1={s1};"
          f" smallest R at s1 without every driver: {smallest_R(rest, nc, s1, 40000)}")

# Cliff row at 0.150 and the next three h-cell ie rows each read 0.03 higher.
others = [k for _, k in top if k != CLIFF][:3]
scenario("cliff 0.150", {CLIFF: -0.035}, 0.003, 0.005)
scenario("cliff 0.150 + 3 rows +0.03", {CLIFF: -0.035, **{k: 0.03 for k in others}}, 0.003, 0.005)
scenario("cliff 0.150 + 3 rows +0.03", {CLIFF: -0.035, **{k: 0.03 for k in others}}, 0.003, 0.004)
scenario("cliff 0.160 + 3 rows +0.02", {CLIFF: -0.025, **{k: 0.02 for k in others}}, 0.003, 0.004)

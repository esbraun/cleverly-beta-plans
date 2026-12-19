import json, os
OUT = "/tmp/wt-plans-9z/rows/X142/remaining/H/run/out"
def rec(i):
    p = f"{OUT}/{i}.jsonl"
    rows = [json.loads(l) for l in open(p)]
    return rows[-1]
for est, dens in [("mtp","binned"),("sdr_mtp","binned"),("mtp","index"),("sdr_mtp","index")]:
    a60 = rec(f"t-{est}-{dens}-T4-w60-B40"); a17 = rec(f"t-{est}-{dens}-T4-w17-B40")
    b60 = rec(f"w-{est}-{dens}-w60-B40"); b17 = rec(f"t-{est}-{dens}-T2-w17-B40")
    def pb(r): return r["counts"]["bins"]
    r4 = (a60["peak"]-a17["peak"]); r2 = (b60["peak"]-b17["peak"])
    r4b = a60["peak"]/pb(a60) - a17["peak"]/pb(a17); r2b = b60["peak"]/pb(b60) - b17["peak"]/pb(b17)
    print(est, dens, "bins T4", pb(a60), pb(a17), "T2", pb(b60), pb(b17),
          f"rise T4 {r4/2**20:.0f} MiB T2 {r2/2**20:.0f} MiB raw ratio {r4/r2:.2f}; per-bin ratio {r4b/r2b:.2f}",
          "->", "TpB" if r4b > 1.5*r2b else "pB")

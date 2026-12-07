"""X151-F1 rev 3: the fewlarge edge at curve ICC 0.1 to 0.3, chosen rule against Krho and KA (R = 16,000)."""
import sys, zlib, numpy as np
from cand3 import one
from mut3 import reading
R = int(sys.argv[1])
for d, law, rho in [("fewlarge", "mean", 0.1), ("fewlarge", "mean", 0.2), ("fewlarge", "mean", 0.3),
                    ("fewlarge", "ctb", 0.25), ("giant0.3", "mean", 0.2), ("lnorm1_J30", "mean", 0.25), ("tenlarge", "mean", 0.25)]:
    res = [one(d, law, rho, (zlib.crc32(f"e3{d}{law}{rho}".encode()) * 100000 + i) % 2**32) for i in range(R)]
    res = [r for r in res if r is not None]
    out = []
    for V, K in [("V3a", "Ktest_css"), ("V3a", "Krho_css"), ("V3a", "KA_css")]:
        sh, cv, ra = reading(res, 9, V, K, True)
        out.append(f"{K[:-4]} sup {sh:.2f} cov {cv:.3f} r {ra:.3f}")
    print(d, law, rho, " | ".join(out), flush=True)

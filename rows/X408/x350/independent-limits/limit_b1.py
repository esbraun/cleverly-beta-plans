"""The new B1 of limits-2.md. limit_b1.py <hazard|iterated_mean> main1.jsonl main2.jsonl prototype.jsonl"""
import json, sys
model = sys.argv[1]; A, B, C = ([json.loads(x) for x in open(p)] for p in sys.argv[2:5]); T = ("causes", "any")
def gap(a, b):
    out = [0.0]
    for t in T:
        if not isinstance(a[t], dict) or not isinstance(b[t], dict): out.append(0.0 if a[t] == b[t] else float("inf")); continue
        for k in a[t]:
            if "regimen[" not in k: continue
            for j in (0, 1):
                d = abs(a[t][k][j] - b[t][k][j]) / (a[t][k][1] or 1); out.append(d if d == d else float("inf"))
    return max(out)
label = lambda a, b: any(isinstance(a[t], dict) and isinstance(b[t], dict) and a[t][k][2:] != b[t][k][2:] for t in T for k in (a[t] if isinstance(a[t], dict) else ()) if "regimen[" in k)
own = [gap(a, b) for a, b in zip(A, B, strict=True)]; new = [gap(a, c) for a, c in zip(A, C, strict=True)]; lab = [a["i"] for a, c in zip(A, C) if label(a, c)]
fits = [c for c in C if isinstance(c["causes"], dict)]; exact = [c["i"] for c in fits if not c.get("exact")]
print(f"B1a {'holds' if not exact else 'MISSED'}: {len(exact)} of {len(fits)} fits are not bit-identical with and without the record", exact[:10])
print(f"B1b {'holds' if not lab else 'MISSED'}: {len(lab)} fits with a moved status or label", lab[:10])
if model == "iterated_mean": print(f"B1c {'holds' if max(new) <= 1e-12 else 'MISSED'}: largest gap {max(new):.2g} standard errors; main against itself {max(own):.2g}")
else:
    calm = [i for i, x in enumerate(own) if x <= 1e-9]; far = [i for i in calm if new[i] > 1e-9]
    print(f"B1d {'holds' if max(new) <= .02 else 'MISSED'}: largest gap {max(new):.2g} standard errors; main against itself {max(own):.2g}")
    print(f"B1e {'holds' if len(far) <= .1 * len(calm) else 'MISSED'}: {len(far)} of the {len(calm)} fits in which main agrees with itself depart by more than 1e-9")

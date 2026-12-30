"""Groups of open_refits.py: python read_open_refits.py <folder of <design>-<first seed>.txt>"""
import sys, glob, collections, numpy as np
from scipy.stats import t
rows = collections.defaultdict(list); errors = collections.Counter()
for p in sorted(glob.glob(sys.argv[1] + "/*.txt")):
    design = p.rsplit("/", 1)[1].rsplit("-", 1)[0]
    for line in open(p):
        x = line.split()
        if x[3] == "error": errors[design, x[1], x[2]] += 1; continue
        rows[design, x[1], x[2]].append([int(x[0]), *map(float, x[3:])])
print("design setting plan | group: samples, shown, RMS SE / RMS error, coverage")
for key, r in sorted(rows.items()):
    r = np.array(r); _, full, flagged, _, err, se, df = r.T; shown = np.isfinite(se)
    q = np.where(df > 0, t.ppf(.975, np.maximum(df, 1)), 1.95996)
    for name, g in (("all", full >= 0), ("no flag", (full == 1) & (flagged == 0)), ("silent", (full == 1) & (flagged > 0)), ("full fit open", full == 0)):
        s = g & shown; n = s.sum()
        if not g.sum(): continue
        text = "none shown"
        if n:
            ratio, cover = np.sqrt((se[s]**2).mean() / (err[s]**2).mean()), (abs(err[s]) < q[s] * se[s]).mean()
            text = f"{ratio:.2f} {cover:.3f}" + (" not judged" if n < 60 else " UNSOUND" if ratio < .9 or cover < .9 else " sound")
        print(f"{' '.join(key):28} | {name:13} {g.sum():5} {n:5} {text}")
print("errors", dict(errors))

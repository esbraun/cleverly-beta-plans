"""Find old values of moved rows that docs quote (3- and 4-decimal forms), and their new values."""
import pathlib, re, sys
import pandas as pd
root = pathlib.Path(sys.argv[1])
texts = {p: p.read_text() for p in list((root / "docs").rglob("*.md")) + list((root / "docs").rglob("*.ipynb")) + [root / "README.md"]
         if "_build" not in p.parts}
num_cols = ["bias", "standardized_bias", "se_ratio", "coverage", "coverage_ci_lower", "coverage_ci_upper",
            "se_ratio_ci_lower", "se_ratio_ci_upper", "rms_ratio", "rms_ratio_ci_lower", "rms_ratio_ci_upper",
            "q1_coverage", "q1_coverage_ci_lower", "q1_coverage_ci_upper", "empirical_se", "mean_std_error", "mean_estimate"]
hits = []
olds = {}
for f, k in (("properties", ["property", "cell"]), ("performance-tests", ["scenario", "estimand"]), ("summary", ["implementation", "scenario", "estimand"]), ("coverage-controls", ["scenario", "estimand"])):
    m = pd.read_csv(f"main/{f}.csv"); r = pd.read_csv(f"regen/{f}.csv")
    if k is None:
        k = [c for c in m.columns if m[c].dtype == object]
    j = m.merge(r, on=k, suffixes=("_m", "_r"))
    for _, row in j.iterrows():
        for c in num_cols:
            if c + "_m" not in row or pd.isna(row[c + "_m"]):
                continue
            a, b = float(row[c + "_m"]), float(row[c + "_r"])
            for d in (3, 4):
                sa, sb = f"{a:.{d}f}", f"{b:.{d}f}"
                if sa == sb or len(sa.strip("-0.")) < 2:
                    continue
                olds.setdefault(sa, []).append((f, " / ".join(str(row[x]) for x in k), c, sb))
for p, t in texts.items():
    for mt in re.finditer(r"(?<![\d.])-?\d\.\d{3,4}(?!\d)", t):
        for info in olds.get(mt.group(0), []):
            line = t.count("\n", 0, mt.start()) + 1
            hits.append((str(p.relative_to(root)), line, *info[:3], mt.group(0), info[3]))
for h in sorted(set(hits)):
    print(*h, sep=" | ")

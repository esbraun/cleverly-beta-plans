"""Summary estimate table against to_frame, row by row, with wrapped aliases."""
import sys, re, warnings, json, numpy as np, pandas as pd
sys.path.insert(0, "/home/user/cleverly-tmle")
import matplotlib; matplotlib.use("Agg")
from tests.unit.test_plotting_result_matrix import FAMILIES
NUM = re.compile(r"(?<![\w\[@=])(-?\d[\d,]*\.\d+|-?\d+\.?\d*e[-+]?\d+|<0\.0001|-?\d+)(?![\w\]])")
def table_rows(s):
    lines = s.splitlines()
    i = next((k for k, l in enumerate(lines) if "estimate" in l and ("95% CI" in l or "std. error" in l)), None)
    if i is None: return None, None
    hdr = lines[i]; col = hdr.index("estimate")
    rows = []
    for l in lines[i+2:]:
        if l.startswith("====") : break
        right = l[col-3:] if len(l) > col-3 else ""
        if re.search(r"\d\.\d|—|n/a|nan|withheld|\bnone\b", right, re.I):
            rows.append(l)
    return hdr, rows
def fmtcheck(val, txt):
    try: x = float(txt.replace(",", ""))
    except: return True
    d = len(txt.split(".")[1]) if "." in txt else 0
    return abs(x - val) <= 0.51 * 10**-d + 1e-12 * abs(val)
fams = sys.argv[1:] or list(FAMILIES)
for name in fams:
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore"); r = FAMILIES[name]()
        s = str(r.summary()); fr = r.to_frame()
        hdr, rows = table_rows(s)
        if rows is None: print(name, "NO TABLE"); continue
        issues = []
        if len(rows) != len(fr): issues.append(f"rows {len(rows)} vs frame {len(fr)}")
        for (_, fr_row), line in zip(fr.iterrows(), rows):
            right = line[hdr.index("estimate")-3:]
            toks = re.findall(r"-?\d[\d,]*\.\d+|<0\.0001", right)
            if not toks: issues.append(f"{fr_row.get('estimand')}: no numbers | {line.strip()}"); continue
            psi = fr_row["psi"]
            if not fmtcheck(psi, toks[0]): issues.append(f"{fr_row.get('estimand')}: psi {psi:.6g} printed {toks[0]}")
            lo, hi = fr_row.get("ci_lower", np.nan), fr_row.get("ci_upper", np.nan)
            ci = re.search(r"\[\s*(-?[\d.,]+),\s*(-?[\d.,]+)\]", right)
            if np.isfinite(lo) and ci:
                if not (fmtcheck(lo, ci.group(1)) and fmtcheck(hi, ci.group(2))):
                    issues.append(f"{fr_row.get('estimand')}: ci [{lo:.6g},{hi:.6g}] printed [{ci.group(1)}, {ci.group(2)}]")
            elif np.isfinite(lo) and not ci: issues.append(f"{fr_row.get('estimand')}: ci in frame, none printed")
            elif ci and not np.isfinite(lo): issues.append(f"{fr_row.get('estimand')}: ci printed, frame NaN")
            sup = fr_row.get("support")
            if isinstance(sup, str):
                has = "experimental" in right
                if (sup == "experimental") != has and "support" in hdr:
                    issues.append(f"{fr_row.get('estimand')}: frame support {sup}, line {'has' if has else 'lacks'} experimental")
                if sup == "experimental" and "support" not in hdr: issues.append(f"{fr_row.get('estimand')}: experimental but no support column")
        print(name, "OK" if not issues else "ISSUES", json.dumps(issues)[:1500], flush=True)
    except Exception as e:
        print(name, "ERROR", type(e).__name__, str(e)[:200], flush=True)

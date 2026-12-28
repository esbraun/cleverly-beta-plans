"""Remove one part at a time in a private copy and run the new test file. Arguments: tree, scratch."""
import concurrent.futures as cf, os, queue, shutil, subprocess, sys
W, S = sys.argv[1:3]
D, E, U, T = ("src/cleverly/" + f for f in ("_design_width.py", "longitudinal/estimator.py", "_support.py", "_studied_widths.py"))
N = "src/cleverly/longitudinal/_node_widths.py"; C = "tests/studies/point_survival_common.py"; H = "tests/studies/longitudinal_width_counts.py"; R = "tests/studies/curve_levels_recount.py"; P = "tests/studies/curve_levels_replay.py"
M = [("CONTROL", T, "G14_TERMINAL: Final", "G14_TERMINAL: Final"),
 ("text 2,000 people", T, '"The three-arm study measured 2 minus 0 on simulated samples of 2,000 people. "\n', "\n"),
 ("text arm risk", T, "\"This exception does not cover either arm's risk alone. The study", '"The study'),
 ("text coverage", T, "Support does not guarantee coverage on your data. ", ""),
 ("text choose and validate", T, '"You choose and validate your nuisance fits.",', '"",'),
 ("text third and first level", T, "(third and first treatment levels in data order)", ""),
 ("text all but eight", T, "all but eight of", "all of"), ("text no smaller width", T, "No smaller width was tested, ", ""),
 ("text whole branch", T, '    if row == "G14.three_arm":\n', "    if False:\n"),
 ("other arm lower bound", E, "                    and not n.lower_bound\n                    and np.isf", "                    and np.isf"),
 ("ordinary limit .0201", D, None, None), ("ordinary limit .0199", D, None, None),
 ("past without tolerance", N, "self.ratio.excess > 1.0 + _TOLERANCE", "self.ratio.excess > 1.0"),
 ("past at equality", N, "self.ratio.excess > 1.0 + _TOLERANCE", "self.ratio.excess >= 1.0"),
 ("past looser", N, "self.ratio.excess > 1.0 + _TOLERANCE", "self.ratio.excess > 1.001"),
 ("mates", D, "            self.mates\n            and item.row", "            item.row"),
 ("table 32", T, "(31, 348.0)", "(32, 348.0)"), ("table 347", T, "(31, 348.0)", "(31, 347.0)"), ("table 163", T, "(31, 164.0)", "(31, 163.0)"),
 ("one direction", D, '(("2", "0"), ("0", "2"))\n            and self', '(("2", "0"),)\n            and self'),
 ("event floor", D, '            and (item.unit != "events" or item.units >= 4 * item.columns)\n', ""),
 ("label scope", E, "*_shown_kind(estimate), scope=scope)", "*_shown_kind(estimate))"),
 ("replay scope", E, "kind, interval, support.width.scope)", "kind, interval)"),
 ("under_width scope", U, "layer.kind, layer.interval, layer.scope)", "layer.kind, layer.interval)"),
 ("columns static 23", C, "return 8 * 2**prefix - 1\n        elif", "return 8 * (prefix + 1) - 1\n        elif"),
 ("columns necessity 7", C, "return 3  # Both", "return 7  # Both"),
 ("columns policy and hazard", C, "return 8 * levels * 2**prefix - 1", "return 8 * levels * 2**prefix"),
 ("columns arm-free policy", C, "if columns == 2 + prefix:\n                return 8 * 2**prefix - 1", "if columns == 2 + prefix:\n                return 8 * 2**prefix"),
 ("columns assignment 8", C, "        return 7\n", "        return 8\n"),
 ("join", H, "    _join_g14(found)\n    for shown", "    for shown"), ("discard", H, "wanted.discard(G14_SOURCE[1])", "pass"),
 ("history check", R, 'or live != CAPS', 'or False'), ("tail size", R, "spare = len(draws) // 200", "spare = 1 + len(draws) // 200"),
 ("earned floor", R, "math.floor(min(units) * 100) / 100", "math.floor(min(units))"), ("seed stream", P, "2026106001", "2026106002")]
Q = queue.Queue(); [Q.put(f"{S}/m{k}") for k in range(3)]
for k in range(3):
    d = f"{S}/m{k}"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for x in ("src", "tests", "docs", "pyproject.toml", ".claude"):
        subprocess.run(["cp", "-al" if x != "src" else "-a", f"{W}/{x}", d], check=True)
def limit():
    out = subprocess.run(["grep", "-rnE", r"DESIGN_WIDTH_LIMIT(: Final[^=]*)? = ", W + "/src"], capture_output=True, text=True).stdout.splitlines()[0].split(":")[0]
    return out[len(W) + 1:]
def run(m):
    d = Q.get(); n, f, a, b = m
    if a is None: f = limit(); s = open(f"{W}/{f}").read(); import re; new = re.sub(r"(DESIGN_WIDTH_LIMIT(?:: Final[^=]*)? = )0?\.02\b", r"\g<1>" + n.split()[-1], s); assert new != s
    else:
        s = open(f"{W}/{f}").read()
        if s.count(a) != 1: Q.put(d); return n, f"PATTERN x{s.count(a)}"
        new = s.replace(a, b)
    try:
        os.remove(f"{d}/{f}"); open(f"{d}/{f}", "w").write(new)
        env = dict(os.environ, PYTHONPATH=f"{d}/src", PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
        q = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-W", "ignore", "--tb=no", "-rf", "tests/unit/test_g14_width.py"], cwd=d, env=env, capture_output=True, text=True)
        l = sorted({x.split("::")[1].split("[")[0].split(" ")[0] for x in q.stdout.splitlines() if x.startswith("FAILED")})
        return n, ("caught by " + ", ".join(l)) if q.returncode == 1 else "SURVIVES" if q.returncode == 0 else "ERROR " + (q.stdout + q.stderr)[-400:]
    finally:
        os.remove(f"{d}/{f}"); shutil.copy(f"{W}/{f}", f"{d}/{f}"); Q.put(d)
with cf.ThreadPoolExecutor(3) as x:
    for n, o in x.map(run, M): print(f"{n:28s} {o}", flush=True)

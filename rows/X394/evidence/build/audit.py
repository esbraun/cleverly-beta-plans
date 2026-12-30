from pathlib import Path
import ast

root = Path("src/cleverly")
for path, lines in {
    "estimators/serialize": [118, 195, 322, 347],
    "_support": [7107, 7118],
    "plotting/_curves": [707, 725, 802, 1333, 1346],
    "sensitivity/evalue": [668],
    "validation/_fit_record": [58, 81],
    "datasets/longitudinal": [697],
    "targets/base": [131, 212],
    "longitudinal/estimator": [
        2961,
        3195,
        3206,
        3270,
        3286,
        3467,
        3478,
        3919,
        3939,
        9170,
        9619,
        10097,
        13482,
        13813,
        9837,
        9882,
        9896,
        8912,
        9806,
        9822,
        1289,
        1298,
        1406,
        1435,
        1549,
        1556,
        7674,
        6408,
        6492,
        6753,
        6816,
        3315,
        3324,
        11889,
        12075,
        11922,
        15887,
    ],
    "study": [8401, 10032, 10082, 9282, 9874, 9958, 9963],
    "longitudinal/drift": [1791],
    "riesz/longitudinal": [1102],
    "longitudinal/separable": [355, 363],
    "longitudinal/regimen": [1485, 1513, 2690, 2697],
    "longitudinal/data": [953, 4714, 4724],
    "msm": [822, 828],
    "longitudinal/_summary": [284, 300],
    "longitudinal/_structural_summary": [105, 114],
    "longitudinal/structural": [1430, 3420],
    "validation/refute": [2791, 2868],
    "validation/_learner_longitudinal": [268],
    "longitudinal/_target_descriptors": [285, 296],
}.items():
    p = root / (path + ".py")
    if not p.exists():
        print(path, "missing")
        continue
    src = p.read_text(encoding="utf8")
    defs = [n for n in ast.walk(ast.parse(src)) if isinstance(n, (ast.ClassDef, ast.FunctionDef))]
    for i in lines:
        print(
            path,
            i,
            next((n.name for n in reversed(defs) if n.lineno <= i <= n.end_lineno), "-"),
            src.splitlines()[i - 1].strip()[:96],
        )
for p in root.rglob("*.py"):
    for i, line in enumerate(p.read_text(encoding="utf8").splitlines(), 1):
        if " vs " in line and any(
            s in line for s in (".split(", ".partition(", ".endswith(", ".rsplit(", ".rpartition(")
        ):
            print(p.as_posix(), i, line.strip())

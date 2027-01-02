"""Read registration and committed rows only. No study draw or fit."""

import ast, csv
from pathlib import Path
from functools import cache
from tests.studies.evidence.registry import registered, property_record_files


@cache
def scan(p):
    dose = weight = False
    for n in ast.walk(ast.parse(p.read_text())):
        if isinstance(n, ast.Call):
            f = ast.unparse(n.func).split(".")[-1]
            if (
                f
                in (
                    "Shift Scale Piecewise ModifiedPolicy JointPolicy DoseResponse DoseResponseTMLE "
                    "DoseQuantile LinearQuantileRegression fit_conditional_density "
                    "bin_edges make_shift_dose"
                ).split()
            ):
                dose = True
            for k in n.keywords:
                if k.arg in (
                    "dose_atoms",
                    "density_bins",
                    "continuous_treatment",
                    "doses",
                    "treatment_support",
                ) or (k.arg == "treatment_kind" and "continuous" in ast.unparse(k.value)):
                    dose = True
                if k.arg in (
                    "weights",
                    "replicate_variance",
                    "two_phase",
                    "replicates",
                    "weight_column",
                    "sample_weights",
                ):
                    weight = True
        if isinstance(n, ast.Dict):
            weight |= any(
                isinstance(k, ast.Constant) and k.value in ("weights", "two_phase") for k in n.keys
            )
    return dose, weight


def count(p):
    if not p.exists():
        return 0
    with p.open(newline="") as f:
        return sum(1 for _ in csv.DictReader(f))


def audit(records):
    root = Path(".")
    totals = [[0] * 4 for _ in range(3)]
    for slug, folder, modules, files in records:
        folder = root / "tests/canonical" / folder
        paths = [
            root / p
            for p in modules
            if p.startswith("tests/") and p.endswith(".py") and "evidence/" not in p
        ]
        flags = [scan(p) for p in paths]
        dose = any(d for d, w in flags)
        both = dose and any(w for d, w in flags)
        missing = [p for p in files if not (folder / p).exists()]
        row = [1, count(folder / "summary.csv"), count(folder / "properties.csv"), len(missing)]
        print(
            slug,
            int(dose),
            int(both),
            *row[1:],
            ",".join(missing) or "-",
            ",".join(p.name for p, (d, w) in zip(paths, flags) if w and both) or "-",
        )
        for j, keep in enumerate((True, dose, both)):
            if keep:
                totals[j] = [a + b for a, b in zip(totals[j], row)]
    print("all, dose, both: studies, summary, properties, absent draw files", totals)


if __name__ == "__main__":
    audit((r.slug, r.artifacts.name, r.modules, property_record_files(r)) for r in registered())

import ast
from pathlib import Path

e = Path(__file__).parent
full = {
    "repeated_leverage",
    "policy_ratio_interval",
    "results_cluster",
    "skew_interval",
    "inference_status_registry",
    "serialization",
    "longitudinal_repeats",
    "structural_deciding_clusters",
    "repeated_crossfit",
    "inference",
    "correlated_contrast_interval",
    "constant_level",
}
names = []
for file in (e / "selected.txt").read_text().splitlines():
    stem = Path(file).stem[5:]
    if stem in full or "memory_guard" in file or stem.endswith("_sites"):
        names.append(file)
        continue
    src = Path(file).read_text()

    def walk(parent, prefix, src=src):
        for node in parent.body:
            if isinstance(node, ast.ClassDef):
                walk(node, prefix + "::" + node.name)
            elif isinstance(node, ast.FunctionDef) and node.name.startswith("test"):
                text = ast.get_source_segment(src, node)
                if any(
                    key in text
                    for key in (
                        "transform_estimate",
                        "median_derived",
                        "median_estimates",
                        "_split_added",
                        "_split_withheld",
                    )
                ) or ("transform" in node.name and "contrast" in node.name):
                    names.append(prefix + "::" + node.name)

    walk(ast.parse(src), file)
for item in names:
    print(item)

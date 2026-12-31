"""Search the lean tree from tmle. Keep direct callers, route fixtures and memory guards."""

from pathlib import Path
import re

root = Path(__file__).parent
direct = r"check_projection_rank|solve_projection|_projection_state|working_model_means|_read_node|folds_without_projection|_msm_reference|_longitudinal_msm_reference|EffectModificationSet|MSMSet|_zero_projection_row|_refine_projection|_check_rank\(|_projection_lengths|_restore_prefix|_raw_rank|_zero_projection_row|_targets\(node|_corrected\(node|\.project\("
route = r"\bMSM\b|\bmsm\s*=|MSMProjection|RegimenMSM|BlipProjection|effect_modification\s*=|EffectModification|msm_regimen\[|cate_projection|msm\[|\bprojection_tiles|quadrature_shift|fold_evaluated|prefix_fits|ProjectionFit|projection_rank|projection_leverage|projection_units|_projection_state"
nearest = r"msm|projection|effect_modification|blip|hazard_walk|longitudinal_refutation|missingness_tilt_part_g|planned_fits_refit|planned_refits|longitudinal_mixed_node_sites|memory|projection_rank"
found = {}
for p in sorted(Path("tests").rglob("test_*.py")):
    if p.name == "test_method_evidence.py" or "canonical" in p.parts or "studies" in p.parts:
        continue
    s = p.read_text(encoding="utf8")
    hits = re.search(direct, s)
    near = re.search(nearest, p.name)
    other = re.search(route, s)
    if near or hits or other:
        found[p.as_posix()] = (
            "direct" if hits else "near" if near else "route",
            (hits or near or other)[0],
        )
selected = [p for p, (why, _) in found.items() if why != "route"]
for name, lines in [
    ("search", [f"{why} {p} {hit}" for p, (why, hit) in found.items()]),
    ("selected", selected),
]:
    (root / f"{name}.txt").write_text("\n".join(lines) + "\n", encoding="utf8", newline="\n")
print(len(found), "matches", len(selected), "nearest")

from pathlib import Path
import re
folders=[p for p in Path("tests").iterdir() if p.is_dir() and p.name not in ("canonical","studies","__pycache__")]
files=sorted(f for folder in folders for f in folder.rglob("test_*.py"))
for f in files:
    s=f.read_text()
    if re.search(r"_carrying_curve|_level_loss|_resolve_level|_apply_bound\(|_level_records|_matches_difference|_level_difference|constant_arm_cell_plugin|constant_node_plugin|curve_acceleration|satterthwaite_df|small_sample_df|restricted_horizons|\.rmst\(|\.rmtl\(|linear_functional\(|smooth_contrast\(|\.contrast\(|\bL?TMLE\(",s) or ("memory_guard" in f.name or "reviewed" in s and "influence" in s):
        print(f)

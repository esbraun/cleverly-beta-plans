from pathlib import Path
import re
root=Path("tmle/tests")
direct=r"missingness_tilt|tipping_gamma|_tilt_(targeting|payload|targets)|_targeted_tilt|_PolicyInterval|observed_variance|_ratio_inputs|withhold_tilt|_withheld_tilt|few_responders|_split_withheld|targeted_tilt_estimates|MissingnessTilt|_qualifying_cuts|_risk_moves|_moved_means|_ratio_reach|hidden_variance|policy_ratio_interval|x424|x399"
route=r"""['"](?:paf|par)(?:['"]|\[)|median_estimates|_hidden\b|\battributable\(|\bapply_leverage\b|_tilt_frame|\bTMLE\("""
for d in sorted(root.iterdir()):
    if d.name=="canonical" or not d.is_dir() or d.name.startswith("."):continue
    for p in sorted(d.rglob("test_*.py")):
        s=p.read_text()
        level="direct" if re.search(direct,s) else "route" if re.search(route,s) else "review" if p.stem.endswith("_sites") or re.search(r"reviewed function",s) else "memory" if "memory_guard" in p.name else ""
        if level:
            print(level,p.relative_to(root.parent),"exclude" if re.search(r"395701|935201|3963840[23]|40827031|41263017|registered_seed|registered_key|run_key\(",s) else "-")

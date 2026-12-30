"""Include mentions without a literal call and names of adjacent readers."""
from pathlib import Path
from tests.tiers import tier_of
import re
d=Path(__file__).parent
seen=set((d/'tests.txt').read_text().splitlines())
if (d/'extra.txt').exists():seen.difference_update((d/'extra.txt').read_text().splitlines())
extra=[]
pattern=re.compile(r"\b(?:_SequentialEstimator|_SilentScores|AdaptiveIPTW|AdaptiveTMLEResult|FloorSource|MediationTMLE|TMLE|CTMLE|DRTMLE|LTMLE|SDR|IPSI|SequentialIPW|SequentialGComputation|ParametricGFormula|_estimates|_policy_estimates|_regimen_fit|_stratum_estimates|_calibration_shifts|_TargetingRows|_arms_read_by_code|_targeting_fit|_trial_status|_static_estimates|_incremental_estimates|_modifier_cells|_pattern_has_constant_cell|_SilentScores|_separated_outside_constant_arms|inference_status|constant_sample|constant_sets|CONSTANT_ARM_CELL_STATUS|CONSTANT_NODE_STATUS|_support_of|NO_CONSTANT_ARM_BANDS|_with_arm_components|_carry_cell_status|_unsolved_codes|reviewed)\b")
for f in sorted(Path("tests").rglob("test_*.py")):
    if f.name in {"test_method_evidence.py","test_constant_arm_any_outcome.py"} or f.as_posix() in seen:continue
    if tier_of(f)!="static" and pattern.search(f.read_text(encoding="utf8")):extra.append(f.as_posix())
(d/"extra.txt").write_text("".join(f+"\n" for f in extra),newline="\n")
print("extra",len(extra))
for file in ("routes.txt","tests.txt"):
    p=d/file
    paths=list(dict.fromkeys(p.read_text().splitlines()+extra))
    p.write_text("".join(f+"\n" for f in paths),newline="\n")

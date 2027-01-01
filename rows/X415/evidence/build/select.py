"""Run with the library on the import path."""
from pathlib import Path
import re
from tests.tiers import tier_of

terms = re.compile(r"\b(?:TMLE|CTMLE|DRTMLE|AdaptiveIPTW|DirectRiesz|LTMLE|SDR|IPSI|SurvivalDRTMLE|SurvivalCTMLE|StructuralNestedMean|BlipProjection|ContinuousSurvivalTMLE|ContinuousLongitudinalTMLE|DoseResponseTMLE|CausalStudy|rank_exposures|_capability_sweep_support|test_estimator_invariances|RegimeMean|EPMethod|AdaptiveTMLEMethod|InterventionalMediation|AnalyticRepresenter|SequentialIPW|ParametricGFormula|SequentialGComputation|MediationTMLE|_riesz_kinds|linear_in_sample|linear_drtmle|linear_ctmle)\b|reviewed function|reviewed_function")
nearest = {"sweep_coverage","projection_units","score_silent_cells","drtmle_projection_coding"}
for root in ["unit","e2e"]:
    for p in sorted(Path("tests",root).glob("test_*.py")):
        stem=p.stem[5:]
        if stem=="estimator_invariances": group="battery"
        elif stem=="refusal_codes":group="reviewed-subset"
        elif tier_of(p)=="static":group="static"
        elif "memory" in stem or stem in nearest: group="near"
        elif terms.search(p.read_text()):group="deferred"
        else: continue
        print(group,p)

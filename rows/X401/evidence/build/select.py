from pathlib import Path
import re
cand=[]
for p in sorted((p for folder in Path("tests").iterdir() if folder.is_dir() and folder.name not in ("canonical","studies") for p in folder.rglob("test*.py"))):
    s=p.read_text()
    if re.search(r"\b(SDR|IPSI|LTMLE|MSM|LongitudinalResult|ParameterEstimate|smooth_contrast|as_reported|median_derived|median_estimates|ratio_contrast|transform_estimate|estimates_table|estimate_interval|constant_nodes|_msm_estimates|_warn_parameter_statuses|_refit_bound|_status_before_deciding|_fit_notes|_rule_limits|_event_hits|_row_support|with_precedent_status|bootstrap_is_diagnostic|_fitted_replay_matches)\b|[\x22'](sdr|ipsi|ltmle|msm_regimen)[\x22']|reviewed functions|unreviewed",s) or 'memory_guard' in p.name:
        cand.append(str(p))
print(*sorted(cand),sep='\n')

rg -l -i 'iptw|_capability_sweep_support|reviewed functions|reviewed sites|reviewed callers|reviewed list|_solve_key|_tilt_fold_slab|_iptw_tilt' tmle/tests/{unit,e2e,diagnostics} -g 'test_*.py' |sort >broad
rg -l '(_iptw|AdaptiveIPTW|adaptive_iptw|fit_iptw|_capability_sweep_support|_solve_key|_tilt_fold_slab|_iptw_tilt|solve_bounded_mechanism|apply_mechanism_tilt|score_scale\(|relative_score\(|reviewed (function|site|caller|list)|REVIEWED|memory_guard|point_memory|guard_point|iptw.py)' tmle/tests/{unit,e2e,diagnostics} -g 'test_*.py'|sort >more
sort -u more broad >allfiles
PYTHONPATH=tmle/src:tmle python plans/rows/X429/evidence/build/select.py

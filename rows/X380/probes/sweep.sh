E=ltmle_cross_fitted_estimated
P=".venv/bin/python $PROBES/sweep.py"
$P ${E}_identity k2_l2_none_survival unequal40 11 0 2000
$P ${E}_identity k2_l3_none_survival unequal40 20 0 2000
$P ${E}_log k3_l2_censored_end unequal40 9 0 2000
$P ltmle_cross_fitted_known_log k2_l3_none_end equal40 19 0 2000
$P ltmle_cross_fitted_known_logit k2_l3_censored_end unequal40 15 0 2000
$P ltmle_in_sample_estimated_identity k2_l2_none_survival unequal40 11 0 2000
$P ${E}_identity k2_l2_none_survival unequal40 11 2000 8000

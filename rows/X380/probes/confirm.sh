E=ltmle_cross_fitted_estimated; P=".venv/bin/python $PROBES/confirm.py"
$P ${E}_identity k3_l2_none_survival unequal40 14 20000 22000
$P ${E}_identity k2_l2_censored_competing unequal40 12 20000 22000
$P ${E}_logit k2_l2_none_survival unequal40 11 20000 22000
$P ltmle_cross_fitted_known_identity k2_l3_censored_survival equal40 10 20000 22000
$P ${E}_log k2_l2_censored_end unequal40 13 20000 22000
$P ltmle_in_sample_estimated_log k2_l3_none_survival unequal40 12 20000 22000

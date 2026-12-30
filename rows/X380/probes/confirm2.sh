#!/bin/sh
# The declared test of the second rule: sh confirm2.sh PROBES, from the cleverly-tmle checkout. 4,000 draws each.
F=ltmle_cross_fitted
while read a; do .venv/bin/python $1/sw2.py cf2 .01 $a 30000 34000 </dev/null; done <<L
${F}_estimated_identity k2_l2_censored_survival unequal40 10
${F}_estimated_identity k3_l2_censored_survival unequal40 12
${F}_known_identity k3_l3_none_survival equal40 18
${F}_estimated_identity k2_l3_none_competing unequal40 18
${F}_estimated_logit k3_l2_none_competing unequal40 18
${F}_estimated_log k3_l3_censored_end unequal40 10
point:tmle_stacked_known:msm_identity unequal_share cl 8
point:tmle_stacked_estimated:msm_logit unequal_arms cl 8
L
echo done

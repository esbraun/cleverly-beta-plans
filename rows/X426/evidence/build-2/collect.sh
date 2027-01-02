# Collection only. Never execute the committed-results test.
set -eu
cd "$1"
export PYTHONPATH=$PWD/src:$PWD
python -m pytest --collect-only -q tests/unit/test_{policy_ratio_interval,mar_hidden_design,tilted_attributable,x399_design,x424_design,attributable_mar_capabilities,hidden_flag}.py | awk -F'::' '/^tests\/unit\//{n[$1]++; if ($2=="test_committed_results") omitted++; total++}END{for (f in n)print f,n[f];print "all",total,"without committed results",total-omitted}'

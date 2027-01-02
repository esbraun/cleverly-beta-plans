set -u
cd "${2:-tmle}"
export PYTHONPATH=$PWD/src:$PWD PYTEST_ADDOPTS='-p no:cacheprovider'
k='not whole_family and not level_pair_reader and not shared_follower_difference and not paired_studies_share_their_samples'
case $1 in
required) set -- tests/unit/test_{mar_hidden_design,policy_ratio_interval,hidden_flag,hidden_variance_refits,attributable_mar_capabilities,tilted_attributable,x399_design,constant_level,level_bound,missingness_tilt_targeted,interval_reference}.py;;
static) export CLEVERLY_TEST_TIER=static; set -- tests/unit;;
near) k="$k and not the_warm_reading_finds_a_real_executor and not test_independent_draw_streams"; set -- $(cat ../plans/rows/X426/evidence/join/near.txt);;
esac
python -m pytest -q --tb=short --disable-warnings -k "$k" "$@"

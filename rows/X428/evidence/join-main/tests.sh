set -u
export PYTHONPATH=$PWD/tmle/src:$PWD/tmle
E=../plans/rows/X428/evidence/join-main
K='not whole_family and not level_pair_reader and not shared_follower_difference and not paired_studies_share_their_samples and not the_warm_reading_finds_a_real_executor'
cd tmle
case $1 in
static) CLEVERLY_TEST_TIER=static python -m pytest -q --tb=short -k "$K" tests/unit;;
unit) python -m pytest -q --disable-warnings --tb=short -k "$K" $(cat $E/selected.txt);;
tools) ruff check .; ruff format --check .; mypy src;;
esac

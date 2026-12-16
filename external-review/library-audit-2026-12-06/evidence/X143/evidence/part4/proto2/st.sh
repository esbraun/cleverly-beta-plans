# source me: single-threaded gate environment for X143 part 4 probes
B=/tmp/claude-0/-home-user/5b2ac308-9873-57f8-a3ad-b2d9ab73ba19/scratchpad
AUD=/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06
export PYTHONPATH=$B/p3base/src:$B/p3base:$AUD:$B/p4/proto2
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=/home/user/cleverly-tmle/.venv/bin/python
P2=$B/p4/proto2; K=$B/p4/pk

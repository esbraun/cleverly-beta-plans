#!/bin/bash
set -e
cd /home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH=/home/user/cleverly-tmle:/tmp/claude-0/-home-user/7c2c8055-5333-5b85-a373-0ddf82d6abdb/scratchpad/fix5-r2
D=/tmp/claude-0/-home-user/7c2c8055-5333-5b85-a373-0ddf82d6abdb/scratchpad/fix5-r2
date
VARLEARNER=d5 .venv/bin/python $D/comvar.py pricing exact 500 $D/pricing_exact_d5.parquet 4
date
VARLEARNER=d3 .venv/bin/python $D/comvar.py pricing learned 300 $D/pricing_learned.parquet 4
date
VARLEARNER=d3 .venv/bin/python $D/comvar.py lawb exact 300 $D/lawb_primary_exact.parquet 4 5000 primary
date

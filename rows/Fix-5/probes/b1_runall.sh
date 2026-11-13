#!/bin/bash
set -e
cd /home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH=/home/user/cleverly-tmle:/tmp/claude-0/-home-user/7c2c8055-5333-5b85-a373-0ddf82d6abdb/scratchpad/fix5-r2
D=/tmp/claude-0/-home-user/7c2c8055-5333-5b85-a373-0ddf82d6abdb/scratchpad/fix5-r2
date
.venv/bin/python $D/comvar.py pricing exact 1000 $D/pricing_exact.parquet 4
date
.venv/bin/python $D/comvar.py lawb exact 800 $D/lawb_correct_exact.parquet 4 4000 correct
date
.venv/bin/python $D/comvar.py pricing learned 600 $D/pricing_learned.parquet 4
date
.venv/bin/python $D/comvar.py lawb exact 400 $D/lawb_primary_exact.parquet 4 5000 primary
date
.venv/bin/python $D/comvar.py lawb learned 300 $D/lawb_correct_learned.parquet 4 4000 correct
date

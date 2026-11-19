#!/bin/bash
# Post-merge check: A1/A2 (default2, 100k, ep_own and fit), 3 pairs, baseline 70ccd44 against main 017602dd.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
/home/user/cleverly-tmle/.venv/bin/python drive.py default2 100000 3 postmerge --arms base,main --seed 551
/home/user/cleverly-tmle/.venv/bin/python drive.py default2 100000 3 postmerge2 --arms base,main --seed 552   # 3 more pairs: pair 0 above ran first after the container resumed

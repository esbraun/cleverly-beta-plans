@echo off
rem Study queue item 9 (X16 R ctmle phase), second local worker, --jobs 3 beside row 41.
set OMP_NUM_THREADS=1
set OPENBLAS_NUM_THREADS=1
set MKL_NUM_THREADS=1
set VECLIB_MAXIMUM_THREADS=1
set NUMEXPR_NUM_THREADS=1
cd /d C:\Users\erics\Documents\Projects\cleverly-tmle-beta-x16q
echo START %DATE% %TIME% > C:\Users\erics\Documents\Projects\cleverly-beta-plans\_x16_r.log
uv run --extra dev python -m tests.canonical.ctmle_sequences.regenerate --skip-properties --output C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x16_r --jobs 3 >> C:\Users\erics\Documents\Projects\cleverly-beta-plans\_x16_r.log 2>&1
echo EXIT %ERRORLEVEL% %DATE% %TIME% >> C:\Users\erics\Documents\Projects\cleverly-beta-plans\_x16_r.log

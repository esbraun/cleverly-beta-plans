@echo off
rem Study queue item 18 (X30 R ctmle phase), second local worker, --jobs 3 beside row 41.
set OMP_NUM_THREADS=1
set OPENBLAS_NUM_THREADS=1
set MKL_NUM_THREADS=1
set VECLIB_MAXIMUM_THREADS=1
set NUMEXPR_NUM_THREADS=1
cd /d C:\Users\erics\Documents\Projects\cleverly-tmle-beta-x30q
echo START %DATE% %TIME% > C:\Users\erics\Documents\Projects\cleverly-beta-plans\_x30_run3.log
uv run --extra dev python -m tests.canonical.ctmle_derivative.regenerate --skip-properties --output C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x30_run3 --jobs 3 >> C:\Users\erics\Documents\Projects\cleverly-beta-plans\_x30_run3.log 2>&1
echo EXIT %ERRORLEVEL% %DATE% %TIME% >> C:\Users\erics\Documents\Projects\cleverly-beta-plans\_x30_run3.log

@echo off
cd /d C:\Users\erics\Documents\Projects\cleverly-tmle-beta-x8
set OMP_NUM_THREADS=1
set OPENBLAS_NUM_THREADS=1
set MKL_NUM_THREADS=1
set VECLIB_MAXIMUM_THREADS=1
set NUMEXPR_NUM_THREADS=1
if exist C:\Users\erics\Documents\Projects\cleverly-beta-plans\_x8_runs\s2 rmdir /s /q C:\Users\erics\Documents\Projects\cleverly-beta-plans\_x8_runs\s2
.venv\Scripts\python.exe -m tests.canonical.drtmle_stratified.regenerate --output C:\Users\erics\Documents\Projects\cleverly-beta-plans\_x8_runs\s2 --jobs 16 > C:\Users\erics\Documents\Projects\cleverly-beta-plans\_x8_s2_run.log 2>&1
echo EXIT %ERRORLEVEL% >> C:\Users\erics\Documents\Projects\cleverly-beta-plans\_x8_s2_run.log

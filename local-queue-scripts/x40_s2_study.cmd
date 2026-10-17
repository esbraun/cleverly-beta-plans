@echo off
cd /d C:\Users\erics\Documents\Projects\cleverly-tmle-beta-x40
set OMP_NUM_THREADS=1
set OPENBLAS_NUM_THREADS=1
set MKL_NUM_THREADS=1
set VECLIB_MAXIMUM_THREADS=1
set NUMEXPR_NUM_THREADS=1
set L=C:\Users\erics\Documents\Projects\cleverly-beta-plans\_x40_s2\study.log
echo step mtp_pricing > %L%
.venv\Scripts\python.exe -m tests.canonical.mtp_pricing.regenerate --jobs 16 --keep-cache >> %L% 2>&1
echo PRICING_EXIT %ERRORLEVEL% >> %L%
echo step mtp_tuning >> %L%
.venv\Scripts\python.exe -m tests.canonical.mtp_tuning.regenerate --jobs 16 --keep-cache >> %L% 2>&1
echo TUNING_EXIT %ERRORLEVEL% >> %L%
echo EXIT done >> %L%

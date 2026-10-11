@echo off
set OPENBLAS_NUM_THREADS=1
cd /d C:\Users\erics\Documents\Projects\cleverly-tmle-beta-x12
.venv\Scripts\python.exe -m tests.canonical.policy_point_mtp.regenerate > C:\Users\erics\Documents\Projects\cleverly-beta-plans\_x12_run_s1f.log 2>&1
echo S1 exit %ERRORLEVEL% > C:\Users\erics\Documents\Projects\cleverly-beta-plans\_x12_repeats.status
.venv\Scripts\python.exe -m tests.canonical.longitudinal_mtp.regenerate > C:\Users\erics\Documents\Projects\cleverly-beta-plans\_x12_run_s2d.log 2>&1
echo S2 exit %ERRORLEVEL% >> C:\Users\erics\Documents\Projects\cleverly-beta-plans\_x12_repeats.status

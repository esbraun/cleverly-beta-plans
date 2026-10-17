@echo off
cd /d C:\Users\erics\Documents\Projects\cleverly-tmle-beta-x39
set OMP_NUM_THREADS=1
set OPENBLAS_NUM_THREADS=1
set MKL_NUM_THREADS=1
set VECLIB_MAXIMUM_THREADS=1
set NUMEXPR_NUM_THREADS=1
set PYTHONPATH=.
set L=C:\Users\erics\Documents\Projects\cleverly-beta-plans\_x39_row41.log
set PY=.venv\Scripts\python.exe -m tests.long_horizon_pilots
echo step key >> %L%
%PY% key >> %L% 2>&1
echo step 2 lawscan >> %L%
%PY% run --family lawscan --from 3449 --jobs 16 >> %L% 2>&1 || goto fail
echo step 5 band_boot >> %L%
%PY% run --family band_boot --jobs 16 >> %L% 2>&1 || goto fail
echo step 6 f2_c1 >> %L%
%PY% run --family f2_c1 --jobs 16 >> %L% 2>&1 || goto fail
echo step 7 truth_msm >> %L%
%PY% run --family truth_msm --jobs 16 >> %L% 2>&1 || goto fail
echo EXIT 0 >> %L%
exit /b 0
:fail
echo EXIT %ERRORLEVEL% >> %L%

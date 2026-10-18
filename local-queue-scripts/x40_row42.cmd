@echo off
rem Study queue row 42 (X40 lmtp R phases), second local worker, --jobs 3 beside row 41.
set OMP_NUM_THREADS=1
set OPENBLAS_NUM_THREADS=1
set MKL_NUM_THREADS=1
set VECLIB_MAXIMUM_THREADS=1
set NUMEXPR_NUM_THREADS=1
cd /d C:\Users\erics\Documents\Projects\cleverly-tmle-beta-x40q
set L=C:\Users\erics\Documents\Projects\cleverly-beta-plans\_x40_row42.log
echo START %DATE% %TIME% > %L%
echo step boundaries >> %L%
uv run --extra dev python -m tests.canonical.mtp_boundaries.regenerate --skip-properties --jobs 3 --keep-cache >> %L% 2>&1 || goto fail
echo step pricing >> %L%
uv run --extra dev python -m tests.canonical.mtp_pricing.regenerate --skip-properties --jobs 3 --keep-cache >> %L% 2>&1 || goto fail
echo step determinism >> %L%
uv run --extra dev python -m tests.canonical.harness_fixture.determinism stage >> %L% 2>&1 || goto fail
echo EXIT 0 %DATE% %TIME% >> %L%
exit /b 0
:fail
echo EXIT %ERRORLEVEL% %DATE% %TIME% >> %L%

@echo off
cd /d C:\Users\erics\Documents\Projects\cleverly-tmle-beta-x20
set PYTHONPATH=.
.venv\Scripts\python.exe -m tests.canonical.full_refit_bootstrap.regenerate --jobs 16 > C:\Users\erics\Documents\Projects\cleverly-beta-plans\x20_run.log 2>&1
echo exit=%ERRORLEVEL% >> C:\Users\erics\Documents\Projects\cleverly-beta-plans\x20_run.log

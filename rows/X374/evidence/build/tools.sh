# Run from the library checkout. Exclude study data outside the named fixture.
export RAYON_NUM_THREADS=1
ruff check --extend-exclude 'tests/canonical' . >../ruff.log 2>&1
echo $? >../ruff.exit
ruff format --check --extend-exclude 'tests/canonical' . >../format.log 2>&1
echo $? >../format.exit
ruff check tests/canonical/option_fixtures >../fixture.log 2>&1
ruff format --check tests/canonical/option_fixtures >>../fixture.log 2>&1
mypy >../mypy.log 2>&1
echo $? >../mypy.exit

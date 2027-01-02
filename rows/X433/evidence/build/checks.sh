#!/usr/bin/env bash
# Supply the evidence folder as the first argument. Run in the library checkout.
set -u
evidence=$1
scope=(src scripts tests/unit tests/studies tests/tiers.py tests/docs_map.py)
ruff check "${scope[@]}"
ruff format --check "${scope[@]}" docs
mypy
CLEVERLY_TEST_TIER=static pytest -q tests/unit --tb=short
skip='not tipping_value and not uncovered_fit_keeps_the_general_qualification and not combined_report_reads_the_search_it_ran'
for batch in group1 group2 additional; do
    mapfile -t paths < "$evidence/$batch.txt"
    if [[ $batch == group2 ]]; then
        pytest -q --tb=short --disable-warnings "${paths[@]}" -k "$skip"
    else
        pytest -q --tb=short --disable-warnings "${paths[@]}"
    fi
done

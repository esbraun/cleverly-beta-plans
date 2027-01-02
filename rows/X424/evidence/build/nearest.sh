# Run from the library root, one pytest process.
python -m pytest -q --disable-warnings --tb=short $(cat ../plans/rows/X424/evidence/build/near.txt) -k 'not tipping_value and not uncovered_fit_keeps and not combined_report_reads and not warm_reading_finds_a_real_executor'

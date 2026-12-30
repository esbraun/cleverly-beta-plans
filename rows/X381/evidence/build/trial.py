"""Collect the final score tests against the frozen trial outside the library checkout."""
import pytest,shutil
from pathlib import Path
import cleverly
assert Path(cleverly.__file__).resolve().is_relative_to(Path('../scratch/trial').resolve())
check=Path('../scratch/check/tests')
(check/'unit').mkdir(exist_ok=True,parents=True)
(check/'canonical/score_assessment').mkdir(exist_ok=True,parents=True)
for file in ['unit/test_score_assessment_tmle.py','unit/test_score_silent_cells.py','canonical/score_assessment/property-replicates.parquet']:
 shutil.copyfile(Path('tests')/file,check/file)
raise SystemExit(pytest.main(['-q','--disable-warnings','--tb=short',str(check/'unit'),'-k','test_t1_the_exact_law or test_t2_a_change or test_t3_the_log_ratio or test_t4_rows or test_t4_the_order or test_t4_two_scores or test_t5_refusals or test_t6_two_scores or test_the_unit_of_a_score or test_t8_the_substitution_equals or test_first_draw_of_each or test_t10_the_paired_row or test_t11_a_rank or test_t12_scores or test_t13_a_score or test_t13_an_interval or test_t14_a_registered or test_t15_scores or test_t15_a_ or test_t16_a_fitted']))

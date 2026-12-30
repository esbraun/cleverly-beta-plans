import sys,runpy
from tests.unit._recorded_floor import recorded_limit
import tests.studies.few_cluster_longitudinal_designs as S
with recorded_limit(): runpy.run_path('/tmp/x353/iso.py',run_name='x')

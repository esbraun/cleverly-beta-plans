import runpy, pathlib, inspect, hashlib
import cleverly
from tests.unit.test_score_silent_cells import frame,pattern,assess,shown
path=pathlib.Path(cleverly.__file__).resolve()
if 'trial' in path.parts:
 root=path.parents[2]
 for row in pathlib.Path(__file__).with_name("frozen.txt").read_text().splitlines():
  digest,file=row.split()
  assert hashlib.sha256((root/file).read_bytes()).hexdigest()==digest
 print("trial hashes unchanged")
for unit in [1e-6,5e-11,1e10]:
 test=runpy.run_path('../tmle/tests/unit/test_score_silent_cells.py')['test_the_unit_of_a_score_moves_no_label_of_its_calibration']
 try: test(unit)
 except AssertionError: print(unit,'failed'); assert 'base' in path.parts and unit!=1e-6
 else: print(unit,'passed'); assert unit==1e-6 or 'base' not in path.parts

"""Use the final reader with the plan's registry and joint mean correction."""
from pathlib import Path
import os,studies2
from cleverly.estimators.drtmle import _read_reduction
os.chdir(Path(__file__).resolve().parent)
studies2.declare=lambda:None
studies2.simple=lambda z,p:_read_reduction(z,p)[1]
studies2.scan()
assert Path('routes2.csv').read_bytes()==Path('../../probes/routes2.csv').read_bytes()
print('identical route table')

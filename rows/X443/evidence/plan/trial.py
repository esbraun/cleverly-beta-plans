"""Scratch-only source experiment. Run in a fresh process before loading fixtures."""
from pathlib import Path
from shutil import copytree
import sys
import tempfile
import os
root=Path(os.environ["PYTHONPATH"].split(os.pathsep)[0])
tmp=tempfile.TemporaryDirectory()
scratch=Path(tmp.name)
copytree(root/"cleverly",scratch/"cleverly")
sys.path.insert(0,str(scratch))
def edit(filename,old,new):
    path=scratch/"cleverly"/"inference"/filename
    s=path.read_text()
    assert s.count(old)==1
    path.write_text(s.replace(old,new))
anchor="        if self.covariance_rule == \"second_moment\":\n            return curve, rows, False"
edit("influence.py",anchor,"""        if self._level_loss is not None and self.components is not None and 0 < self._unit < 1 and self.variance >= np.finfo(float).tiny and self._unit**2 >= np.finfo(float).tiny:
            curve = curve / self._unit
"""+anchor)
from reach import *
import cleverly
assert Path(cleverly.__file__).is_relative_to(scratch)

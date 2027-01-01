from pathlib import Path
import runpy
from cleverly.learners import _threads as u
u._controller()
import torch
torch.set_num_threads(4)
try:
    runpy.run_path(str(Path(__file__).with_name("matrix.py")))
finally:
    assert torch.get_num_threads()==4 and not u._STACK

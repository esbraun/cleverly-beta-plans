import sys
from pathlib import Path
from unittest.mock import patch
sys.path.append("driver/rows/X385/replay")
import holds
out=Path("scratch/stop-test")
out.mkdir()
slug="learned-rule-ep-declared"
replace=Path.replace
def overlap(temp,path):
    with patch.object(Path,"replace",replace):
        holds.record(out,slug,"second screen","B")
    return replace(temp,path)
try:
    with patch.object(Path,"replace",overlap):
        holds.record(out,slug,"first screen","A")
except FileNotFoundError:
    print("first writer: FileNotFoundError")
print("stopped",list(holds.stopped(out)))

"""Only the reviewed X165 tail confirmation can reach the shared supervisor."""
from pathlib import Path
import sys

from long_sampling_worker import bind

OUT = Path("runs/R-long-confirm165")
CELLS = {"tail": (16_000, 50, 35_700_000)}
STEP = 80

if __name__ == "__main__":
    sys.exit(bind(sys.argv[1:], OUT, CELLS, STEP, "probes/R/long_confirm165_main.py",
                  {"rmain-x165-confirm-a": ["tail"]}))

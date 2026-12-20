"""Bind R_worker to the eight fixed X164 assignments, one fresh VM per range."""
from pathlib import Path
import sys

from long_sampling_worker import bind

OUT = Path("runs/R-long-x164")
# Total independent frames, frames per chunk and seed of the first frame.
CELLS = {"q05": (800,1,220000), "twin": (3000,3,30300000)}
STEP = 100
ALLOWED = {f"rmain-x164-{cell}-{suffix}":[f"{cell}:{j*width}:{(j+1)*width}"]
           for cell,width in (("q05",200),("twin",250))
           for j,suffix in enumerate("abcd")}


if __name__=="__main__":
    sys.exit(bind(sys.argv[1:],OUT,CELLS,STEP,"probes/R/long_sampling_panel.py",ALLOWED))

import sys, pathlib
root=pathlib.Path("plans/rows/X353")
sys.path.extend(map(str,[root/"probes",root/"evidence-review"]))
import proto6 as P
sys.modules["proto5"]=P
from laws5 import *
def mode(ship):
    P.hz.HazardInputs.boundary_cells=P._bc if ship else P.boundary_cells
    P.use("ship" if ship else "new")
def source(name):
    return (root/"evidence-review"/(name+".py")).read_text()


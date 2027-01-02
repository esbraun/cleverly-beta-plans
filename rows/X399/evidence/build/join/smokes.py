"""Record only the ten independent smoke fits in each cell."""
from tests.studies.x399 import cells,draw
import json,sys
records={name:{"rows":[row for i in range(10) for row in draw(j,i,True)]} for j,name in enumerate(cells)}
with open(sys.argv[1],"w") as out:
    json.dump(records,out,default=lambda v:v.item(),separators=(",",":"))

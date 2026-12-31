"""Run against BASE from the checkout parent, with base/src and base on PYTHONPATH."""
from pathlib import Path
import sys
import ast
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'replay'))
from replay import bands,pair
key=next(k for k in bands._payloads() if k[0][:2]==('survival_crossfit',1082))
print(key)
r=pair(bands._fit_replication,key,bands._draw(key))
print("off rows",len(r['off']['rows']),"on",r['on']['flags'])
got,want=r['on']['failure'].split(" covers ")[1].split(", not ")
print("missing",sorted(set(ast.literal_eval(want))-set(ast.literal_eval(got))))

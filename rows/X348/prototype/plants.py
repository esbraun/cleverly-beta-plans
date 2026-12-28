import hashlib,os
from dataclasses import replace
from pathlib import Path
def pytest_sessionstart(session):
 from cleverly._support import registered_rows
 global a,b,key,cells,digest
 rows={r.id:r for r in registered_rows()}
 a=rows['T52.scaled_var.one_step.binary']
 b=rows['T55.stacked']
 key,cells=a.key,b.cells
 digest=hashlib.sha256(repr((a,b)).encode()).hexdigest()
 object.__setattr__(a,'key',replace(key,family=key.family|{'P4'}))
 object.__setattr__(b,'cells',(cells[0],cells[1].replace('atc_known_score_stacked','att_known_score_in_sample')))
 assert cells!=b.cells and key!=a.key
def pytest_sessionfinish(session):
 object.__setattr__(a,'key',key)
 object.__setattr__(b,'cells',cells)
 assert digest==hashlib.sha256(repr((a,b)).encode()).hexdigest()
 Path('../tmp/hash'+str(os.getpid())).write_text(digest)

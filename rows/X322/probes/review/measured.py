import sys; sys.path[:0]=['/tmp/x322-review']
from proto import *
import cleverly; print(cleverly.__file__)
from dataclasses import replace
from cleverly.validation import refute
from cleverly.validation._interpretation import fit_configuration, resolve
import tests.studies.refuter_calibration_band as B, tests.studies.ovb_limit_coverage as O, tests.studies._learned_rule_ovb_limits_law as S
from cleverly.sensitivity.omitted_variable import omitted_variable_bounds as ob
for seed in (5,6,7):
    for cell,dr in (("PJ1",B.draw_point),("LJ1",B.draw_panel)):
        r=B.fit_cell(cell,dr(2000,seed),3); c=fit_configuration(r,B.CELLS[cell].estimand); t=B._placebo(r,B.CELLS[cell],11) if seed==5 else None
        print(cell,seed,c.target,"|",t and (t.rung,t.passed), resolve("placebo","t",replace(c,replicates=20,placebo_draw=B.CELLS[cell].placebo_draw)).licensed)
    for cell in ("O1","O2","O3","O4","O5"):
        x=O.fit(cell,O.draw_from_seed(cell,2000,seed)[0])
        for lab in O.CELLS[cell].parameters:
            q,n=O.parameter_result(cell,x,lab); b=ob(q,n,cf_y=.3,cf_d=.2,rho=1.); print(cell,seed,n,fit_configuration(q,n).target,b.limit_reading.rung if b.limit_reading else None, "" if b.limit_reading.licensed else b.limit_reading.sentence[-120:])
    s=S.fit("S6",S.draw("S6",2000,seed),3)
    for n in s.estimates:
        if "learned_rule" in n: b=ob(s,n,cf_y=.3,cf_d=.2,rho=1.); print("S6",seed,n,fit_configuration(s,n).target,b.limit_reading.rung,"" if b.limit_reading.licensed else b.limit_reading.sentence[-120:])

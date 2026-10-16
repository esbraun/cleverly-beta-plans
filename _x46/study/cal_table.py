from tests.unit import test_longitudinal_repeated_crossfit_design as t
p=t.p
for label,(fs,sc,name) in p.CALIBRATION.items():
    n=p.FIT_SETS[fs][2]
    try: row=t.probe(t.SETS[sc],sc,name)
    except ValueError: continue
    print(label, round(row.standardized_bias,4), round(row.se_ratio,4), row.replicates, [round(t.calibrated_pass_probability(row,n,R),4) for R in (3600,4800,6000)], round(t.predictive_calibration(row,n,6000),4))
for h in (2,3):
    row=t.probe("s@8000","law_s",t.s.s_contrast(h)); print("s h",h, round(row.standardized_bias,3), round(row.se_ratio,4), round(t.calibrated_pass_probability(row,8000,6000),4))
for sc,st in (("law_d_ltmle","d@2000"),("law_s","s@2000"),("law_c","c@2000"),("law_m","m@2000")):
    for label,(fs,s2,name) in p.CALIBRATION.items():
        if s2!=sc: continue
        row=t.probe(st,sc,name); print("2000",label, round(row.se_ratio,4), round(t.calibrated_pass_probability(row,2000,6000),4))
    if sc=="law_s":
        row=t.probe(st,sc,t.s.s_contrast(3)); print("2000 s h3", round(t.calibrated_pass_probability(row,2000,6000),4))

import subprocess,os,pathlib
R=pathlib.Path("../cleverly-tmle/src/cleverly")
M=[("floor uses clusters-blind square","inference/influence.py","floor = float(np.linalg.norm(v))","floor = float(np.linalg.norm(v)) ** 2"),
("step of a third","inference/influence.py","k /= 2","k /= 3"),
("blend toward zero","inference/influence.py","(1 - k) * base + k * signed","base + k * (signed - base) * 1.02"),
("gate ignores truncation","inference/influence.py","return None if np.any(bounded.units) else bounded.values","return bounded.values"),
("gate ignores sample law","inference/influence.py","        divides_by_declaration(data)\n        and not","        data.known_treatment is not None\n        and not"),
("gate ignores missing outcome","inference/influence.py","        and not data.has_missing_outcome\n",""),
("score gate always off","effect_curves.py","            if declared:\n","            if False:\n"),
("score loading keeps fitted matrix","effect_curves.py","                jacobian = _ratio_jacobian(jacobian, phi, e, w, d_t + d_r)\n            calibration","                calibration_matrix = _ratio_jacobian(jacobian, phi, e, w, d_t + d_r)\n            calibration_matrix = calibration_matrix if declared else jacobian\n            calibration"),
("strata not passed","estimators/tmle.py","                ratio_inverse=ratio_inverse,\n                index=index,\n                natural_course","                index=index,\n                natural_course"),
("folds not passed","estimators/tmle.py","            ratio_inverse=ratio_inverse,\n            index=index,\n            drop_undefined","            index=index,\n            drop_undefined"),
("arms swapped","estimators/tmle.py","targeted.propensity.column_for(arm)","1 - targeted.propensity.column_for(arm) if targeted.propensity.column_for(arm) < 2 else 2")]
for n,f,a,b in M:
    p=R/f;s=p.read_text();assert s.count(a)==1,(n,s.count(a));p.write_text(s.replace(a,b))
    r=subprocess.run("timeout 90 python -m pytest -q -p no:cacheprovider tests/unit/test_log_ratio_inference.py -n 4 2>&1 | tail -1",shell=True,cwd="../cleverly-tmle",env=os.environ|{"PYTHONPATH":str(R.parent)},capture_output=True,text=True)
    p.write_text(s);print(n,"|",r.stdout.strip(),flush=True)

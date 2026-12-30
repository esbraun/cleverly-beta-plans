from pathlib import Path
base=Path("tmle/src/cleverly")
for file,lines in {
"estimators/tmle.py":[10062,10081,11031,11349,11781,12477,12526],
"targets/base.py":[504,665,673],
"inference/influence.py":[7253,7344],
"estimators/drtmle.py":[1247,1627,1882],
"estimators/reduced.py":[1299,1300,1316,1385,1391],
"validation/drtmle.py":[688,933],
"_support_families/_build.py":[75,77],
"sensitivity/positivity.py":[1262],
"inference/replicate.py":[560],
"validation/score.py":[1126],
"validation/_fit_record.py":[493]}.items():
    code=(base/file).read_text(encoding='utf8').splitlines()
    print(file,[(i,code[i-1].strip()) for i in lines])

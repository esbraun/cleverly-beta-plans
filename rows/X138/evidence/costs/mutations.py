"""Run using the build import paths. Each temporary edit must break its test."""
from dataclasses import replace
from unittest.mock import patch
from cleverly.learners import _cost as c
from tests.unit import test_cost_forms as t

h = "hist_gradient_boosting"
for task, args in [
    ("classification", (1000,(4,5,6,7),.380603763,.69240436472,.41678726000009353)),
    ("regression", (20000,(1,2,3,24),2.628275933,3.39585785005,2.759518709002549)),
]:
    model = c.COSTS[h,task]
    def check():
        t.test_calibrated_boosting(task,*args)
    def try_change(key, value, test, label):
        test()
        with patch.dict(c.COSTS,{key:value}):
            try:
                test()
            except AssertionError:
                print(key,label,"failed")
            else:
                raise AssertionError(label)
        test()
        print("restored PASS")
    try_change((h,task),replace(model,cpu=replace(model.cpu,a=model.cpu.a[::-1])),check,"swap classes")
    try_change((h,task),replace(model,cpu_delta={2:c.Delta(0,(0,)*4,(0,)*4)}),check,"zero delta")
    try_change((h,task),replace(model,cpu_delta={2:model.cpu_delta[2],4:model.cpu_delta[2]},wall_delta={2:model.wall_delta[2],4:model.wall_delta[2]}),check,"price four threads")
    try_change(("random_forest",task),model,lambda:t.test_calibration_miss("random_forest",task),"price forest")
try_change(("lasso","regression"),model,lambda:t.test_calibration_miss("lasso","regression"),"price regression")
k=("lasso","classification")
m=c.COSTS[k]
try_change(k,replace(m,cpu=replace(m.cpu,c=0)),t.test_calibrated_lasso,"drop width")
try_change(k,replace(m,cpu=replace(m.cpu,v0=0)),t.test_calibrated_lasso,"bypass domain")
try_change(k,replace(m,cpu_factor={4:((1000,1),)},wall_factor={4:((1000,1),)}),t.test_calibrated_lasso,"add factor")

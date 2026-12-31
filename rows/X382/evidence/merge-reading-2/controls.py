from common import *
import traceback
def run():
    src=Path("tmle/tests/unit/test_positive_weight_nodes.py").read_text()
    ns=dict(__name__="probe")
    exec(compile(src,"tests/unit/test_positive_weight_nodes.py","exec"),ns)
    for model,expected in (("iterated_mean",1/3),("hazard",5/18)):
        try: ns["test_rows_without_weight_do_not_merge_two_orders"](model,expected)
        except AssertionError as e:
            tb=e.__traceback__.tb_next
            line=src.splitlines()[tb.tb_lineno-1]
            v=tb.tb_frame.f_locals
            print(model,line.strip(),"extra",v["extra"],"reach",v["reach"],"expected",expected,"psi",v["estimate"].psi)
            assert tree=="before" and "assert reach" in line and v["extra"]>0
        else:
            assert tree=="tmle"
            print(model,"pass")
    if tree=="tmle":
        c=(first/"control.py").read_text()
        c=c[:c.index("prior={}")] + c[c.index("original=t.screen"):]
        c=c[:c.index("    try: prior")] + c[c.index("    def stats"):]
        exec(c,{})
save("controls-"+tree,run)

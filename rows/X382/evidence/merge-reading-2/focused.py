from common import *
import pytest,uuid
def run():
    base="tmp/x382-"+uuid.uuid4().hex
    code=pytest.main(["-q","-p","no:cacheprovider","--basetemp",base,
        "tmle/tests/unit/test_positive_weight_nodes.py::test_rows_without_weight_do_not_merge_two_orders",
        "tmle/tests/unit/test_deep_ltmle_stack_screen.py::test_one_bin_is_the_shipped_fluctuation"])
    assert code==0
save("focused",run)

"""Run from the library root. Count only nested limit work, with no learner or draw."""
from collections import Counter
from contextlib import ExitStack
from subprocess import check_output
import sys
from types import ModuleType
from unittest.mock import patch

import sklearn.ensemble
import threadpoolctl

print("threadpoolctl", threadpoolctl.__version__, "torch loaded", "torch" in sys.modules)
for rev in ("45645f68", "283c6af01b0fb3f4743d9e4a44bac4f3d74c4980"):
    source = check_output(["git", "show", rev + ":src/cleverly/learners/_threads.py"])
    scope = ModuleType("limit_" + rev)
    sys.modules[scope.__name__] = scope
    exec(compile(source, "_threads.py", "exec"), vars(scope))
    with scope.thread_limit(1):
        pools = scope._controller().lib_controllers
        with ExitStack() as stack:
            def watch(pool, name):
                return stack.enter_context(patch.object(pool, name, wraps=getattr(pool, name)))

            calls = [(p.internal_api, watch(p, "get_num_threads"), watch(p, "set_num_threads"))
                     for p in pools]
            with scope.thread_limit():
                pass
            counts = Counter((api, get.call_count, put.call_count) for api, get, put in calls)
        for (api, reads, writes), number in sorted(counts.items()):
            print(rev[:8], api, number, "pools, each", reads, "reads", writes, "writes")

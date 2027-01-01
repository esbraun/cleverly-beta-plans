from contextlib import contextmanager
from importlib import import_module
from unittest.mock import patch
import numpy as np

tmle = import_module("cleverly.estimators.tmle")


@contextmanager
def surfaces(info):
    natural = tmle.natural_course_mean
    records = tmle._point_records

    def observe(y,targeted,*args,**kw):
        info["O"] = targeted.observed.copy()
        result = natural(y,targeted,*args,**kw)
        info.setdefault("obs",{})[result.psi] = info["O"]
        return result

    def capture(context,nuisance,*args,**kw):
        info["pi"] = nuisance.missingness
        info["B"] = context.targeted.arms[context.reference].copy()
        if context.observed.all():
            info["O"] = context.scaled.copy()
        return records(context,nuisance,*args,**kw)

    with patch.object(tmle,"natural_course_mean",observe),patch.object(tmle,"_point_records",capture):
        yield

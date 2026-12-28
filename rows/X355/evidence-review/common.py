"""Shared set-up of the X355 check. Run with PYTHONPATH=<cleverly-tmle checkout>:<its src>."""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("OMP_NUM_THREADS","1")
import numpy as np, pandas as pd
from sklearn.dummy import DummyClassifier
from tests.unit.test_unseen_history_status import *  # noqa
from tests.unit._unseen_history_support import *  # noqa

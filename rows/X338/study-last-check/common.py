from tests.unit import test_msm_cumulative_bound_design as t
s,p,l,r=t.study,t.pilot,t.law,t.properties
import numpy as np,pandas as pd,json,io,contextlib,pytest
from unittest.mock import patch
from pathlib import Path
from tempfile import mkdtemp
def probe(title,f):
 try: print(title,f())
 except Exception as e: print(title,type(e).__name__,str(e)[:105])
def temp(): return Path(mkdtemp(dir='scratch'))

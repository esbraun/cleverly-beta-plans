"""P02: width of the default adaptive TMLE dictionary (phi, psi) and its dense memory, by p.

The harness "point" law (70% continuous correlated, 20% binary, 10% categorical with 5-50
levels), the default WorkingBasis / WorkingDictionary as the fit builds them on all rows, and
the bytes of one dense (n x J) float64 copy at n = 100,000 and of a J x J Gram.

    PYTHONPATH=<audit folder> python p02_dictionary_width.py
"""
import numpy as np
from harness import data
from cleverly.estimators._working_basis import WorkingBasis, WorkingDictionary
import inspect
print(inspect.signature(WorkingDictionary.fit))
import pandas as pd
for p in (5, 10, 20, 40, 100, 300):
    # The harness law holds categoricals as pandas "category", which cleverly one-hot encodes
    # before the dictionary (as the fit sees them); "codes" would understate the width.
    frame, truth = data.make("point", n=4000, p=p, seed=0, n_truth=1000)
    x = pd.get_dummies(frame[truth.design["adjustment"]], drop_first=True).to_numpy(dtype=float)
    basis = WorkingBasis().fit(x)
    phi = basis.transform(x)
    J = phi.shape[1]
    Jpsi = 2 * J
    print(f"p={p:4d} encoded inputs={x.shape[1]:5d} phi cols={J:6d} psi cols~{Jpsi:6d}  one n=100k psi copy={8e5*Jpsi/1e9:7.2f} GB  psi Gram={8*Jpsi**2/1e9:7.2f} GB")

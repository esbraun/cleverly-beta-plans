from cleverly.inference import _hidden
import numpy as np
if hasattr(_hidden,'_ratio_inputs'):
    from tests.studies import x424 as study
else:
    import study
for cell in range(8):
    for i in (0,3,8):
        row=study.one(cell,i,True)
        print(*row[:2],*(f'{v:.10f}' for v in row[2:6]),*row[6:])

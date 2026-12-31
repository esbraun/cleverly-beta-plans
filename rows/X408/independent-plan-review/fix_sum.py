import span,inspect
s=inspect.getsource(span.decide).replace("width=max(width,hi-lo)","width+=hi-lo"); exec("import numpy as np\n"+s,span.__dict__)

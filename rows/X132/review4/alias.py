# A SeedSequence tag of 0 aliases the bare seed: SeedSequence([s, 0]) == SeedSequence(s) ==
# default_rng(s), the stream sibling studies draw their data from (calibration_slope_warning.py:210).
import numpy as np
S = np.random.SeedSequence
print(S(7).generate_state(2), S([7, 0]).generate_state(2), S([7, 3]).generate_state(2))

from unittest.mock import patch
from tests.studies import mar_hidden as m

original = m.np.random.default_rng
for i in range(12):
    def fresh(seed=None):
        if isinstance(seed, list) and len(seed) == 5:
            return original([43490731, i, 123])
        return original(seed)
    with patch.object(m.np.random, "default_rng", fresh):
        print(m.one(4, i, True)[4], flush=True)

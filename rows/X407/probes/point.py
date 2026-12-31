from collapse import *

warnings.simplefilter("ignore")
LTMLE._resolve_tilts = resolved
for j in [1, 2]:
    frame = panel()
    col = "A" + str(j)
    p = (frame.W > 0).astype(float)
    frame.Y += p - frame[col]
    frame[col] = p
    frame["G"] = p
    frame["B"] = 1 - p

    def make(t):
        def density(h):
            z = (h["W"] > 0).astype(float)
            return np.column_stack([1 - z, z])

        f, c = script()
        n = (T if t is T else Stochastic(density, "q", density_kind="known"), f)
        return n if j == 1 else n[::-1], c

    pair(
        make,
        frame=frame,
        cols=dict(treatment_probabilities={col: {0: "B", 1: "G"}}),
        v="jackknife",
    )

from check import *


def case(code):
    frame = panel()
    nodes = []
    cont = []
    probs = {}
    for i, z in enumerate(code, 1):
        a = "A" + str(i)
        if z in "HDP":
            cont.append(a)
            frame[a] = np.random.default_rng(40 + i).normal(size=len(frame))
        else:
            probs[a] = {0: "P", 1: "P"}
        nodes.append(
            dict(
                T=T,
                S=S,
                F=script()[0],
                H=Shift(0.25, cap=None),
                D=Shift(0.25, cap=DoseQuantile(0.75), target="fold_average"),
                P=Shift(0.25, cap=DoseQuantile(0.75), target="population"),
            )[z]
        )
    frame.Y = (
        frame.A1 + frame.A2 + frame.W + np.random.default_rng(8).normal(size=len(frame))
    )
    return tuple(nodes), dict(
        frame=frame,
        cols=dict(continuous_treatment=cont, treatment_probabilities=probs or None),
        density_bins=10,
    )


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    for code in map("".join, itertools.product("TSFHDP", repeat=2)):
        for k in [1, 5]:
            nodes, kw = case(code)
            try:
                r = est(run(nodes, k, **kw))
                print(code, k, round(r.psi, 6), r.inference)
            except Exception as e:
                print(code, k, type(e).__name__, str(e)[:130])

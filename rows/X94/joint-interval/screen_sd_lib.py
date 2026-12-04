"""The S libraries of screen_sd.py, importable without running a draw."""
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, PolynomialFeatures, StandardScaler
import sys
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies.fractional_glm import QuasiBinomialGLM


def node_and_baseline(x):
    """The baseline W1..W3 and the node's own covariate L_t: the history's first three and last
    columns (`LongitudinalData.history_names`)."""
    return x[:, [0, 1, 2, -1]]


def poly2(select=True):
    steps = [FunctionTransformer(node_and_baseline)] if select else []
    return make_pipeline(*steps, PolynomialFeatures(2, include_bias=False), StandardScaler(), QuasiBinomialGLM())


LIBRARIES = {
    "poly2": lambda: poly2(True),          # S: degree 2 in (W, L_t), the declared library
    "poly2hist": lambda: poly2(False),     # degree 2 in the whole history (overfits late nodes)
    "main": lambda: QuasiBinomialGLM(),    # main terms in the whole history (JSm)
}



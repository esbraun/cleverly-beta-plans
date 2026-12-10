"""C2/C7: both access levels agree; pickle and save/load keep predictions; build_module matches."""

import io
import pickle
import tempfile
from pathlib import Path

from _common import REGIMENS, SMALL, fit_kwargs, simulate

import numpy as np
import torch

import cleverly
from cleverly.learners.torch import TDTransformer
from cleverly.longitudinal import LongitudinalData, LTMLE
from cleverly.longitudinal.joint import panel_inputs

frame = simulate(300, n_nodes=3, seed=4)
kw = fit_kwargs(3)
net = TDTransformer(random_state=11, **SMALL)

# Estimator level, one fold, keep_learners.
res = LTMLE(REGIMENS, n_folds=1, horizons=(3,), random_state=2, keep_learners=True,
            joint_learner=net).fit(frame, **kw)
kept = res.repeats[0].fitted_learners["joint"]
print("kept type:", type(kept).__name__, getattr(kept, "keys", lambda: None)())
fold_net = kept[0]
fold_net = getattr(fold_net, "learner", fold_net)
print("kept learner class:", type(fold_net).__name__)

# Direct level.
data = LongitudinalData.from_frame(frame, **kw)
tokens, followers, arms = panel_inputs(data, REGIMENS)
direct = TDTransformer(random_state=11, **SMALL).fit_panel(tokens, followers, arms, (3,))
same = all(np.array_equal(direct.state_[k], fold_net.state_[k]) for k in direct.state_)
print("direct fit_panel state == LTMLE one-fold kept state:", same)

# build_module agrees with predict_heads.
heads = direct.predict_heads(tokens)
mod = direct.build_module()
with torch.no_grad():
    out = mod(direct.to_tensor(tokens))
print("build_module max |q diff|:", float(np.abs(out.q.double().numpy() - heads.q).max()))
print("to_tensor device=cpu ok:", direct.to_tensor(tokens, device="cpu").values.device)

# Pickle round trip.
back = pickle.loads(pickle.dumps(direct))
print("pickle predict equal:", np.array_equal(back.predict_heads(tokens).q, heads.q))

# Result save/load.
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "res.clv"
    try:
        res.save(path)
        loaded = cleverly.load(path)
        print("save/load summary equal:", loaded.to_frame().equals(res.to_frame()))
    except Exception as error:  # noqa: BLE001
        print("save/load error:", type(error).__name__, error)

# Ensemble: build_module vs predict_heads.
ens = TDTransformer(random_state=5, n_networks=3, **SMALL).fit_panel(tokens, followers, arms, (3,))
h = ens.predict_heads(tokens)
with torch.no_grad():
    o = ens.build_module()(ens.to_tensor(tokens))
print("ensemble build_module max |q diff|:", float(np.abs(o.q.double().numpy() - h.q).max()))
print("ensemble hidden in predict_heads:", h.hidden is None)

# Hook-carrying learner pickles (cloudpickle of a lambda module factory).
def factory(spec, generator):
    from cleverly.learners.torch._transformer_module import TDTransformerModule
    return TDTransformerModule(spec, generator)
hooked = TDTransformer(random_state=5, module=factory, **SMALL).fit_panel(tokens, followers, arms, (3,))
again = pickle.loads(pickle.dumps(hooked))
print("hooked pickle predict equal:", np.array_equal(again.predict_heads(tokens).q, hooked.predict_heads(tokens).q))

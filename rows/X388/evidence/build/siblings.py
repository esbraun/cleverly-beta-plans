"""Run once in each tree. Keep raw sibling arrays and measured changes after a failed raw check."""

from pathlib import Path
import json
import numpy as np
import cleverly
from cleverly import msm
from cleverly.effect_modification import EffectModificationSet
from cleverly.fluctuation import node_arms

tree = Path.cwd().name
assert Path(cleverly.__file__).is_relative_to(Path.cwd())
root = Path(__file__).parent
record = {}


def save(name, value):
    a = np.asarray(value)
    record[name] = [a.dtype.str, a.shape, a.tobytes().hex()]


rng = np.random.default_rng(388)
n = 701
w = rng.uniform(0.2, 1.7, n)
q = rng.normal(size=(n, 15))
h = rng.uniform(0.2, 1.7, q.shape)
v = rng.normal(size=q.shape)
v[:, 5:] = 310 + 0.5 * v[:, 5:]
x = np.stack((np.ones_like(v), v), axis=2)
mass = h.copy()
mass[:, 5:] = 0
model = msm.MSMSet(
    ("1", "dose"),
    x,
    mass,
    tuple(range(15)),
    dose_values=tuple(range(15)),
    n_coarse=5,
    fine_weights=h[:, 5:],
    observed_design=x[:, 0],
    observed_weights=w,
)
shifts = []
for budget in (2**40, 2**17):
    node_arms.TILE_BYTES = budget
    for dense in (True, False):
        index = np.arange(n)
        a, b = msm.quadrature_shift(model, q if dense else lambda i: q[i], w, [index])
        save(str((budget, dense)), a)
        shifts.append([b[0, 0] + 310 * b[0, 1], 0.5 * b[0, 1]])
for kind in ("identity", "logit", "log"):
    fit = msm.solve_projection(x[:, :5], mass[:, :5], 1 / (1 + np.exp(-q[:, :5])), w, kind)
    for key in ("beta", "jacobian", "score", "converged", "n_iter"):
        save(kind + key, getattr(fit, key))
for scale in ("difference", "log_ratio"):
    model = EffectModificationSet(("1", "V"), x[:, 0], (0, 1), (1, 0), scale)
    fit = model.project(np.exp(q[:, :2]), w)
    for key in ("beta", "jacobian", "score", "converged", "n_iter"):
        save(scale + key, getattr(fit, key))
hard = []
for n in (1200, 60000):
    z = np.tile([-1.0, 1.0], n // 2)
    x = np.column_stack((np.ones(n), 45000.13 + z))
    y = 0.5 + 0.2 * z
    for step in (n, 19 if n == 1200 else 997):

        def tiles():
            for i in range(0, n, step):
                rows = slice(i, i + step if i < 60 * step else n)
                if i > 60 * step:
                    break
                yield (
                    x[rows, None, :],
                    np.ones((len(y[rows]), 1)),
                    y[rows, None],
                    np.ones_like(y[rows]),
                )

        fit = msm.solve_projection_tiles(tiles, n, 2)
        t = np.array([[1, 45000.13], [0, 1]])
        noise = np.tile([-0.1, -0.1, 0.1, 0.1], n // 4)
        curve = np.linalg.solve(fit.jacobian, (x * (noise + y - x @ fit.beta)[:, None]).T).T @ t.T
        hard.append(list(t @ fit.beta))
        print(
            n,
            step,
            "max coefficient error",
            max(abs(t @ fit.beta - [0.5, 0.2])),
            "curve",
            np.max(abs(curve - np.column_stack((noise, z * noise)))),
            "relative SE",
            max(abs(curve.std(axis=0) / 0.1 - 1)),
        )
payload = json.dumps(dict(raw=record, fine=shifts, hard=hard), sort_keys=True)
(root / f"{tree}-sibling.json").write_text(payload + "\n", newline="\n")
if tree == "tmle":
    old = json.loads((root / "base-sibling.json").read_text())
    assert old["raw"] == json.loads(payload)["raw"]
    print(len(record), "exact including coarse siblings")
    print("fine max mapped move", np.max(abs(np.array(shifts) - old["fine"])))
    print("outside admission max mapped move", np.max(abs(np.array(hard) - old["hard"])))

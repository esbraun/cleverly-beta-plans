from check import *
from cleverly.longitudinal.regimen import _is_point_mass


def resolved(self, data, plans):
    start = len(seen)
    out = []
    for p, q in zip(plans, patch(self, data, plans)):
        if p.has_tilt and p.fold_plans:
            for j in range(1, data.n_times + 1):
                if not p.is_tilt_node(j):
                    continue
                mask = data.uncensored_through(j - 1) & data.event_free_through(j - 1)
                den = q.policy_at(j)
                if not _is_point_mass(den[mask]):
                    continue

                def fix(a):
                    v = a.values.copy()
                    v[:, j - 1] = np.where(mask, den.argmax(axis=1), 0.0)
                    pol = list(a.policy)
                    pol[j - 1] = None
                    return replace(
                        a,
                        values=v,
                        policy=tuple(pol),
                        point_mass_nodes=tuple(sorted((*a.point_mass_nodes, j))),
                    )

                q = replace(fix(q), fold_plans=tuple(map(fix, q.fold_plans)))
        out.append(q)
    seen[start:] = [q for q in out if q.fold_plans]
    return tuple(out)

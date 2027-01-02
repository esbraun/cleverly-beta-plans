from pathlib import Path
def edit(file,old,new):
    p=Path("tmle/src/cleverly")/file
    s=p.read_text()
    assert s.count(old)==1,old
    p.write_text(s.replace(old,new))
edit('estimators/tmle.py','''                curves = (
                    None
                    if surfaces is None
                    else (ref.influence_curve / len(rows), obs.influence_curve / len(rows))
                )''','''                surfaces = (pair[0], pair[1])
                curves = (ref.influence_curve / len(rows), obs.influence_curve / len(rows))''')
r='inference/results.py'
edit(r,'''    elif fraction:
        if surfaces is None:
            raise RuntimeError("An untilted fraction needs both fitted surfaces")''','''    elif fraction or grouped is not None:
        if surfaces is None:
            raise RuntimeError("An attributable movement needs both fitted surfaces")''')
edit(r,'arm, natural, estimate.alpha, slopes, ratio=(component,) if component else None','arm, natural, estimate.alpha, slopes, ratio=(component,) if fraction and component else None')
edit('inference/influence.py','''            ratio=ratio or None,
            grouped=grouped,''','''            ratio=ratio or None,
            grouped=grouped,
            fraction=parts[0].scale == "fraction",''')
h='inference/_hidden.py'
edit(h,'''    noise: _Noise | None = None
    if grouped is not None:''','''    noise: _Noise | None = None
    par_noise = None
    if grouped is not None:''')
edit(h,'''            noise = _cluster_noise(group, units, *curves, len(B), z)''','''            noise = _cluster_noise(group, units, *curves, len(B), z)
        elif ratio and curves is not None:
            # The difference has constant slopes. Combine all folds of each unit
            # before squaring, including rows outside the candidate cut.
            i, n = curves
            par_noise = z * np.sqrt(_cluster_credit((n - i) / len(B), units))''')
edit(h,'''                args = (
                    (idx, ends[binary], v[binary], q[binary]),''','''                if par_noise is not None:
                    # Agreement with any responders retains only the slope floor.
                    binary = np.isnan(v)
                    if not binary.any():
                        continue
                args = (
                    (idx, ends[binary], v[binary], q[binary]),''')
edit(h,'''                        finite = abs(change[np.isfinite(change)])
                        reach = max(reach, float(finite.max(initial=0.0)))''','''                        distance = abs(_mar_average(change))
                        if par_noise is not None:
                            squared = _empty_squared(distance, par_noise, np.full_like(distance, par_noise))
                            distance = np.sqrt(np.maximum(0.0, squared))
                        finite = distance[np.isfinite(distance)]
                        reach = max(reach, float(finite.max(initial=0.0)))''')
edit(h,'''            empty, (change + noise) ** 2 - old**2, change**2 + np.maximum(0, noise**2 - old**2)''','''            empty, _empty_squared(change, old, noise), change**2 + np.maximum(0, noise**2 - old**2)''')

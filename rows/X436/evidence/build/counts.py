from tests.unit.test_positive_observations import fit,SDR,_longitudinal_stagewise
for k in (0,80):
    d=_longitudinal_stagewise(fit(k,engine=SDR))
    print(k,[(x.sdr.bound_binding,x.share_truncated) for x in d.rows],d.draw_max_share_truncated)

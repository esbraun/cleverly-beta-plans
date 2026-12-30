from pilot import run, read, bare
from tests.studies import canonical_hazard_time_varying_multinode as h
from cleverly.inference.multiplier import simultaneous_bands


def hazard(label, seed, i):
    d, t = h.draw_from_seed("multinode", 2000, seed)
    r = h.fit(label, d, simultaneous=label == "multinode")
    rows = [dict(name=k, **read(e, t[k])) for k, e in r.estimates.items()]
    if label == "multinode":
        b = r.simultaneous
        if b is not None:
            a = simultaneous_bands(
                {k: bare(e) for k, e in r.estimates.items()},
                random_state=0,
                kind=b.kind,
                n_replicates=b.n_replicates,
                band_scale=b.band_scale,
            )
            for x in rows:
                k = x["name"]
                x.update(
                    band_label=b.support.label,
                    band_low=a.bands[k][0],
                    band_high=a.bands[k][1],
                    reported_band_low=b.bands[k][0],
                    reported_band_high=b.bands[k][1],
                )
    return rows


if __name__ == "__main__":
    for k in h.FITS:
        run(k, hazard, 1000)

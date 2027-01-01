"""Dose route only. Keep all predictions and the existing training loss."""
from contextlib import contextmanager
from unittest.mock import patch
import numpy as np
import cleverly.learners.density as den
import cleverly.estimators.dose_response as dr
from check import sample, fit, gaps

@contextmanager
def repair():
    original = den._grid
    fitter = den.fit_conditional_density

    def positive_fit(learner, covariates, treatment, weights, *args, **kw):
        def checked(values, eligible, *a, **k):
            mask = np.asarray(weights) > 0
            if eligible is not None:
                mask &= eligible
            return original(values, mask, *a, **k)
        with patch.object(den, '_grid', checked):
            return fitter(learner,covariates,treatment,weights,*args,**kw)

    def quadrature(self,data):
        a = data.treatment[data.weights > 0]
        k = den.default_density_bins(a.size) if self.density_bins is None else self.density_bins
        edges = den.bin_edges(a,k,name=data.treatment_name)
        breaks = dr.density_breaks(edges)
        return k, edges, self.curve.quadrature(breaks), self.curve.quadrature(breaks,refine=2)

    with (
        patch.object(dr.DoseResponseTMLE,'_quadrature',quadrature),
        patch.object(den,'fit_conditional_density',positive_fit),
        patch('cleverly.estimators._nuisance.fit_conditional_density',positive_fit,create=True),
    ):
        yield

if __name__ == '__main__':
    for i,n,k,f in [(0,500,20,.25),(8,980,None,.5)]:
        d,e = sample(i,n)
        x,_ = fit(e,k,f)
        with repair():
            y,_ = fit(e,k,f)
        print(i,gaps(x,y),[(a.inference,b.inference) for a,b in zip(x,y)])

from numpydoc.validate import validate
import runpy
checks = runpy.run_path('docs/conf.py')['numpydoc_validation_checks']
for name in ['inference.ParameterEstimate','inference.with_components','inference.interval_reference','longitudinal.estimator.LongitudinalResult.rmst','longitudinal.estimator.LongitudinalResult.rmtl']:
    print(name, [row for row in validate('cleverly.'+name)['errors'] if row[0] in checks])

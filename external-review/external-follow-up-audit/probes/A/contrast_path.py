"""Fixed paths and documentary scope. No data or randomness required."""
import cleverly.inference as parent
from cleverly.inference import results
from cleverly._inference_status import status_record

for key in ("smooth_contrast", "ratio_contrast", "make_estimate", "absent_probe_control"):
    print(key, "inference", callable(getattr(parent,key,None)),
          "inference.results", callable(getattr(results,key,None)))
print("Expect both contrast helpers at the path in continuous-time-survival.md,",
      "make_estimate at the parent, absent control at neither.")
for key in ("low_dose_support_plugin", "sparse_arm_plugin"):
    rec = status_record(key)
    print(key, rec.interval, rec.reason, rec.plain_reason)
print("Expect completed measurement at the dose threshold and the registered sparse-arm record.")

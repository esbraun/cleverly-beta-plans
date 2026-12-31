from pathlib import Path
import cleverly
print(Path(cleverly.__file__).resolve().relative_to(Path.cwd() / "src").as_posix())
import traceback
from unittest.mock import patch, PropertyMock
from cleverly.inference.influence import ParameterEstimate, ClusterReference
from tests.unit.test_projection_guard import test_panel_limits_use_the_new_reference as check

for case, mutation in [
    ((5193, "t", 0.05512134, 0.03457351),
     patch.object(ParameterEstimate, "std_error", new_callable=PropertyMock, return_value=0.0)),
    ((33467, "r", -0.03881058, 0.17939352),
     patch.object(ClusterReference, "reference_df", return_value=7.0)),
]:
    check(*case)
    with mutation:
        try:
            check(*case)
        except AssertionError as error:
            frame = traceback.extract_tb(error.__traceback__)[-1]
            assert frame.name == check.__name__
            print(case[0], "caught", frame.lineno, frame.line)
        else:
            raise AssertionError("mutation survived")

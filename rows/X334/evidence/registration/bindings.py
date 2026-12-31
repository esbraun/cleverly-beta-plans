from pathlib import Path
import cleverly
import pandas as pd
from tests.canonical import property_differential as p
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
subjects=['correlated-contrast-interval','hazard-time-varying-multinode']
prior=Path('../base/tests/canonical/clause-bindings.csv')
assert not p._write(Path('../scratch/bindings'),subjects,prior=prior)
def others(file):
    df=p.read_bindings(file)
    return df[~df.subject.isin([*subjects,'tests.studies.correlated_contrast_interval'])].reset_index(drop=True)
pd.testing.assert_frame_equal(others(prior),others(p.BINDINGS))
out=f'{len(others(prior))} unrelated witnesses identical, {len(p.read_bindings())} total'
print(out)
Path(__file__).with_suffix('.txt').write_text(out+'\n',newline='\n')

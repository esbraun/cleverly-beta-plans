"""Smallest fix tried for finding 1: _repeats + SplitPoint view on StructuralNestedMeanResult, in a copy of src."""
import re,pathlib
p=pathlib.Path("proto/cleverly/longitudinal/structural.py");s=p.read_text()
i=s.index("class StructuralNestedMeanResult");head,body=s[:i],s[i:]
body=body.replace("    repeats: tuple[StructuralRepeat, ...]\n","    _repeats: tuple[StructuralRepeat, ...]\n",1)
body=body.replace("self.repeats","self._repeats").replace("_refit(folds).repeats[0]","_refit(folds)._repeats[0]")
j=body.index("    @property\n")
body=body[:j]+'''    @property
    def repeats(self):
        """One record per split; points and spreads only when several are combined."""
        if len(self._repeats) < 2:
            return self._repeats
        return tuple(_structural_split(part) for part in self._repeats)

'''+body[j:]
head+=""
helper='''
@dataclass(frozen=True, slots=True)
class SplitPoint:
    psi: float
    plugin_spread: float
    scale: str
    context: str = field(default="one split", init=False)


def _structural_split(part):
    from types import SimpleNamespace
    return SimpleNamespace(**{k: getattr(part, k) for k in ("folds","seed","coefficients","psi_curve","pure_curves","structural_diagnostics","fold_redraws","learner_redraws","fitted_learners","redraws")},
        context="one split",
        estimates={n: SplitPoint(float(e.psi), e.plugin_std_error, e.scale) for n, e in part.estimates.items()})


'''
k=head.rindex("@dataclass")
s=head[:k]+helper+head[k:]+body
s=re.sub(r"(\n        +)repeats=tuple\((parts|repeats)\)",r"\1_repeats=tuple(\2)",s)
p.write_text(s)

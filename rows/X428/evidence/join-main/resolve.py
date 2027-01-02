from pathlib import Path
import re
def edit(path,*func):
 p=Path(path)
 fs=iter(func)
 p.write_text(re.sub(r'^<<<<<<< HEAD\n(.*?)^=======\n(.*?)^>>>>>>> .*?\n',lambda m:next(fs)(*m.groups()),p.read_text(),flags=re.S|re.M))
edit('docs/development/releases.md',lambda a,b:a+'\n'+b.split('\n\n')[1])
edit('src/cleverly/estimators/tmle.py',lambda a,b:b,lambda a,b:a+b.split('\n',1)[1])
def dispatch(a,b):
 return b.split('        if self._contrast is not None and self._contrast.grouped')[0]+a.replace('        elif self._contrast is not None and self.skew_interval:', '''        elif self._contrast is not None and self._contrast.grouped:
            if self.supplies_inference:
                self._apply_bound(self._contrast.bound / self._unit**2)
        elif self._contrast is not None and self.skew_interval:''')
edit('src/cleverly/inference/influence.py',dispatch,lambda a,b:a.replace('if self.node is not None:', 'if self.node is not None and not (self._contrast is not None and self._contrast.net):'))
p=Path('src/cleverly/inference/influence.py')
p.write_text(p.read_text().replace('            existing = self.node.loadings.bound(self.node.gradient / self._unit)','''            existing = (
                self.node.node_variance
                if self._unit == 1.0
                else self.node.loadings.bound(self.node.gradient / self._unit)
            )'''))
p.write_text(p.read_text().replace('self._apply_bound(self._contrast.bound / self._unit**2)','''self._apply_bound(
                    self._contrast.bound / self._unit**2, net=self._contrast.net
                )''').replace('def _apply_bound(self, bound: float)', 'def _apply_bound(self, bound: float, *, net: bool = False)').replace('if self.node is not None and not (self._contrast is not None and self._contrast.net):','if self.node is not None and not net:'))
# Finish with ruff format src/cleverly/inference/influence.py

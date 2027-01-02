"""Check the display and export descriptions and search every page in scope."""
from pathlib import Path
import re
pages=[p for root in ['docs/development','docs/technical-reference','.claude/rules']
       for p in Path(root).rglob('*.md') if 'method-evidence' not in p.parts
       and not p.name.startswith('release-notes-') and p.name!='example-notebooks.md']
pages.extend(Path('docs',n+'.md') for n in ['references','roadmap','architecture-invariants'])
mistakes=0
for p in sorted(pages):
    for n,s in enumerate(p.read_text().splitlines(),1):
        if re.search(r'\[(?:few_rows|few_events|few_clusters|heavy_tail|poor_overlap|same_rows|limits_bind|fixed_weights|not_solved|experimental)\]|(?:reads?|prints?|labelled) `?experimental\b|(?:fold_evaluated|pooled|simultaneous|bootstrap|band|adjusted)_support\b',s):
            print(p,n,'review old display wording')
            mistakes+=1
s=' '.join(Path('docs/technical-reference/inference.md').read_text().split())
for term in ['estimate name followed by a colon','one line','fixed order','JSON','empty string','`caution_counts`','`assumptions`','`cautions`','`where`','`share`','`bootstrap_`','`band_`','`simultaneous_`','`adjusted_`','`fold_evaluated_`','`pooled_`']:
    if term not in s:
        print('Missing description',term)
        mistakes+=1
print(len(pages),'pages and rules,',mistakes,'findings')
raise SystemExit(bool(mistakes))

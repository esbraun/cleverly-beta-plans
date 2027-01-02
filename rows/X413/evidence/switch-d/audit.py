"""Run from tmle. Review all remaining switch terms, including link destinations."""
from pathlib import Path
import re
roots = ['docs/development','docs/technical-reference','.claude/rules']
files = [p for root in roots for p in Path(root).rglob('*.md')
         if 'method-evidence' not in p.parts and not p.name.startswith('release-notes-')
         and p.name != 'example-notebooks.md']
files.extend(Path('docs',s+'.md') for s in ('references','roadmap','architecture-invariants'))
pattern = re.compile(r'(?:fold_evaluated|pooled|bootstrap|band|simultaneous|adjusted)_support\b|\bunsupported\b|experimental|\bsupported\b|support[._ -](?:reason|evidence|limits|column|label|row|status)|OutcomeTailWarning|`support`|\.support\b',re.I)
def reason(p,n,s):
    key=p.stem
    if 'unsupported' in s.lower():
        if key=='point-treatment-tmle':return 'Name of an overlap diagnostic field.'
        if key=='cv-tmle':return 'A split lacks observations of the required level or regimen.'
        return 'A combination the method refuses or cannot evaluate.'
    if key=='releases':return 'Removal notice for the previous API.'
    if key=='method-benchmarking':return 'Full mathematical support of a bounded variable in a study gate.'
    if 'supported-estimands' in s:return 'Existing DR-TMLE page filename or toctree target.'
    if 'test_group_a_experimental' in s or 'reads_experimental' in s:return 'Existing test identifier, owned by A.'
    if 'experimental' in s.lower():
        if key=='references' and 'Experimental' in s:return 'Published title.'
        if key=='roadmap':
            if n in (220,2799,2972):return 'Working-model interval with external trial data.'
            if n in (222,961,970,1092):return 'Value of a learned or optimal rule.'
            return 'Bootstrap theory gap.'
        if key in ('adaptive-tmle','natural-extension-verdicts'):return 'External-data working-model interval.'
        if key in ('references','validation-methods','scope-and-refusals','evidence') and ('Benjamini' in s or 'bh' in s):return 'Benjamini-Hochberg dependence conditions.'
        if key=='index' and n==56:return 'Learned and optimal treatment rule values.'
        if key=='inference' and n in (1113,2295):return 'Adaptive working-model projection.'
        if key=='inference' and n==1862:return 'Optimal or learned rule value.'
        if key=='longitudinal-tmle' and n<3100:return 'Learned regimen value.'
        if key in ('hard-stop-review','continuous-time-survival','conditional-effects','index','inference','longitudinal-tmle'):return 'Cross-fitted or continuous-time bootstrap theory gap.'
        return 'Learned or optimal rule value or contrast.'
    if s.startswith('#'):return 'Heading targeted by existing links. Section records study scope.'
    if 'support-label' in s or 'support-row' in s:return 'Existing study or technical heading in the link destination.'
    if 'support_row' in s:return 'Internal study registry or test filename.'
    if 'Plan.support' in s:return 'Domain of the intervention.'
    return 'Overlap diagnostic or diagnostic operation name.'
for p in sorted(files):
    for n,s in enumerate(p.read_text().splitlines(),1):
        if not pattern.search(s):continue
        print(f"{p}:{n}",' / '.join(dict.fromkeys(pattern.findall(s))),reason(p,n,s))

"""From paired lean roots, transfer evidence sentences by BASE worksheet index."""
from pathlib import Path
import re, json, csv, textwrap
from collections import defaultdict
root=Path(__file__).parent
rows=list(map(json.loads,(root/'texts.jsonl').read_text().splitlines()))
pages=defaultdict(list)
folder=Path("docs/technical-reference/method-evidence")
def add(page,t):
    assert (Path("base")/page).is_file(),page
    pages[page].append(t)
def extra(name,t): add(str(folder/(name+'.md')),t)
fix={
2:"The doubled-sample stratum 0 ATE failed the worst-case check with one failure in 2,000 fits. The coverage interval was 0.9222 to 0.9506 and the SE ratio interval was 0.9316 to 1.0113.",
4:"In stratum 2 the paired calibration excess bound was 0.0523 against 0.0500 at resolution 0.0476. The estimate, RMSE and coverage comparisons passed.",
5:"For the stratum 2 identity slope the empirical efficiency ratio interval reached 1.0766. Coverage ranged from 0.9233 to 0.9515.",
10:"In stratum 2 the calibration intervals were 0.9372 to 0.9626 for coverage, 0.9592 to 1.0438 for the SE ratio, 1.0348 to 1.1237 for empirical efficiency and 1.0626 to 1.0999 for reported efficiency.",
13:"At n = 1,500 the coverage interval for contraction with a correct treatment model and pooled reductions was 0.8921 to 0.9428.",
18:"At three arms the calibration intervals were 0.9321 to 0.9614 for coverage and 0.9281 to 1.0148 for the SE ratio.",
19:"At n = 500 the SE ratio was 1.0021.",
20:"With three arms and both treatment and outcome missing, the high-arm mean failed the truth check with 741 of 800 intervals covering (0.92625). See the [randomized missing-outcome results](randomized-missing-outcome-dr-tmle.md) for a different design.",
23:"For a six-level treatment the categorical policy missed both efficiency checks. The empirical ratio interval was 1.0746 to 1.1643 and the reported ratio interval was 1.0948 to 1.1006.",
26:"Only the weighted five-visit calibration missed the SE ratio criterion (0.9807 to 1.0762). The ordinary fit passed. The in-sample three-arm calibration checked only the visit 3 difference of arm 2 minus arm 0. Weighted, continuous-time and end-of-study differences give no separate arm-risk evidence.",
27:"With three arms, cross-fitting missed the empirical efficiency criterion (1.0101 to 1.1085). Two arms passed. At visits 1 and 3 the three-arm truth comparisons checked risks for arms 0 and 2 and both differences against 0. They did not check the arm 1 risk.",
28:"Clustered and cross-fitted bootstrap checks concern separate designs from the in-sample independent bootstrap.",
34:"The two-branch policy p4 produced heavy cumulative ratios under SDR. The calibration SE ratio interval was 0.9087 to 0.9764.",
35:"The flexible-mechanism bias checks used gradient boosting. Their failures apply to that fit.",
37:"The failure for the uncapped shift by one used a density learned in sample. The primary comparison used cross-fitting.",
44:"The paired ATE comparison at V = 2 lacked power. Its calibration excess bound was 0.0618 against 0.0500 at resolution 0.0725. The estimate difference interval was −0.0011 to 0.0015 within a margin of 0.0083.",
52:"The ATT check at 24 sites concerns a different population from the checks of marginal arm means and differences.",
53:"The fitted hazard check used a pooled hazard over six visits. It gives no evidence for a five-node pricing policy.",
54:"The cross-fitted estimator passed its own overfitting check. Its family failed through the in-sample control.",
55:"Hazard and competing-risk working models require their own thin-cell checks, separate from point-treatment projections.",
57:"The limiting-rule condition C3 excludes the exceptional law. The weak-blip law satisfies C3 but still undercovers at n = 2,000. Coverage was 0.8938 and 0.8948 respectively, with SE ratios of 0.8211 and 0.8314. See [conditions for learned rules](../../roadmap.md#f27-learned-policy-value-outside-the-published-conditions).",
59:"At n = 4,000 the p4 SDR fit covered 0.9347 with an SE ratio of 0.9412.",
64:"On the complete binary law the zEpid comparison checked only the fold-targeted ATE. Coverage was 0.958125 for cleverly and 0.9575 for zEpid. The property checks used bounded outcomes. For pooled targeting see [stacked predictions](stacked-point-treatment-cv-tmle.md) and [five folds](five-fold-cvtmle.md).",
91:"In the smallest stratum the binary logit slope missed SE calibration. Its SE ratio interval was 0.7818 to 0.9387 and its coverage interval was 0.9289 to 0.9560.",
104:"The policies used additive shifts. Scaling and piecewise maps were outside the comparison.",
106:"The fitted policy also returned additive shifts.",
131:"At z = 0 the [default band](default-simultaneous-bands.md) had joint coverage between 0.9119 and 0.9397. The [t reference](band-t-reference.md) had a separate check.",
139:"For the stratified treated mean at V = 2, coverage was 0.94 for cleverly and 0.8925 for the reference. Only the reference failed this truth check.",
142:"The randomized three-arm missing-outcome calibration passed with coverage 0.94375.",
151:"At n = 500 the selector passed with coverage 0.9475. The calibration check failed.",
155:"The declared derivative pair passed with coverage 0.92875.",
176:"The fixed-basis interval stacks the reduced regression score. The study used correctly specified parametric mechanisms. With an estimated mechanism the remainder is linear in its error. On law P a cross-fitted boosting model gave standardized biases of −0.73, 0.81 and 1.17.",
181:"For an estimated mechanism the evidence concerns the point estimate. The plug-in standard error and interval are diagnostics.",
190:"The study did not assess held-out curve diagnostics. See [compositions](projection-compositions.md) for missing treatments, strata, repeats and the in-sample bootstrap, and [other methods](projection-methods.md) for DR-TMLE and per-arm C-TMLE.",
191:"For a controlled direct effect the study used stacked cross-fitting with a separate outcome regression per arm and complete outcomes. Exact discrete-law checks also cover declared assignment, randomization and fold targeting.",
215:"The intermediate-variable checks exclude in-sample fits, pooled regression, weights, clusters, repeats, bootstrap and simultaneous bands.",
245:"The two-stage surveys used continuous outcomes, binary treatment, fixed weights, 20 rows per PSU and separate outcome regressions by arm. The study checked the means and ATE with two PSUs per stratum at 15, 31 and 63 strata, three at 10 strata and 31 unstratified PSUs. With at least 15 design degrees of freedom every gated t interval passed. Binary outcomes, missing data, other targets and cross-fitted refits have exact-law checks only.",
254:"The studies used at most 51 dictionary terms per stage, with two continuous history variables and two joint levels, or one continuous variable and two levels at the second regimen node. They used correctly specified GLMs and a cubic spline sieve. The [Riesz conditions](../riesz-tmle.md) require bounded representers, cross-fitting, consistency and a sufficiently small error product at every stage. The implementation limit of 4,096 terms exceeds every studied width.",
265:"For the in-sample categorical fit the [default band](default-simultaneous-bands.md) had joint coverage between 0.9191 and 0.9458. See the separate t checks for [fixed](band-t-reference.md) and [stochastic plans](band-t-reference-stochastic.md).",
275:"Eight of the 1,600 fits fell outside these limits. The exception concerns the contrast alone and used an earlier interval calculation.",
334:"At five nodes and n = 5,000 the price_down contrast covered 0.9200 for LTMLE and 0.9230 for SDR. The SE ratios were 0.9310 and 0.9339 respectively. These are truth checks. See the separate [policy-weighted variance study](mtp-policy-variance.md).",
419:"The [Riesz rate and product conditions](../riesz-tmle.md) still apply to the nuisance fits. Check them for the chosen learners.",
}
for i,name,se in zip([6,7,8,9],['the marginal ATE','V = 0','V = 1','V = 2'],['0.9963','0.9630','0.9504','1.0977']):
    fix[i]=f"With pooled reductions and a correct treatment model the SE ratio for {name} was {se}."
for i,model,se in [(14,'outcome','0.9901'),(15,'treatment','0.9730'),(17,'treatment','1.0022')]:
    fix[i]=f"With pooled reductions and a correct {model} model the SE ratio was {se}."
fix.update({
16:"With the outcome model correct at n = 4,000, the contraction check had a coverage interval of 0.8988 to 0.9542 and bias of 0.000900.",
21:"For the halving policy the SE ratio interval reached 1.0886, with coverage between 0.9485 and 0.9713.",
22:"For static plans the SE ratio interval extended down to 0.9263 and the coverage interval ran from 0.9241 to 0.9499.",
25:"For static plans with fixed weights the empirical efficiency ratio interval reached 1.1006. The coverage interval was 0.9278 to 0.9529.",
29:"For the treat-all plan the SE ratio interval was 0.9259 to 1.0000 and the coverage interval was 0.9305 to 0.9552.",
30:"At horizon 3 the competing-risk contrast had an SE ratio interval of 1.0124 to 1.0830 and coverage between 0.9491 and 0.9681.",
32:"With a learned density the price increase had SE ratio intervals of 0.9878 to 1.0786 at two nodes and 1.0000 to 1.0867 at three nodes.",
38:"With the stacked initial fit the always-treated risk had SE ratio intervals of 1.0277 to 1.0903 at visit 3 and 1.0234 to 1.0858 at visit 5.",
40:"The visit 5 ATE bias interval reached 0.0066 against a margin of 0.0063.",
41:"The always versus never difference had bias intervals of 0.0026 to 0.0058 at visit 3 and 0.0036 to 0.0079 at visit 5. The always-treated risk at visit 5 had a bias interval of 0.0015 to 0.0041.",
111:"With repeats, the marginal estimate takes the median of the share mixtures. This study did not test that aggregation.",
179:"For a binary outcome, two regimes that give positive weight to the same observation can yield too short an interval for their difference.",
217:"The pooled regression checks exclude weights, clusters, missing outcomes, three arms, strata, repeats, in-sample estimation, bootstrap and simultaneous bands.",
227:"The comparison excludes log ratios. The projection refuses strata and missing outcomes or treatments.",
350:"In the binary design a rule used a baseline covariate and then the current covariate. The known policy assigned treatment with probability 0.5 to 0.75. The comparison specified the second policy as the reference at fit time.",
355:"The categorical design also used a rule based on baseline and current covariates. The known policy drew among three arms using the current covariate and previous arm. The comparison specified the second policy at fit time.",
424:"The joint fit with only the network initial estimate falls outside this comparison."
})
merge={33:32,39:38,42:41,43:41,56:91,58:334,90:91,97:4,99:21,132:134,135:16,137:10,141:142,143:20,276:26,278:27,336:334}
def sentence(i,t,refs):
    if i in fix:return fix[i]
    if i in merge:return fix.get(merge[i],rows[merge[i]][2])
    if i in (62,63,66,67,78,89,102,186,211,247,317):
        return "The study used "+t.split(':')[0].replace('Measured with ','').split(', which')[0]+"."
    if t.startswith("Measured clusters up to"):
        a,b,n=re.search(r'up to ([.0-9]+).*?\(([.0-9]+) by weight.*?fewer than (\d+)',t).groups()
        return f"The study used at least {n} clusters. The largest cluster reached {a} times the mean by size and {b} times the mean by weight."
    if t.startswith("Measured on equal,"):
        return "The study used at least "+re.search('fewer than (\\d+)',t)[1]+" equal clusters with equal total weights."
    if i in (349,351,352,354,356,357,359):
        design=refs[0][2].split('.')[-1].replace('_k',' at horizon ')
        return f"For {design} the study checked Wald intervals only from twice the target’s tail size. "+t.split(". ",1)[1].split(" The row grain")[0].replace(", and the BCa row of a Wald-gated quantity reports","") + (" The BCa checks excluded known stochastic nodes." if "without a known" in t else "")
    if i in [24,36,270,288,327,329,332,286]:t=t.split(': ',1)[1]
    if i in range(45,50):t=t.split(': ',1)[1]
    if i in [50,51,86]:t=['For in-sample fits','For stacked fits','For the separate equal-size comparison'][[50,51,86].index(i)]+', '+t.split(': ',1)[1]
    if i in [92,93,94,95,96]: t=('For the logit dose model, ' if i<95 else 'For the identity dose model, ')+t[0].lower()+t[1:]
    if i in [98,101]: t="The study measured "+t.split(" measured ")[1].replace("Each mean must describe the natural course or a listed shift. Each difference must compare a listed shift with the natural course in either order. Otherwise every estimate in the fit reads experimental. ","").replace("The row requires stacked cross-fitting on 40 core bins. The study used three folds, but the row allows other fold counts.","The study used stacked cross-fitting with three folds and 40 core bins.")
    if i in [327,328,329,330]:t=('For LTMLE, ' if i<329 else 'For SDR, ')+t
    if i in [76,77,80,92,95,107,118,119,187,202,212,216,218,222,225,257,313,362,388]:
        t=re.split(r' (?:Below 40 clusters the label|Most of its draws|The key |The basis,|A fit reads supported|That study is a decision|No cell measured|A working-model coefficient takes)',t)[0]
    if i==100:t=t.split(" The row")[0]+" In a separate 60-fit check with default booster settings the mean SE reached 3.91 times the empirical SD."
    t=re.sub(r' Another [^.]*takes the same label, on the theory alone\.','',t)
    t=re.sub(r' The key does not hold the stratum shares\.| Row D11 covers [^.]+\.|; row D1[123] covers it| The other rows of T49.*| The basis,.*?theory alone\.|; the row covers any outcome learner[^.]*\.',lambda m:'.' if m[0].startswith('; the row') else '',t)
    t=t.replace("The in-sample configuration reads experimental. ","").replace(" Its exit is an in-sample variance correction.","").replace("That check shows robustness and is not evidence for the label (composite-tmle-targets).","This is a robustness check.").replace("which this row does not cover","outside this study").replace("so the row covers the point only","so the study covers only the point").replace("matches no row","falls outside the study").replace("match no row","fall outside the study").replace("so the row lists no band","so only pointwise intervals were checked").replace("outside the row","outside the study").replace(" and reads experimental","").replace(" and read experimental","").replace("reads experimental on every other row","was measured only for those settings")
    t=t.replace("The cross-fitted bootstrap reads experimental: on","For the cross-fitted bootstrap on").replace(" is experimental on this row: no gated cell measures three nodes."," at three nodes has no gated check.").replace(" reads experimental"," was outside the study").replace(" read experimental"," were outside the study").replace(" stay experimental"," were outside the study").replace(" is experimental."," was outside the study.").replace("make it experimental","were outside the measured range").replace("the row","the study") if i in [122,157,160,163,165,166,169,171,172,173,185,192,198,201,204,210,220,224,308,328,330,342] else t
    return t
out=[]
for i,(page,reason,t,r) in enumerate(rows):
    if reason:
        out.append([i,page,reason])
        continue
    t=sentence(i,t,r)
    scope={
    68:"For unweighted fits",69:"For cluster averages",71:"For fold evaluation",75:"For in-sample and stacked TMLE and DR-TMLE",77:"For fold evaluation",78:"For the fold-evaluated comparison",140:"For DR-TMLE",180:"With a known mechanism",182:"With an estimated mechanism",199:"For the clustered projection",229:"On the binary law",231:"On the continuous law",253:"For design II",260:"For in-sample longitudinal TMLE",261:"For the single-node longitudinal fit",263:"For cross-fitted longitudinal TMLE",277:"For the clustered survival fits",291:"For the larger clustered design",292:"For the smaller clustered design",407:"With the variance-scaled rule",409:"With the sample-size rule",
    }
    if i in scope:t=scope[i]+", "+t[0].lower()+t[1:]
    if i==310:t=t.replace('The same study','The [thin-cluster study](snmm-clustered-thin.md)')
    if i==301:t=t.replace('A G42 match covers','The study checked')
    if i==360:t='The SDR bootstrap band had no acceptance criterion.'
    if i==361:t='At three and four categorical nodes the SDR study checked only Wald calibration in the property cells. It did not test BCa intervals.'
    if i==365:t=t.replace('as G48.in_sample','as the in-sample fit')
    if i==375:t=t.replace('reads this row too','gives the same result')
    if i==388:t=t.split(', so an estimate whose')[0]+'. This check gives no evidence for the additional variance on a constant path. Working-model coefficients do not include that variance.'
    t=t.replace('outside this row','outside this design').replace('sdr_categorical','categorical SDR').replace('No comparator: no maintained','No maintained').replace('No comparator: ','').replace('For information, ','The separate study ').replace(' and were outside the study.','.').replace(' and was outside the study.','.')
    t=t.replace('A fit at four arms falls outside the study.', 'Four arms were outside the study.').replace('For the cross-fitted bootstrap on boot_stacked_2k it covers','On boot_stacked_2k the cross-fitted bootstrap covers')
    if i in merge:
        out.append([i,rows[merge[i]][0],"Combined with "+str(merge[i])])
        continue
    if i in [327,329]: t=t.replace("the price_down","the price_down")
    t=re.sub(r'\s+',' ',t).strip().replace('; ','. ').replace('—',', ')
    t=re.sub(r'\. ([a-z])',lambda m:'. '+m[1].upper(),t)
    t=t[0].upper()+t[1:]
    if not t.endswith('.'): t+='.'
    add(page,t)
    out.append([i,page,t])
(root/'placement.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out))
for slug,page in [('tmle_weighted','weighted-point-treatment-tmle'),('tmle_learned_weighted','learned-weighted-point-treatment-tmle'),('cvtmle_fold','fold-evaluated-point-treatment-cv-tmle')]:
    groups=defaultdict(list)
    path=Path("base/tests/canonical")/slug
    for row in csv.DictReader((path/'performance-tests.csv').open()):
        groups[row['scenario'],row['implementation']].append(row['estimand'])
    for (scenario,impl),names in groups.items():
        extra(page,f"In `{scenario}`, `{impl}` was checked for "+', '.join(f'`{n}`' for n in names)+'.')
    extra(page,'The separate [property checks](https://github.com/esbraun/cleverly-tmle/blob/main/tests/canonical/'+slug+'/properties.csv) concern the ATE. They do not establish simultaneous coverage.')
extra('learned-rule-cvtmle','Learning on validation rows was a failure control with zero coverage. The correctly specified fit covered 0.9484. See also the [boundary laws](learned-rule-cvtmle-boundary.md).')
extra('point-survival-curve','The default curve uses one step. Explicit per-horizon fits follow a different path. See the [iterative hazard fit](point-survival-hazard.md) and the [multinode study](hazard-multinode.md), where the one-step comparison was diagnostic.')
extra('dr-tmle-one-inconsistent-nuisance','With a slow response mechanism and a wrong outcome model the two bias controls covered 0.922 and 0.926. The ATE was diagnostic. See the [randomized study](randomized-missing-outcome-dr-tmle.md) for randomized missing outcomes.')
extra('clustered-few-cluster-tmle','The DR ATE used five folds, foldwise reduction, two linear regressions, ColumnLogistic and probability bounds of 0.01 and 0.99.')
extra('few-cluster-point-estimands','The study declared the mechanism and used pooled targeting with up to five folds, 100 iterations and tolerance 1e-10. It did not use strata or simultaneous bands.')
extra('blip-projection','Before the standard error change, the first blip intercept at n = 500 covered 0.920 and 0.919 at five and ten folds. Some longitudinal intervals were wide, including ten-fold always-treat means with coverage 0.967 and 0.968. The [fold comparison](../../roadmap.md) separates these from the incremental policy fold effect.')
extra('canonical-dr-tmle','In sparse regions an [unregistered check](../../development/release-notes-0.2.12.md) of 800 draws gave ATE coverage of 0.929. The separate [120-stratum check](https://github.com/esbraun/cleverly-tmle/blob/main/tests/canonical/sparse_arm_support/report.txt) gave 0.935 for the treated mean and 0.956 for the ATE.')
def wrap(t):
    return textwrap.fill(t,98,break_long_words=False,break_on_hyphens=False)
for page,lines in pages.items():
    old=(Path("base")/page).read_text()
    key='\n## Reproduction\n'
    block='\n## Scope of the checks\n\n'+'\n\n'.join(wrap(t) for t in dict.fromkeys(lines))+'\n'
    if key not in old:
        print("append",page)
        new=old.rstrip()+'\n'+block
    else:new=old.replace(key,block+key)
    (Path("tmle")/page).write_text(new)
p=folder/'red-cells.md'
old=(Path("base")/p).read_text()
new=old.replace('The test fails if the\ncell turns green','The truth gate failed for\n`cleverly-adaptive-tmle-selective/s6_cv/psi`. Its bias interval was 0.0216 to 0.0366, coverage\n0.9437 and SE ratio 0.9521. This result was accepted by exception. The test fails if the\ncell turns green')
assert new!=old
(Path('tmle')/p).write_text(new)
print(len(pages),len(out))

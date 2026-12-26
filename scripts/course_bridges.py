"""Close prerequisite and reasoning gaps without replacing the established case."""
from retail_ui import p,table,formula,esc
from curriculum_content import teach,bullets
from course_practice import evidence,TASKS

def f(x): return f'{x:.2f}'
def tab(headers,rows,caption): return table(headers,rows,caption)
def item(title,visual,note): return (title,teach(title,visual,note))

def additions(n):
    d=evidence(n); theory=[]; application=[]
    if n==1:
        application=[
          item('Some records remain unresolved after the source checks',tab(['Store','Stockouts','Opportunities'],[['A','10','100'],['B','Missing','50'],['C','8 or 12','40']], 'Separate fictional exercise extract; two C rows describe the same opportunities'),
               'The main case has a reliable repair ledger. This exercise deliberately removes that convenience. Record A is resolved; B has an unknown numerator; C has two conflicting values for one key. Keep both source claims in a repair log, seek a timestamp or source owner, and report the ambiguity until it is resolved. Do not sum C twice or silently turn missing into zero.'),
          item('A complete-record rate answers a narrower population question',tab(['Target and choice','Rate'],[['A and C, use C=8',f(d['complete_low'])+'%'],['A and C, use C=12',f(d['complete_high'])+'%'],['All opportunities, worst-case low',f(d['all_low'])+'%'],['All opportunities, worst-case high',f(d['all_high'])+'%']], 'The denominator is 140 for observed-count stores and 190 for the full extract'),
               'For A and C, count 100 + 40 = 140 opportunities. The two possible totals are 10 + 8 = 18 and 10 + 12 = 22. Restoring B brings the denominator to 190. At best B adds zero stockouts, giving 18 ÷ 190 = 9.47%. At worst it adds 50, giving 72 ÷ 190 = 37.89%. The bounds straddle the 10% limit. Recover B’s count before declaring success or failure. These bounds describe missing information, not sampling error.'),
          item('Unequal exposure makes the weighting choice visible',formula('A and C with C=8: pooled = 18/140 = 12.86%; equal-store mean = (10%+20%)/2 = 15%'),
               'With C set to 8, imagine choosing one check at random. A supplies 100 of 140 checks, so its 10% rate carries more weight than C’s 20%. Choose a store at random instead and each gets half the weight. Name the question you answered and record the disputed count and missing 50 of 190 checks in the repair log.')]
    elif n==2:
        theory=[
          item('Begin probability with one countable set of opportunities',tab(['Delivery group','Available','Stockout','Total'],[['Short',54,6,60],['Long',28,12,40],['Total',82,18,100]], 'Fictional teaching table: one randomly selected product-day from these 100'),
               'For this example, switch from deliveries to product-days. Pick one of the 100 checks at random, with each equally likely. Let A mean a stockout and L mean a long wait. The two stockout cells give 6 + 12 = 18, so P(A) = 18 ÷ 100 = 18%. These are invented counts. Applying this risk to another period would require similar conditions.'),
          item('Conditioning changes the denominator to the named group',tab(['Question','Calculation','Answer'],[['P(stockout)', '18/100','18%'],['P(stockout | long)','12/40','30%'],['P(stockout | short)','6/60','10%'],['P(stockout and long)','12/100','12%']], 'The bar means “among”; “and” retains the whole-table denominator'),
               'Read the vertical bar in P(A|L) as “among”. Cover the short row with your hand. Of the 40 checks left, 12 found a stockout, giving 30%. Uncover the row. The same 12 cases out of all 100 give P(A and L) = 12%. Reverse the question and ask how often a stockout involved a long wait. Now keep the stockout column, so P(L|A) = 12 ÷ 18 ≈ 67%.'),
          item('An expected value is an average with probability weights',formula('Y = 1 for stockout, 0 otherwise; E[Y] = 0×0.82 + 1×0.18 = 0.18'),
               'Write 1 beside each stockout and 0 beside each available product. The 18 ones and 82 zeros sum to 18. Their average is 0.18, even though no check scores 0.18. This is why the expected value of a zero-or-one indicator equals the event probability. In Σ yP(Y=y), multiply each possible value by its probability, then add. If Y measures cost, its expectation is also in currency units.'),
          item('Conditional means recombine using population shares',formula('E[Y|short]=0.10; E[Y|long]=0.30; E[Y]=0.60×0.10+0.40×0.30=0.18'),
               'E[Y|X=x] means the average outcome among checks in group x. Giving 10% and 30% equal weight would produce 20%, as if half the checks came from each group. Here 60% are short and 40% long, giving 18%. If 75% were long, the rate would rise to 0.25 × 10% + 0.75 × 30% = 25% even with no change within either group. Standardization compares groups using a common mix.'),
          item('A conditional association does not identify an intervention effect',bullets('18 of 100 checks found a stockout','12 of 40 long-wait checks found a stockout','If waiting time gave no information, what rate would you expect among long waits?','Would speeding up deliveries remove the gap?'),
               'If A and L were independent, learning that a wait was long would leave the stockout probability at 18%. Equivalently, P(A and L) would equal P(A) × P(L) = 0.18 × 0.40 = 0.072. We observe 0.12 instead. This establishes association in the table. Busy stores might both face delays and sell out, so the table alone cannot predict the effect of shortening waits. For numerical variables, even zero correlation can hide dependence, as the curved example below shows.')]
    elif n==3:
        theory=[
          item('An outcome distribution differs from a distribution of estimates',tab(['Object','What varies?','Example'],[['Outcome Y','Product-day or store selected','Stockout indicator or store rate'],['Estimate from n stores','The newly drawn sample','Mean audit rate'],['Target parameter','Fixed for the stated population','Expected week-16 equal-store mean']], 'Repeat the sampling and measurement process to understand the estimator'),
               'Picture two histograms. The first has one entry per store in today’s audit. The second has one entry per repeated audit, each an average over 30 stores. The spread of the second histogram is the standard error. Drawing more stores can narrow it, but a list that omits busy stores can still give a precise answer for the wrong population.'),
          item('Choose the information budget before collecting outcomes',formula('Approximate 95% margin m = 1.96σ/√n; choose n ≥ (1.96σ/m)²'),
               'To keep the margin at or below m, require 1.96σ/√n ≤ m. Multiply by √n and divide by the positive margin m. This gives √n ≥ 1.96σ/m. Both sides are positive, so squaring preserves the inequality. Use the same units for the planning SD and the margin. This normal approximation assumes independent observations. Small samples with estimated spread may need a t calculation. Allow separately for clustering and nonresponse.')]
        application=[
          item('A one-point audit margin requires sixty-two independent stores',tab(['Illustrative plan','Stores','Approximate margin','Cost at 25 CU/store'],[['Precision target',d['audit_n'],'±1 point',d['audit_cost']],['Budget limit',40,'±'+f(d['budget_margin'])+' points',d['budget_cost']]], 'Planning SD=4 percentage points; these are assumed inputs, not new audit findings'),
               'With a planning SD of 4 percentage points and a one-point margin, (1.96 × 4 ÷ 1)² = 61.4656. Round up to 62 stores, costing 62 × 25 = 1,550 currency units. A budget of 1,000 covers 40 stores and gives a margin of 7.84 ÷ √40 ≈ 1.24 points. Would narrowing the margin by about 0.24 points change the decision enough to justify another 550?'),
          item('Two sources of audit variation need two pieces of reasoning',bullets('The audit selects 30 of the 150 stores without replacement','It then takes a fresh availability measurement within each selected store','The target is the expected equal-store rate at week 16','The displayed t interval is an introductory approximation'),
               'Imagine auditing all 150 stores. Uncertainty about which stores entered the sample would disappear. A fresh set of shelf checks could still give different results at the same stores. The finite-population correction √((150−30)/(150−1)) applies to variation from selecting stores without replacement. Applying it to the whole standard error would also shrink measurement noise. The displayed s/√30 is an approximation. A more precise design calculation separates those two sources.')]
    elif n==4:
        theory=[
          item('The best line can miss the true conditional mean',tab(['X','True mean X²','Best line','Mean minus line'],[[-2,4,2,2],[-1,1,2,-1],[0,0,2,-2],[1,1,2,-1],[2,4,2,2]], 'Illustrative population with five equally likely X values'),
               'Pair −2 with 2, then −1 with 1. Each pair has the same mean outcome on both sides. Tilting a horizontal line raises one prediction and lowers its twin, adding squared error overall. The best horizontal line is the average (4 + 1 + 0 + 1 + 4)/5 = 2. This best linear approximation, called the linear projection, has zero slope even though X determines the entire mean curve. Any noise with mean zero at each X adds to the remaining curved pattern.'),
          item('Compare candidate losses before declaring the least-squares solution',tab(['Candidate line','Sum of squared misses'],[['0',d['loss'][0]],['2',d['loss'][1]],['2+X',d['loss'][2]]], 'The middle candidate is the optimum for these five values'),
               'For the line at 2, the gaps are 2, −1, −2, −1 and 2. Their squares add to 14. Their signed sum is zero, and multiplying each gap by its X gives −4 + 1 + 0 − 1 + 4 = 0. These two balances hold for any OLS fit with an intercept and slope. Now read the signs in order. Both ends sit above the line and the middle sits below. Neither balance rules out curvature.'),
          item('Separate the conditions for fitting, inference and causal interpretation',tab(['Claim','What it needs'],[['Compute a unique OLS line','Variation in X and full column rank'],['Line equals the conditional mean','Correct mean form and E[u|X]=0'],['Valid coefficient uncertainty','Appropriate sampling/dependence and variance method'],['Slope is an intervention effect','A causal identification argument and suitable model']], 'A fitted residual uses estimated coefficients; a population error uses a population model'),
               'The distinction explains why a program can return coefficients for a poorly justified model. Robust standard errors can accommodate unequal error variance across independent units; they do not repair a missing curve or omitted common cause. Use each diagnostic to address the corresponding claim.')]
    elif n==5:
        theory=[
          item('Holding controls fixed means comparing their remaining variation',bullets('Predict delivery days X from the other columns Z','Keep the unexplained days rX = X − fitted X','Use the same Z to find the unexplained stockout rate rY','Regress rY on rX. Which delivery slope does this recover?'),
               'How much longer is delivery than the other columns would predict? And how much higher is the stockout rate than those same columns would predict? Call these two residuals rX and rY. Regress rY on rX. Using raw delivery days instead would leave variation already explained by the controls in the denominator. Here Z includes the intercept, urban flag, demand, promotion share and delivery × urban. This partial regression recovers the nonurban slope. The algebra alone gives no causal interpretation.'),
          item('Dependence determines which uncertainty calculation is defensible',tab(['Observed structure','Uncertainty method','Requirement'],[['Independent, equal-variance errors','Classical covariance','Correct mean and sampling conditions'],['Independent, unequal-variance errors','Robust covariance','Enough independent observations'],['Repeated outcomes within stores','Cluster by store','Enough independent store clusters']], 'Changing the covariance calculation does not change the OLS coefficients'),
               'Imagine a disruption affecting every week at one store. Eight weekly rows from that store share a shock, so treating them as eight independent pieces of evidence can understate uncertainty. Clustering by store allows this dependence when there are enough independent stores. If one delivery team serves many stores, the shock could cross store boundaries. Choose the cluster to reflect how shocks travel. Robust errors for independent rows allow unequal spread alone.')]
        application=[
          item('Two residualizations reconstruct the adjusted delivery slope',tab(['Calculation','Result'],[['Slope of residual Y on residual X',f(d['partial'])],['Delivery coefficient in full regression',f(d['full'])]], 'Same 150 baseline stores and same six-column model'),
               'Compute rX=X−Zγ̂ and rY=Y−Zδ̂. Multiply the two residuals for each store and add across stores to obtain rX′rY ≈ 134.282 day × percentage points. The sum of squared delivery residuals rX′rX is about 87.715 days squared. Dividing gives 1.531 percentage points per day, the full-model delivery coefficient. If the other columns predicted delivery perfectly, the denominator would be zero and no separate delivery slope could be estimated.'),
          item('Covariance belongs in the uncertainty of a sum',tab(['Urban delivery-slope variance component','Value'],[['Var(delivery coefficient)',f(d['variance_parts'][0])],['Var(interaction coefficient)',f(d['variance_parts'][1])],['Twice their covariance',f(d['variance_parts'][2])],['Square root of their sum: SE',f(d['se'])]], 'Compute with unrounded entries; negative covariance can reduce the sum variance'),
               f'The urban slope is b_delivery + b_interaction = {d["urban_slope"]:.3f} percentage points per day. The estimates tend to move in opposite directions across samples. With zero-based indices, V11 + V55 + 2V15 ≈ 0.01471 + 0.02593 − 0.02965 = 0.01099. Take the square root to get an SE of about 0.105 percentage points per day. Using unrounded values and 1.96 standard errors gives the HC1 normal-reference interval from {d["low"]:.3f} to {d["high"]:.3f}. Adding separate interval endpoints would miss the covariance.')]
    elif n==6:
        application=[
          item('Compare a forecast with a timely last-week benchmark',tab(['Frozen rule','Final RMSE','Review slots','Stockout product-days in queue'],[[x['rule'],f(x['rmse']),x['reviewed'],int(x['burden'])] for x in d['metrics']], 'Secondary retrospective check: five stores in each of weeks 14–16'),
               'Each week, rank the stores once by the frozen forecast and once by last week’s observed rate. Break ties by store ID. Take the first five from each list before looking up that week’s outcomes. Across three weeks this gives each rule 15 review slots. The model list contains 352 − 305 = 47 more stockout product-days. We devised this comparison after seeing final outcomes. Keep the original RMSE selection and test the ranking measure on fresh weeks before adopting it.'),
          item('Burden captured measures review coverage rather than prevented harm',tab(['Rule','Queue mean rate','Share of all stockout product-days'],[[x['rule'],f(x['mean_rate'])+'%',f(100*x['share'])+'%'] for x in d['metrics']], 'Both rules consume the same five reviews per week'),
               'Two percentages answer different questions. How often was an item unavailable in the model queue? Divide 352 by the 15 × 140 = 2,100 scheduled product-days in those slots to get 16.76%. How much of the chain’s problem fell in the queue? Divide 352 by all 7,262 stockout product-days to get 4.85%. Neither calculation tells us how many a visit would prevent. A high-risk store may be hard to help. Test the response and record its cost.'),
          item('Repeated fitted samples separate bias from prediction variability',tab(['Model at X=0','Squared bias','Fit variance','Expected new loss'],[[str(x['degree'])+' degree',f(x['bias2']),f(x['variance']),f(x['expected_loss'])] for x in d['decomposition']], 'Separate simulation: true mean X², noise variance 1, 500 independent training outcomes'),
               'Hold the 20 training X values fixed. Draw new errors and refit both models 500 times. At X=0 the true mean is zero. Square the average prediction to estimate squared bias, then measure how much the predictions vary across fits. For the line, 2.17 + 0.05 + 1 = 3.22 includes one unit of new outcome noise. The quadratic adds about 0.06 in fitting variance but removes nearly 2.17 in squared bias. These estimates describe the simulation, separate from the retail forecasts.')]
    elif n==7:
        theory=[
          item('A trial protocol defines both the effect and the information needed',bullets('Who qualifies, and should we randomize stores or teams?','Which outcome and follow-up period will determine success?','How will we handle refusals, missing reports and spillovers?','What gain would cover costs, and how large a trial would detect it?'),
               'If a store receives the offer and declines, where should it count? Keep it in the offer group. Comparing stores as assigned is called intention-to-treat. Comparing users with nonusers would allow staff choices to select the groups. Plan how to recover missing reports before seeing results. If one team serves several stores, consider assigning teams and planning the sample around independent teams.'),
          item('An assumed two-point benefit requires sixty-three stores per arm',formula('n per arm ≈ 2(1.96+0.84)²×4²/2² → round upward to 63'),
               'Imagine a new trial with equally sized groups of independent stores and a common standard deviation of 4 percentage points. With n stores per arm the standard error is about 4√(2/n). The 1.96 sets a two-sided 5% cutoff and 0.84 allows for 80% power at a true two-point benefit. Solving gives 62.72, so plan for 63 complete stores per arm and allow for missing reports. This calculation concerns a difference from zero. To test cost recovery, plan around the amount by which the expected reduction exceeds 2.38 points. The current pilot has 25 stores per arm.')]
        application=[
          item('Missing outcomes can reverse an apparently favorable trial result',tab(['Separate fictional trial','Observed','Missing','Observed mean'],[['Offered',40,10,'12%'],['Control',50,0,'15%']], 'All 50 assigned stores in each arm belong to the offer-effect target'),
               'In this separate trial, the 40 reporting stores in the offer arm average 12%, three percentage points below the controls. Only 80% of the offer arm reported. If stores with severe stockouts were more likely to miss a report, that comparison could exaggerate the benefit. Keep all 50 assigned stores in the target. A store that declines the service but reports its outcome still contributes an observed rate.'),
          item('State what the missing outcomes would need to look like',tab(['Assumption about ten missing outcomes','Reduction range'],[['Any rate from 0% to 100%',f(d['bounds'][0])+' to '+f(d['bounds'][1])],['Their average lies between 12% and 20%',f(d['sensitivity'][0])+' to '+f(d['sensitivity'][1])]], 'These are missing-data sensitivity ranges, not confidence intervals'),
               'Let m be the average missing rate in percent. The full offer mean is (40 × 12 + 10 × m)/50 = 9.6 + 0.2m. Subtract from 15 to get a reduction of 5.4 − 0.2m points. At m = 27% the apparent benefit disappears. Allowing 0% to 100% gives −14.6 to 5.4 points. If follow-up evidence supports 12% to 20%, the range narrows to 1.4 to 3.0 points. Seek the missing reports and assess sampling uncertainty separately.')]
    elif n==8:
        theory=[
          item('Build a graph from dated mechanisms before choosing controls',bullets('Story A • a manager checks workload W before adopting alerts D','Workload also affects later stockouts Y','Draw D ← W → Y and D → Y','Which path closes when we compare stores with the same workload?'),
               'Comparing stores at the same workload blocks D ← W → Y. The route D → Y stays open. In this first story workload is the only common cause. Before relying on that assumption, ask the manager what else they knew when they chose whether to adopt. A regression cannot supply that history.'),
          item('A plausible second story can leave no observed valid adjustment set',bullets('Story B • a supplier privately warns the manager of a closure','That warning U affects adoption and signals future shortages','Add D ← U → Y to the graph','Does comparing stores at the same workload still suffice?'),
               'Imagine a manager knows a supplier is about to close, but the workload file has no entry for that news. The warning U could prompt adoption and predict later stockouts. Holding workload W fixed blocks D ← W → Y while leaving D ← U → Y open. Ask whether the warning was recorded before adoption and how it affected the decision. If no measured set closes that route, report the limitation and consider a randomized offer. A noisy proxy alone gives no guarantee.')]
    elif n==9:
        theory=[
          item('A propensity score is a conditional treatment probability',formula('e(X)=P(D=1|X); odds=e/(1−e); logit(e)=log[e/(1−e)]'),
               'Read P(D=1|X) as the chance of adoption among stores with starting profile X. The response in this model is the adoption flag. We can fit it before opening the stockout outcomes. Logistic regression first combines the inputs into a score η. Exponentiating gives the odds of adoption, and dividing those odds by one plus the odds gives e=1/(1+exp(−η)). This keeps the estimated probability between zero and one.'),
          item('Log odds translate a linear score into a bounded probability',tab(['Linear score η','Odds exp(η)','Probability'],[['0','1','0.50'],['log(3)≈1.099','3','0.75'],['−log(3)≈−1.099','1/3','0.25']], 'The lesson fits a regularized logistic model on standardized pre-adoption inputs'),
               'At odds of three to one, imagine three adopters for every nonadopter. That makes the probability 3/(3+1) = 0.75. Reverse the odds and it becomes 1/(1+3) = 0.25. In the implementation C=1 sets the inverse penalty strength. It says nothing about the chance a store will adopt. Even a model that predicts adoption accurately may leave few comparable controls. Check the original inputs after matching.')]
        application=[
          item('Complete the location-constrained matching redesign before opening outcomes',tab(['Frozen redesign rule','Observed result'],[['Exact urban status; original logit caliper',f(d['caliper'])],['Retained / excluded adopters',f'{d["retained"]} / {d["excluded"]}'],['Unique controls / maximum reuse',f'{d["unique_controls"]} / {d["max_reuse"]}']], 'Same estimated scores and caliper; candidates must now share urban status'),
               'Start again with all 26 adopters. For each one, first limit the controls to the same urban status. Then find the closest logit and apply the original distance limit, allowing reuse. For example, S056 now pairs with S064 instead of S059. S088 loses its match. The redesign changes several pairs as well as the number retained. Freeze the 18 pairs using only starting conditions and adoption labels before bringing in outcomes.'),
          item('Fixing one imbalance still requires checking all the others',tab(['Pre-adoption variable','Redesigned standardized difference'],[[x['variable'],f(x['smd'])] for x in d['balance']], 'Divide by the square root of the mean of the two original group variances. Count a control once per match in the gap.'),
               'Ten of the 18 adopters are urban and so are ten of the 18 control appearances. Location therefore balances exactly. Delivery time also balances on average. The baseline SMD of −0.08 means the adopters start slightly lower. An absolute difference below 0.10 is a common screening guide. It cannot establish exchangeability. Check the distributions and the eight excluded adopters before deciding how far the result applies.'),
          item('Compare two estimates for the same redesigned target',tab(['Reduction for retained adopters','Points'],[['Matching contrast',f(d['matched'])],['Regression standardized to these adopters',f(d['adjusted'])],['Regression HC1 interval',f(d['low'])+' to '+f(d['high'])]], 'The interval belongs to the outcome model, not to the nearest-neighbor contrast'),
               'Keep the fitted equation from all 50 stores. Average its design-row differences only over the 18 retained adopters to obtain c. The estimate c′b is 2.98 points and its standard error is √(c′Vc). The HC1 interval of 2.36 to 3.59 points uses a normal reference, independent store errors and a suitable mean model. It holds the profiles and retained set fixed. It omits design search and unmeasured confounding. The 2.67-point matching estimate needs a separate uncertainty calculation.'),
          item('Reused controls carry squared weights into uncertainty',formula(f'Control effective count = (Σw)²/Σw² = {d["effective_controls"]:.2f}; unique controls = {d["unique_controls"]}'),
               'In the redesign, two controls appear three times each, four appear twice and four appear once. The weights sum to 18. Their squares sum to 2 × 9 + 4 × 4 + 4 × 1 = 38. Reusing one outcome three times triples its contribution to the sum, so its variance contribution increases ninefold. With independent controls of equal variance and fixed weights, 18²/38 ≈ 8.53 gives the effective control count. This measures weight concentration. It does not supply a full matching interval. Treating pairs as independent or automatically resampling pair rows would miss the shared outcomes.')]
    elif n==10:
        theory=[
          item('Store and time effects extend the two-period comparison',formula('Yᵢₜ = αᵢ + λₜ + τ[Dᵢ×1(t=final)] + uᵢₜ'),
               'Imagine four stores starting at 10%, 12%, 14% and 16%. All rise two points each period without alerts. Only the last two receive alerts in period three, cutting their rates by three points. The first store moves from 12% to 14% and the third from 16% to 15%. The final changes give −1 − 2 = −3 points. Store effects αᵢ absorb stable differences and date effects λₜ absorb common movements. A shock unique to adopters still enters τ. Staggered starts with varying effects require further methods.')]
        application=[
          item('Selecting temporarily high outcomes can create a false improvement',tab(['Separate untreated scenario','Before','After','Change'],[['Selected high stores',18,14,-4],['Comparison stores',10,14,4]], 'Both groups return to a common level; no store receives a treatment'),
               'Imagine choosing stores just after a supply failure pushed their stockout rate to 18%. The comparison stores had an unusually good week at 10%. Both return to 14% as conditions normalise. The signed contrast is −4 − (+4) = −8 points even though nobody received alerts. This regression toward usual levels can mimic success. Check whether the actual rollout targeted a temporary spike or a persistent problem.'),
          item('Changing composition can reverse a reported time comparison',tab(['Two stores in a separate exercise','Before','After'],[['Store A',20,18],['Store B',10,'8, but missing from the export']], 'Each true change is −2; only A appears in the observed after export'),
               'Before the export loses B, the two stores average (20% + 10%) ÷ 2 = 15%. The later export contains only A at 18%, suggesting a three-point rise. Restore B and the later mean is (18% + 8%) ÷ 2 = 13%, a two-point fall. Keeping only A happens to give the same fall here. In practice B’s missing change could differ. Check IDs and missing counts by group and date, then vary the assumed missing outcome.')]
    return theory,application

def revise(n,c):
    theory,application=additions(n)
    def insert(key,title,blocks,phase,at):
        if not blocks:return
        c['sections'].insert(at,dict(id=key,title=title,body=''.join(b for _,b in blocks),phase=phase))
        c['headlines'][key]=[t for t,_ in blocks]
    # Core prerequisites precede the established theory that uses them.
    first_theory=next(i for i,s in enumerate(c['sections']) if s['phase']=='General theory')
    if n in [3,4]:
        foundation_index=next((i for i,s in enumerate(c['sections']) if s['id']=='theory-foundations'),None)
        if foundation_index is not None:first_theory=foundation_index+1
    if n in [7,8,10]:
        first_theory=next(i for i,s in enumerate(c['sections']) if s['phase']=='Worked application')
    if n==9:first_theory=next(i for i,s in enumerate(c['sections']) if s['id']=='matching-theory')
    if n==5:
        # Move the multiple-model definition before its inference section.
        foundation=next((s for s in c['sections'] if s['id']=='theory-foundations'),None)
        if foundation:
            c['sections'].remove(foundation);c['sections'].insert(first_theory,foundation)
        specification=next(s for s in c['sections'] if s['id']=='theory-specification')
        c['sections'].remove(specification);c['sections'].insert(first_theory+1,specification)
        first_theory+=1
    insert('reasoning-foundations','Connect the foundations before calculating',theory,'General theory',first_theory)
    # Enrich the application before its final operating decision.
    at=next(i for i,s in enumerate(c['sections']) if s['id']=='act')
    insert('reasoning-worked','Work through the reasoning gap',application,'Worked application',at)
    if n==5:
        order=['read-data','calculate','reasoning-worked','controls','interpret','regression-uncertainty',
               'interval-bands','model-comparison','residual-review','act']
        by_id={s['id']:s for s in c['sections'] if s['phase']=='Worked application'}
        assert set(order)==set(by_id)
        c['sections']=[s for s in c['sections'] if s['phase']=='General theory']+[by_id[key] for key in order]
    from self_study import EXERCISES
    task=EXERCISES[n]
    criteria=TASKS[n][3]
    practice=[
        item('Reconstruct the calculation before inspecting the worked answer',
             f'<ol><li>{esc(task.first)}</li><li>{esc(task.second)}</li></ol>',
             task.data+' '+task.hint),
        item('Transfer the method and defend the decision',
             f'<ol start="3"><li>{esc(task.third)}</li></ol>',
             task.data+' '+TASKS[n][2])]
    insert('independent-practice','Try it yourself',practice,'Decision and synthesis',len(c['sections']))
    # Reading-only answer disclosure is kept outside presentation source frames.
    c['practice_criteria']=criteria
    return c

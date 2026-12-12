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
               'The complete-record range is a sensitivity to the conflicting C count, not a confidence interval. The full-extract bounds let B range from zero to 50 stockouts; they express ignorance rather than sampling uncertainty. Excluding B changes the represented opportunities and can be selective. A defensible report names both the observed subset and the missing share.'),
          item('Unequal exposure makes the weighting choice visible',formula('A and C with C=8: pooled = 18/140 = 12.86%; equal-store mean = (10%+20%)/2 = 15%'),
               'The pooled rate describes a randomly selected monitored opportunity among these stores; the equal-store rate describes the average store percentage. Both can be appropriate, but they answer different questions. Document the key, denominator, disputed record, chosen sensitivity and unresolved source in your repair log.')]
    elif n==2:
        theory=[
          item('Begin probability with one countable set of opportunities',tab(['Delivery group','Available','Stockout','Total'],[['Short',54,6,60],['Long',28,12,40],['Total',82,18,100]], 'Fictional teaching table: one randomly selected product-day from these 100'),
               'Each product-day belongs to exactly one row and one outcome column. Define A as a stockout and L as long delivery. A probability here is a count divided by the number of eligible opportunities. P(A)=18/100=.18. This describes this finite table; using it to forecast another setting requires a stability argument. The table is an illustration, not an additional estimate from the shared chain.'),
          item('Conditioning changes the denominator to the named group',tab(['Question','Calculation','Answer'],[['P(stockout)', '18/100','18%'],['P(stockout | long)','12/40','30%'],['P(stockout | short)','6/60','10%'],['P(stockout and long)','12/100','12%']], 'The bar means “among”; “and” retains the whole-table denominator'),
               'Read P(A|L) aloud as the probability of A among L. Restrict the table first, then calculate the share. The joint probability P(A and L)=.12 combines membership and outcome. The conditional probability .30 uses only the 40 long-delivery opportunities. Neither the notation nor a difference between groups implies that changing delivery would cause the difference.'),
          item('An expected value is an average with probability weights',formula('Y = 1 for stockout, 0 otherwise; E[Y] = 0×0.82 + 1×0.18 = 0.18'),
               'Y names a numerical outcome before a product-day is selected. E means its probability-weighted average across possible values. The formula Σ yP(Y=y) means multiply each possible value by its probability and add; Σ is an instruction to sum. An expectation need not be an outcome any single unit takes. For a zero-or-one indicator it equals the event probability. For a cost or duration it retains the units of that variable.'),
          item('Conditional means recombine using population shares',formula('E[Y|short]=0.10; E[Y|long]=0.30; E[Y]=0.60×0.10+0.40×0.30=0.18'),
               'E[Y|X=x] is the average outcome in the group named by x. Recombine the two means by the shares of opportunities in those groups. A simple average of .10 and .30 would implicitly give each group half the weight. If the long-delivery share changes to .75 while the conditional risks stay fixed, the overall mean becomes .25. This is the same weighting logic later used in standardization.'),
          item('A conditional association does not identify an intervention effect',bullets('Independence would make the conditional probabilities equal','Here 30% differs from the overall 18%','Other group differences can explain the association','In Lesson 3, the estimate itself varies across samples'),
               'For these binary events, independence requires P(A|L)=P(A) when P(L)>0; equivalently the joint probability equals P(A)P(L). This table fails that condition. For numerical variables, zero correlation alone does not imply independence: a symmetric U-shaped relationship is a counterexample. Keep extensive distribution families and Bayes calculations in the optional appendix. The required foundation is counts, conditional comparisons and weighted averages.')]
    elif n==3:
        theory=[
          item('An outcome distribution differs from a distribution of estimates',tab(['Object','What varies?','Example'],[['Outcome Y','Product-day or store selected','Stockout indicator or store rate'],['Estimate from n stores','The newly drawn sample','Mean audit rate'],['Target parameter','Fixed for the stated population','Expected week-16 equal-store mean']], 'Repeat the sampling and measurement process to understand the estimator'),
               'Lesson 2 averaged outcomes using probability weights. Here each hypothetical repetition draws stores and measures their outcomes again; it produces one estimate. The distribution across those estimates determines the standard error. More independent stores usually reduces that variation. It does not automatically remove a biased frame, inaccurate measurement or selective nonresponse.'),
          item('Choose the information budget before collecting outcomes',formula('Approximate 95% margin m = 1.96σ/√n; choose n ≥ (1.96σ/m)²'),
               'Specify the target, independent unit, plausible standard deviation, desired margin and cost before calculating n. This normal approximation treats σ as a planning assumption and observations as independent. A small sample with an estimated SD needs a t-based refinement. Complex sampling, clustering and missing outcomes require design-specific planning; the formula is a starting calculation, not a universal guarantee.')]
        application=[
          item('A one-point audit margin requires sixty-two independent stores',tab(['Illustrative plan','Stores','Approximate margin','Cost at 25 CU/store'],[['Precision target',d['audit_n'],'±1 point',d['audit_cost']],['Budget limit',40,'±'+f(d['budget_margin'])+' points',d['budget_cost']]], 'Planning SD=4 percentage points; these are assumed inputs, not new audit findings'),
               'Round the computed sample size upward. Compare the cost of 62 observations with the attainable precision at 40. Measuring more product-days per store may reduce measurement noise, but does not add independent stores or resolve between-store variation. Decide whether that precision is useful for the action threshold before paying for a larger audit.'),
          item('Two sources of audit variation need two pieces of reasoning',bullets('The audit selects 30 of the 150 stores without replacement','It then takes a fresh availability measurement within each selected store','The target is the expected equal-store rate at week 16','The displayed t interval is an introductory approximation'),
               'Sampling stores without replacement reduces the between-store component through a finite-population correction. Fresh within-store measurement adds another component. Applying √((150−30)/(150−1)) to the entire observed standard error would shrink both components indiscriminately. The existing s/√30 interval is a working approximation; a refined design-based interval must separate store sampling and measurement variation. This limitation belongs beside the main audit result.')]
    elif n==4:
        theory=[
          item('The best line can miss the true conditional mean',tab(['X','True mean X²','Best line','Mean minus line'],[[-2,4,2,2],[-1,1,2,-1],[0,0,2,-2],[1,1,2,-1],[2,4,2,2]], 'Illustrative population with five equally likely X values'),
               'The true conditional mean is curved. Its best squared-error straight-line approximation is the constant 2. A linear projection summarizes the curve within the chosen line family; it need not equal E[Y|X]. If actual Y also has mean-zero noise, then Y minus the fitted line includes both that noise and the remaining systematic curve.'),
          item('Compare candidate losses before declaring the least-squares solution',tab(['Candidate line','Sum of squared misses'],[['0',d['loss'][0]],['2',d['loss'][1]],['2+X',d['loss'][2]]], 'The middle candidate is the optimum for these five values'),
               'OLS minimizes total squared vertical error among all intercept-slope pairs. With an intercept, the fitted residuals sum to zero and their product with X sums to zero. Those are algebraic consequences of minimization, including in this curved example. They are not empirical tests that the population conditional mean is linear. Plot the residual pattern to see what those two totals conceal.'),
          item('Separate the conditions for fitting, inference and causal interpretation',tab(['Claim','What it needs'],[['Compute a unique OLS line','Variation in X and full column rank'],['Line equals the conditional mean','Correct mean form and E[u|X]=0'],['Valid coefficient uncertainty','Appropriate sampling/dependence and variance method'],['Slope is an intervention effect','A causal identification argument and suitable model']], 'A fitted residual uses estimated coefficients; a population error uses a population model'),
               'The distinction explains why a program can return coefficients for a poorly justified model. Robust standard errors can accommodate unequal error variance across independent units; they do not repair a missing curve or omitted common cause. Use each diagnostic to address the corresponding claim.')]
    elif n==5:
        theory=[
          item('Holding controls fixed means comparing their remaining variation',bullets('Regress delivery X on all the other columns Z','Regress outcome Y on the same columns Z','Regress the remaining Y on the remaining X','The residual slope equals the full-model X coefficient'),
               'This is the partial-regression construction. Include an intercept in Z. Removing Z from both variables isolates the variation available for the X coefficient. Residualizing only the outcome is insufficient. In the six-column model Z includes urban, demand, promotions and delivery×urban, so the construction targets the delivery main coefficient, interpreted at urban=0. It is a projection identity, not proof that these controls identify a causal effect.'),
          item('Dependence determines which uncertainty calculation is defensible',tab(['Observed structure','Uncertainty method','Requirement'],[['Independent, equal-variance errors','Classical covariance','Correct mean and sampling conditions'],['Independent, unequal-variance errors','Robust covariance','Enough independent observations'],['Repeated outcomes within stores','Cluster by store','Enough independent store clusters']], 'Changing the covariance calculation does not change the OLS coefficients'),
               'A robust covariance accounts for varying spread; clustering additionally permits dependence within the named group. If delivery teams link stores, clustering only by store may miss shared shocks. Few clusters require special care. These choices support uncertainty about an estimable comparison and do not establish its causal identification.')]
        application=[
          item('Two residualizations reconstruct the adjusted delivery slope',tab(['Calculation','Result'],[['Residual X against residual Y slope',f(d['partial'])],['Delivery coefficient in full regression',f(d['full'])]], 'Same 150 baseline stores and same six-column model'),
               'Compute rX=X−Zγ̂ and rY=Y−Zδ̂, then (rX′rY)/(rX′rX). The notebook reconstructs both residual vectors and verifies numerical equality with the full regression. Read this as the variation left after the other design columns have been accounted for. The observed overlap and available residual variation limit the precision of that comparison.'),
          item('Covariance belongs in the uncertainty of a sum',tab(['Urban delivery-slope variance component','Value'],[['Var(delivery coefficient)',f(d['variance_parts'][0])],['Var(interaction coefficient)',f(d['variance_parts'][1])],['Twice their covariance',f(d['variance_parts'][2])],['Square root of their sum: SE',f(d['se'])]], 'Compute with unrounded entries; negative covariance can reduce the sum variance'),
               f'The urban slope is b_delivery+b_interaction={d["urban_slope"]:.3f} points/day. Its variance is V11+V55+2V15 using the zero-based code indices. The HC1 normal-reference interval is {d["low"]:.3f} to {d["high"]:.3f}. Adding standard errors, or adding the endpoints of two separate intervals, does not calculate this interval. The full covariance matrix expresses how the two estimates move together.')]
    elif n==6:
        application=[
          item('Compare a forecast with a timely last-week benchmark',tab(['Frozen rule','Final RMSE','Review slots','Stockout days in queue'],[[x['rule'],f(x['rmse']),x['reviewed'],int(x['burden'])] for x in d['metrics']], 'Secondary retrospective check: five stores in each of weeks 14–16'),
               'The original selection used rolling-validation RMSE and remains fixed. Last week’s rate is a timely benchmark requiring no new fitted coefficients. Rank each week using only the available forecast, break ties by store ID, and compare on the same 15 review slots. This added check was developed after the final outcomes were available, so it is exploratory. Predeclare the queue metric and evaluate a new future period before adopting a new ranking rule.'),
          item('Burden captured measures review coverage rather than prevented harm',tab(['Rule','Queue mean rate','Share of all stockout days'],[[x['rule'],f(x['mean_rate'])+'%',f(100*x['share'])+'%'] for x in d['metrics']], 'Both rules consume the same five reviews per week'),
               'A queue capturing more burden locates problems efficiently at this capacity. It does not say the response prevents them. Measure staff time, actions, stockouts prevented by a credible experiment, and the value per prevented event. A risk score ranks expected outcomes under the observed policy; a treatment policy requires expected improvement under a different action. A high-risk store can be difficult to help.'),
          item('Repeated fitted samples separate bias from prediction variability',tab(['Model at X=0','Squared bias','Fit variance','Expected new loss'],[[str(x['degree'])+' degree',f(x['bias2']),f(x['variance']),f(x['expected_loss'])] for x in d['decomposition']], 'Separate simulation: true mean X², noise variance 1, 500 independent training outcomes'),
               'Each repetition holds 20 training X values fixed but draws new independent errors and refits. At X=0 the true mean is zero. The squared average prediction estimates squared bias; the spread across predictions estimates fitting variance. Add the known new-outcome noise variance 1 to obtain estimated expected squared prediction loss. These are Monte Carlo approximations for this design, not properties inferred from the single retail fit.')]
    elif n==7:
        theory=[
          item('A trial protocol defines both the effect and the information needed',bullets('Eligibility, assignment unit and allocation rule','Primary outcome, follow-up and worthwhile improvement','Participation, missing outcomes and spillover rules','Sample size, costs and a prespecified decision threshold'),
               'Plan the offer effect using every assigned unit: intention-to-treat. Analyze receipt only with a further identification argument because users may differ from nonusers. If staff serve several stores, consider team-level assignment and corresponding sample-size planning. Specify how missing outcomes will be sought and how departures from complete follow-up will be reported before learning which arm performs better.'),
          item('An assumed two-point benefit requires sixty-three stores per arm',formula('n per arm ≈ 2(1.96+0.84)²×4²/2² → round upward to 63'),
               'This illustrative plan uses independent stores, equal allocation, a common outcome SD of 4 points, two-sided size .05 and 80% power against a 2-point difference. It is not a claim that the existing 25-per-arm pilot had this planned sensitivity. Two points is below the current 2.38-point accounting break-even reduction: detecting a difference from zero is not the same as demonstrating profitability. If the goal is to establish benefit above break-even, plan that threshold contrast explicitly and allow for missing outcomes.')]
        application=[
          item('Missing outcomes can reverse an apparently favorable trial result',tab(['Separate fictional trial','Observed','Missing','Observed mean'],[['Offered',40,10,'12%'],['Control',50,0,'15%']], 'All 50 assigned stores in each arm belong to the offer-effect target'),
               'The complete-case difference is a 3-point reduction, but it represents the assigned groups only with a justified missingness argument. A store with no recorded outcome still belongs to its randomized arm. Separately, a store declining the service remains in the offer arm if its outcome is observed. Randomization protects assignment comparisons; it does not fill in outcomes.'),
          item('State what the missing outcomes would need to look like',tab(['Assumption about ten missing outcomes','Reduction range'],[['Any rate from 0% to 100%',f(d['bounds'][0])+' to '+f(d['bounds'][1])],['Their average lies between 12% and 20%',f(d['sensitivity'][0])+' to '+f(d['sensitivity'][1])]], 'These are missing-data sensitivity ranges, not confidence intervals'),
               'The lower offer-arm mean is (40×12+10×0)/50=9.6%; the upper is 29.6%. Subtract these from the complete control mean 15% to get the worst-case reduction range. Narrower assumptions give narrower ranges but need evidence. Sampling uncertainty would be added separately. Report observed coverage, pursue the missing outcomes, and show how the decision depends on the assumption.')]
    elif n==8:
        theory=[
          item('Build a graph from dated mechanisms before choosing controls',bullets('Before offer: workload W is measured','A manager uses W to choose offer D','Both W and D can influence later outcome Y','Candidate story A: D←W→Y and D→Y'),
               'Ask who made the decision, what they knew then, and what else could affect the later outcome. In story A, adjusting for pre-offer workload blocks the only backdoor path D←W→Y while retaining the effect path D→Y. The arrows are substantive assumptions. Neither a significant regression coefficient nor a software-drawn diagram establishes them.'),
          item('A plausible second story can leave no observed valid adjustment set',bullets('Story B adds private management knowledge U','Open path: D←U→Y remains after controlling W','A noisy record of U does not automatically block that path','A defensible conclusion can be “not identified from these records”'),
               'List every backdoor path under both stories. In B, measured workload blocks one fork but the unobserved fork remains. Obtain a credible measure or use an alternative design such as randomized offers; simply adding a proxy does not guarantee identification. If the graph instead contains a mediator after the offer, conditioning on it would change the total-effect question. Explain which story the evidence supports and retain uncertainty about the graph itself.')]
    elif n==9:
        theory=[
          item('A propensity score is a conditional treatment probability',formula('e(X)=P(D=1|X); odds=e/(1−e); logit(e)=log[e/(1−e)]'),
               'The conditioning bar has the same meaning as in Lesson 2: among units with these pre-treatment inputs, what share would receive treatment? Here the binary outcome is adoption, not stockouts. A logistic model maps a linear score η to e=1/(1+exp(−η)), keeping the fitted probability between zero and one. It models the assignment process and does not by itself justify the no-unmeasured-confounding assumption.'),
          item('Log odds translate a linear score into a bounded probability',tab(['Linear score η','Odds exp(η)','Probability'],[['0','1','0.50'],['log(3)≈1.099','3','0.75'],['−log(3)≈−1.099','1/3','0.25']], 'The lesson fits a regularized logistic model on standardized pre-adoption inputs'),
               'Three-to-one odds means three treated for each untreated unit, hence probability 3/(3+1)=.75. C=1 is the specified inverse penalty-strength setting in the implementation; it is not a 100% probability. The matching caliper uses the logit scale and the original score SD. A well-predicted treatment label does not guarantee balance or useful overlap; inspect those outcomes of the design directly.')]
        application=[
          item('Complete the location-constrained matching redesign before opening outcomes',tab(['Frozen redesign rule','Observed result'],[['Exact urban status; original logit caliper',f(d['caliper'])],['Retained / excluded adopters',f'{d["retained"]} / {d["excluded"]}'],['Unique controls / maximum reuse',f'{d["unique_controls"]} / {d["max_reuse"]}']], 'Same estimated scores and caliper; candidates must now share urban status'),
               'Choose this redesign in response to the urban-balance failure, using inputs and treatment labels only. Loop through adopters in store-ID order, find the closest eligible control, apply the unchanged caliper, and permit reuse. Freeze the accepted pairs before merging outcomes. The retained adopters define the target. The code starts from a covariate-only table so the selection step cannot accidentally depend on the later stockout outcome.'),
          item('Fixing one imbalance still requires checking all the others',tab(['Pre-adoption variable','Redesigned standardized difference'],[[x['variable'],f(x['smd'])] for x in d['balance']], 'Use the original pooled SD and count repeated controls with their weights'),
               'Exact location matching makes its mean difference zero. Delivery and baseline rate may remain imbalanced; a value below .10 in absolute magnitude is a common descriptive heuristic, not proof of exchangeability. Inspect overlap, distributions and retained versus excluded profiles too. Do not keep changing the design until an attractive treatment result appears. Remaining imbalance or loss of important adopters can justify requesting more comparison data.'),
          item('Compare two estimates for the same redesigned target',tab(['Reduction for retained adopters','Points'],[['Matching contrast',f(d['matched'])],['Regression standardized to these adopters',f(d['adjusted'])],['Regression HC1 interval',f(d['low'])+' to '+f(d['high'])]], 'The interval belongs to the outcome model, not to the nearest-neighbor contrast'),
               'Fit the established outcome model to all 50 stores and average its counterfactual design-row contrasts only across the retained adopters. The contrast c gives estimate c′b and SE √(c′Vc). The displayed normal-reference HC1 interval conditions on the observed covariates and the frozen retained target, assumes a suitable outcome mean and independent store errors, and does not incorporate searching over designs or uncertainty about unmeasured causes. It cannot be relabelled as an interval for matching.'),
          item('Reused controls carry squared weights into uncertainty',formula(f'Control effective count = (Σw)²/Σw² = {d["effective_controls"]:.2f}; unique controls = {d["unique_controls"]}'),
               'A control used four times contributes the same outcome four times. Conditional on fixed weights and independent unit outcomes, the variance of a weighted mean contains Σw²Var(Y)/(Σw)²; four appearances contribute sixteen times its individual variance, not four. The effective count shown assumes equal control variances and is a precision diagnostic, not an extra sample size. Full nearest-neighbor inference must account for the estimator and design; treating pairs as independent or automatically bootstrapping their rows is not justified.')]
    elif n==10:
        theory=[
          item('Store and time effects extend the two-period comparison',formula('Yᵢₜ = αᵢ + λₜ + τ[Dᵢ×1(t=final)] + uᵢₜ'),
               'With a common treatment start, αᵢ represents stable store-level differences and λₜ the shared change at each date. Before estimating τ, explain why treated and comparison stores would share untreated changes. In a three-period illustration, store baselines are 10,12,14,16, every period adds 2 points, and the final-period treatment subtracts 3; the fitted coefficient recovers −3. Stable fixed effects cannot remove an unequal evolving shock. Staggered timing and varying treatment effects require further methods, left as an extension.')]
        application=[
          item('Selecting temporarily high outcomes can create a false improvement',tab(['Separate untreated scenario','Before','After','Change'],[['Selected high stores',18,14,-4],['Comparison stores',10,14,4]], 'Both groups return to a common level; no store receives a treatment'),
               'The signed DiD is −4−4=−8, which would be reported as an 8-point reduction. The entire apparent effect comes from selecting groups during opposite temporary shocks. This is regression toward usual levels, not evidence that the actual rollout estimate is wrong. The exercise shows what its parallel-trend argument must rule out: investigate why high baseline stores were selected and use earlier histories to assess persistence.'),
          item('Changing composition can reverse a reported time comparison',tab(['Two stores in a separate exercise','Before','After'],[['Store A',20,18],['Store B',10,'8, but missing from the export']], 'Each true change is −2; only A appears in the observed after export'),
               'The observed unpaired means give 18−15=+3, while the complete-pair change for A is −2. Neither automatically identifies the full-population effect: the paired analysis changes its target when B is missing. Report counts, IDs and missingness by group and date; compare complete-pair and defensible sensitivity results. A pre-trend test with a large p-value cannot prove future parallel trends, especially with low precision.')]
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
    prompt,flaw,transfer,criteria=TASKS[n]
    practice=[
        item('Reconstruct the calculation before inspecting the worked answer',bullets(prompt,flaw),
             'State the unit and the population your calculation describes. Explain why your method fits the question.'),
        item('Transfer the method and defend the decision',bullets(transfer,'Write down your calculation, one assumption and a justified next step'),
             'What would change your recommendation? Identify one assumption and explain what you would do if it failed.')]
    insert('independent-practice','Apply the method',practice,'Decision and synthesis',len(c['sections']))
    # Reading-only answer disclosure is kept outside presentation source frames.
    c['practice_criteria']=criteria
    return c

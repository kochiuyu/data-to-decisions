"""Causal reasoning through potential outcomes, assignment, and worked estimates."""
from functools import lru_cache
import re
import numpy as np
from lesson2_depth import figure,text

CALCULATIONS = '''# Four hypothetical units: outcomes under control and treatment.
from itertools import combinations
from scipy.stats import norm, t
y0 = np.array([5.,6.,7.,8.]); y1 = np.array([4.,6.,8.,7.])
D = np.array([0,0,1,1], dtype=bool)
observed = np.where(D,y1,y0); individual = y1-y0
ate = individual.mean(); att = individual[D].mean(); atu = individual[~D].mean()
gap = observed[D].mean()-observed[~D].mean()
selection = y0[D].mean()-y0[~D].mean()
assert np.allclose([ate,att,atu,gap,selection],[-.25,0,-.5,2,2])
assert np.isclose(gap,att+selection)
# Give each pair a turn and reveal its own outcomes under that assignment.
assignments = []
for pair in combinations(range(4),2):
    assigned = np.zeros(4,dtype=bool); assigned[list(pair)] = True
    factual = np.where(assigned,y1,y0)
    assignments.append((pair,float(factual[assigned].mean()-factual[~assigned].mean())))
assert np.isclose(np.mean([v for _,v in assignments]),ate)
# The retail experiment has 50 assigned units, not 400 independent assignments.
panel = world()['panel'].query("cohort=='Pilot' and 17<=week<=24")
stores = panel.groupby(['store_id','offer']).stockout_rate.mean().reset_index()
control = stores.loc[stores.offer==0,'stockout_rate'].to_numpy()
offered = stores.loc[stores.offer==1,'stockout_rate'].to_numpy()
v0 = control.var(ddof=1); v1 = offered.var(ddof=1)
se = np.sqrt(v0/25+v1/25)
df = (v0/25+v1/25)**2/((v0/25)**2/24+(v1/25)**2/24)
critical = t.ppf(.975,df); reduction = control.mean()-offered.mean()
pilot_interval = np.array([reduction-critical*se,reduction+critical*se])
result = lesson_result(7)
assert np.isclose(reduction,result['effect']['value'])
assert np.allclose(pilot_interval,[result['effect']['low'],result['effect']['high']])
# OLS reproduces the contrast; HC2 reproduces its Welch standard error.
X = np.column_stack([np.ones(50),stores.offer]); y = stores.stockout_rate.to_numpy()
beta = np.linalg.lstsq(X,y,rcond=None)[0]; residual = y-X@beta
bread = np.linalg.inv(X.T@X); leverage = np.sum((X@bread)*X,axis=1)
hc2 = bread@(X.T@((residual**2/(1-leverage))[:,None]*X))@bread
assert np.isclose(beta[1],-reduction) and np.isclose(np.sqrt(hc2[1,1]),se)
assert np.allclose(8.4*pilot_interval-20,[result['savings']['low'],result['savings']['high']])
# Optional transfer example: original advertising summary counts.
advertising = []
for name,a,b in [('Clicks',3323,3128),('Actions',32,21)]:
    n = 1_000_000; pa = a/n; pb = b/n; binary_gap = pa-pb
    binary_se = np.sqrt(pa*(1-pa)/n+pb*(1-pb)/n)
    advertising.append(dict(name=name,a=a,b=b,pa=pa,pb=pb,gap=binary_gap,
        se=binary_se,pvalue=2*norm.sf(abs(binary_gap/binary_se)),
        low=binary_gap-1.96*binary_se,high=binary_gap+1.96*binary_se))
assert np.allclose([r['pvalue'] for r in advertising],[.015025064693,.130791741],atol=1e-9)
assert 3323+3128 == 6451 and np.isclose(1000/32,31.25)
# Reveal the pilot's potential paths only after the observed-data decision.
potential = panel.groupby(['store_id','offer'])[['y0','y1']].mean().reset_index()
potential['reduction'] = 100*(potential.y0-potential.y1)/140
treated = potential.offer==1
pilot_att = potential.loc[treated,'reduction'].mean()
pilot_atu = potential.loc[~treated,'reduction'].mean()
pilot_selection = 100*(potential.loc[~treated,'y0'].mean()-potential.loc[treated,'y0'].mean())/140
assert np.isclose(reduction,pilot_att+pilot_selection)
assert np.isclose(potential.reduction.mean(),.5*pilot_att+.5*pilot_atu)
'''
DETAIL_TITLES = [
 'Adding and subtracting one counterfactual mean isolates selection',
 'Equal untreated means identify ATT without equating every average effect',
 'Random assignment makes the mean difference unbiased over assignments',
 'Welch uncertainty uses variation across independently assigned stores',
 'HC2 regression uncertainty reproduces the two-group standard error',
 'A binary outcome turns group means into conversion rates',
 'Click and action outcomes produce different precision from the same impressions',
 'Observed cost per action favors A while action evidence remains imprecise',
 'Potential paths explain the pilot contrast after the decision',
]
CODE_TITLES = [
 'Calculate effects and selection in the four-unit teaching example',
 'Enumerate assignments and construct the retail analysis rows',
 'Build the store-level interval and verify the reported estimate',
 'Fit the equivalent regression and start the binary-outcome comparison',
 'Calculate binary uncertainty and begin the potential-outcome reveal',
 'Verify the pilot decomposition and population-weighted average',
]

@lru_cache(maxsize=1)
def evidence():
    import retail_case
    ns=dict(retail_case.__dict__)
    exec(compile(CALCULATIONS,'lesson7-worked-calculations','exec'),ns)
    return ns

def picture(title,body,caption,height=300):
    visual=figure(title,body,caption,height)
    return re.sub(r'font-size="(\d+)"',lambda m:m.group(0)+' style="font-size:'+str(max(17,int(m.group(1))))+'px"',visual)

def assignment_picture(d):
    sx=lambda v:110+(v+3)*100
    body=''
    for j,(pair,value) in enumerate(d['assignments']):
        y=35+j*33
        body+=text(25,y+6,','.join(chr(65+i) for i in pair),17)+f'<line x1="{sx(-.25)}" x2="{sx(value)}" y1="{y}" y2="{y}" stroke="#aebbb6"/><circle cx="{sx(value)}" cy="{y}" r="6" fill="#276451"/>'+text(sx(value)+12,y+5,f'{value:g}',17)
    body+=f'<line x1="{sx(-.25)}" x2="{sx(-.25)}" y1="12" y2="220" stroke="#b05225" stroke-dasharray="5 4"/>'
    body+=text(110,252,'Treated − control difference (points)',18)+text(110,282,'Dashed line: ATE = −0.25; average of all six estimates',17)
    return picture('Random assignment varies the estimate around the population effect',body,'Left labels identify the two treated units. Each allocation has probability 1/6.',310)

def interval_picture(d):
    sx=lambda v:80+110*v
    lo,hi=d['pilot_interval'];estimate=d['reduction'];threshold=20/8.4
    body=''.join(f'<line x1="{sx(v)}" x2="{sx(v)}" y1="45" y2="200" stroke="#d5ded9"/>'+text(sx(v),230,v,17,'middle') for v in range(6))
    body+=f'<line x1="{sx(threshold)}" x2="{sx(threshold)}" y1="40" y2="200" stroke="#b05225" stroke-width="2" stroke-dasharray="6 4"/>'
    body+=f'<line x1="{sx(lo)}" x2="{sx(hi)}" y1="130" y2="130" stroke="#276451" stroke-width="5"/><circle cx="{sx(estimate)}" cy="130" r="8" fill="#276451"/>'
    body+=text(sx(lo),105,f'{lo:.2f}',17,'middle')+text(sx(hi),105,f'{hi:.2f}',17,'middle')+text(sx(estimate),165,f'Estimate {estimate:.2f}',17,'middle')
    body+=text(80,25,'Zero: no effect',18)+text(sx(threshold)+10,55,'Break-even 2.38',17)+text(360,275,'Reduction in stockout rate (percentage points)',18,'middle')
    return picture('The service interval clears zero and reaches just below break-even',body,'Line: 95% interval. Dashed line: the reduction needed to cover the policy cost.')

def restore(c):
    from retail_ui import section,table,formula,step_link
    from curriculum_content import teach,bullets
    from slide_titles import Tree,visual_frames
    d=evidence();r=d['result'];fmt=lambda v:f'{v:.3f}'
    c['sections']=[];c['authored_sections']=True
    c['headlines']={k:v for k,v in c['headlines'].items() if k in {'main','decision-brief','memo','big-picture'}}
    c['brief']='Should the chain pay for weekly alerts? In this pilot, stores S001 to S050 entered a lottery regardless of forecast rank. For weeks 17 to 24, the chain offered alerts to 25 stores and left the other 25 on usual operations. As in the opening example, managers could choose how to respond. Which stores should count when we weigh the savings against the cost of an offer?'
    c['presentation_points']={'memo':['Estimated reduction • 3.49 percentage points','95% interval • 2.36 to 4.62 percentage points','Each point saves 8.40 CU per store-week before the 20 CU weekly cost'],
      'question':['Break-even reduction • 20 ÷ 8.40 ≈ 2.38 percentage points','Compare the range 2.36 to 4.62 with zero and with 2.38','Would you fund a wider trial? What remains uncertain?'],
      'answer':['The pilot supports a reduction in stockouts','Using unrounded rates, estimated net saving is 9.28 CU per store-week','The lower endpoint allows a loss of 0.22 CU per store-week','Expand in stages and track service and costs together'],
      'truth':['Expected pilot reduction: 3.81 points','Realized potential-path average: 3.72 points','Observed randomized comparison: 3.49 points']}
    c['headlines']['memo']=['The pilot supports staged expansion with continued measurement','Service improvement and cost recovery answer different questions']
    def block(title,visual,*notes):
        if 'class="calculation"' in visual: visual=visual.replace('\n','<br>')
        return teach(title,visual,list(notes))
    def put(key,title,body,phase='General theory'):
        c['sections'].append(dict(**section(key,title,body),phase=phase))
        c['headlines'][key]=[t for t,_ in visual_frames(Tree(body).root,title)]
    put('causal-question','Distinguish a forecast from an intervention effect',
      block('Predicting an outcome does not identify what an action would change',table(['Question','Comparison'],[['Prediction','Which outcome is likely given available information?'],['Causation','How would the same unit fare under alternative actions?']], 'Different questions can use the same measured outcome'),
        'Think of two stores on last week’s high-risk list. One could bring an order forward if warned. The other faces a supplier shutdown. Both may run short, yet the same alert could help only the first. Now imagine stores choose whether to subscribe. Those facing the worst shortages might sign up first and still have higher rates even if alerts help. Extra preventive effort could also hide a risk difference. These are possible explanations for an observed association, separate from the randomized pilot.')+
      block('A causal question names the unit, intervention, outcome, and horizon',bullets('Imagine one store over the same eight weeks','Compare an offer of replenishment alerts with usual practice','Measure the share of product-days with a stockout','If staff ignore the alert, which group does the store belong to?'),
        'Keep the store in the offer group. Assignment, delivery and use are different steps. The director can choose to offer alerts, but staff decide how to respond. Write D = 1 for assignment to the offer and D = 0 for usual practice. To isolate the effect of the offer for one store, we would need its stockout rate under each assignment during exactly the same weeks. Which of those rates can we observe?'))
    put('counterfactuals','Understand what the factual data cannot show',
      block('Two potential outcomes define one individual treatment effect',formula('τᵢ = Yᵢ(1) − Yᵢ(0); Yᵢ = DᵢYᵢ(1) + (1−Dᵢ)Yᵢ(0)'),
        'Imagine writing two rates beside each store for the same weeks. Y(1) is the rate with the offer and Y(0) the rate under usual practice. The assignment indicator D acts as a switch. Set D=1 and the term multiplied by 1−D disappears, leaving Y(1). Set D=0 and only Y(0) remains. The other rate is the counterfactual. It concerns the same weeks, so last month’s rate cannot fill that blank.')+
      block('Observed rows leave one potential outcome missing for every unit',table(['Hypothetical unit','D','Observed Y','Y(0)','Y(1)'],[['A',0,5,5,'?'],['B',0,6,6,'?'],['C',1,8,'?',8],['D',1,7,'?',7]], 'Teaching example: four hypothetical stores; stockout-rate units (%)'),
        'Start with store C in this fictional example. Its assignment is 1 and its observed rate is 8%. Which cell can you fill? Enter 8 under Y(1). Before looking at the next table, try two possibilities for Y(0). If it were 7%, the offer would have raised stockouts by one percentage point. If it were 9%, the offer would have lowered them by one. Both possibilities fit the observed row.')+
      block('A revealed teaching table shows effects with different signs',table(['Unit','Y(0)','Y(1)','Observed Y','Effect'],[['A',5,4,5,-1],['B',6,6,6,0],['C',7,8,8,1],['D',8,7,7,-1]], 'Reveal after discussing the missing cells; effect = Y(1) − Y(0)'),
        'The example supplies C’s missing rate as 7%. Its signed effect is 8% − 7% = +1 percentage point. Store D goes from 8% under usual practice to 7% with the offer, giving −1 point. Since fewer stockouts are desirable, a negative effect means improvement. Store A also improves by one point. B has the same rate either way. Only the fictional example supplies all these comparisons.')+
      block('An average effect can hide different responses to the same intervention',bullets('Offer minus usual rate, in percentage points','Stores A, B, C and D • −1, 0, +1 and −1','What is the average for C and D? What about all four?','Does a zero average mean nobody was affected?'),
        'For C and D, (+1 − 1) ÷ 2 = 0. C got worse and D improved. Across all four stores the signed effect is (−1 + 0 + 1 − 1) ÷ 4 = −0.25 percentage points. Expressed as a reduction, that is +0.25 points. Variation in individual responses is called treatment effect heterogeneity. Staffing could matter, but these four invented effects cannot establish which stores would benefit most in a rollout. Name the population before reporting an average.'))
    put('effect-targets','Calculate the average that answers the question',
      block('ATE averages individual effects across the full target population',formula('ATE = E[τ] = E[Y(1)] − E[Y(0)] = (−1 + 0 + 1 − 1)/4 = −0.25'),
        'Imagine offering alerts to all four stores. Their average rate would be (4 + 6 + 8 + 7)/4 = 6.25%. Under usual practice for all four, it would be (5 + 6 + 7 + 8)/4 = 6.50%. Subtract to get −0.25 percentage points. Averaging the four individual effects gives the same answer because both scenarios give each store the same weight.')+
      block('ATT and ATU average effects among treated and untreated units',table(['Target','Units in this assignment','Calculation','Effect'],[['ATT','C, D','(1 − 1)/2',0],['ATU','A, B','(−1 + 0)/2',-.5]], 'Both averages use individual effects, not observed group means'),
        'For the average treatment effect on the treated (ATT), keep C and D on both sides of the comparison. For the average treatment effect on the untreated (ATU), ask what offering alerts to A and B would change for those two stores. Their effects average −0.5 percentage points. Each calculation needs a path that the actual assignment hides.')+
      block('Population shares connect the three treatment-effect averages',formula('ATE = P(D=1) ATT + P(D=0) ATU = 0.5 × 0 + 0.5 × (−0.5) = −0.25'),
        'Imagine picking a store at random. Half the time it comes from C and D, whose average effect is zero. Half the time it comes from A and B, whose average is −0.5 points. That gives −0.25 points overall. With unequal groups, weight by their population shares. The identity always holds, even when available records cannot tell us either group’s effect.'))
    put('selection','Separate an observed contrast from a causal effect',
      block('The observed difference is two points despite a negative population effect',formula('Observed difference = (8 + 7)/2 − (5 + 6)/2 = 7.5 − 5.5 = 2'),
        'Now cover the two potential-outcome columns. The offered stores average 7.5%, compared with 5.5% for the others. The apparent two-point disadvantage seems to contradict the quarter-point benefit just calculated. Check the names in each average. The observed comparison changes both the offer and the stores being compared.')+
      block('Adding one counterfactual mean separates effect from selection',formula('E[Y|D=1] − E[Y|D=0]\n= {E[Y(1)|D=1] − E[Y(0)|D=1]}\n+ {E[Y(0)|D=1] − E[Y(0)|D=0]}'),
        'Insert one intermediate question. What would C and D have averaged without the offer? Call that missing mean M. Write the observed gap as (7.5 − M) + (M − 5.5). The first bracket keeps the stores fixed and changes the offer, giving ATT. The second keeps usual practice fixed and changes the stores, giving the selection component. Adding and subtracting M leaves the total unchanged.')+
      block('The teaching example attributes the entire observed gap to selection',formula('Selection = (7 + 8)/2 − (5 + 6)/2 = 2\nObserved difference = ATT + selection = 0 + 2'),
        'The completed table gives M = (7 + 8)/2 = 7.5%. So the first bracket is zero and the second is +2 percentage points. The entire observed gap was present under usual practice. If the groups had equal untreated means, the observed contrast would instead equal ATT. We would still need to establish whether the other stores respond similarly before extending that effect to everyone.'))
    put('random-assignment','Use assignment to identify the comparison',
      block('Random assignment makes treatment independent of both potential outcomes',formula('(Y(0), Y(1)) ⟂ D\nE[Y(j)|D=1] = E[Y(j)|D=0] = E[Y(j)], j ∈ {0,1}'),
        'Give each of the four stores an equal chance of receiving the offer. Across repeated draws, every store contributes its Y(1) equally often in expectation to the offered mean, and its Y(0) equally often to the control mean. Provided the offer is well defined and stores do not affect one another, subtracting those expected means gives the ATE. Each store needs a positive chance of either assignment.')+
      block('Six random allocations produce six different observed comparisons',assignment_picture(d),
        'Keep all eight potential rates fixed. There are 4 × 3 ways to pick a first and second store, but order does not matter, so there are six equally likely pairs. Read the left labels as the offered pair. For A and B, the contrast is (4 + 6)/2 − (7 + 8)/2 = −2.5 percentage points. For C and D it is +2. Only the assignment changed.')+
      block('The average across random assignments equals the true population effect',formula('E_assignment[estimated effect] = (−2.5 − 1 − 1 + 0.5 + 0.5 + 2)/6 = −0.25'),
        'Averaging the six estimates gives the true −0.25 points. This is what unbiased means here. A single draw can still give the wrong sign. Each store appears in three offered pairs and three control pairs, which explains why the average works. We switch between the two supplied outcomes as the assignment changes. A permutation test under a sharp null of no effect would keep each observed outcome fixed.'))
    put('experiment-design','Define an experiment that estimates the intended effect',
      block('A stable intervention gives the potential-outcome comparison a clear meaning',bullets('Store A receives an alert before orders close. B receives it afterwards.','Are A and B getting the same service?','A shared team moves stock from a control store to A','Whose outcome could change because A got the offer?'),
        'Only A can use the alert for today’s order. Specify timing so that “offer” has a clear meaning. Consistency links the observed rate to the potential outcome for the assigned version. A stock transfer can improve A’s rate and worsen the control store’s rate. That spillover violates the assumption of no interference between stores. No hidden versions and no interference form the stable unit treatment value assumption (SUTVA). If stores share inventory, consider assigning whole teams and analysing the trial at the appropriate level.')+
      block('Experiment types differ in setting and the source of assignment',table(['Design','Source of variation','Example setting'],[['Laboratory','Designed assignment','Controlled task'],['Field','Designed assignment','Operating stores'],['Online A/B','Designed assignment','Users or accounts'],['Natural experiment','External event or rule','Eligibility or policy change']], 'A credible causal comparison depends on the assignment mechanism'),
        'Laboratory settings offer close control; field and online experiments observe behavior in operating settings. A natural experiment obtains variation from an external source, but external does not automatically mean independent of potential outcomes. Its rules must justify the comparison. Lessons 8–10 develop other ways to construct a comparison when ordinary random assignment is unavailable.')+
      block('Assignment records establish randomization while balance describes the realized groups',bullets('A lottery assigns 25 of 50 stores to the offer','15 offered stores and 12 controls are urban','Does that difference prove the lottery failed?','Which record would you request first?'),
        'Request the eligibility list and the lottery record, then check for substitutions. The urban shares are 15 ÷ 25 = 60% and 12 ÷ 25 = 48%. A difference of three stores can occur by chance. Perfect balance alone would not prove random assignment either. Check delivery and uptake separately. The pilot delivered the service as assigned. Even if some staff ignored it, comparing the original groups would still address the offer decision.'))
    put('estimation-theory','Connect group comparisons to rates and regression',
      block('A mean difference estimates the effect and a standard error measures its precision',formula('Effect estimate = Ȳ₁ − Ȳ₀\nSE = √(s₁²/n₁ + s₀²/n₀)\nInterval = estimate ± critical value × SE'),
        'First average the eight weeks within each store. Then measure how much those store averages vary within each arm. A group mean has estimated variance s²/n, where n counts independently assigned stores. For the Welch approximation, add the two groups’ variance contributions because both means are uncertain, even though we subtract the means. Take the square root to get the standard error in percentage points. Welch allows the two variances to differ.')+
      block('For a binary outcome the group mean is the success rate',formula('Y ∈ {0,1}: p̂₁ = successes₁/n₁; p̂₀ = successes₀/n₀\nRate difference = p̂₁ − p̂₀'),
        'A conversion indicator, completion indicator, or service-success indicator is one for success and zero otherwise. Its mean is a proportion. Define the eligible denominator before comparing rates. For a funnel, clicks per impression and actions per impression measure different outcomes. Conditioning on people who clicked changes the population after treatment and does not preserve the original randomized comparison.')+
      block('Percentage-point change and relative lift use different denominators',table(['Measure','Illustration: 10% becomes 12%'],[['Percentage-point change','12 − 10 = 2 points'],['Relative lift','(12 − 10)/10 = 20%']], 'Illustrative arithmetic; these are not pilot results'),
        'Out of 1,000 eligible observations, rates of 10% and 12% correspond to 100 and 120 successes. The gain of 20 is two percentage points of the full 1,000 but 20% of the original 100 successes. Always name the denominator. A small starting rate can make a modest absolute gain look large in relative terms. The appendix uses advertising counts to illustrate this.')+
      block('A treatment-indicator regression fits the two group means exactly',formula('Yᵢ = a + bDᵢ + eᵢ\nâ = Ȳ₀; â + b̂ = Ȳ₁; b̂ = Ȳ₁ − Ȳ₀'),
        'In the equation a + bD, a control store gets a and an offered store gets a + b. Least squares fits each group at its own mean. Subtracting a from a + b leaves b, the offered mean minus the control mean. For a binary outcome each mean is a proportion, so b is a probability difference. The choice of standard error still depends on the assignment and measurement design.'))
    put('read-data','Construct the pilot comparison at the assignment unit',
      block('The pilot randomizes fifty stores to an alert offer or usual operation',table(['Design element','Pilot specification'],[['Eligible units','S001–S050'],['Offer group','25 stores; alerts and weekly review'],['Comparison group','25 stores; usual operation'],['Follow-up','Weeks 17–24'],['Outcome','Each store’s mean stockout rate']], 'One assigned store contributes one analysis row'),
        'The alert lists low-stock products before the weekly review so staff can bring orders forward. Every store offered the service receives it. We assign each store once and follow it for eight weeks. A shared staffing problem can affect several of those weeks. A store-level average keeps the unit of analysis aligned with the lottery. The voluntary adopters and later rollout are separate studies.')+
      block('Each pilot row averages eight weekly outcomes for one assigned store',table(['Store','Offer','Baseline (%)','Follow-up (%)'],[[x['store_id'],x['offer'],fmt(x['baseline_rate']),fmt(x['rate'])] for x in r['sample']], 'Six factual rows from the 50-store analysis table'),
        'Check S001. Over weeks 17–24 it recorded 121 stockout product-days out of 8 × 140 = 1,120 scheduled product-days. That gives 10.804%. Every week has the same denominator, so averaging its eight weekly rates gives the same result. The 9.196% baseline comes from earlier weeks. It cannot tell us the missing follow-up outcome under an offer. The six rows illustrate the calculation. All 50 stores enter the analysis.')+
      block('Baseline characteristics describe the actual randomized draw',table(['Characteristic','Offered','Usual operation'],[[x['variable'],fmt(x['offered']),fmt(x['usual'])] for x in r['depth']['balance']], 'Measured before the offer'),
        'The offered stores waited 3.60 days on average, compared with 3.88 for controls. Their urban shares were 60% and 48%, a difference of three stores (15 versus 12). Such differences can arise by chance even when the starting stockout rates are close. Check the assignment record. Keep the planned unadjusted contrast as the primary result and label any baseline adjustment as a separate precision analysis.'),phase='Worked application')
    put('calculate','Reconstruct the effect and its uncertainty',
      block('The observed group means imply a reduction of 3.49 points',table(['Assignment','Stores','Mean rate (%)','SD across stores'],[['Usual operation',25,fmt(d['control'].mean()),fmt(np.sqrt(d['v0']))],['Alert offer',25,fmt(d['offered'].mean()),fmt(np.sqrt(d['v1']))]], 'Reduction = usual − offered = 11.9357 − 8.4500 = 3.4857 points'),
        'Keep the order of subtraction visible. Offered minus usual gives 8.4500% − 11.9357% = −3.4857 percentage points. The director asks how much stockouts fell, so report the reduction as usual minus offered, +3.4857 points. Negating an interval reverses the order of its endpoints. The most negative signed effect becomes the largest positive reduction.')+
      block('Store-level variation gives a standard error of 0.562 points',formula('SE = √(2.0521²/25 + 1.9212²/25) = 0.5622\n95% interval = 3.4857 ± 2.0109 × 0.5622 = [2.3552, 4.6162]'),
        'The usual and offered groups contribute about 0.16844 and 0.14764 squared percentage points to the estimated variance. Their sum gives an SE of √0.31608 ≈ 0.5622 points. With 47.793 Welch degrees of freedom, the 95% margin is 2.0109 × 0.5622 ≈ 1.131 points. Subtract and add that margin to the estimated reduction. This interval concerns the average offer effect across the pilot population. Individual stores may respond quite differently.')+
      block('The fitted treatment coefficient reproduces the same signed effect',table(['Regression quantity','Value'],[['Intercept: usual-operation mean',fmt(d['beta'][0])],['Offer coefficient',fmt(d['beta'][1])],['Fitted offered mean',fmt(sum(d['beta']))],['HC2 standard error',fmt(np.sqrt(d['hc2'][1,1]))]], 'Rate = intercept + offer coefficient × offer'),
        'HC2 corrects each squared residual for its regression leverage and reproduces the Welch standard error for this two-group design. For the identical interval, retain the Welch degrees of freedom; a package’s default normal or residual-df multiplier can differ. The appendix derives this connection. Adding controls changes the specification and should be explained as a separate analysis.')+step_link(7,'calculation'),phase='Worked application')
    put('interpret','Translate precision into the operating decision',
      block('The policy must reduce stockouts by 2.38 points to cover its cost',formula('1 point = 140 × 0.01 = 1.4 product-days\nValue per point = 1.4 × 6 = 8.40 CU\nBreak-even reduction = (12 + 8)/8.40 = 2.38 points'),
        'One percentage point of the weekly rate represents 140/100 = 1.4 product-days on average. Each avoided stockout product-day is worth 6 currency units (CU) under the accounting rule, so one point saves 1.4 × 6 = 8.40 CU per store-week before costs. The alert fee of 12 CU and extra holding cost of 8 CU total 20 CU. Divide 20 by 8.40 to find the reduction needed to break even.')+
      block('The service interval excludes zero but includes the break-even threshold',interval_picture(d),
        'The entire interval is positive, supporting a reduction in stockouts. Its lower endpoint, 2.355 points, is slightly below the 2.381-point break-even threshold. That is why a service improvement and assured cost recovery are different conclusions. Compare the interval with the actual decision threshold, not only with zero.')+
      block('The estimated saving is positive while its interval includes a small loss',formula('Saving = 8.40 × 3.4857 − 20 = 9.28 CU per store-week\n95% interval = 8.40 × [2.3552, 4.6162] − 20 = [−0.22, 18.78]'),
        'Did you get 9.32 CU? That comes from multiplying by the rounded 3.49 points. Keep the original rates until the last step and check against the cost records. Usual operation averaged 100.26 CU per store-week and offered stores averaged 90.98 CU, leaving 9.28 CU. With fixed exposure and charges, multiplying each reduction endpoint by 8.40 and subtracting 20 gives the same cost comparison. Even the lower endpoint of 2.3552 points exceeds zero, so the interval supports fewer stockouts. It falls just short of the 2.38 points needed to break even, allowing a loss of 0.22 CU per store-week. Would a wider trial help resolve that budget risk?'),phase='Worked application')
    put('act','Decide and carry the design into the next phase',
      block('A staged expansion preserves the evidence needed for the next decision',bullets('Keep the offer and eight-week follow-up comparable','Record staff time and stock transfers alongside shortages','Would stores that volunteer provide the same comparison as a lottery?'),
        'Keep the same service measure and accounting rule so that a second trial can test whether the gain persists. Staff time and stock transfers are additional measures to collect. The pilot estimate does not include those wider costs. If stores volunteer because they already struggle with shortages, their outcomes may differ even without alerts. Lesson 8 examines what led stores to adopt the service.')+
      block('After the decision, potential paths explain the observed pilot reduction',formula('Observed reduction = ATT reduction + untreated-path difference\n3.4857 = 3.6071 + (−0.1214)'),
        'Make the decision from observed data first. Now use the simulated paths. Without alerts, the offered stores would have averaged 8.4500 + 3.6071 = 12.0571%. The controls averaged 11.9357% under usual practice, about 0.1214 points lower. Using the controls as the comparison therefore understates the offered stores’ own reduction by 0.1214 points in this draw.')+
      block('The realized and expected pilot effects refer to different averages',table(['Quantity','Reduction (points)'],[['Observed randomized contrast',fmt(r['effect']['value'])],['Average realized potential-path reduction',fmt(r['depth']['ate'])],['Average expected reduction before outcome draws',fmt(r['truth'])]], 'Different quantities; one continuing pilot population'),
        'For each of the 50 simulated stores, subtract its rate with the offer from its rate without the offer. The average of these differences is 0.5 × 3.6071 + 0.5 × 3.8321 = 3.7196 points. Repeating the lottery with those outcomes fixed targets this average. Drawing new stockout outcomes from the underlying probabilities adds another source of variation. Before those draws the expected reduction is 3.808 points.'),phase='Worked application')
    c['question']='The 95% reduction interval excludes zero but crosses the cost threshold. What does each comparison tell the director?'
    c['answer']='The interval lies above zero, so the pilot supports a reduction in stockouts. It straddles the break-even point because 2.36 is below 2.38 and 4.62 is above it. A small loss is still plausible. Fund a staged trial and track both outcomes.'
    c['code']=CALCULATIONS
    c['extension_code']="""effect = lesson_result(7)['effect']
cost = 22 + 8
print(cost / 8.40)
for key in ['value', 'low', 'high']:
    print(key, 8.40 * effect[key] - cost)
y0 = np.array([5, 6, 7, 8])
y1 = np.array([4, 6, 8, 7])
for pair in [[2, 3], [0, 1]]:
    offered = np.isin(np.arange(4), pair)
    print(y1[offered].mean() - y0[~offered].mean())
print("Mean effect", (y1 - y0).mean())
observed = np.where([False, False, True, True], y1, y0)
print("Fixed-outcome swap", observed[:2].mean() - observed[2:].mean())
print("Break-even fee (CU)", 8.40 * effect['value'] - 8)
lower_limit = 8.40 * effect['low'] - 8
print("Fee must be strictly below (CU per offered store-week)", lower_limit)
for fee in [11, 12]:
    print("Fee", fee, "Lower net saving (CU per offered store-week)", lower_limit - fee)"""
    c['extension_check']=('1. Convert the estimate and the lower endpoint separately to CU. After paying for extra stock, how much remains for the fee in each case? 2. For each store select the outcome under its assigned condition. 3. Write down the four outcomes observed when C and D are treated. The optional code checks both swaps after setup.',
        '1. Each point saves 1.4 × 6 = 8.40 CU. Break-even requires (22 + 8) ÷ 8.40 ≈ 3.57 points. The estimated gross saving is 29.28 CU per offered store-week, leaving 21.28 CU for the fee after holding costs. At 22 CU the estimated net saving falls from 9.28 to −0.72 CU. Applying the same conversion to both endpoints gives −10.22 to +8.78 CU per offered store-week. At the lower endpoint, 2.3552 × 8.40 − 8 leaves about 11.78 CU before the fee. Rounding up to 12 would leave a loss of 0.22 CU at that endpoint. Negotiate a fee of at most 11 whole CU per offered store-week. At 11 the lower endpoint is about +0.78 CU. This rule allows for sampling uncertainty in the reduction while treating costs and the value of each point as fixed.',
        '2. With C and D treated, the gap is (8 + 7)/2 − (5 + 6)/2 = +2 units. With A and B treated it is (4 + 6)/2 − (7 + 8)/2 = −2.5 units. The four individual effects remain −1, 0, +1 and −1. Their mean stays at −0.25 units because the potential outcomes have not changed.',
        '3. The first assignment reveals (5, 6, 8, 7). Swapping labels while keeping these values gives 5.5 − 7.5 = −2 units. Under the sharp null each store would give the same outcome either way. A zero average alone would allow offsetting effects. A randomisation test must also follow the actual assignment rule.')
    c['technical']=[
      'A store received one assignment for eight weeks. Average its weekly rates over weeks 17 to 24 before comparing the 25 offered stores with the 25 controls. This gives 50 observations for the comparison. The four hypothetical stores and the two advertising summaries are separate exercises.',
      'Check the sign before comparing outputs. In the four-store example, subtract the control mean from the treated mean. In the retail pilot, managers want a positive number for a reduction, so subtract the offered mean of 8.45% from the control mean of 11.935714%. An offer coefficient from a regression of stockout rate on an intercept and an offer indicator has the opposite sign. The lab also checks all six hypothetical assignments, the advertising comparisons and the simulated outcomes under both policies.',
      'Each group mean contributes uncertainty. Add their estimated variances, s₀²/25 + s₁²/25, then take the square root to get 0.562 percentage points. The Welch–Satterthwaite formula gives about 47.79 degrees of freedom for the t multiplier. The regression with HC2 variance correction gives the same standard error. Use the same multiplier and reverse the coefficient interval’s signs and endpoint order to recover the 95% reduction interval of 2.3552 to 4.6162 points. Each point saves 140 × 0.01 × 6 = 8.40 CU per store-week. Multiply both endpoints by 8.40 and subtract the 20 CU weekly cost. The resulting interval runs from −0.22 to 18.78 CU per store-week. Even a positive service gain could leave a small loss.',
      '1. The alert fee rises from 12 to 22 CU per offered store-week. Extra holding costs remain 8 CU. Each percentage point of reduction saves 1.4 stockout product-days worth 6 CU each. The pilot estimates a reduction of 3.485714 percentage points with a 95% interval of 2.3552 to 4.6162 points. Find the new break-even reduction, weekly net saving and its interval. What fee would just cover costs at the point estimate? If the director requires the lower end of the net saving interval to be positive, what is the highest whole-CU fee to offer? Assume the fee leaves service unchanged.\n2. In a separate example, stores A to D have outcomes (5, 6, 7, 8) under control and (4, 6, 8, 7) under treatment. Switch treatment from C and D to A and B. Compute both treated-minus-control gaps and the mean of the four individual effects.\n3. Starting from the first assignment, instead hold every observed outcome fixed and swap the labels. What gap does that give? Which assumption makes this a valid permutation under the null?'
    ]
    details=[
      (formula('Δobs = E[Y(1)|D=1] − E[Y(0)|D=0]\nAdd 0 = −E[Y(0)|D=1] + E[Y(0)|D=1]\nΔobs = ATT + {E[Y(0)|D=1] − E[Y(0)|D=0]}'),
       'Read the vertical bar as “among”. E[Y(0)|D=1] is the average outcome the offered stores would have had under usual practice. Subtracting this mean from the first term completes the comparison within offered stores. Adding it back beside the last term compares both groups under usual practice. In the four-store example, the signed contrast is 0 + 2 = 2 percentage points. For a reduction, reverse both signs.'),
      (table(['Constructed counterexample','Y(0)','Y(1)','Effect'],[['Untreated unit',5,5,0],['Treated unit',5,7,2]],'Both untreated paths equal 5; treatment effects still differ'),
       'In this separate two-unit example both units would score 5 without treatment, so selection in untreated outcomes is zero. Treatment raises the treated unit’s outcome by 2 and leaves the other unchanged. The observed gap of 2 therefore equals ATT. Yet the equally weighted ATE is (2 + 0)/2 = 1. To equate both groups’ expected effects, independence of assignment from both potential outcomes suffices.'),
      (formula('E_D[Ȳ₁] = (1/N)ΣYᵢ(1); E_D[Ȳ₀] = (1/N)ΣYᵢ(0)\nE_D[Ȳ₁−Ȳ₀] = (1/N)Στᵢ'),
       'Hold all potential outcomes fixed and draw exactly n₁ of N units. In the offered mean, unit i contributes Yᵢ(1)/n₁ if selected and zero otherwise. Its chance of selection is n₁/N. Its expected contribution is therefore (n₁/N) × Yᵢ(1)/n₁ = Yᵢ(1)/N. Sum over i and repeat for controls with n₀=N−n₁. Subtract the two expected means. The result averages all individual effects even when those effects differ.'),
      (formula('ν = (s₁²/n₁+s₀²/n₀)² / {(s₁²/n₁)²/(n₁−1)+(s₀²/n₀)²/(n₀−1)}'),
       'Compute each sample variance using n_g−1. Write v_g=s_g²/n_g. For the pilot the numerator is approximately (0.14764 + 0.16844)² and the denominator is (0.14764² + 0.16844²)/24. Using unrounded values gives ν=47.793 and a 95% multiplier of 2.0109. Welch gives an approximate interval. Under complete randomization in a fixed population the exact variance also subtracts the finite-population variance of individual effects divided by N. We cannot recover that term from one observed outcome per store.'),
      (formula('V_HC2 = (X′X)⁻¹ X′ diag[eᵢ²/(1−hᵢ)] X (X′X)⁻¹'),
       'Each observation in group g has weight ±1/n_g in the slope and leverage hᵢ=1/n_g. The group’s squared residuals sum to (n_g−1)s_g². Multiply by the squared weight and apply the HC2 correction to get (n_g−1)s_g²/[n_g²(1−1/n_g)] = s_g²/n_g. Adding both contributions reproduces the Welch variance. HC0 skips the leverage correction, so with 25 stores in each arm it gives 24/25 of that variance. The fitted slope stays the same.'),
      (formula('Δp = p̂A−p̂B\nSE_large = √[p̂A(1−p̂A)/nA + p̂B(1−p̂B)/nB]'),
       'Code a success as 1 and every other eligible observation as 0. Within version A the estimated binary variance is p̂A(1−p̂A). Divide by nA to obtain the variance contribution of its mean. Do the same for B, then add the contributions for independent groups. This large-sample unpooled calculation matches HC0 for the indicator regression. Counts and denominators suffice here. Repeated users or assignment by cluster would require the dependence structure as well.'),
      (table(['Outcome','A / 1m','B / 1m','Difference (pp)','Two-sided p'],[[a['name'],a['a'],a['b'],f"{100*a['gap']:.4f}",f"{a['pvalue']:.3f}"] for a in d['advertising']], 'Optional transfer example: advertising counts from the original deck'),
       'Clicks are 0.3323% versus 0.3128%, a 0.0195-point difference and 6.23% relative lift. Actions are 0.0032% versus 0.0021%, a 0.0011-point difference and 52.38% relative lift. The large-sample 95% intervals in points are [0.00378,0.03522] and [−0.000327,0.002527]. The action estimate has a much larger relative lift but weaker precision. Each rate uses impressions as denominator.'),
      (table(['Version','Cost','Actions','Observed cost/action'],[['A','1,000',32,'31.25'],['B','1,000',21,'47.62']], 'Impression cost: 0.001; one million impressions per version'),
       'Each version costs 1,000,000 × 0.001 = 1,000 currency units. Dividing by 32 actions gives 31.25 per action for A. Dividing by 21 gives 47.62 for B. A looks cheaper in this sample, but the interval for the action-rate difference still includes zero. The 6,451 clicks cannot resolve that uncertainty. A click need not produce an action, and one person may click more than once.'),
      (table(['Pilot target','Reduction (points)'],[['ATT',fmt(r['depth']['att'])],['ATU',fmt(r['depth']['atu'])],['ATE',fmt(r['depth']['ate'])],['Control minus treated Y(0)',fmt(r['depth']['selection_component'])]], 'Both generated paths are used only for the teaching reveal'),
       'The observed reduction equals ATT plus the control-minus-treated untreated-path difference. The population average equals the weighted average of ATT and ATU. In actual observational data the treated Y(0) and untreated Y(1) remain hidden; this table explains the problem rather than supplying a generally available adjustment recipe.'),
    ]
    refs='<p>Further reading: <a href="https://www.theeffectbook.net/ch-TreatmentEffects.html">Treatment-effect targets</a>; <a href="https://www.theeffectbook.net/ch-UndertheRug.html#it-lurks-they-call-it-sutva">Treatment versions and interference</a>.</p>'
    c['appendix_extra']='<section id="causal-details"><h2>Work through identification and experimental estimation</h2>'+''.join(block(t,v,n) for t,(v,n) in zip(DETAIL_TITLES,details))+refs+'</section>'
    return c

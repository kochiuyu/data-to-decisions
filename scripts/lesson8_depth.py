"""Worked graphical identification, adjustment, and population weighting."""
from functools import lru_cache
from math import hypot
from lesson7_depth import picture
from lesson2_depth import text

CALCULATIONS = '''# Keep the endpoints, conditioned nodes and all their ancestors.
def l8_ancestors(edges, nodes):
    ancestors = set(nodes)
    while True:
        expanded = ancestors | {u for u,v in edges if v in ancestors}
        if expanded == ancestors:
            return ancestors
        ancestors = expanded
# Moralize the ancestral graph by linking parents and dropping directions.
def l8_neighbors(edges, ancestors):
    adjacent = {u:set() for u in ancestors}
    for child in ancestors:
        parents = {u for u,v in edges if v == child}
        for parent in parents:
            adjacent[parent].add(child)
            adjacent[child].add(parent)
            adjacent[parent].update(parents-{parent})
    return adjacent
# Search for a route that avoids conditioned nodes.
def l8_separated(edges, a, b, conditioned):
    edges, z = set(edges), set(conditioned)
    ancestors = l8_ancestors(edges, {a,b} | z)
    adjacent = l8_neighbors(edges, ancestors)
    reached, frontier = set(), [a]
    while frontier:
        node = frontier.pop()
        if node in reached or node in z: continue
        reached.add(node)
        frontier.extend(adjacent[node]-reached-z)
    return b not in reached
# The graph supplies assumptions; these checks do not learn arrows from data.
l8_queries = [
    ([('X','M'),('M','Y')], 'X','Y', [], False),
    ([('X','M'),('M','Y')], 'X','Y', ['M'], True),
    ([('X','Y'),('X','Z')], 'Y','Z', ['X'], True),
    ([('B','A'),('C','A'),('A','R')], 'B','C', [], True),
    ([('B','A'),('C','A'),('A','R')], 'B','C', ['R'], False),
    ([('C','A'),('C','B'),('B','E'),('D','E')], 'A','D', ['E'], False),
    ([('C','A'),('C','B'),('B','E'),('D','E')], 'A','D', ['E','C'], True),
]
assert all(l8_separated(e,a,b,z)==answer for e,a,b,z,answer in l8_queries)
# A deterministic population covariance calculation verifies sign reversal.
l8_var_t = .5**2+1; l8_sorting = .5/l8_var_t
l8_short = 1-5*l8_sorting
assert np.isclose(l8_short,-1)
# Y=2T+e, C=5T+Y+v, Var(e)=Var(v)=.04, independent disturbances.
l8_collider_slope = 2-7*(.04/(.04+.04))
assert np.isclose(l8_collider_slope,-1.5)
# Homoskedastic linear-model variance factors, relative to no extra control.
l8_outcome_only_factor = 1/(2**2+1)
l8_treatment_only_factor = (2**2+1)/1
assert np.allclose([l8_outcome_only_factor,l8_treatment_only_factor],[.2,5])
# One post-period mean per store in the voluntary-adoption cohort.
l8_panel = world()['panel']
l8_rows = l8_panel.query("cohort=='Voluntary' and 17<=week<=24")
l8_stores = l8_rows.groupby(['store_id','offer','risk_group']).stockout_rate.mean().reset_index()
l8_strata = []
for name, rows in l8_stores.groupby('risk_group'):
    contrast = rows.loc[rows.offer==0,'stockout_rate'].mean()-rows.loc[rows.offer==1,'stockout_rate'].mean()
    l8_strata.append(dict(group=name,n=len(rows),n1=int(rows.offer.sum()),n0=int((1-rows.offer).sum()),reduction=float(contrast)))
l8_estimates = {target:sum(g['reduction']*g[count]/sum(h[count] for h in l8_strata) for g in l8_strata)
                for target,count in [('ate','n'),('att','n1'),('atu','n0')]}
l8_saved = lesson_result(8)
for target in l8_estimates:
    assert np.isclose(l8_estimates[target],l8_saved['depth'][target])
assert np.isclose(l8_estimates['ate'],26/50*l8_estimates['att']+24/50*l8_estimates['atu'])
# The existing separate mechanism experiments are reproducible in the shared source.
for experiment in l8_saved['depth']['simulations']:
    assert experiment['total_reduction'] == 3 and np.isfinite(experiment['adjusted'])
'''
CODE_TITLES = [
 'Collect ancestors before checking the graph implied by conditioning',
 'Connect common parents and test reachability after conditioning',
 'Verify chain and combined collider path exercises',
 'Calculate population bias and compare precision under explicit linear models',
 'Construct store comparisons and the three target weighting rules',
 'Verify population averages and reproduce the mechanism summaries',
]
DETAIL_TITLES = [
 'Ancestral moralization checks whether conditioning blocks every path',
 'The graph exercises have reproducible separation answers',
 'Regression simulations connect the diagrams to changes in estimated slopes',
 'The omitted-variable identity explains the sign reversal algebraically',
 'A collider can reverse a coefficient even without initial confounding',
 'Precision depends on residual noise and remaining treatment variation',
 'Conditional exchangeability identifies the observed comparison within each stratum',
 'Changing population weights changes the average while keeping comparisons fixed',
]

@lru_cache(maxsize=1)
def evidence():
    import retail_case
    scope=dict(retail_case.__dict__)
    exec(compile(CALCULATIONS,'lesson8-worked-calculations','exec'),scope)
    return scope

def graph(title,nodes,edges,caption,marked=(),height=250):
    """Native SVG causal diagram; fill indicates a conditioned variable."""
    body=''
    for start,end in edges:
        x,y=nodes[start];xx,yy=nodes[end];length=hypot(xx-x,yy-y);dx=(xx-x)/length;dy=(yy-y)/length
        ax,ay=x+29*dx,y+29*dy;bx,by=xx-33*dx,yy-33*dy
        body+=f'<line x1="{ax}" y1="{ay}" x2="{bx}" y2="{by}" stroke="#436c61" stroke-width="3"/>'
        body+=f'<path d="M {bx} {by} L {bx-10*dx+5*dy} {by-10*dy-5*dx} L {bx-10*dx-5*dy} {by-10*dy+5*dx} Z" fill="#436c61"/>'
    for name,(x,y) in nodes.items():
        fill='#cce6da' if name in marked else '#f7faf7'
        body+=f'<circle cx="{x}" cy="{y}" r="28" fill="{fill}" stroke="#436c61" stroke-width="2"/>'+text(x,y+7,name,22,'middle')
    return picture(title,body,caption,height)

def restore(c):
    from retail_ui import table,formula,p
    from retail_content import section
    from curriculum_content import teach,bullets
    from slide_titles import Tree,visual_frames
    d=evidence();r=d['l8_saved'];g=r['strata'];fmt=lambda x:f'{x:.2f}'
    c['authored_sections']=True
    c['sections']=[]
    c['headlines']={k:v for k,v in c['headlines'].items() if k in {'main','decision-brief','memo','big-picture'}}
    def block(title,visual,*notes):return teach(title,visual.replace('\n','<br>') if 'class="calculation"' in visual else visual,list(notes))
    def put(key,title,body,phase='General theory'):
        c['sections'].append(dict(**section(key,title,body),phase=phase))
        c['headlines'][key]=[t for t,_ in visual_frames(Tree(body).root,title)]
    c['brief']='In the opening example, shops with alerts reported more shortages. In a separate group of 50 stores in the chain, volunteers reported fewer. Could both comparisons be misleading? Here managers chose whether to adopt. The pilot lottery played no part. Before comparing their later stockout rates, ask what might have led them to sign up.'
    put('identification','Define what makes an observational comparison credible',
      block('Comparable potential outcomes require conditioning on the relevant starting variables',formula('(Y(0), Y(1)) ⟂ D | X\n0 < P(D=1 | X=x) < 1'),
        'Suppose every store with a five-day delivery wait signs up. Whose records could tell us how those stores would have fared without alerts? Now picture two stores with the same recorded starting conditions X. One adopts alerts (D=1) and the other does not (D=0). Could the first have faced worse shortages even without alerts? Conditional exchangeability assumes that within X, knowing D tells us nothing further about either potential outcome. Positivity requires both choices to be possible for each profile we want to study. Seeing only adopters at five days leaves a gap in our sample, even if another sample could include nonadopters. Consistency links the recorded outcome to the version of the service actually received. A close fit alone cannot establish these assumptions.')+
      block('A causal graph states assumptions about how variables affect one another',bullets('X = earlier shortages, D = adoption, Y = later shortages','Sketch D ← X → Y','Can you trace a path from D to Y?','Can you follow the arrows forward from D to Y?'),
        'There is a path, but neither arrow leaves D in this sketch. You can trace a path against an arrow without reversing what the arrow means. Each variable is a node. X is a parent of D and Y because it points directly to both. A descendant is any node reachable by following arrows forward. If adoption could also affect later shortages, add D → Y. This directed acyclic graph (DAG) has no route back to the same node following arrows forward. Separating earlier from later shortages lets us describe feedback over time. The arrows record assumptions about how decisions and outcomes arise.'))
    put('graph-structures','Read the three basic structures before choosing controls',
      block('A chain transmits an effect through an intermediate variable',graph('Chain: D → M → Y',{'D':(110,110),'M':(360,110),'Y':(610,110)},[('D','M'),('M','Y')],'M is the mediator; conditioning on M blocks this path.',height=220),
        'Suppose adopting alerts D prompts earlier order reviews M, which reduce stockouts Y. Now compare stores that review orders equally early. You have held fixed the very change through which alerts help. In this pure chain, fixing the mediator M blocks the only path between D and Y. We say D and Y are d-separated given M. To measure the total effect, leave this route open. Estimating a direct effect requires its own assumptions.')+
      block('A fork creates an association through a shared cause',graph('Fork: D ← X → Y',{'D':(140,175),'X':(360,65),'Y':(580,175)},[('X','D'),('X','Y')],'X is a common cause; fixing X blocks this path.'),
        'Long delivery times X might encourage adoption D and also make shortages Y more likely. That shared cause can make adopters look worse even if alerts do nothing. Compare stores with the same delivery time. This blocks the fork at X and d-separates D and Y in the graph shown. If there is also a direct arrow D → Y, it stays open.')+
      block('A collider blocks a path until it or its descendant is conditioned on',graph('Collider: D → C ← Y',{'D':(140,65),'C':(360,175),'Y':(580,65)},[('D','C'),('Y','C')],'C is a common consequence; selecting C can link its two causes.'),
        'Imagine a manager escalates a case whenever a store adopts alerts or records poor results. Among escalated stores, a nonadopter must have had poor results. An adopter could have qualified either way. Restricting the comparison to escalated stores can therefore make adoption look beneficial even if it has no effect. The arrows meet at C, a collider. Selecting cases, grouping by C or adding C to a regression can all open this path.')+
      block('D-separation requires every path between the queried variables to be blocked',table(['Middle node on a path','Without conditioning','When conditioned'],[['Noncollider: chain or fork','Open at this node','Blocked at this node'],['Collider','Blocked unless a descendant is conditioned on','Open at this node']], 'A path is open only if no node blocks it'),
        'Trace one route at a time. At each internal node, ask whether both arrowheads point into it. If so, the node blocks the path unless you condition on it or a descendant. Otherwise, conditioning on the node blocks the path. One block is enough to close a route. If every route is blocked, the endpoints are d-separated, implying conditional independence under the graph assumptions. An open route permits association without guaranteeing a detectable one.'))
    put('combined-paths','Practice how conditioning changes a path',
      block('Conditioning downstream of a collider can also open its path',graph('B → A ← C, with A → R',{'B':(160,55),'C':(560,55),'A':(360,125),'R':(360,220)},[('B','A'),('C','A'),('A','R')],'Predict whether B and C are separated: no control, A, then R.',height=270),
        'Imagine B and C are two reasons for an escalation A. An escalation can lead to a written report R. If you study only stores with reports, what have you learned about A? Before reading the table, predict which route connects B and C when you know nothing, when you know A and when you know only R.')+
      block('The descendant exercise changes from separated to connected',table(['Conditioning set','B and C d-separated?','Reason'],[['None','Yes','A blocks the path'],['A','No','The collider is conditioned on'],['R','No','A descendant of the collider is conditioned on']], 'Read the blocking rule at each internal node'),
        'A is a collider on B → A ← C. Recording all stores without conditioning leaves that route blocked. Restricting the sample to reports can select stores indirectly on A because R is its descendant. The graph then permits an association between B and C. Its size and direction depend on how escalations and reports arise.')+
      block('Opening a collider does not prevent another node from blocking the same path',graph('A ← C → B → E ← D',{'A':(70,130),'C':(215,55),'B':(360,130),'E':(505,205),'D':(650,130)},[('C','A'),('C','B'),('B','E'),('D','E')],'Compare no control, E, then E together with C.',height=260),
        'Trace A ← C → B → E ← D. At C both arrows point out. At B one points in and one out. Only E has two arrowheads pointing in. Which node blocks the path before adjustment? Trace it again after conditioning on E, then after conditioning on both E and C.')+
      block('Conditioning on the noncollider reblocks the opened route',table(['Given','Separated?','Why?'],[['None','Yes','E blocks at the collider'],['E','No','The only path is open'],['E and C','Yes','C blocks at the fork']], 'Are A and D d-separated? Check which node blocks the path.'),
        'Imagine that a low-stock flag is triggered by high sales or a delivery delay. Among stores with the flag, slow sales make a delay a plausible explanation. This can create an association between checkout queues and delays even though neither causes the other.',
        'With nothing held fixed, E blocks the only path. Fix E and the route opens. Fix visits (C) as well and it closes at the fork. A and D are then d-separated, meaning every path between them is blocked under the graph’s assumptions. An open path allows an association. It does not fix its size or direction. In a larger graph, check every route.'))
    put('backdoor','Choose a set that blocks all backdoor paths',
      block('The standard backdoor criterion preserves causal paths while removing confounding routes',bullets('Suppose D → Y and D ← X → Y','Which path starts with an arrow into adoption D?','What happens to each path if we compare stores at the same X?','Would you also hold review effort fixed if D → review → Y?'),
        'The route D ← X → Y starts with an arrow into D. Comparing stores at the same earlier shortage level X blocks this backdoor path while leaving D → Y open. To estimate the total effect, keep the route through review effort open too. The standard backdoor criterion requires blocking every backdoor path with a set containing no descendants of D. In D → C ← Y the first arrow leaves D, so this is a different case. The path is blocked at the collider C until we condition on C or one of its descendants.')+
      block('Two common causes create two separate backdoor paths',graph('Both X and Z affect assignment and outcome',{'D':(130,130),'Y':(590,130),'X':(360,45),'Z':(360,215)},[('X','D'),('X','Y'),('Z','D'),('Z','Y'),('D','Y')],'Paths: D ← X → Y and D ← Z → Y, plus causal D → Y.',height=275),
        'Imagine X is delivery time and Z is the prior stockout rate. Even among stores waiting exactly four days, managers with a history of shortages might be more likely to adopt and more likely to face shortages again. Holding X fixed closes the delivery route but leaves D ← Z → Y open. Holding both fixed blocks both forks while preserving D → Y in this graph.')+
      block('Controlling only one common cause leaves the other route open',table(['Proposed set','Path through X','Path through Z','Valid here?'],[['None','Open','Open','No'],['X','Blocked','Open','No'],['Z','Open','Blocked','No'],['X and Z','Blocked','Blocked','Yes']], 'Validity is relative to the stated graph and total-effect question'),
        'The table is a complete path audit for this graph, not a recommendation to include every recorded variable. Adding a mediator could remove part of the intended total effect; adding a selected consequence could open a new route. Explain what each control does before fitting the regression.'))
    sims=r['depth']['simulations']
    put('regression-effects','Connect graph roles to fitted coefficients',
      block('The same added control changes the comparison according to its causal role',table(['Mechanism','Added variable','Unadjusted reduction','Adjusted reduction'],[[x['mechanism'],x['control'],fmt(x['naive']),fmt(x['adjusted'])] for x in sims], 'Three separate 3,000-scenario mechanism experiments; known total reduction = 3'),
        'Read each row as a separate simulation with 3,000 scenarios and a known total reduction of three stockout-pressure index units. These units belong to the simulation. The retail case later uses percentage points. First regress the index on a binary offer indicator. Then add the named variable. In both fits, reverse the sign of the offer coefficient so a positive number means improvement. Which estimate moves closer to three?')+
      block('Removing a mediator and removing a confounder answer different questions',bullets('Which adjustment helps recover the total reduction of three index units?','Chain • the offer increases review effort, which lowers pressure','Fork • initial pressure affects both the offer and later pressure','Collider • the offer and later pressure both affect escalation'),
        'Adjust for initial operating pressure in the fork. The estimated reduction moves from 1.13 to 3.09 index units. In the chain, holding review effort fixed blocks the only route of benefit. The adjusted reduction of −0.02 index units is close to the true direct effect of zero. In the collider example, keep the original randomized comparison. Conditioning on escalation pulls the estimated reduction from 3.01 down to 2.19 index units. A significance test cannot establish which way the arrows point.')+
      block('Omitted-variable bias can reverse the sign of a treatment coefficient',formula('Short slope = causal slope + omitted effect × sorting slope\n−1 = +1 + (−5) × 0.4'),
        'In this population example T=0.5X+u and Y=T−5X+e. Let X, u and e be independent with mean zero and Var(X)=Var(u)=1. Then Var(T)=0.5² × 1 + 1 = 1.25 and Cov(X,T)=0.5. Each extra unit of T predicts 0.5/1.25 = 0.4 more units of X. Omitting X folds its contribution of −5 × 0.4 = −2 into the direct slope of +1. That gives −1. The common-cause story supplies the causal interpretation of the Lesson 5 algebra.')+
      block('Adding a collider can reverse an otherwise correct treatment coefficient',formula('Y = 2T + e; C = 5T + Y + v\nSlope of Y on T: +2\nSlope of Y on T and C: −1.5'),
        'In a separate example, T, e and v are mutually independent and Var(e)=Var(v)=0.04. Substitute Y into C to get C=7T+e+v. Compare two cases with the same C. If T rises by one, e+v must fall by seven. In the linear projection, the two equal-variance errors share that offset equally. The predicted change in Y is therefore 2 − 3.5 = −1.5. Conditioning on the common consequence creates the reversal.'))
    put('precision-controls','Separate identification from estimation precision',
      block('An outcome-only predictor can reduce unexplained outcome variation',graph('D → Y ← X',{'D':(130,100),'Y':(360,100),'X':(590,100)},[('D','Y'),('X','Y')],'D and X are independent; X predicts Y and is measured before treatment.',height=210),
        'Let Y=βD+2X+e with D, X and e mutually independent and Var(X)=Var(e)=1. Both regressions target β. Without X the unexplained part is 2X+e, with variance 2² × 1 + 1 = 5. Including X leaves only e, with variance 1. Independence means X explains none of the variation in D. The large-sample variance of the slope falls to one fifth under this constant-variance model. Its standard error falls by a factor of √5.')+
      block('A treatment-only predictor can reduce the variation available to estimate the effect',graph('X → D → Y',{'X':(130,100),'D':(360,100),'Y':(590,100)},[('X','D'),('D','Y')],'X predicts D but has no separate route to Y.',height=210),
        'Now suppose D=2X+u and Y=βD+e, with X, u and e mutually independent and each having variance 1. Both fits still target β. Here X explains four of the five units of variance in D. Holding X fixed leaves only u to distinguish treatment levels. The outcome noise remains e. With one fifth as much treatment variation and unchanged noise, the large-sample slope variance rises fivefold in this example.')+
      block('Good prediction alone does not determine a good causal control',table(['Question','What to inspect'],[['Identification','Does the set block the relevant noncausal paths?'],['Target','Does adjustment remove a pathway included in the effect?'],['Precision','How do residual noise and treatment variation change?']], 'Choose the effect and comparison before optimizing the model'),
        'A control may improve prediction while changing the causal target or introducing selection. First establish an admissible comparison, then consider precision. Large datasets do not remove the need to understand assignment and measurement.'))
    put('proxies','Distinguish blocking a path from measuring a related variable',
      block('A measured intermediary can block a route from an unobserved cause',graph('U → M → D → Y, with U → Y',{'U':(130,60),'M':(350,60),'D':(570,60),'Y':(350,195)},[('U','M'),('M','D'),('D','Y'),('U','Y')],'M is measured before D; conditioning on M blocks D ← M ← U → Y.',marked=('M',),height=255),
        'Suppose managers respond to hidden supply problems U only through a recorded warning M received before adoption. Trace D ← M ← U → Y. Holding M fixed blocks the path because all the influence of U on adoption passes through that warning. Although M comes after U, it comes before D. Its position on the path is what makes this adjustment work.')+
      block('A noisy proxy can leave the unobserved common-cause path open',graph('U causes M, D and Y',{'U':(350,65),'M':(130,190),'D':(350,190),'Y':(590,190)},[('U','M'),('U','D'),('U','Y'),('D','Y')],'Conditioning on M leaves D ← U → Y open.',marked=('M',),height=250),
        'Now imagine managers also see the supply problem directly. The warning M is just a noisy record of U. Trace D ← U → Y with your finger. You never pass through M, so conditioning on M leaves the fork open. A very accurate proxy may help, but this graph gives no guarantee of full adjustment. In the simulated retail case, the adoption rule uses recorded baseline rate, delivery time and location.'))
    put('conditional-effects','Turn the identification argument into a weighted estimate',
      block('Conditional exchangeability connects potential outcomes to observed group means',formula('τ(x) = E[Y(1) − Y(0) | X=x]\n= E[Y(1)|D=1,X=x] − E[Y(0)|D=0,X=x]\n= E[Y|D=1,X=x] − E[Y|D=0,X=x]'),
        'Read each line for one starting profile x. The first asks what would change if everyone with that profile adopted. Conditional exchangeability lets adopters represent the outcome under adoption and nonadopters represent the outcome under usual practice. Consistency lets us replace those potential outcomes with observed rates. Positivity requires a chance of both choices at x. The subtraction here is adoption minus usual. Reverse it when reporting a reduction.')+
      block('The target population determines which weights combine the conditional effects',formula('ATE = Σₓ τ(x)P(X=x)\nATT = Σₓ τ(x)P(X=x | D=1)\nATU = Σₓ τ(x)P(X=x | D=0)'),
        'Imagine drawing a store from the population you care about. How often would you draw profile x? For the average treatment effect (ATE), use its share among all stores, n_x/n. For the effect on adopters (ATT), use its share among adopters, n_1x/n_1. For the effect on nonadopters (ATU), use n_0x/n_0. Each formula combines the same conditional effects with a different distribution of starting profiles.')+
      block('A missing comparison group prevents a within-stratum estimate',table(['Illustrative stratum','Treated','Untreated','Observed comparison?'],[['Profile A',6,5,'Yes'],['Profile B',4,0,'No']], 'Small teaching example, separate from the course records'),
        'Profile B has four treated stores and no untreated store. The missing comparison mean is unknown. Entering zero would claim those absent stores had no stockouts. A fitted regression can supply a number only by borrowing assumptions from other profiles. A small sample can have an empty cell even when both choices are possible in the population. Lesson 9 checks which stores have close comparisons and which are left out.'))
    put('read-data','Specify the retail assignment story before estimating',
      block('The voluntary cohort asks a different question from the randomized pilot',bullets('Stores S051 to S100 decide whether to adopt in week 17','26 managers sign up and 24 decline','Compare each store’s average rate over weeks 17 to 24','What might the volunteers have known before they signed up?'),
        'A manager facing long deliveries or frequent shortages might be especially keen to sign up. The same conditions could affect later stockouts even without alerts. Keep delivery days, urban status and the baseline rate from weeks 1 to 8. Each store contributes one follow-up average. Subtract the adopter mean from the nonadopter mean so a positive gap indicates fewer stockouts among adopters. Whether alerts caused that gap depends on how comparable the groups were before adoption.')+
      block('Recorded starting conditions guide the proposed adoption comparison',graph('L, B and R each affect adoption D and outcome Y',{'L':(150,45),'B':(360,45),'R':(570,45),'D':(160,205),'Y':(560,205)},[('L','D'),('L','Y'),('B','D'),('B','Y'),('R','D'),('R','Y'),('D','Y')],'L: delivery time; B: baseline rate; R: urban indicator. All three are measured.',height=265),
        'Start at D and trace three routes back through delivery time L, baseline rate B and urban status R. In this graph each can influence both the decision and future stockouts. The diagram omits links among starting conditions for readability. Keep any changes in review effort caused by alerts inside the total effect. A later escalation triggered by adoption or poor results could act as a collider.')+
      block('Adopters begin with longer delivery cycles and higher prior stockout rates',table(['Starting variable','Adopters','Nonadopters'],[[v['variable'],fmt(v['adopters']),fmt(v['comparison'])] for v in r['balance']], 'Measured before adoption; same 50 stores'),
        'Adopters waited about 0.83 days longer for delivery and started about 1.53 percentage points higher in stockouts. An urban indicator averages 0.54 when about 54% of stores are urban. Even a small difference in that share deserves a look if location affects both decisions and outcomes. The operating history justifies the proposed arrows. The table tells us how much the groups differ.'))
    put('calculate','Calculate the first within-group comparisons',
      block('Both delivery groups contain adopters and nonadopters',table(['Delivery group','Adopters','Nonadopters','Usual rate','Alert rate','Reduction'],[[x['group'],x['offered'],x['control'],fmt(x['usual']),fmt(x['alerts']),fmt(x['reduction'])] for x in g], 'Rates in percent; differences in percentage points'),
        'Start with the 18 long-delivery stores. Average the six nonadopters’ follow-up rates to get 12.57% and the twelve adopters’ rates to get 9.26%. The gap is 3.31 percentage points. Now repeat for short delivery. Why does subtracting the displayed rates give 2.07 instead of 2.06? Before rounding, 9.85615% − 7.79337% gives about 2.06278 points. Round only after subtraction.')+
      block('The all-store target weights delivery groups by their population shares',formula('All-store reduction = (18/50) × 3.31101 + (32/50) × 2.06278\n= 1.19196 + 1.32018 = 2.51215 points'),
        'The two contributions are rounded separately. Use the original rates for the final digit. Why does the gap grow from 10.536% − 8.472% ≈ 2.06 points to 2.51? Long waits go with higher stockout rates in both groups. Give long waits a weight of 36% on each side. That raises their weight among nonadopters from 6/24 = 25%, pushing the usual rate up. It lowers their weight among adopters from 12/26 ≈ 46%, pulling the alert rate down. Both changes widen the gap. The raw gap and the short-wait gap round to 2.06 by coincidence.'))
    put('target-weights','Use the same comparisons for three clearly named populations',
      block('Adopters and nonadopters give different weights to the same delivery groups',table(['Population','Long-delivery weight','Short-delivery weight','Reduction'],[['All 50 stores','18/50','32/50',fmt(r['depth']['ate'])],['26 adopters','12/26','14/26',fmt(r['depth']['att'])],['24 nonadopters','6/24','18/24',fmt(r['depth']['atu'])]], 'Delivery-stratified estimates; percentage-point reductions'),
        'For a decision about extending alerts to current nonadopters, start in the last row. Only 6 of 24 have long delivery, so three quarters of the weight goes to the smaller short-delivery gap. For a decision about retaining alerts among adopters, 12 of 26 have long delivery. Giving more weight to the larger gap raises the summary from 2.37 to 2.64 percentage points. Neither group’s underlying comparison has changed.')+
      block('Writing all three sums makes the population choice visible',formula('Adopters: (12/26) × 3.31101 + (14/26) × 2.06278 = 2.63889\nNonadopters: (6/24) × 3.31101 + (18/24) × 2.06278 = 2.37484\nAll stores: (26/50) × 2.63889 + (24/50) × 2.37484 = 2.51215'),
        'Pick a store at random from all 50. The chance of drawing an adopter is 26/50. Weighting the adopter and nonadopter results by their shares recovers the all-store result, just as in Lesson 7. This checks the arithmetic. It leaves open whether two stores inside the same broad delivery group are comparable.'))
    put('act','Carry the comparison design into the next analysis',
      block('The next estimate should follow the graph and preserve the target population',bullets('Six adopters wait five days. No nonadopter waits that long.','Would a four-day store be a fair comparison?','If we exclude all six, whose experience can we still describe?'),
        'Removing the six leaves at most 20 of the 26 adopters for a matched comparison. A result for those stores leaves the five-day group unanswered. To keep those six, explain why a one-day difference is acceptable and check urban status and baseline stockouts too. Another option is to seek more comparison stores. Lesson 9 asks how regression and matching handle this gap in the evidence.'),phase='Worked application')
    put('interpret','Explain what the initial adjustment has accomplished',
      block('Delivery standardization changes the mix but does not finish the adjustment',bullets('Raw gap • 2.06 percentage points','Using the same delivery mix • 2.51 percentage points','Long waits include both four and five days','Do both groups include stores at each exact wait?'),
        'Look inside the long-delivery group. Six adopters wait four days and six wait five days. All six nonadopters wait four days. The table therefore has both groups in the same row yet no direct comparison for a five-day adopter. Broad grouping also leaves urban status and prior stockouts unadjusted. Treat 2.51 points as a delivery-standardized gap. A causal reading would need stronger support.'),phase='Worked application')
    c['sections'].insert(-1,c['sections'].pop())
    next(s for s in c['sections'] if s['id']=='calculate')['body']+='<p><a href="lesson-8-appendix.html#calculation">Follow this calculation further →</a></p>'
    # Mark all retail sections as applications after the completed theory.
    for s in c['sections']:
        if s['id'] in {'read-data','calculate','target-weights'}:s['phase']='Worked application'
    c['code']=CALCULATIONS
    c['extension_code']="""groups = lesson_result(8)['strata']
print("Target | stores | gap (points) | implied net saving (CU per store-week)")
targets = {'n': 'All', 'offered': 'Adopters', 'control': 'Nonadopters'}
for weight in targets:
    total = sum(g[weight] for g in groups)
    gap = sum(g[weight] * g['reduction'] for g in groups) / total
    print(targets[weight], total, gap, 8.40 * gap - 20)
by_wait = {g['group'].split()[0]: g['reduction'] for g in groups}
extra_gap = by_wait['Long'] - by_wait['Short']
critical_share = (20 / 8.40 - by_wait['Short']) / extra_gap
print("Break-even long-wait share (%)", 100 * critical_share)
for count in [6, 7]:
    candidate = by_wait['Short'] + count / 24 * extra_gap
    print(count, "long waits out of 24", candidate, "points",
          8.40 * candidate - 20, "CU per store-week")"""
    c['extension_check']=('1. Trace the path through W alone. 2. Multiply each gap by its group count, add and divide by the target population size. 3. Start with all short waits. Each replacement adds the difference between the two gaps divided by 24. How many replacements take you above 20 ÷ 8.40 points? Run the optional code after setup. Use the row labelled Nonadopters for the expansion decision. Its weights count stores still eligible to adopt.',
        '1. The path stays open because none of the matching variables is W. If warned stores adopt more often and face higher underlying risk, their observed rate could be high even with effective alerts. Other things equal, subtracting it from the nonadopter rate understates the reduction.',
        '2. All stores give (18 × 3.31101 + 32 × 2.06278) ÷ 50 ≈ 2.51214 points from the displayed gaps, or +1.10 CU per store-week. Nonadopters give (6 × 3.31101 + 18 × 2.06278) ÷ 24 ≈ 2.37484 points. Multiplying the unrounded gap by 8.40 and subtracting 20 gives −0.05 CU per store-week. Use this second mix for expansion to current nonadopters.',
        '3. Replacing one short wait raises the weighted gap by (3.31101 − 2.06278) ÷ 24 ≈ 0.05201 points. For a long-wait share p, the weighted gap is 2.06278 + p × (3.31101 − 2.06278). Set it equal to 20 ÷ 8.40 points and solve for p. Break-even occurs at about 25.5%, just above 6/24 = 25%. Seven is the smallest count that clears it. At 7/24 the implied saving is +0.39 CU per store-week. This sensitivity calculation assumes unchanged group gaps. Neither mix establishes causation. Collect warning histories before adoption and check for comparable stores within each group, or randomise offers among current nonadopters before expanding.')
    c['technical']=[
      'Use the 50 voluntary stores S051 to S100. Average weeks 17 to 24 within each store. The field offer here records a store’s choice to adopt. A pilot offer in Lesson 7 was assigned at random. Keep the graph examples and simulated regressions separate from these 50 records.',
      'Within each delivery group, subtract the adopter mean from the nonadopter mean. A positive gap means fewer shortages among adopters. To describe all 50 stores, give the long-wait gap weight 18/50. For adopters alone the weight is 12/26. For nonadopters it is 6/24. The remaining weight goes to short waits. Which group would you use to plan an expansion?',
      'A narrow interval can still surround a biased comparison. Trace common causes before interpreting the graph checks and simulated sign reversals. The simulations report minus the offer slope so a positive number means a reduction. Their precision factors compare large-sample regression variances under the stated independence and equal-variance assumptions. They do not estimate uncertainty for these 50 stores.',
      '1. Suppose a private supplier warning W prompts adoption D and triggers panic buying that raises stockouts Y. Would matching on delivery time, location and earlier shortages block D ← W → Y? Which way might this distort the apparent reduction?\n2. The nonadopter rate minus the adopter rate is 3.31101 percentage points for long waits and 2.06278 for short waits. Of 50 stores, 18 have long waits. Of 24 nonadopters, six have long waits. Compare the implied saving for each mix at 8.40 CU per point and 20 CU cost per store-week. Round only final savings.\n3. Suppose the next 24 candidates include seven long waits instead of six. Keep both gaps fixed. Does the sign change? Find the share of long waits that would just cover costs. What evidence would you seek before expanding?'
    ]
    details=[
      (bullets('Retain ancestors of the two queried nodes and the conditioning set','Ignore directions and connect parents sharing a child','Remove conditioned nodes','Check whether the queried nodes remain connected'),
       'Try the lab’s ancestral moralization rule on B → A ← C with A → R. To query B and C alone, keep them and their ancestors. A and R drop out, leaving B and C disconnected. Now condition on R. Its ancestor A must stay, so connect A’s parents B and C before removing arrowheads. Remove R. The new B–C link remains, so the nodes are no longer separated. This calculation checks the supplied arrows. It cannot establish that the arrows match the business process.'),
      (table(['Graph','Query','Condition','Separated?'],[['Chain','X, Y','M','Yes'],['Fork','Y, Z','X','Yes'],['Collider descendant','B, C','None','Yes'],['Collider descendant','B, C','R','No'],['Fork plus collider','A, D','E','No'],['Fork plus collider','A, D','E and C','Yes']], 'The same graph implications used in the main exercises'),
       'NetworkX provides is_d_separator for a valid DAG and disjoint node sets. Use the exact arrows shown in the lesson: reversing the collider arrows produces a fork and reverses the intended conclusion. All queried nodes must exist. The supplied pure-Python check avoids requiring a graph package for the downloadable lab.'),
      (formula('Chain: M=1.5D+u; Y=20−2M+e\nFork: D=1[0.8X+u>0]; Y=12+2X−3D+e\nCollider: Y=12−3D+e; C=0.8D+0.8Y+v'),
       'Each simulation uses 3,000 scenarios with independent standard-normal disturbances and the shared seed 20261109+808. In the chain and collider D has probability 0.5. In the fork X is standard normal. In the chain, moving D from 0 to 1 increases M by 1.5 and therefore changes Y by −2 × 1.5 = −3. In the other equations the coefficient of D in Y is already −3. Regress Y on an intercept and D, then add M, X or C. Negate the D slope to report each reduction.'),
      (formula('T=0.5X+u; Var(X)=Var(u)=1\nSlope(X on T)=Cov(X,T)/Var(T)=0.5/1.25=0.4\nY=T−5X+e ⇒ short slope=1−5(0.4)=−1'),
       'Independent disturbances make X a common cause and make the adjusted treatment slope equal its structural value +1. The identity is the same algebra taught in Lesson 5, now interpreted using assignment assumptions. Intercepts do not affect these slopes. Finite-sample fitted slopes fluctuate around the population calculation.'),
      (formula('C=5T+Y+v=7T+e+v\nCoefficient on C given T=Var(e)/[Var(e)+Var(v)]=0.5\nCoefficient on T given C=2−7(0.5)=−1.5'),
       'Remove the linear contribution of T from both variables. The residuals are e for Y and e+v for C. Their covariance is Var(e) because e and v are independent. Divide by Var(e+v) to obtain 0.04/(0.04+0.04) = 0.5. Now use the Lesson 5 slope identity. The short slope 2 equals the adjusted slope plus 0.5 × 7, so the adjusted slope is −1.5. This bias appears when we include the collider.'),
      (formula('Large-sample Var(β̂_D) ≈ σ² / [n Var(D residualized on X)]\nOutcome-only example: variance ratio = 1/5\nTreatment-only example: variance ratio = 5'),
       'For the outcome-only example, adding X lowers residual outcome variance from 5 to 1 while D’s variance is unchanged. For the treatment-only example, adding X leaves the outcome error variance unchanged while residual treatment variance falls from 5 to 1. These are asymptotic model-based comparisons; finite samples also use degrees of freedom and actual realized designs. More general heteroskedastic settings need the appropriate covariance calculation.'),
      (formula('E[Y(j)|X=x]=E[Y(j)|D=j,X=x]=E[Y|D=j,X=x]\nτ(x)=m₁(x)−m₀(x); ATE=Σₓ τ(x)P(X=x)'),
       'The first equality uses conditional exchangeability and the second consistency. Positivity is required at the relevant profiles. Averaging over X uses the law of total expectation. ATE, ATT and ATU differ through their target distributions of X. Identification does not require a linear response surface; the sample implementation must still estimate the conditional means adequately.'),
      (formula('w_ATE,x=n_x/n; w_ATT,x=n_1x/n_1; w_ATU,x=n_0x/n_0\nReduction_target=Σₓ w_target,x(ȳ₀x−ȳ₁x)'),
       'For all 50 stores, the long and short groups contribute approximately 1.19196 and 1.32018 percentage points. Adding these rounded numbers gives 2.51214. Adding before rounding gives 2.51215 to five decimal places. The lab keeps full precision. As a check, weight the adopter and nonadopter estimates by 26/50 and 24/50. They must recover the same value before rounding. If matching later excludes stores, recalculate the weights for the retained population.')
    ]
    refs='<p>Further reading: <a href="https://networkx.org/documentation/stable/reference/algorithms/d_separation.html">Graph separation and software checks</a>; <a href="https://ftp.cs.ucla.edu/pub/stat_ser/r416-reprint.pdf">Pearl: The Mathematics of Causal Inference</a>; <a href="lesson-5.html">Regression and omitted-variable algebra</a>; <a href="lesson-9.html">Matching and fuller adjustment</a>.</p>'
    c['appendix_extra']='<section id="graph-worked"><h2>Reproduce the graphical and numerical reasoning</h2>'+''.join(block(t,v,n) for t,(v,n) in zip(DETAIL_TITLES,details))+refs+'</section>'
    return c

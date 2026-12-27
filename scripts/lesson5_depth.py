"""Regression inference and adjusted comparisons, from one executable analysis."""
from functools import lru_cache
import numpy as np
from lesson2_depth import figure, text

CALCULATIONS = '''# Fit the same baseline stores; HC1 is the course robust covariance.
from scipy.stats import norm, t, f as f_dist, chi2
stores = world()['stores']
x = stores.lead_days.to_numpy(); y = stores.baseline_rate.to_numpy()
u = stores.urban.to_numpy(); demand = stores.baseline_demand.to_numpy()-100
promo = stores.promotion_share.to_numpy(); n = len(y)
X = np.column_stack([np.ones(n),x,u,demand,promo,x*u])
b, V, residual = fit_ols(X,y); fitted = X@b
p = X.shape[1]; B = np.linalg.inv(X.T@X)
sigma2_full = residual@residual/(n-p)
classical_se = np.sqrt(np.diag(sigma2_full*B))
robust_se = np.sqrt(np.diag(V)); z_score = b/robust_se
p_value = 2*norm.sf(np.abs(z_score))
ci95 = np.column_stack([b-1.96*robust_se,b+1.96*robust_se])
ci99 = np.column_stack([b-norm.ppf(.995)*robust_se,b+norm.ppf(.995)*robust_se])
# Simple-model pointwise bands use a classical future-variance model.
S = np.column_stack([np.ones(n),x]); bs, Vs, es = fit_ols(S,y)
s2 = es@es/(n-2); bread = np.linalg.inv(S.T@S)
grid = np.linspace(2,5,101); G = np.column_stack([np.ones(len(grid)),grid])
mean = G@bs; mean_se = np.sqrt(s2*np.einsum('ij,jk,ik->i',G,bread,G))
prediction_se = np.sqrt(s2+mean_se**2); critical = t.ppf(.975,n-2)
mean_band = np.column_stack([mean-critical*mean_se,mean+critical*mean_se])
prediction_band = np.column_stack([mean-critical*prediction_se,mean+critical*prediction_se])
row4 = np.array([1,4]); mean4 = row4@bs
mean_se4 = np.sqrt(s2*(row4@bread@row4)); prediction_se4 = np.sqrt(s2+mean_se4**2)
# Recover the omitted-variable identity without changing the sample.
L = np.column_stack([np.ones(n),x,u]); bl, Vl, el = fit_ols(L,y)
sorting, _, _ = fit_ols(S,u); ovb_product = bl[2]*sorting[1]
assert np.isclose(bs[1],bl[1]+ovb_product)
# Centering delivery changes the reference, not fitted values.
C = np.column_stack([np.ones(n),x-3,u,demand,promo,(x-3)*u])
bc, Vc, ec = fit_ols(C,y)
assert np.allclose(C@bc,fitted)
contrasts = []
for lead in [2,3,4,5]:
    c = np.array([0,0,1,0,0,lead]); value = c@b; se = np.sqrt(c@V@c)
    contrasts.append([lead,value,se,value-1.96*se,value+1.96*se])
urban_slope_row = np.array([0,1,0,0,0,1])
urban_slope_se = np.sqrt(urban_slope_row@V@urban_slope_row)
# A two-restriction test asks whether the group lines coincide.
R = np.eye(p)[[2,5]]; restrictions = R@b; RV = R@V@R.T
wald = restrictions@np.linalg.solve(RV,restrictions); wald_p = chi2.sf(wald,2)
A = np.column_stack([np.ones(n),x,demand,promo]); ba, Va, ea = fit_ols(A,y)
F = ((ea@ea-residual@residual)/2)/(residual@residual/(n-p))
F_p = f_dist.sf(F,2,n-p)
# Add centered curvature on the same rows and inspect nested training fit.
Q = np.column_stack([X,(demand/10)**2]); bq,Vq,eq = fit_ols(Q,y)
P = X[:,:5]; bp,Vp,ep = fit_ols(P,y)
sst = np.sum((y-y.mean())**2); fit_rows = []
for label,design,error in [('Lead only',S,es),('Add urban',L,el),('Add demand / promo',P,ep),('Group slopes',X,residual),('Add demand squared',Q,eq)]:
    count = design.shape[1]; sse = error@error
    fit_rows.append([label,count,1-sse/sst,1-(sse/(n-count))/(sst/(n-1)),np.sqrt(sse/n)])
# Regress each predictor on the others to measure variance inflation.
def vif_values(design):
    values = []
    for j in range(1,design.shape[1]):
        other = np.delete(design,j,axis=1); target = design[:,j]
        error = target-other@np.linalg.lstsq(other,target,rcond=None)[0]
        values.append(np.sum((target-target.mean())**2)/(error@error))
    return np.array(values)
raw_vif = vif_values(X); centered_vif = vif_values(C)
# Predictions keep the full profile visible.
profiles = []
for group in [0,1]:
    for lead in [2,3,4,5]:
        row = np.array([1,lead,group,0,.25,lead*group])
        profiles.append([group,lead,row@b])
assert np.all(prediction_band[:,1]-prediction_band[:,0] > mean_band[:,1]-mean_band[:,0])
assert np.allclose(b[[1,5]],[1.53089239224744,.22833509751825537])
assert np.isclose(bc[2],contrasts[1][1])
assert np.allclose(X.T@residual,0,atol=1e-8)
'''

DETAIL_TITLES = [
 'A covariance matrix connects every coefficient to its uncertainty',
 'Classical slope precision depends on residual spread and predictor spread',
 'HC1 and HC3 change uncertainty while preserving the OLS fit',
 'A future individual adds residual variance to mean-estimation variance',
 'Profile uncertainty includes covariance between coefficients',
 'A joint restriction uses the covariance of the whole restricted vector',
 'The classical F test compares nested residual sums of squares',
 'Centering preserves fitted values while changing the reference comparison',
 'Shared control slopes distinguish this model from unrestricted group fits',
]

@lru_cache(maxsize=1)
def evidence():
    import retail_case
    ns=dict(retail_case.__dict__)
    exec(compile(CALCULATIONS,'lesson5-shared-calculations','exec'),ns)
    return ns

def graph(title,x,y,xlabel,ylabel,lines=(),bands=(),diagonal=False,labels=(),show_points=True,desc=''):
    allx=np.asarray(x); vals=list(y)
    for xx,yy,col,dash in lines:vals.extend(yy)
    for xx,lo,hi,col in bands:vals.extend(lo);vals.extend(hi)
    xmin,xmax=float(min(allx)),float(max(allx));ymin,ymax=float(min(vals)),float(max(vals))
    if diagonal:xmin=ymin=min(xmin,ymin);xmax=ymax=max(xmax,ymax)
    dx=xmax-xmin or 1;dy=ymax-ymin or 1;xmin-=dx*.05;xmax+=dx*.05;ymin-=dy*.08;ymax+=dy*.08
    sx=lambda v:65+590*(v-xmin)/(xmax-xmin);sy=lambda v:255-200*(v-ymin)/(ymax-ymin)
    pts=lambda xx,yy:' '.join(f'{sx(a):.2f},{sy(b):.2f}' for a,b in zip(xx,yy))
    body=text(65,23,ylabel,14)
    for tick in np.linspace(ymin,ymax,5):
        yy=sy(tick);body+=f'<line x1="65" x2="655" y1="{yy:.2f}" y2="{yy:.2f}" stroke="#dce4da"/>'+text(57,yy+4,f'{tick:.1f}',12,'end')
    for tick in np.linspace(min(allx),max(allx),5):body+=text(sx(tick),279,f'{tick:.1f}',12,'middle')
    for xx,lo,hi,col in bands:
        body+=f'<polygon points="{pts(xx,lo)} {pts(list(xx)[::-1],list(hi)[::-1])}" fill="{col}" opacity=".45"/>'
    for xx,yy in (zip(x,y) if show_points else []):body+=f'<circle cx="{sx(xx):.2f}" cy="{sy(yy):.2f}" r="2.7" fill="#526f68" opacity=".5"/>'
    if diagonal:lines=list(lines)+[(np.array([xmin,xmax]),np.array([xmin,xmax]),'#9b421e',True)]
    for xx,yy,col,dash in lines:body+=f'<polyline points="{pts(xx,yy)}" fill="none" stroke="{col}" stroke-width="3"'+(' stroke-dasharray="6 4"' if dash else '')+'/>'
    for xx,yy,label in labels:body+=f'<circle cx="{sx(xx):.2f}" cy="{sy(yy):.2f}" r="5" fill="#9b421e"/>'+text(sx(xx)+7,sy(yy)-8,label,13)
    body+=text(360,317,xlabel,15,'middle')
    return figure(title,body,desc)

def lines_picture():
    body=''
    for j,interaction in enumerate([False,True]):
        left=50+j*350
        body+=text(left,25,'Parallel slopes' if not interaction else 'Different slopes',17)
        body+=f'<path d="M{left},255 H{left+270} M{left},255 V55" fill="none" stroke="#72847a"/>'
        for k,col in enumerate(['#276451','#3259a2']):
            ya=230-45*k;yb=160-45*k-(55 if interaction and k else 0)
            body+=f'<line x1="{left+15}" y1="{ya}" x2="{left+250}" y2="{yb}" stroke="{col}" stroke-width="4"/>'
        body+=text(left+130,285,'Predictor X',14,'middle')
    body+=text(360,320,'Schematic: green D=0; blue D=1',14,'middle')
    return figure('An interaction changes how the group difference varies with X',body,'Schematic equations: parallel lines use a+bX+cD; unrestricted group lines add dXD. Both include the group main effect.')

def restore(c):
    from retail_ui import section,table,formula,p,step_link
    from curriculum_content import teach,bullets
    from slide_titles import Tree,visual_frames
    d=evidence();b=d['b'];V=d['V'];se=d['robust_se'];s=d['stores']
    c['sections']=[]
    c['headlines']={k:v for k,v in c['headlines'].items() if k in {'main','decision-brief','memo','big-picture'}}
    c['authored_sections']=True
    c['presentation_points']={
      'memo':['Nonurban slope • 1.53 percentage points per day','Urban slope • 1.76 percentage points per day','95% interval for urban minus nonurban slope • −0.09 to +0.54 points per day'],
      'question':['The joint test rejects identical lines','The interval for the difference in slopes includes zero','Can you sketch two lines consistent with both findings?'],
      'answer':['Draw two parallel lines one percentage point apart','The gap stays constant as delivery time rises','Equal slopes remain plausible even if the lines differ in height'],
      'truth':['The mechanism includes an interaction','A known nonzero effect need not be significant in every sample']}
    c['headlines']['memo']=['Report the comparison and its uncertainty together','A joint rejection can reflect level differences rather than slope differences']
    def block(title,visual,*notes):return teach(title,visual,list(notes))
    def put(key,title,body,phase='Worked application'):
        c['sections'].append(dict(**section(key,title,body),phase=phase))
        c['headlines'][key]=[t for t,_ in visual_frames(Tree(body).root,title)]
    put('theory-inference','Quantify uncertainty in a regression relationship',
      block('A coefficient and its standard error answer different questions',bullets('Slope • how much does the fitted rate rise per extra day?','Standard error • how much might that slope vary across samples?','Interval • which slopes are compatible with the data and model?','Test • is a specified slope consistent with the evidence?'),
        'The opening example assumed a city slope 0.3 percentage points per day steeper than the nonurban slope. In the simulated chain, a difference could arise from sampling variation. If we repeated the study with comparable stores, how much might the estimated difference move? Its standard error measures that variation in percentage points per day. We will use it to judge whether the data can distinguish the difference from zero.')+
      block('A test measures the distance from a benchmark in standard-error units',formula('Statistic = (b − β₀) / SE(b); interval = b ± critical value × SE(b)'),
        'For a two-sided test, the null specifies β=β₀ and the alternative allows values on either side. Under the null, compare the statistic with its reference distribution; the p-value is its two-tail probability at least this far from zero. It is not the probability that the null is true. A matching two-sided 5% test rejects exactly when the corresponding 95% interval excludes β₀. A 99% interval is wider and corresponds to a 1% test. Classical normal-error OLS uses Student t with n−p degrees of freedom; the robust examples here use a large-sample normal reference.')+
      block('More information narrows uncertainty when the model is held fixed',bullets('Audit A covers stores with waits of three or four days','Audit B covers stores with waits of two or five days','Both split the same number of stores evenly between their two waits','With the same residual spread, which slope is more precise?'),
        'Both audits centre on 3.5 days. In A every wait is 0.5 day from the mean. In B every wait is 1.5 days away. Tripling those distances multiplies their squared sum by nine. In simple classical OLS, SE(b) = s/√Σ(X−X̄)² with s² = SSE/(n−2). At the same s, audit B has one third of the slope standard error. The comparison assumes a common straight line and independent errors of constant variance. More independent observations also help. With multiple predictors, what matters is the spread in delivery time left after accounting for the others.')+
      block('Robust standard errors change uncertainty without changing the fitted line',table(['Choice','Variance model','Same OLS coefficients?'],[['Classical','Constant residual variance','Yes'],['HC1 robust','Variance may differ across independent stores','Yes']], 'Choose the covariance estimate, then use it consistently'),
        'Suppose five-day stores vary more around their fitted line than two-day stores. Unequal error variance is called heteroskedasticity. HC1 uses the squared residuals and a degrees-of-freedom correction to estimate how the coefficients vary together across samples. HC3 gives extra weight to residuals from unusual input profiles with high leverage. We use HC1 throughout the robust comparisons. Neither correction fixes a missing curve or supplies the variance for a new store.'),phase='General theory')
    put('theory-prediction','Distinguish a mean response from one new outcome',
      block('A mean interval and an individual interval target different quantities',table(['Target','Uncertainty included'],[['E[Y | X=x]','Estimation of the mean relationship'],['A new Y at X=x','Mean estimation plus individual variation']], 'Use the same profile and outcome period for both'),
        'Imagine opening a new four-day store. The planning team asks for the average rate across stores with this profile. The manager wants a range for this particular store. Even with a precisely estimated average, the new store can differ from it. Its prediction interval includes that extra variation and is wider at the same confidence level under the same variance model. Both questions concern an eight-week average for a store. A single check or a single week would require another model.')+
      block('Classical mean uncertainty widens away from the predictor mean',formula('SE(mean at x) = s √[1/n + (x−X̄)²/Sxx]'),
        'Sxx=Σ(X−X̄)². Under constant residual variance, the mean standard error is smallest at X̄, where the second term vanishes. For a new individual, add 1 inside the square root. More data can make mean uncertainty small, while individual variation remains. These are pointwise intervals at each x, not a simultaneous confidence statement about the entire curve.')+
      block('A model’s scope follows the stores, period, and measurement it represents',bullets('We fitted eight-week averages for 150 stores','A manager asks for next Monday’s stockout risk','Which inputs would be known on Sunday?','What outcome would let us check a Monday forecast?'),
        'Usual delivery time and location may be known on Sunday. Actual Monday demand is still unknown. To check a daily forecast, record Monday’s stockout product-days and the number monitored, then repeat across comparable Mondays. An eight-week average can hide day-to-day swings. External validity asks how well evidence carries to a new setting. Check the time period, store format and supply network before transferring a result.'),phase='General theory')
    put('theory-foundations','Define adjusted comparisons and joint questions',
      block('Multiple regression holds the other included predictors fixed',formula('Y = β₀ + β₁X₁ + … + βₖXₖ + u'),
        'Picture two stores with the same location type, demand and promotion share. One waits three days for delivery, the other four. Which terms in the equation change? Both delivery time and its product with the urban flag can change. Write down every input for each store as a row, called a design row. Ordinary least squares (OLS) chooses coefficients to minimise the sum of squared gaps between observed and fitted rates across all rows.')+
      block('Overlapping predictors make separate coefficient estimates less precise',table(['R² from predicting one input with the others','Variance inflation','SE multiplier'],[['0.00','1','1'],['0.75','4','2'],['0.96','25','5']], 'Classical relationship: VIF=1/(1−R²); SE multiplier=√VIF'),
        'Imagine every city store waits two days and every other store waits five. We cannot tell how the rate varies with waiting time within either location type. With this exact overlap, the delivery slope has no unique estimate. With some variation left inside each type, the slope can be estimated, often with more uncertainty.',
        'We call the overlap among predictors multicollinearity. In the middle example, the variance inflation factor (VIF) is 1 ÷ 0.25 = 4. The standard error grows by √4 = 2. These classical multipliers assume the same total variation in delivery time and independent errors with the same variance. Partial overlap by itself causes no bias in ordinary least squares and can coexist with useful forecasts.')+
      block('A joint test asks whether several restrictions hold together',bullets('Sketch two parallel lines one percentage point apart','Do they rise by the same amount per day?','Do they predict the same rate at every delivery time?','Which question needs two restrictions?'),
        'Imagine two parallel lines separated by one percentage point. They pass the equal-slope condition d=0 but fail the requirement that the lines coincide, c=d=0. To test coincidence, assess both restrictions together. Two separate tests ignore how the estimates move together. The classical F test compares residual sums of squares under constant variance. The robust Wald test uses the HC1 covariance matrix. The appendix works through both.')+
      block('Omitted-variable changes combine an outcome association with sorting',formula('b short = b long + γ × δ'),
        'Suppose Z is the urban flag and X is delivery time. For each extra day, how much does the fitted urban share change? Call that slope δ. How far apart are urban and nonurban fitted rates at the same delivery time in the additive model? Call that gap γ. Multiplying gives γδ in percentage points per day. On the same rows, the slope from Y on X alone equals the slope from Y on X and Z plus γδ. This identity describes adjustment. A causal claim still needs a suitable design.'),phase='General theory')
    put('theory-specification','Encode the comparisons the model should allow',
      block('K categories use K−1 indicators when an intercept is present',table(['Delivery category','D3','D4','D5'],[['2 days: reference',0,0,0],['3 days',1,0,0],['4 days',0,1,0],['5 days',0,0,1]], 'Alternative categorical coding of the same delivery variable'),
        'With two days as the reference, record three flags for three, four and five days. A two-day store has three zeros and still contributes to the fit. A four-day store has [0,1,0], so the middle coefficient gives its fitted gap from two days at the same other inputs. Adding a two-day flag would make the four flags sum to the intercept column of ones. This coding allows unequal steps between days.')+
      block('Interactions let a group difference change with the predictor',lines_picture(),
        'Substitute D=0 into a+bX+cD+dXD. The line is a+bX. Set D=1 and collect terms to get (a+c)+(b+d)X. Subtract the first prediction from the second at the same X. The gap is c+dX, so one step in X changes that gap by d. Dropping c would force the lines to meet at X=0. Centering X moves the reference without changing predictions. With continuous Z in place of D, the X slope is b+dZ.')+
      block('Curvature and interactions answer different questions about changing slopes',table(['Term added','Slope in X','Question'],[['qX²','b+2qX','Does the slope change with X?'],['dXZ','b+dZ','Does the slope change with Z?']], 'Interpret the complete expression at specified values'),
        'Lesson 4 introduced curved relationships. Multiple regression combines them with measured controls. With centered demand d=D−100 and term q(d/10)², the demand slope is b_d+2qd/100 in rate points per demand-index unit. For a continuous interaction with coefficients b=.5 and d=.2, the X slope is .5 at Z=0 and .9 at Z=2; these are illustrative coefficients, not retail estimates.'),phase='General theory')
    put('read-data','Keep the same outcome and analysis rows',block('The comparison uses the same 150 baseline store profiles',table(['Input','Meaning'],[['Outcome','Stockout rate over weeks 1–8 (%)'],['Lead / urban','Usual delivery days / 0–1 location'],['Demand−100','Observed baseline demand above reference'],['Promotion share','Fraction of baseline weeks promoted'],['Lead×urban','Allows the delivery slope to differ']], 'All models below use the same store-level rows'),
      'Use one row per store for the same 150 stores and the same eight-week baseline as in Lesson 4. A promotion share of 0.25 means two of those eight weeks had promotions. Each delivery time from two to five days occurs in both groups. For example, 19 urban and 21 nonurban stores have four-day delivery. Their exact demand and promotion profiles can differ, so the model supplies the comparison at common settings.'))
    put('regression-uncertainty','Read uncertainty before comparing the richer model',
      block('The lead coefficient is precise; the slope difference is less precise',table(['Term','Estimate','HC1 SE','95% interval'],[[name,f'{b[i]:.3f}',f'{se[i]:.3f}',f'{d["ci95"][i,0]:.3f} to {d["ci95"][i,1]:.3f}'] for i,name in enumerate(['Intercept','Lead','Urban','Demand−100','Promotion share','Lead×urban'])], 'Six-column model; normal-reference 95% intervals'),
        'The lead coefficient is the slope for nonurban stores. The interaction estimates how much the urban slope differs. The urban main effect refers to lead=0 here; we will move that reference into the observed range. HC1 leaves the fitted coefficients unchanged.')+
      block('The interaction estimate does not establish a slope difference at 5%',formula(f'z = {b[5]:.3f}/{se[5]:.3f} = {d["z_score"][5]:.3f}; two-sided p = {d["p_value"][5]:.3f}'),
        'If the population slopes were equal, the interaction would be zero. The estimate sits about 0.228/0.161 = 1.42 standard errors above zero. That falls inside the two-sided 5% cutoffs of ±1.96. The 95% interval allows the urban slope to be slightly smaller or as much as 0.544 percentage points per day larger. Would that upper end matter for planning? A failure to reject equality still leaves room for a meaningful difference.')+
      block('A higher confidence level produces a wider interval from the same estimate',table(['Term','95% interval','99% interval'],[[name,f'{d["ci95"][i,0]:.3f} to {d["ci95"][i,1]:.3f}',f'{d["ci99"][i,0]:.3f} to {d["ci99"][i,1]:.3f}'] for i,name in [(1,'Nonurban lead slope'),(5,'Slope difference')]], 'Same coefficient and HC1 SE; critical values 1.960 and 2.576'),
        'The estimate does not change when the confidence level changes. A larger critical value gives wider coverage and a stricter matching two-sided test. The nonurban slope excludes zero at both levels; the slope difference includes zero at both.'))
    put('interval-bands','Return to the simple line to see prediction uncertainty',
      block('A new store’s rate has a wider interval than the average relationship',graph('Mean and individual uncertainty around the Lesson 4 line',d['x'],d['y'],'Delivery time (days)','Stockout rate (%)',lines=[(d['grid'],d['mean'],'#276451',False)],bands=[(d['grid'],d['prediction_band'][:,0],d['prediction_band'][:,1],'#e6c487'),(d['grid'],d['mean_band'][:,0],d['mean_band'][:,1],'#6fa99b')],desc='Green: 95% pointwise mean interval. Gold: 95% pointwise individual prediction interval. Classical simple regression; each dot is one baseline store average.'),
        'We deliberately use the two-column simple model here to expose the textbook calculation. It is the same line as Lesson 4, not the six-column model in the preceding table. Constant residual variance and a normal-error reference supply the classical individual interval. The uncertainty target is a new comparable eight-week store average.')+
      block('The individual standard error adds residual variance before taking a square root',table(['Four-day delivery profile','Calculation'],[['Fitted mean',f'{d["mean4"]:.3f}%'],['Mean SE',f'{d["mean_se4"]:.3f} points'],['Residual variance',f'{d["s2"]:.3f} points²'],['Individual SE',f'√({d["s2"]:.3f}+{d["mean_se4"]:.3f}²) = {d["prediction_se4"]:.3f}'],['95% mean interval',f'{d["mean4"]-d["critical"]*d["mean_se4"]:.3f} to {d["mean4"]+d["critical"]*d["mean_se4"]:.3f}%'],['95% individual interval',f'{d["mean4"]-d["critical"]*d["prediction_se4"]:.3f} to {d["mean4"]+d["critical"]*d["prediction_se4"]:.3f}%']], 'Student t critical value with 148 degrees of freedom'),
        'At four days both intervals centre on 13.433%. For the mean, the margin is about 1.976 × 0.142 = 0.28 percentage points. For one independent store, first add variances in squared percentage points. Taking √(2.611 + 0.142²) gives an SE of about 1.622 points. The same multiplier now gives a margin of about 3.21 points. Even a precisely estimated average leaves substantial room for individual differences.'))
    put('controls','Explain the coefficient change with three regressions',
      block('The omitted-variable identity names both ingredients of the change',table(['Regression','Coefficient'],[['Rate on lead: short slope',f'{d["bs"][1]:.5f}'],['Rate on lead and urban: lead slope',f'{d["bl"][1]:.5f}'],['Rate on lead and urban: urban coefficient γ',f'{d["bl"][2]:.5f}'],['Urban on lead: sorting slope δ',f'{d["sorting"][1]:.5f}']], 'Identical 150-store sample in all three fits'),
        'In the additive model, urban stores have a fitted stockout rate about 1.923 percentage points higher at the same delivery time. Now read the last row carefully. The urban flag is coded 0 or 1, so a slope of −0.0344 means the fitted share of urban stores falls by 3.44 percentage points per extra day. More of the higher-rate group appears at the short end of the fitted trend. Ignoring location therefore flattens the delivery slope.')+
      block('The signs and arithmetic explain why the short slope is smaller',formula(f'{d["bs"][1]:.5f} ≈ {d["bl"][1]:.5f} + ({d["bl"][2]:.5f} × {d["sorting"][1]:.5f})'),
        f'Use −0.0344 as a fraction in the multiplication. The product is {d["ovb_product"]:.5f} percentage points per day. Adding it to the common slope of 1.68487 gives about 1.61872, the Lesson 4 result. Why start at 1.68487 instead of 1.531? The first slope adjusts only for location. The second describes nonurban stores in the six-column model, which also adjusts for demand and promotions and allows different slopes.'))
    put('calculate','Construct complete adjusted profiles',
      block('The richer equation includes every input used by the profile',formula('Rate = b₀ + b₁lead + b₂urban + b₃(demand−100) + b₄promotion + b₅lead×urban'),
        'Take a four-day store at demand 100 with promotions in two of eight weeks. In the order shown above, the nonurban row is [1,4,0,0,0.25,0]. The initial 1 includes the intercept. Demand contributes zero because 100−100=0. The urban row is [1,4,1,0,0.25,4]. Multiply each entry by its coefficient and sum. Remember to update the last entry when the location changes.')+
      block('The fitted group lines compare the same demand and promotion scenario',graph('Adjusted group profiles',np.array([2,5]),np.array([9,16]),'Delivery time (days)','Fitted rate (%)',lines=[(d['grid'],b[0]+b[1]*d['grid']+b[4]*.25,'#276451',False),(d['grid'],b[0]+b[1]*d['grid']+b[2]+b[4]*.25+b[5]*d['grid'],'#3259a2',True)],show_points=False,desc='Green solid: nonurban. Blue dashed: urban. Demand=100, promotion share=.25. Lines are model predictions, not raw store observations.'),
        f'The nonurban slope is {b[1]:.3f} points/day and the urban slope is {b[1]+b[5]:.3f}. These are estimated lines. Their apparent separation concerns level differences as well as slope differences; the slope test alone does not test whether the lines coincide.')+
      block('Two complete four-day profiles differ by the main and interaction terms together',table(['Profile: demand 100, promotion .25','Fitted rate'],[['Nonurban, four days',f'{b[0]+4*b[1]+.25*b[4]:.3f}%'],['Urban, four days',f'{b[0]+4*b[1]+b[2]+.25*b[4]+4*b[5]:.3f}%'],['Urban minus nonurban',f'{b[2]+4*b[5]:.3f} points']], 'Difference = urban coefficient + 4 × interaction coefficient'),
        'Subtract the two rows to get [0,0,1,0,0,4]. Only the urban term and four times the interaction remain. Check the result directly from the fitted rates. The difference 14.106% − 12.196% is 1.910 percentage points at four days. The 0.228 percentage points per day from the interaction tell us how much that gap grows for each extra day.'))
    put('interpret','Put uncertainty around the comparison that matters',
      block('Centering delivery at three days gives the group coefficient a useful reference',table(['Coefficient meaning','Lead uncentered','Lead−3 centered'],[['Urban difference at reference',f'{b[2]:.3f} at zero days',f'{d["bc"][2]:.3f} at three days'],['Lead×urban coefficient',f'{b[5]:.3f}',f'{d["bc"][5]:.3f}'],['Predictions','Original profiles','Identical profiles']], 'Reference changes; fitted values and slope difference do not'),
        'With uncentered delivery time, the urban coefficient compares stores at zero days, outside our data. Write L = (L−3) + 3 in the gap c + dL. This gives (c + 3d) + d(L−3). The new urban coefficient is the three-day gap, about 1.682 percentage points. The new intercept describes a nonurban three-day store at demand 100 with no promotions. Coefficients and their covariance change together, preserving every fitted rate.')+
      block('Meaningful group differences can be precise even when a reference coefficient is not',table(['Lead days','Urban difference','HC1 SE','95% interval'],[[int(v[0]),f'{v[1]:.3f}',f'{v[2]:.3f}',f'{v[3]:.3f} to {v[4]:.3f}'] for v in d['contrasts']], 'Contrasts hold demand and promotion fixed; units are percentage points'),
        'The row difference c = [0,0,1,0,0,L] selects the urban gap at delivery time L. Its estimate is cᵀb and its variance is cᵀVc. At four days, add and subtract 1.96 × 0.181 from 1.910 to get about 1.555 to 2.265 percentage points. The gap can be precisely estimated even when its change per day is uncertain.')+
      block('The joint test finds a group difference without establishing different slopes',formula(f'Robust joint Wald χ²(2) = {d["wald"]:.2f}; p < 0.001'),
        f'Test urban=0 and lead×urban=0 together, holding demand and promotion terms in the model. The computed p-value is {d["wald_p"]:.3g}. The joint null of coincident lines is rejected, while the slope-only p-value is {d["p_value"][5]:.3f}. The results answer different questions: the joint rejection can be driven by level differences.'))
    put('model-comparison','Add complexity for a defined comparison',
      block('Adjusted R-squared accounts for parameters consumed by the fit',formula('Adjusted R² = 1 − [SSE/(n−p)] / [SST/(n−1)]'),
        'Why can training R² only rise or stay flat? Setting each new coefficient to zero reproduces the old fit on the same rows. OLS can always do at least that well. Adjusted R² compares residual variation per remaining degree of freedom, using n−p where p counts every coefficient including the intercept. A small improvement can fail to offset that cost. Neither measure tells us how well the model will forecast a later week.')+
      block('The same-sample comparison separates fit gains from extra parameters',table(['Model','p','R²','Adjusted R²','RMSE'],[[a,k,f'{r:.3f}',f'{ar:.3f}',f'{rm:.3f}'] for a,k,r,ar,rm in d['fit_rows']], '150 rows throughout; RMSE in rate points'),
        'Start with delivery time, location, demand and promotions. Allowing the delivery slopes to differ lowers training RMSE from 1.010 to 1.002 percentage points. Adding the squared demand term brings it to 0.991. Those gains describe the same 150 stores we used to choose the coefficients. Lesson 6 asks whether such gains persist on later data.')+
      block('A quadratic extends the controlled model with a changing demand slope',formula(f'Added term: {d["bq"][-1]:.4f} × [(demand−100)/10]²'),
        f'Write the added term as q × (demand−100)²/100. Squaring the scale factor 10 explains the divisor 100. The slope in percentage points per demand-index unit is {d["bq"][3]:.4f} + 2 × ({d["bq"][-1]:.4f}) × (demand−100)/100. At demand 100 the second term vanishes. At 110 the slope is {d["bq"][3]+d["bq"][-1]/5:.4f}. This is the local slope with delivery time, location and promotion share fixed.'))
    top=int(np.argmax(d['residual']));bottom=int(np.argmin(d['residual']))
    put('residual-review','Use model errors to choose the next practical inquiry',
      block('Above the diagonal means more stockouts than the model fits',graph('Observed versus fitted baseline rates',d['fitted'],d['y'],'Fitted rate (%)','Observed rate (%)',diagonal=True,labels=[(d['fitted'][top],d['y'][top],s.iloc[top].store_id),(d['fitted'][bottom],d['y'][bottom],s.iloc[bottom].store_id)],desc='Fitted values are horizontal; observed values are vertical. Positive residuals lie above the diagonal.'),
        'Find S023 at a fitted rate of about 15.18% on the horizontal axis and an observed rate of 18.30% on the vertical axis. The point lies above the equality line. Its vertical gap is 18.30% − 15.18% = +3.12 percentage points. A point below the line would mean the model overpredicted that store’s rate.')+
      block('Residuals identify stores whose observed outcomes need another explanation',table(['Store','Observed','Fitted','Residual'],[[s.iloc[i].store_id,f'{d["y"][i]:.2f}',f'{d["fitted"][i]:.2f}',f'{d["residual"][i]:.2f}'] for i in np.argsort(d['residual'])[-5:][::-1]], 'Largest positive residuals from the six-column model'),
        'For these stores, inspect delivery disruptions, unrecorded practices, and measurement. The residual shortlist asks where to learn more; it does not establish who caused the difference. Keep the outcome period and compared profile visible during that conversation.')+
      block('A residual plot asks whether unexplained spread changes with the fitted rate',graph('Residuals versus fitted values',d['fitted'],d['residual'],'Fitted rate (%)','Observed − fitted (points)',lines=[(np.array([min(d['fitted']),max(d['fitted'])]),np.zeros(2),'#9b421e',True)],desc='The zero line separates underprediction from overprediction. Each dot is one store.'),
        'Look for systematic curvature, changing spread, or individual records that deserve investigation. Robust SEs address coefficient uncertainty under unequal variance, but they do not remove a missing mean pattern. Review the model and records together before expanding the operating use.'))
    put('act','Decide where this comparison can be used next',block('Use the baseline comparison to design a testable operating review',bullets('The original stores wait two to five days','A new region waits seven days and uses a different promotion system','Which assumptions would you check before using the fitted line there?'),
      'Seven days lies outside the fitted range. The trend could flatten after day five, and the new system might count promotions differently. Agree on a common definition, record complete profiles and compare predicted rates with observed eight-week rates in the new region. At existing stores, check large positive residuals against staffing and delivery records. Lesson 6 asks how well we can predict next week using only information available before it starts.'))
    c['memo']='Keep location in the comparison. The joint test asks whether the lines differ in height, slope or both. It finds evidence of a difference, but the slope test alone falls short at the 5% level. Compare stores at wait times observed in both groups and test the forecasts on later weeks before using them to allocate visits.'
    c['question']='How can the group-lines joint test reject while the slope-difference test does not?'
    c['answer']='The fitted difference is 1.76 − 1.53 = 0.23 percentage points per extra day. The interval includes zero, so equal slopes remain plausible. Picture two parallel lines one point apart. Knowing the location would still improve the forecast even though another day adds the same amount in both places.'
    c['truth']='In the simulation the urban slope exceeds the nonurban slope by 1.70 − 1.40 = 0.30 percentage points per day. The fitted difference is 0.23, with a robust 95% interval from −0.09 to 0.54 points per day. Both zero and 0.30 fit inside. With these data we could miss a real difference even when the model includes the right interaction.'
    c['technical'][1]='Start with the six-column fit. The vector b holds the coefficients and V records their estimated variances and covariances using HC1, which allows error variability to differ across independent stores. Subtracting the two four-day rows leaves [0, 0, 1, 0, 0, 4]. Multiply this row by b to get the fitted gap. To find its standard error, multiply the row by V and then by the transposed row before taking the square root. This keeps the covariance between the two coefficients in the calculation.'
    c['technical'][3]='1. The fitted urban minus nonurban gap at equal demand and promotion share is 1.682 percentage points at three delivery days and 1.910 at four. With raw days, the urban coefficient describes a zero-day wait outside the data. How could you make it report the four-day gap while preserving every prediction? Starting from that four-day gap, predict the fitted gap at five days.\n2. Find the change in the gap per extra day. Its robust standard error is 0.161 percentage points per day. Use estimate ± 1.96 standard errors for a 95% interval.\n3. The slope test gives p = 0.156. The joint test that both the urban and interaction coefficients are zero gives p below 0.001. At 5%, should a manager ignore location? Should they assume the gap grows with delivery time?'
    c['extension_code']="""def check_reference_days():
    stores = world()['stores']
    x = stores.lead_days.to_numpy()
    u = stores.urban.to_numpy()
    y = stores.baseline_rate.to_numpy()
    print("Reference day | urban gap (points) | change per day | largest prediction change")
    for ref in [0, 3, 4, 5]:
        z = x - ref
        design = np.column_stack([np.ones(len(stores)), z, u,
            stores.baseline_demand-100, stores.promotion_share, z*u])
        coef, cov, _ = fit_ols(design, y)
        predictions = design @ coef
        if ref == 0:
            original = predictions
        if ref == 4:
            four_day_fit = coef, cov
        change = np.max(np.abs(predictions - original))
        print(ref, round(coef[2], 4), round(coef[5], 4), change)
        assert change < 1e-6
    return four_day_fit

four_coef, four_cov = check_reference_days()
from scipy.stats import norm, chi2
delta = four_coef[5]
delta_se = np.sqrt(four_cov[5, 5])
print("95% interval (points per day)", delta - 1.96*delta_se, delta + 1.96*delta_se)
print("Slope p", 2 * norm.sf(abs(delta / delta_se)))
idx = [2, 5]  # urban gap at four days and change per day
pair = four_coef[idx]
block_cov = four_cov[np.ix_(idx, idx)]
joint_stat = pair @ np.linalg.solve(block_cov, pair)
print("Joint p", chi2.sf(joint_stat, 2))"""
    c['extension_check']=('1. Make the interaction vanish at four days. 2. Subtract the earlier gap from the later one. 3. Picture two parallel lines at different heights. Which null hypothesis holds? Run the cell and compare the four rows. Which coefficient changes when you move the reference day? A prediction change such as 2e−14 means 2 × 10⁻¹⁴ points, a rounding difference.',
        '1. Replace delivery days with days − 4 in both the main term and the interaction. At four days the interaction is zero. The urban coefficient now gives the 1.910-point gap. Writing days as (days − 4) + 4 simply moves four days of each slope into its intercept. At five days, add one more day of gap growth, 1.910 + (1.910 − 1.682) ≈ 2.138 points using the rounded gaps. The full fit gives 2.1386 points. Adding the whole urban slope would move the urban line alone even though both predictions change. All 150 fitted rates agree across reference choices to within 0.000001 percentage points.',
        '2. The gap grows by 1.910 − 1.682 = 0.228 percentage points per day in the fitted model. The two gaps share the same data. Subtracting cancels the common urban term and leaves the interaction coefficient, so its standard error is the square root of the sixth diagonal entry of the robust covariance matrix. Python counts from zero, so use four_cov[5, 5]. The interval is 0.228 ± 1.96 × 0.161, about −0.09 to +0.54 points per day.',
        '3. Keep location in the benchmark. The joint test rejects coincident lines because p < 0.001. The slope test alone gives 0.156 > 0.05 and the interval includes zero. Parallel lines at different heights are plausible. The evidence leaves room for the gap to shrink or grow, so avoid promising a wider gap at longer waits.')
    detail=[
      (formula('b = (XᵀX)⁻¹Xᵀy; classical Var(b) = s²(XᵀX)⁻¹'),'Stack the 150 design rows to form X. Its six columns include the intercept and the delivery × urban product. At the least-squares minimum, each column has zero cross-product with the residuals, so Xᵀ(y−Xb)=0. Rearranging gives XᵀXb=Xᵀy. Full column rank gives a unique solution. In code use a least-squares solver. For the classical covariance estimate, s²=SSE/(n−p) uses 150−6=144 residual degrees of freedom.'),
      (formula('SE(slope)=s/√Sxx; SE(intercept)=s√[1/n+X̄²/Sxx]'),'For the simple line, b=Σ(Xᵢ−X̄)Yᵢ/Sxx with Sxx=Σ(Xᵢ−X̄)². The squared weights sum to 1/Sxx. With independent errors of equal variance, the estimated slope variance is therefore s²/Sxx, where s²=SSE/(n−2). In a=Ȳ−bX̄ the mean and slope have zero covariance because the slope weights sum to zero. Adding their scaled variances gives s²/n + X̄²s²/Sxx. This explains why an intercept far from the data can be imprecise. Normal errors give the classical t reference with n−2 degrees of freedom.'),
      (formula('HC1 = [n/(n−p)] B Xᵀdiag(e²)XB; B=(XᵀX)⁻¹'),'The diagonal matrix uses a separate squared residual for each store. HC1 multiplies the result by 150/144 to account for the six fitted coefficients. HC3 instead replaces eᵢ² with eᵢ²/(1−hᵢ)², where leverage hᵢ=xᵢᵀBxᵢ measures how strongly a row can pull its own fit. Both keep the OLS estimates and allow unequal variances across independent rows. The robust intervals use HC1 and a normal reference. The classical prediction bands use constant variance and a t reference.'),
      (formula('Var(mean at x₀)=x₀ᵀVar(b)x₀; classical prediction variance=s²+x₀ᵀs²Bx₀'),'The added s² represents a new independent outcome’s variance. For simple regression this becomes s²[1+1/n+(x₀−X̄)²/Sxx]. A robust covariance estimate for b does not automatically determine that new outcome’s conditional variance. The plotted bands are pointwise, and target the same eight-week store-average measurement.'),
      (formula('Estimate=cᵀb; SE=√(cᵀVc)'),'Subtract the nonurban row from the urban row at delivery time L. This produces the weights c=[0,0,1,0,0,L]. The gap variance is Vurban,urban + L²Vinteraction,interaction + 2L Vurban,interaction. At four days this is approximately 0.36207 + 16 × 0.02593 − 8 × 0.09303, giving an SE near 0.181 percentage points. To estimate the urban slope instead, use c=[0,1,0,0,0,1]. The choice of weights determines both the estimate and its units.'),
      (formula('W = (Rb−r)ᵀ(RVRᵀ)⁻¹(Rb−r) → χ²(q)'),'To ask whether the two lines coincide, take two rows of R that select the urban coefficient and the interaction coefficient. The null sets both to zero, so r=[0,0]ᵀ and q=2. RVRᵀ extracts their joint covariance from HC1. The Wald statistic measures the distance of the two estimates from zero while accounting for their spread and correlation. Compare it with a large-sample chi-squared distribution with two degrees of freedom.'),
      (formula('F = [(SSE restricted−SSE full)/q] / [SSE full/(n−p)]'),f'Remove both location terms and keep delivery time, demand and promotions. The numerator measures how much extra squared error each of the two restrictions costs on average. Divide by the full model’s residual variance estimate. On the same 150 stores, F={d["F"]:.3f} with (2,144) degrees of freedom and p={d["F_p"]:.3g}. The exact F reference assumes independent normal errors of constant variance under the linear model. The HC1 Wald calculation allows unequal variances.'),
      (table(['Term','VIF before centering','VIF after lead−3'],[[name,f'{d["raw_vif"][j]:.2f}',f'{d["centered_vif"][j]:.2f}'] for j,name in [(1,'Urban'),(4,'Lead×urban')]],'Reparameterizing these interaction columns'), 'For each non-intercept column, regress it on all other columns and compute VIF=1/(1−R²). Centering can reduce reference-related overlap in an interaction basis, but does not create new information or fix fundamentally redundant predictors. Fitted values, residuals, and equivalent contrasts remain unchanged.'),
      (formula('Current model: group-specific intercept and lead slope; shared demand and promotion slopes'),'Separate unrestricted group fits would also allow the demand and promotion coefficients to differ. They match a pooled model only when the corresponding group interactions are included. As an optional extension, add centered-demand×promotion and interpret its demand slope at two promotion shares; keep the main terms and evaluate the resulting comparison on the same rows.'),
    ]
    c['appendix_extra']='<section id="multiple-regression-details"><h2>Reconstruct uncertainty and adjusted comparisons</h2>'+''.join(block(title,visual,note) for title,(visual,note) in zip(DETAIL_TITLES,detail))+'</section>'
    next(s for s in c['sections'] if s['id']=='calculate')['body']+=step_link(5,'calculation')
    return c

"""Trace regression standardization and matching on the same voluntary stores."""
from functools import lru_cache

CALCULATIONS = '''# One outcome per store; every input precedes week-17 adoption.
l9_w = world()
l9_post = l9_w['panel'].query("cohort=='Voluntary' and 17<=week<=24")
assert len(l9_post)==400 and l9_post.groupby('store_id').size().eq(8).all()
l9_v = l9_post.groupby(['store_id','offer']).stockout_rate.mean().reset_index()
l9_vars = ['lead_days','urban','baseline_rate']
l9_v = l9_v.merge(l9_w['stores'][['store_id']+l9_vars],on='store_id',validate='one_to_one')
assert len(l9_v)==50 and l9_v.offer.sum()==26 and not l9_v.isna().any().any()
l9_D = l9_v.offer.to_numpy(); l9_y = l9_v.stockout_rate.to_numpy()
l9_X = voluntary_design(l9_v,l9_D)
# Fit the observed outcomes, then change treatment and its interactions together.
l9_beta,l9_V,l9_residual = fit_ols(l9_X,l9_y)
l9_X0 = voluntary_design(l9_v,np.zeros(50))
l9_X1 = voluntary_design(l9_v,np.ones(50))
l9_C = l9_X0-l9_X1; l9_effect = l9_C@l9_beta
l9_v['pred0'] = l9_X0@l9_beta; l9_v['pred1'] = l9_X1@l9_beta
l9_v['reduction'] = l9_effect
l9_c = l9_C.mean(axis=0); l9_se = float(np.sqrt(l9_c@l9_V@l9_c))
l9_targets = [float(l9_effect.mean()),float(l9_effect[l9_D==1].mean()),float(l9_effect[l9_D==0].mean())]
l9_saved = lesson_result(9)
# Nearest neighbors use covariates only; outcomes enter after choosing matches.
l9_tr = l9_v[l9_v.offer==1]; l9_ct = l9_v[l9_v.offer==0]
l9_scale = l9_v[l9_vars].std(ddof=0).to_numpy()
l9_dist = (((l9_tr[l9_vars].to_numpy()[:,None,:]-l9_ct[l9_vars].to_numpy()[None,:,:])/l9_scale)**2).sum(axis=2)
l9_nearest = l9_dist.argmin(axis=1)  # store-ID order breaks exact ties
l9_pairs = [(int(i),int(l9_ct.index[j])) for i,j in zip(l9_tr.index,l9_nearest)]
l9_nn = float(np.mean([l9_y[j]-l9_y[i] for i,j in l9_pairs]))
l9_candidate = l9_ct[['store_id']+l9_vars].copy()
l9_candidate['distance'] = l9_dist[0]
l9_candidate = l9_candidate.sort_values(['distance','store_id']).head(4)
# Exact strata and coarsened strata keep only cells with both options.
l9_groups = []; l9_comparisons = []
l9_frame = l9_v.assign(band=np.floor(l9_v.baseline_rate/5).astype(int))
for l9_cols in [['lead_days','urban'],['lead_days','urban','band']]:
    l9_kept = []; l9_gains = []; l9_cells = []
    for l9_key,l9_g in l9_frame.groupby(l9_cols):
        l9_a = l9_g[l9_g.offer==1]; l9_b = l9_g[l9_g.offer==0]
        l9_cells.append(dict(key=l9_key,n1=len(l9_a),n0=len(l9_b),ids=l9_g.store_id.tolist(),control_mean=float(l9_b.stockout_rate.mean())))
        if len(l9_a) and len(l9_b):
            l9_kept.extend(l9_a.index); l9_gains.extend(l9_b.stockout_rate.mean()-l9_a.stockout_rate)
    l9_groups.append(l9_cells)
    l9_comparisons.append(dict(n=len(l9_kept),match=float(np.mean(l9_gains)),model=float(l9_effect[l9_kept].mean()),kept=l9_kept))
# Fit a regularized logistic score using only the recorded starting variables.
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
l9_score_model = make_pipeline(StandardScaler(),LogisticRegression(C=1.,max_iter=1000))
l9_score_model.fit(l9_v[l9_vars],l9_D)
l9_score = l9_score_model.predict_proba(l9_v[l9_vars])[:,1]
l9_v['score'] = l9_score; l9_v['logit'] = np.log(l9_score/(1-l9_score))
l9_caliper = .2*l9_v.logit.std(ddof=1); l9_ps_pairs = []
# A fixed logit caliper rejects distant candidates; controls may be reused.
l9_controls = l9_v[l9_v.offer==0]
for l9_a in l9_v[l9_v.offer==1].itertuples():
    l9_j = nearest_score_match(l9_controls,l9_a.logit)
    if abs(l9_controls.loc[l9_j,'logit']-l9_a.logit)<=l9_caliper:
        l9_ps_pairs.append((int(l9_a.Index),int(l9_j)))
l9_kept = [i for i,j in l9_ps_pairs]; l9_used = [j for i,j in l9_ps_pairs]
l9_ps = float(np.mean([l9_y[j]-l9_y[i] for i,j in l9_ps_pairs]))
l9_comparisons.append(dict(n=len(l9_kept),match=l9_ps,model=float(l9_effect[l9_kept].mean()),kept=l9_kept))
l9_balance = []
# Keep the original pooled standard deviation fixed; count reused controls again.
for l9_col in l9_vars:
    l9_denom = np.sqrt((l9_tr[l9_col].var(ddof=1)+l9_ct[l9_col].var(ddof=1))/2)
    l9_before = (l9_tr[l9_col].mean()-l9_ct[l9_col].mean())/l9_denom
    l9_after = (l9_v.loc[l9_kept,l9_col].mean()-l9_v.loc[l9_used,l9_col].mean())/l9_denom
    l9_balance.append(dict(variable=l9_col,before=float(l9_before),after=float(l9_after)))
l9_urban_counts = [int(l9_v.loc[l9_kept,'urban'].sum()),int(l9_v.loc[l9_used,'urban'].sum())]
l9_example = l9_v.iloc[0].to_dict()
l9_nn_unique = len(set(j for i,j in l9_pairs))
l9_ps_unique = len(set(l9_used))
# Verify published results without changing the shared generator or estimates.
assert np.allclose(l9_targets[:2],[l9_saved['estimate'],l9_saved['att']])
assert np.isclose(l9_se,l9_saved['se']) and np.isclose(l9_nn,l9_saved['matching_att'])
assert np.allclose(l9_beta,l9_saved['coefficients'])
for l9_actual,l9_expected in zip(l9_comparisons,l9_saved['depth']['matching']):
    assert l9_actual['n']==l9_expected['matched_adopters'] and np.isclose(l9_actual['match'],l9_expected['estimate'])
for l9_actual,l9_expected in zip(l9_balance,l9_saved['depth']['balance']):
    assert np.allclose([l9_actual['before'],l9_actual['after']],[l9_expected['before'],l9_expected['after']])
assert l9_ps_unique==10 and l9_urban_counts==[11,16]
'''

CODE_TITLES = [
 'Construct fifty complete store outcomes from four hundred dated records',
 'Predict both options and average their contrasts for the chosen population',
 'Rank potential controls using standardized starting conditions',
 'Form exact and coarsened cells with both treatment options',
 'Estimate adoption probabilities from measured starting conditions',
 'Apply the logit caliper and retain the accepted adopter comparisons',
 'Measure balance with the original scale and repeated control weights',
 'Verify the published estimates and the failed urban balance check',
]
DETAIL_TITLES = [
 'An explicit data contract keeps treatment and outcome periods aligned',
 'Logical filters and category labels determine the population being analyzed',
 'The fitted design separates baseline relationships from treatment heterogeneity',
 'The average contrast carries coefficient uncertainty into the population estimate',
 'Exact cells weight each retained adopter equally',
 'Standardization makes the distance rule reproducible across measurement units',
 'Propensity scores summarize assignment while overlap still limits the comparison',
 'Repeated controls retain their matching weights in the balance calculation',
 'Matching uncertainty must account for how comparisons were constructed',
]

@lru_cache(maxsize=1)
def evidence():
    import retail_case
    scope=dict(retail_case.__dict__)
    exec(compile(CALCULATIONS,'lesson9-worked-calculations','exec'),scope)
    return scope

def restore(c):
    from retail_ui import table,formula,p
    from retail_content import section
    from curriculum_content import teach,bullets
    from slide_titles import Tree,visual_frames
    d=evidence();r=d['l9_saved'];v=d['l9_v'];f=lambda x:f'{x:.2f}';f3=lambda x:f'{x:.3f}'
    c['authored_sections']=True;c['sections']=[]
    c['headlines']={k:val for k,val in c['headlines'].items() if k in {'main','decision-brief','memo','big-picture'}}
    def block(title,visual,*notes):return teach(title,visual.replace('\n','<br>') if 'class="calculation"' in visual else visual,list(notes))
    def put(key,title,body,phase='General theory'):
        c['sections'].append(dict(**section(key,title,body),phase=phase))
        c['headlines'][key]=[t for t,_ in visual_frames(Tree(body).root,title)]
    c['brief']='Should the chain extend alerts to the 24 stores that declined? Using only their delivery mix, we came within 0.05 CU per store-week of breaking even. Now account for exact delivery days, location and earlier shortages. Can predictions for these 24 answer the budget question? Can matches made for current adopters answer it too?'

    put('ideal-experiment','Define the experiment the observed comparison should emulate',
      block('An observational evaluation begins with the experiment we would like to run',bullets('Imagine allocating alerts by lottery to 26 of 50 stores in week 17','Compare average stockout rates over weeks 17 to 24','In stores S051 to S100, managers chose whether to adopt','How could that choice affect the comparison?'),
        'Imagine a lottery just before week 17. Enrol S051–S100, assign each store to use alerts or continue usual practice, then compare average stockout rates over weeks 17–24. Would the director want the average effect for all 50 stores or for a particular group? Describing that hypothetical experiment defines a target trial. Here managers chose whether to adopt. A natural experiment would instead rely on an outside event or rule whose ability to create a fair comparison needs justification.')+
      block('Comparable starting conditions connect observed outcomes to the causal question',formula('(Y(0), Y(1)) ⟂ D | X\n0 < P(D=1|X=x) < 1\nmⱼ(x) = E[Y|D=j,X=x]'),
        'Let D indicate adoption and X record delivery time, urban status and baseline stockouts. For the same profile x, call the mean rate with alerts m₁(x) and the mean under usual practice m₀(x). To read their gap causally, assume comparable potential outcomes given X (exchangeability), a well-defined treatment matching what stores received (consistency) and a chance of either choice (overlap). Recall the six five-day adopters in Lesson 8. No five-day nonadopter appears in these records, so check how each method supplies or excludes that comparison.')+
      block('Assignment history determines controls before any regression is fitted',bullets('Earlier shortages persist and prompt managers to sign up','Alerts then prompt staff to reorder sooner','Which difference should we adjust for?','Which change helps explain how alerts work?'),
        'Put the events in order. Earlier shortages may persuade a manager to adopt. Adoption may then influence later shortages. If the original difficulty also persists, a raw comparison mixes the effect of alerts with the conditions that prompted adoption. This is one source of endogeneity. Use the timing and causal argument to choose controls. First ask whether the comparison is credible for these stores (internal validity). Then ask how well it applies to other stores (external validity).'))
    put('regression-theory','Predict both potential outcomes for the same target rows',
      block('Regression adjustment predicts two outcomes for each target unit',formula('Fit m̂₀(x) and m̂₁(x) using observed outcomes\nτ̂ᵢ = m̂₁(xᵢ) − m̂₀(xᵢ)\nATE estimate = (1/n) Σᵢ τ̂ᵢ'),
        'Fit one model using each store’s recorded choice and follow-up rate. Now make two copies of its starting profile. Set adoption to zero in one copy and one in the other. The formula gives the change on adoption. If the fitted rate falls from 12% to 9%, the change is 9 − 12 = −3 percentage points. For a reduction, report 12 − 9 = +3 points. Both numbers are fitted means for that profile. We observed only one outcome for the store. Averaging the paired gaps gives each starting profile the weight it has in the chosen population.')+
      block('Treatment interactions let the effect vary across starting profiles',formula('m̂(D,X) = β̂₀ + β̂D D + β̂X X + γ̂ DX\nτ̂(x) = β̂D + γ̂x'),
        'What would make the two predictions farther apart for a five-day store than for a two-day store? A term multiplying adoption by delivery time changes when we switch adoption on. A term multiplying delivery time by urban status stays the same in both copies and cancels in the subtraction. In an additive linear model, the adoption gap stays constant unless we allow it to interact with starting conditions.')+
      block('The population weights turn individual contrasts into ATE or ATT',table(['Target','Rows averaged','Question'],[['ATE','All eligible units','What is the average effect here?'],['ATT','Treated units','How much did participants gain?'],['ATU','Untreated units','What could nonparticipants gain?']], 'All averages use the same fitted response surfaces'),
        'To estimate the average treatment effect (ATE), average all the paired differences. To ask about continuing alerts, keep only current adopters (ATT). To ask about expanding alerts, keep only nonadopters (ATU). The fitted equation stays the same. When benefits vary, changing whose profiles count can change the answer. A single coefficient describes the reference profile and need not equal any of these averages.'))
    put('matching-theory','Construct the comparison before reading its outcome',
      block('Matching uses comparable untreated units to supply the missing comparison',formula('For treated unit i, choose controls using X\nτ̂ᵢ = Yᵢ − Σⱼ wᵢⱼYⱼ, with Σⱼ wᵢⱼ = 1\nAverage over the retained treated units'),
        'Choose an adopter. Which nonadopters could stand in for that store under usual operations? Choose them using starting conditions before opening the follow-up outcomes. A single neighbour gets weight 1. Four equally weighted controls get ¼ each. The formula subtracts their weighted mean from the adopter rate. Reverse that subtraction to report a reduction. Average the resulting gaps across adopters with acceptable matches and report who was left out.')+
      block('Exact, coarsened and distance matching define similarity differently',table(['Method','How a comparison qualifies'],[['Exact','Same values of selected baseline variables'],['Coarsened exact','Same prespecified categories or bands'],['Nearest neighbor','Smallest distance on scaled variables'],['Propensity score','Nearby estimated probability of adoption']], 'The matching rule determines retained units and weights'),
        'Suppose two urban stores both wait three days for delivery but start at 11.52% and 11.79% stockouts. They match exactly on delivery and location. Requiring identical baseline rates would split them apart. A 10% to under 15% band keeps them together but also permits wider differences. A distance or propensity rule trades exact agreement for proximity. Check which differences remain after matching.')+
      block('A caliper limits distance while replacement permits control reuse',bullets('Example • accept distances up to 0.20','Only store C qualifies for adopters A and B','Distances to C are 0.08 for A and 0.12 for B','If A goes first, can we still match B?'),
        'Both distances fall within the limit, called a caliper. With replacement, C can serve twice. We have two pairs but only one distinct comparison store. An error in its outcome affects both differences. Without replacement, A takes C and B drops out. Reverse the order and A drops out instead. Specify the distance, limit, order, tie rule and reuse policy before inspecting outcomes.' )+
      block('Balance evaluates the constructed comparison on the original covariates',formula('Standardized mean difference =\n(treated mean − weighted control mean) / original pooled SD'),
        'Subtract the control mean from the adopter mean and divide by the original pooled within-group standard deviation. This standardized mean difference (SMD) is positive when adopters start higher. Keep the denominator fixed so movement toward zero reflects a smaller mean gap. Equal means can conceal different ranges. Check distributions, overlap and repeated controls too.'))
    app='Worked application'
    put('read-data','Build the store-level analysis table',
      block('Four hundred dated records become fifty independent store outcomes',table(['Preparation step','Rows or units','Purpose'],[['Voluntary cohort, weeks 17–24','400 store-weeks','One common follow-up window'],['Average eight weeks within each store','50 stores','One outcome per decision unit'],['Join starting conditions by store ID','50 complete rows','One-to-one merge'],['Split by observed adoption','26 adopters; 24 controls','Define the observed groups']], 'Stores S051–S100; no stores are dropped in this release'),
        'In the voluntary group, the column named offer records adoption (1 for yes, 0 for no). Managers made the choice. Each week covers 140 product-days, so averaging eight weekly stockout percentages gives the same rate as dividing total stockout product-days by 1,120 and multiplying by 100. The lab checks that each store contributes eight weeks and joins to exactly one baseline record. That gives 50 rows for regression.')+
      block('The analysis fixes adoption at week seventeen and controls measured earlier',table(['Field','Definition'],[['D','1 for adoption; 0 for usual operations'],['Y','Mean stockout percentage, weeks 17–24'],['L','Delivery lead time in days'],['U','Urban indicator: 1 urban, 0 otherwise'],['B','Baseline stockout percentage, weeks 1–8']], 'One row per store; starting variables are measured before adoption'),
        'The measured adjustment set is delivery time, urban location and baseline performance, as established in Lesson 8. Post-alert review effort and escalations are not added to this total-effect comparison. Coding D as a binary indicator, checking its counts and recording exclusions are part of the estimand: they determine which units and options are compared. Unordered categories would use indicators with named reference levels rather than arbitrary integer scores.')+
      block('The first rows show both adoption groups in the same data structure',table(['Store','D','L','U','Baseline %','Outcome %'],[[x.store_id,int(x.offer),int(x.lead_days),int(x.urban),f(x.baseline_rate),f(x.stockout_rate)] for x in v.head(5).itertuples()], 'Observed outcomes; model predictions come next'),
        'Read across S051. Its baseline rate of 11.52% describes weeks 1–8. It continued usual operations and recorded 12.68% during weeks 17–24. That change over time cannot tell us how S051 would have fared with alerts during those same follow-up weeks. S053 chose alerts, so the missing comparison runs in the opposite direction.'))
    put('calculate','Calculate the two fitted outcomes and their difference',
      block('A positive reduction reverses the signed stockout effect',formula('Signed effect = alert rate − usual-operation rate\nReported reduction = usual-operation rate − alert rate'),
        'General theory uses treatment minus control. In this application fewer stockouts are better, so every displayed improvement is the negative of the signed treatment effect. Rates are percentages and differences are percentage points. Keep that convention for the regression, matched pairs and cost calculation.')+
      block('The fitted model separates usual operations from the alert adjustment',formula('m̂(D,L,U,B) = m̂₀(L,U,B) + D × â(L,U)\nm̂₀ = 7.110 + 1.137(L−3.5) + 1.707U + 0.296B\nâ = −3.188 − 0.957(L−3.5) − 0.294U'),
        'Read the equation in two pieces. Set D=0 to get the usual rate. Set D=1 to add the alert adjustment. Least squares estimates all seven coefficients together from 50 rows. At L=3.5 and U=0 both interactions vanish, leaving −3.188 points. The 3.5-day reference lies between recorded delivery times, so this coefficient describes a model reference rather than an actual store. Use unrounded coefficients for calculations.')+
      block('S051 has an estimated usual-operation stockout rate of 11.658 percent',formula('S051: L=3, U=1, B=11.517857\nm̂₀ = 7.110133 + 1.137155(−0.5)\n       + 1.707366 + 0.295988(11.517857)\n     = 11.658070%'),
        'For S051, centering gives 3 − 3.5 = −0.5. Enter U=1 and the baseline rate in percent, 11.517857. With D=0 the model predicts 11.658070%. The observed 12.678571% sits about 1.021 percentage points above that prediction. This residual is the miss under usual operations. It tells us nothing directly about the size of the alert benefit.')+
      block('Turning alerts on changes S051’s prediction by minus 3.004 points',formula('â = −3.188210 − 0.956853(−0.5) − 0.294452\n   = −3.004235 points\nm̂₁ = 11.658070 − 3.004235 = 8.653835%\nReduction = 11.658070 − 8.653835 = 3.004235'),
        'Switch D to 1. The delivery interaction becomes −0.5 and the urban interaction becomes 1. The baseline contribution appears in both predictions and cancels because the model has no D × B term. Subtract the two unrounded fitted rates to get 3.004235 percentage points. Subtracting the rounded table entries gives 3.01 instead of 3.00. Using the observed 12.678571% would also add the store’s residual to the estimated benefit.')+
      block('Repeating the calculation yields a paired reduction for every store',table(['Store','Usual prediction %','Alert prediction %','Reduction points'],[[x.store_id,f(x.pred0),f(x.pred1),f(x.reduction)] for x in v.head(5).itertuples()], 'Same five starting profiles; both options predicted for each'),
        'Compare S051 and S053. Both are urban, but S053 waits two more days. The model adds 2 × 0.956853 ≈ 1.914 points to its predicted reduction, bringing it to 4.918 points. No five-day store in the sample operated without alerts. The usual rate of 15.70% for S053 therefore extends a fitted relationship beyond the delivery times observed among controls.'))
    put('population-effects','Average the contrasts and quantify their uncertainty',
      block('All fifty stores average a 3.01-point predicted reduction',formula('Average usual prediction = 11.22195%\nAverage alert prediction = 8.21332%\nAverage paired reduction = 11.22195 − 8.21332 = 3.00864 points'),
        'Place all 50 usual predictions in one column and all 50 alert predictions in another. The column means are about 11.222% and 8.213%. Their difference is 3.009 percentage points. Subtracting within each row first and averaging the differences gives the same answer because each store receives weight 1/50 on both sides. The raw comparison instead uses different stores on each side.')+
      block('Adopter weighting raises the model’s average reduction to 3.38 points',table(['Target population','Stores','Model reduction'],[['All stores',50,f(d['l9_targets'][0])],['Adopters',26,f(d['l9_targets'][1])],['Nonadopters',24,f(d['l9_targets'][2])]], 'Same fitted model; different target weights; percentage points'),
        'Adopters include more profiles with larger predicted benefits. The all-store estimate is the weighted average of the adopter and nonadopter estimates: (26/50)×3.38356+(24/50)×2.60247=3.00864. A management question about current adopters should use their target, while expansion to current nonadopters has a different population.')+
      block('The interval uses uncertainty in the average model contrast',formula('SE = 0.31489 points\n95% interval = 3.00864 ± 1.96 × 0.31489\n= [2.39145, 3.62583] points'),
        'If the estimated adoption coefficient shifts, all 50 predicted gaps shift together. Treating the gaps as independent would miss that shared uncertainty. Average the design-row differences first, then use the HC1 coefficient covariance matrix. The approximate 95% margin is 1.96 × 0.31489 ≈ 0.617 percentage points. This interval allows unequal error variances and holds the observed profiles fixed. It cannot account for a missing common cause or guarantee accurate extrapolation.')+
      block('Richer adjustment changes the estimate while preserving the analysis rows',table(['Specification','Reduction','95% interval'],[[x['model'],f(x['reduction']),f(x['low'])+' to '+f(x['high'])] for x in r['depth']['models']], 'All specifications use the same fifty stores'),
        'The raw comparison gives 2.06 points. A common additive treatment contrast after controlling starting variables gives 2.90. Allowing delivery and urban interactions and standardizing to all fifty stores gives 3.01. These are transparent specification changes on fixed rows. Choose controls and effect structure from the comparison argument, rather than selecting whichever estimate is largest.'))
    first=d['l9_tr'].iloc[0];scale=d['l9_scale'];nearest=d['l9_candidate'].iloc[0]
    put('nearest-matching','Follow one adopter through a distance-based match',
      block('Scaling makes delivery days and baseline percentages comparable in a distance',formula('Distance²(i,j) = Σₖ [(Xᵢₖ−Xⱼₖ)/sₖ]²\n'+f's = ({f3(scale[0])} delivery days, {f3(scale[1])} urban, {f3(scale[2])} baseline points)'),
        'A difference of one delivery day and a difference of one percentage point have different meanings. Divide each gap by the standard deviation of its variable across all 50 stores, using divisor 50. Square the three resulting gaps so opposite signs cannot cancel, then add. Smaller totals mean closer profiles by this rule. We allow control reuse here and impose no maximum distance.')+
      block('S053’s closest candidate is S052 under the stated distance rule',table(['Candidate','L','U','Baseline %','Distance²'],[[x.store_id,int(x.lead_days),int(x.urban),f(x.baseline_rate),f3(x.distance)] for x in d['l9_candidate'].itertuples()], 'S053: lead 5 days, urban 1, baseline 17.50%; four closest controls'),
        f'Compare S053 with all 24 controls. For S052 the delivery contribution is ((5−4)/{scale[0]:.6f})² ≈ 0.9612. Both stores are urban, so ((1−1)/{scale[1]:.6f})² = 0. The baseline contribution is ((17.5−13.839286)/{scale[2]:.6f})² ≈ 2.2185. Using full precision gives a squared distance of {nearest.distance:.6f}. Most of the mismatch comes from baseline stockouts. The follow-up rates played no part in choosing S052.')+
      block('Only after selecting S052 do we calculate the observed pair difference',formula('S052 usual-operation outcome: 14.37500%\nS053 alert outcome: 10.44643%\nMatched reduction: 14.37500 − 10.44643 = 3.92857 points'),
        'Matching compares S052’s recorded usual rate with S053’s recorded alert rate. Regression compared two fitted rates for S053 alone. The matched gap is 3.93 percentage points and the fitted gap is 4.92. S052 received deliveries a day sooner and began about 3.66 points lower in stockouts. Those differences give us a reason to question how well S052 represents S053 under usual operations.')+
      block('The twenty-six matched pairs average a 2.90-point reduction',table(['Adopter','Selected control','Observed reduction'],[[x['adopter'],x['comparison'],f(x['reduction'])] for x in r['matches']], 'First five pairs; average uses all twenty-six'),
        f'All 26 adopters contribute one gap, averaging {r["matching_att"]:.5f} points. Only {d["l9_nn_unique"]} distinct controls supply the comparison rates. S052 serves six adopters. If its rate had been recorded one percentage point too high, the matched average would rise by 6/26 ≈ 0.231 points with the pairs fixed. The model estimate of 3.38356 points covers the same adopters but constructs their missing outcomes differently.'))
    cells=d['l9_groups'][0];cell=next(g for g in cells if g['key']==(3,1));g=v[(v.lead_days==3)&(v.urban==1)];a=g[g.offer==1];b=g[g.offer==0]
    profiles = {(int(x['key'][0]),int(x['key'][1])):f"{x['n1']} adopted, {x['n0']} did not" for x in cells}
    counts = [[f'{days} days', profiles[days,0], profiles[days,1]] for days in range(2,6)]
    put('exact-matching','Use cells to make eligibility and exclusions visible',
      block('Exact matching on delivery and location retains twenty adopters',table(['Wait','Nonurban','Urban'], counts, 'All 50 stores. Each comparison needs adopters and nonadopters in the same cell.'),
        'First group the 50 stores by delivery time and urban status. All six stores waiting five days adopted alerts. Three are urban and three are nonurban. Neither group has any controls, leaving 20 of 26 adopters with a comparison.',
        'For each retained adopter, use the mean stockout rate of the controls in its group. These stores can still have different starting rates. Requiring a similar starting rate changes which adopters we can study.')+
      block('Each retained adopter receives the mean of its exact-cell controls',formula(f'Delivery 3 days, urban 1: {len(a)} adopters and {len(b)} controls\nControl-cell mean = {b.stockout_rate.mean():.5f}%\nS054 reduction = {b.stockout_rate.mean():.5f} − {v.loc[v.store_id=="S054","stockout_rate"].iloc[0]:.5f}\n= {b.stockout_rate.mean()-v.loc[v.store_id=="S054","stockout_rate"].iloc[0]:.5f} points'),
        'The three-day urban cell contributes seven of the 20 retained adopters, so its mean gap carries 7/20 of the total weight. Its four controls share that weight equally. Each therefore contributes 7/80 of the overall comparison mean. Giving every cell an equal vote would underweight this cell. Averaging the 20 adopter gaps gives 2.56205 percentage points.')+
      block('Adding five-point baseline bands leaves thirteen comparable adopters',formula('Baseline band = floor(B / 5)\nBand 2: 10% ≤ B < 15%\nMatch on delivery days, urban status and baseline band\nRetained: 13/26 adopters; reduction: 2.79567 points'),
        'Choose the bands before inspecting outcomes. A baseline of 11.517857% falls in band 2 because dividing by five gives 2.30 and rounding down gives 2. A rate of exactly 15% enters band 3, as does 17.5%. Seven more adopters lose their comparison when we add this requirement. The new 2.79567-point figure covers only half the original 26 adopters.'))
    put('propensity-matching','Inspect what the fitted assignment score actually achieves',
      block('The propensity model predicts adoption from the three starting variables',formula('e(X) = P(D=1|X)\nFit logistic adoption on standardized L, U and B\nMatch on logit(ê) = log[ê/(1−ê)]'),
        'This is a model of adoption, not of the stockout outcome. The supplied implementation standardizes inputs and fits regularized logistic regression with C=1. The true propensity score has a balancing property; a fitted score and finite matching procedure still need their balance checked. Genuine absence of an untreated comparison at a relevant profile cannot be repaired by compressing variables into a score.')+
      block('The logit caliper retains nineteen adopters using ten distinct controls',formula(f'Caliper = 0.2 × SD(logit(ê)) = {d["l9_caliper"]:.5f}\nKeep nearest candidate only when distance ≤ caliper\n19 adopters retained; 7 excluded; 10 unique controls'),
        'Measure the absolute gap between the adopter’s log odds and each control’s log odds. The caliper is one fifth of the sample standard deviation of all 50 logits. A logit gap of 0.15 qualifies here, while 0.20 fails. Keep the nearest qualifying control and allow reuse. For distances tied within 10⁻⁸, choose the lowest store ID so rounding in the CSV does not change the tie decision.')+
      block('Propensity matching improves delivery balance but worsens urban balance',table(['Starting variable','Before SMD','After SMD'],[[{'lead_days':'Delivery time','urban':'Urban indicator','baseline_rate':'Baseline stockout rate'}[x['variable']],f(x['before']),f(x['after'])] for x in d['l9_balance']], 'SMD: standardized mean difference; closer to zero means closer means'),
        'Read each difference as adopters minus comparison stores, in standard deviation units. Delivery time moves from 0.88 to zero. The baseline rate crosses zero from +0.64 to −0.24, so the matched controls now have a slightly higher average baseline rate. The city share stays negative and moves farther from zero, from −0.09 to −0.52. City stores were already more common among controls. Matching widens that gap.')+
      block('Eleven urban adopters face sixteen urban control appearances',formula('Matched adopter urban share = 11/19 = 57.9%\nWeighted control urban share = 16/19 = 84.2%\nDifference = −26.3 percentage points\nStandardized difference = −0.52'),
        'The denominator is 19 because a reused control contributes once for each adopter it represents. Count the ten distinct controls only once each and you change the comparison. The control group has five more urban appearances than the adopters, a gap of 5/19 ≈ 26.3 percentage points. Delivery time balances on average, but location predicts stockouts and may change the benefit of alerts.')+
      block('The failed balance check calls for a revised comparison before a causal conclusion',bullets('The first match retains 19 of 26 adopters','Estimated reduction • 3.54 percentage points','The gap in urban shares grew after matching','What might we lose by requiring the same urban status?'),
        'The worked redesign later in this lesson implements exact urban status plus the same logit caliper. Before reading its result, predict which adopters might be lost and which balance checks must be repeated. Exact urban matching removes urban mean imbalance for retained pairs, but can lose adopters or worsen another covariate. Another option is to reconsider nonlinear terms in the assignment model using baseline balance. Freeze a defensible comparison rule and disclose its retained target before estimating and reporting the outcome contrast.'))
    put('interpret','Compare methods for identical target populations',
      block('Comparing the same retained adopters separates method differences from population changes',table(['Matching rule','Adopters','Matched reduction','Model on same adopters'],[['Nearest covariates',26,f(d['l9_nn']),f(d['l9_targets'][1])]]+[[name,x['n'],f(x['match']),f(x['model'])] for name,x in zip(['Exact L and U','Plus baseline bands','Propensity caliper'],d['l9_comparisons'])], 'Percentage points; propensity result fails the displayed urban balance check'),
        'Read across the propensity row. Matching gives 3.54323 points. Average the model’s predictions over those same 19 adopters to get 3.03134, a gap of about 0.51 points between methods. Using 3.38356 for all 26 adopters would change both the method and the population. Keep the model fitted on all 50 stores and change only the rows averaged. Neither numerical agreement nor a large benefit would fix the urban imbalance.')+
      block('The spending question uses the effect for the stores covered by the decision',formula('One-point reduction saves 140 × 0.01 × 6 = 8.4 CU/week\nAll-store model saving = 8.4 × 3.00864 − 20\n= 5.27 CU per store-week'),
        'Each avoided stockout product-day is worth 6 currency units (CU). With 140 scheduled product-days and a weekly cost of 20 CU, the model implies about 8.40 × 3.38356 − 20 = 8.42 CU saved per store-week for current adopters. For expansion to current nonadopters the estimate is only 8.40 × 2.60247 − 20 = 1.86 CU. Both depend on the observational assumptions and the stated costs. Use the estimate for the stores facing the decision.'))
    put('act','Carry a defensible comparison into the management memo',
      block('The recommendation reports the target, calculation and comparison quality together',bullets('Modelled reductions in percentage points','All 50 stores • 3.01 (95% interval 2.39 to 3.63)','26 adopters • 3.38     |     24 nonadopters • 2.60','Which estimate belongs in a budget for expansion to the other 24?'),
        'Keep the same 24 nonadopters in view. Using broad delivery groups gave 2.37484 points. The model gives 2.60247 points. At 8.40 CU per point, the difference of about 0.228 points adds 1.91 CU per store-week. That turns a projected loss of 0.05 CU into a saving of 1.86 CU. The interval for all 50 cannot settle the budget for these 24. Test expansion in stages and check for hidden differences. Lesson 10 compares changes over time in a separate rollout.'))
    for s in c['sections']:
        if s['id'] not in {'ideal-experiment','regression-theory','matching-theory'}:s['phase']=app
    next(s for s in c['sections'] if s['id']=='calculate')['body']+='<p><a href="lesson-9-appendix.html#calculation">Follow this calculation further →</a></p>'
    c['memo']='For all 50 stores, regression estimates a reduction of 3.01 percentage points (95% interval 2.39 to 3.63). For the 26 adopters alone it gives 3.38. Matching within location retains 18 adopters. For those same 18, matching gives 2.67 points and regression gives 2.98. Report the eight exclusions and any reused controls. The groups now look more alike on measured factors, but unmeasured differences may still matter.'
    c['question']='The propensity attempt gives 3.54 points. Should the memo compare it with the model’s 3.38-point adopter average and present the larger number as stronger evidence?'
    c['answer']='The original comparison changes both the method and the stores. Keep the fitted regression and average its estimates over the same 19 adopters that matching retained. Regression now gives 3.03 percentage points against 3.54 for matching. The larger estimate does not resolve the location imbalance. Try matching city stores only with city stores and other stores only with other stores.'
    c['presentation_points']={
      'memo':['Regression for all 50 stores • 3.01 percentage points','Matching within location retains 18 of 26 adopters','For those 18 • matching 2.67 points, regression 2.98'],
      'question':['First match • 3.54 points for 19 adopters','Regression • 3.38 points for all 26 adopters','How can we compare methods without changing the population?'],
      'answer':['Keep the regression fitted to all 50 stores','Average its predicted reductions for the same 19 adopters','Regression gives 3.03 points against 3.54 for matching','The matched groups still differ in their urban shares']
    }
    c['headlines']['memo']=['The memo connects each estimate to its population and comparison quality','Does a larger estimate make the matched comparison more convincing?']

    c['bigger']='Regression and matching make the unobserved alternative concrete in different ways. Regression predicts two outcomes for each target profile; matching supplies observed comparisons from other units. In both methods, the credibility of the comparison and the population weights determine what the estimate can contribute to a decision.'
    c['transfer_points']=['A comparison needs a defined population and assignment argument','Predictions or matches make the missing alternative explicit','Balance and target weights give an estimate its interpretation']
    c['code']=CALCULATIONS
    c['extension_code']="""from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
w = world()
cols = ['lead_days', 'urban', 'baseline_rate']
v = w['stores'].query("cohort == 'Voluntary'")[['store_id', 'offer'] + cols].copy()
model = make_pipeline(StandardScaler(), LogisticRegression(C=1, max_iter=1000))
model.fit(v[cols], v.offer)
v['logit'] = model.decision_function(v[cols])
limit = 0.2 * v.logit.std(ddof=1)
a, c = v[v.offer == 1], v[v.offer == 0]
pairs = []
for i, row in a.iterrows():
    pool = c[c.urban == row.urban]
    if pool.empty:
        continue
    j = nearest_score_match(pool, row.logit)
    if abs(row.logit - pool.loc[j, 'logit']) <= limit:
        pairs.append((i, j))
left, right = zip(*pairs)
scale = np.sqrt((a[cols].var() + c[cols].var()) / 2)
gap = v.loc[list(left), cols].mean() - v.loc[list(right), cols].mean()
print("Adopter minus control (standardised)", gap / scale)
print("Pairs and distinct controls", len(left), len(set(right)))
print("Delivery days | adopters | control appearances")
for day in sorted(v.lead_days.unique()):
    print(day, (v.loc[list(left), 'lead_days'] == day).sum(),
          (v.loc[list(right), 'lead_days'] == day).sum())
print(v.loc[list(right), 'store_id'].value_counts())

# Inspect balance before running the remaining lines.
post = w['panel'].query("cohort == 'Voluntary' and 17 <= week <= 24")
y = v.store_id.map(post.groupby('store_id').stockout_rate.mean())
b, _, _ = fit_ols(voluntary_design(v, v.offer.to_numpy()), y.to_numpy())
kept = v.loc[list(left)]
X0 = voluntary_design(kept, np.zeros(len(kept)))
X1 = voluntary_design(kept, np.ones(len(kept)))
matched = np.mean([y[j] - y[i] for i, j in pairs])
print("Matched and model reductions", matched, np.mean((X0 - X1) @ b))
corrected = y.copy()
corrected.loc[v.store_id == 'S064'] -= 1
updated = np.mean([corrected[j] - corrected[i] for i, j in pairs])
uses = sum(v.loc[j, 'store_id'] == 'S064' for j in right)
assert np.isclose(updated - matched, -uses / len(pairs))
print("Corrected match and change (points)", updated, updated - matched)
# Keep the same starting profiles and refit only the outcome model.
new_b, _, _ = fit_ols(voluntary_design(v, v.offer.to_numpy()), corrected.to_numpy())
refitted = np.mean((X0 - X1) @ new_b)
print("Refitted model and change (points)", refitted, refitted - np.mean((X0 - X1) @ b))
print("Model minus match (points)", refitted - updated)"""
    c['extension_check']=('1. Filter by urban status before comparing absolute distances. 2. Run only the lines above the balance checkpoint first. A logit is the fitted log odds of adoption. Divide each mean gap by the square root of the average of the two original group variances. Count each control once per use. Inspect balance before running the remaining lines. 3. Count the rows that change in the pair list and in the regression data. Which inputs were measured before the error occurred?',
        '1. Exclude the rural store first. Both urban controls are 0.15 away, within 0.2 × 0.80 = 0.16. Choose S002 by the tie rule. At 0.2 × 0.70 = 0.14 neither qualifies. A tighter limit can remove an adopter even when there are controls in the right group.',
        '2. The negative gap means the matched controls started slightly higher. A zero mean difference alone could hide different distributions. Here both lists actually contain three two-day, ten three-day and five four-day waits. No five-day adopter is represented. Report results for the 18 retained adopters. The other eight had no qualifying match. Reusing ten controls cannot supply independent evidence for 18 control stores.',
        '3. The model fitted to all 50 stores and averaged over the retained 18 gives a reduction about 0.31 points larger. Correcting S064 lowers three control rates in the pair list, so the mean falls by 3 × 1 ÷ 18 ≈ 0.167 points to 2.502 points. Audit S064 and S060 first because each appears three times. The adoption scores use only earlier data, so the pairs stay fixed. The outcome regression uses S064 once among 50 stores. Refitting changes its coefficients and gives 2.933 points for the same 18 adopters. The gap between methods widens from 2.980 − 2.669 = 0.311 to 2.933 − 2.502 = 0.431 points. Agreement alone cannot tell us which estimate is closer to the causal effect.')
    c['technical']=[
      'Each of the 50 voluntary stores, S051 to S100, has eight weekly rates in weeks 17 to 24. Average within stores before comparing the 26 adopters with the 24 nonadopters. Match on delivery days, urban status and the baseline rate from weeks 1 to 8. Check that the join gives one complete row per store.',
      'Start with one store. Predict its rate without alerts and again with alerts, changing the adoption indicator and both interaction terms together. Subtract the second prediction from the first. Average these reductions over all stores, adopters or nonadopters to answer three different questions. For matching, inspect l9_pairs for nearest neighbours and l9_ps_pairs for propensity matches. When a rule drops adopters, compare the matched result with the model average for those same adopters.',
      'All 50 predicted reductions use the same seven fitted coefficients. Average the contrast rows first, then use their common coefficient covariance matrix. With 50 stores and seven coefficients, HC1 scales the robust covariance matrix by 50/(50 − 7) = 50/43. The normal interval holds the store profiles fixed. It cannot account for hidden causes of adoption. Reusing a control also links pair differences, so an independent-pairs standard error would be misleading.',
      '1. Match an urban adopter with fitted log odds of adoption of 0.50. Two urban controls have scores of 0.35 (S002) and 0.65 (S003). A rural control scores 0.49. These are illustrative stores. Require the same urban status, then the nearest score. Break ties by lowest ID. Allow a distance of at most 0.2 times the score standard deviation of 0.80. Which control qualifies under this rule? What if the standard deviation were 0.70?\n2. Apply that rule with reuse to the 50 voluntary stores using their own score standard deviation. The first code block retains 18 of 26 adopters and uses 10 distinct controls. Adopter minus matched control differences in original pooled standard deviations are 0 for delivery days, 0 for urban status and −0.079 for the baseline rate. Which group started higher? Each matched list contains three two-day waits, ten three-day waits and five four-day waits. Can these matches tell us about five-day adopters?\n3. The matched reduction averages 2.669 percentage points across 18 pairs. The model gives 2.980 points for those adopters. Control S064 appears three times. Its eight-week mean was hypothetically overstated by one percentage point. With the matches fixed, how would correction affect the matched estimate? S060 also appears three times and no control appears more often. Which records would you audit first? The outcome model refitted after correction gives 2.933 points for the same adopters. Did the two estimates move closer together?'
    ]
    details=[
      (table(['Check','Implementation or meaning'],[['Time zero','Week 17; controls measured before adoption'],['Outcome','Eight weekly rates averaged within each store'],['Join','Unique store ID; validate one-to-one'],['Eligibility','50 voluntary stores; no missing inputs'],['Target','All stores or an explicitly named retained subset']], 'The same data contract used in the main calculation'),
       'A row count is an analytical fact, not merely a software check. Inspect missing-value codes, treatment coding and any eligibility filters before fitting. If a future release drops a store, report why and recalculate the counts and target weights. The present release has no analysis-row exclusions before matching. Unequal exposure would require an explicit choice between exposure-weighted and equally weighted rates.'),
      (formula('Inclusive eligibility: (size ≥ 50) AND (size ≤ 5000)\nA retained value must satisfy both limits\nUnordered categories use indicators with named reference levels'),
       'This is a general preparation example adapted from the original deck, not an extra retail eligibility restriction. Using OR between the two inequalities retains every finite value because at least one side is always true. Treat missing-category codes as missing, not as numerical magnitudes. A log requires positive values and changes interpretation. Stable category labels and a reproducible reference group are preferable to treating arbitrary factorization codes as ordered measurements. Lessons 1, 4 and 5 develop these preparation and specification tools.'),
      (table(['Design term','Coefficient'],[[name,f'{value:.6f}'] for name,value in zip(['Intercept','D','L−3.5','U','B'],d['l9_beta'][:5])], 'The first five jointly fitted coefficients')+formula('D×(L−3.5): −0.956853; D×U: −0.294452'),
       'Start with [1,D,L−3.5,U,B,D(L−3.5),DU]. Subtract the row with D=1 from the row with D=0 to express a reduction. The result is [0,−1,0,0,0,3.5−L,−U]. For S051 it becomes [0,−1,0,0,0,0.5,−1]. Multiplying by the coefficient vector gives +3.004235 points. The baseline term cancels because its coefficient is shared. Adding D × B would leave −B in the new contrast column.'),
      (formula('Cᵢ = X₀ᵢ − X₁ᵢ; c = mean(Cᵢ)\nc = [0, −1, 0, 0, 0, 0.36, −0.56]\nV = (X′X)⁻¹ X′diag(e²)X (X′X)⁻¹ × 50/43\nSE(cβ̂) = √(cVc′) = 0.31489'),
       'Across the 50 stores, mean delivery time is 3.14 days and the urban share is 28/50 = 0.56. Thus the final two entries of c are 3.5 − 3.14 = 0.36 and −0.56. For a different target, recompute those means on the chosen rows. All contrasts share the same coefficients, so apply the covariance matrix once to the average row. The HC1 factor is 50/(50−7) because seven coefficients were fitted. This calculation conditions on the observed profiles and leaves out any uncertainty from searching for matches.'),
      (formula('For each eligible cell g: Δg = mean(Y₀|g) − mean(Y₁|g)\nReduction = Σg (n₁g / Σh n₁h) Δg\nOnly cells with n₁g>0 and n₀g>0 contribute'),
       'Imagine one cell with three adopters and one control. Its control rate enters three comparisons. If 20 adopters survive matching across all cells, this cell gets weight 3/20. In general, divide the cell’s adopter count n₁g by the total number of retained adopters. The denominator is 20 with delivery and location alone, then 13 after adding floor(B/5). Recalculate the weights each time so they sum to one for the population still represented.'),
      (formula('sₖ² = (1/50) Σᵢ(Xᵢₖ−X̄ₖ)²\nd²(i,j) = Σₖ[(Xᵢₖ−Xⱼₖ)/sₖ]²\nOne nearest control per adopter, with replacement'),
       'Rows are sorted by store ID before argmin, giving a deterministic first choice for exact distance ties. Standardizing by the same common scale makes the distance dimensionless. The notebook keeps l9_dist, l9_pairs and l9_candidate so students can audit a selected control and its alternatives. A covariance-aware distance or a caliper would define a different design and should be evaluated through retained populations and balance.'),
      (formula('True score: e(X)=P(D=1|X)\nBalancing property: D ⟂ X | e(X)\nEstimated score here: standardized logistic regression, C=1\nCaliper: 0.2 × sample SD of all fifty fitted logits'),
       'The balancing property concerns the true assignment probability. Causal identification additionally requires the relevant conditional exchangeability, consistency and overlap assumptions. Estimating a score and finding a nearby value does not create overlap where none exists. Here C sets the inverse strength of the penalty on the logistic coefficients. A smaller C means stronger shrinkage. We use C=1. A close score can hide a mismatch in location, so check the original variables after matching.'),
      (formula('sₚ = √[(s₁²+s₀²)/2], measured before matching\nSMDafter = (X̄treated, retained − X̄control, weighted)/sₚ\nUrban: (11/19 − 16/19)/sₚ = −0.52007'),
       'Before matching, the urban shares are 14/26 among adopters and 14/24 among controls. For each group compute the binary sample variance n × p(1−p)/(n−1). Average the two variances and take the square root to get a pooled scale near 0.506. Keep it fixed. After matching, divide −5/19 by that scale to get about −0.52. The nearest-neighbour distance uses a different scale, the standard deviation of all 50 stores with divisor 50. Check the distributions too, since similar means can hide different ranges.'),
      (bullets('Repeated controls create dependence among pair differences','A standard error must match the estimator and its design','A mean-balance check does not measure hidden confounding','Freeze the design before interpreting outcomes'),
       'The lab intentionally reports matching point estimates without applying an independent-pairs formula. Nearest-neighbor estimators also require care when choosing a resampling method; ordinary resampling is not automatically valid for every fixed-neighbor design. A full inferential extension should select an estimator-specific variance procedure, account for control reuse and state whether the retained target is fixed. The main lesson’s HC1 interval applies to regression standardization only.')
    ]
    # The coefficient table and its interaction formula use consecutive slides.
    refs='<p>Further reading: <a href="https://www.stat.cmu.edu/~ryantibs/journalclub/rosenbaum_1983.pdf">Rosenbaum and Rubin: the propensity score</a>; <a href="https://www.statsmodels.org/stable/examples/notebooks/generated/formulas.html">Model formulas and interaction terms</a>; <a href="https://www.nber.org/papers/t0325">Abadie and Imbens: bootstrap limitations for fixed-neighbor matching</a>; <a href="lesson-8.html">Graph-based control selection</a>.</p>'
    c['appendix_extra']='<section id="matching-worked"><h2>Reconstruct the comparison and its diagnostics</h2>'+''.join(block(t,vis,note) for t,(vis,note) in zip(DETAIL_TITLES,details))+refs+'</section>'
    return c

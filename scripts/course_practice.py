"""Independent student tasks and reproducible answers for the course bridges.

Exercise extracts are explicitly labelled; the shared case is never mutated.
All code runs after the existing self-contained retail_case setup.
"""
from functools import lru_cache

WORK = {
1: '''# A separate fictional export: B has an unresolved count; C has conflicting duplicates.
extract = pd.DataFrame({'store':['A','B','C','C'], 'count':[10,np.nan,8,12], 'exposure':[100,50,40,40]})
assert extract.duplicated('store').sum()==1
# The two C records describe the same 40 opportunities: never add both denominators.
a, b, c = [extract.loc[extract.store == key] for key in 'ABC']
assert c.exposure.nunique() == 1
known_days = a.exposure.item() + c.exposure.iloc[0]
known_counts = a['count'].item() + c['count'].to_numpy()
complete_low, complete_high = 100 * np.sort(known_counts) / known_days
equal_store_low = (10 + 100*8/40) / 2
# Could the full export meet the limit? Count how many more stockouts it allows.
missing_days = b.exposure.item()
total_days = known_days + missing_days
all_low = 100 * known_counts.min() / total_days
all_high = 100 * (known_counts.max() + missing_days) / total_days
allowance = total_days // 10 - known_counts
# A negative allowance means even zero stockouts at B would exceed the limit.
assert allowance.tolist() == [1, -3]
assert all_low < complete_low < complete_high < all_high
# How does the failure rate change when each clinic gets one vote?
failures = np.array([4, 9])
visits = np.array([20, 180])
visit_rate = 100 * failures.sum() / visits.sum()
mean_clinic_rate = 100 * (failures / visits).mean()
answer = dict(complete_low=complete_low,complete_high=complete_high,
              all_low=all_low,all_high=all_high,equal_store_low=equal_store_low,
              allowance_for_B=allowance.tolist(),visit_rate=visit_rate,mean_clinic_rate=mean_clinic_rate)
''',
2: '''# Fictional 100 product-days, with mutually exclusive delivery groups and equal counting units.
counts = np.array([[54,6],[28,12]])  # rows: short/long delivery; columns: available/stockout
assert counts.sum()==100
group_share = counts.sum(axis=1)/counts.sum()
# Learning the delivery group restricts the draw to one row.
conditional = counts[:,1]/counts.sum(axis=1)
joint = counts[1,1]/counts.sum()
# Reverse the question. Among stockout days, how many had long waits?
long_given_stockout = counts[1,1]/counts[:,1].sum()
overall = counts[:,1].sum()/counts.sum()
weighted = group_share@conditional
# Y is 1 for stockout and 0 for available: E[Y] is the probability of stockout.
assert np.isclose(overall,weighted) and np.allclose(conditional,[.1,.3])
# A changed population mix changes the overall risk even if both conditional risks stay fixed.
new_mix = np.array([.25,.75])
new_probability = float(new_mix @ conditional)
change_points = 100 * (new_probability - overall)
# Round only for display. Binary arithmetic can leave a tiny tail.
answer = dict(overall=overall,short=conditional[0],long=conditional[1],
              weighted=weighted,new_mean=round(new_probability, 10),
              joint_long_stockout=joint,long_given_stockout=long_given_stockout,
              change_in_percentage_points=round(float(change_points), 10))
''',
3: '''# Planning assumptions, not estimates from the realized experiment.
from scipy.stats import norm
sigma = 4.0  # SD in percentage points across independent store outcomes
margin = 1.0
audit_n = int(np.ceil((norm.ppf(.975)*sigma/margin)**2))
budget_n = 1000 // 25
extra_funding = max(0, 25*audit_n - 1000)
budget_margin = norm.ppf(.975)*sigma/np.sqrt(budget_n)
# Two equal randomized arms: two-sided 5% test, 80% power, worthwhile reduction 2 points.
delta = 2.0
per_arm = int(np.ceil(2*(norm.ppf(.975)+norm.ppf(.8))**2*sigma**2/delta**2))
# Test the last rejected sample size as well as the first size that meets the target.
margins = norm.ppf(.975)*sigma/np.sqrt([audit_n-1, audit_n])
assert margins[0] > margin >= margins[1]
assert audit_n==62 and per_arm==63
answer = dict(audit_n=audit_n,budget_margin=float(budget_margin),per_arm=per_arm,
              audit_cost=25*audit_n,budget_cost=25*budget_n, margins_at_61_and_62=margins.tolist(),
              total_trial_stores=2*per_arm,extra_funding=extra_funding)
''',
4: '''# Which straight line minimises the sum of squared errors?
x = np.array([-2.,-1.,0.,1.,2.])
mean_y = np.array([4.,1.,0.,1.,4.])
X = np.column_stack([np.ones(5),x])
beta = np.linalg.lstsq(X,mean_y,rcond=None)[0]
residual = mean_y-X@beta
rules = np.vstack([np.zeros_like(x), np.full_like(x, 2), 2+x])
errors = mean_y - rules
rule_totals = np.sum(errors**2, axis=1)  # sum across the five outcomes in each row
candidate_loss = rule_totals.tolist()
assert candidate_loss == [34,14,24]
assert np.allclose(beta,[2,0]) and np.allclose(X.T@residual,0)
# Can a curved rule predict the outcomes when correlation is zero?
correlation = float(np.corrcoef(x, mean_y)[0,1])
curved_predictions = x**2
curved_loss = float(np.sum((mean_y - curved_predictions)**2))
assert np.isclose(correlation, 0) and curved_loss == 0
assert not np.allclose(residual,0)
# Which forecast works better on fresh service times?
minutes = np.array([13., 11., 15.])
forecasts = np.array([[12., 12., 12.], [14., 10., 14.]])
desk_errors = minutes - forecasts
desk_mse = np.mean(desk_errors**2, axis=1)
answer = dict(intercept=float(beta[0]),slope=float(beta[1]),loss=candidate_loss,
              desk_mse_minutes_squared=desk_mse.tolist(),
              residual=residual.tolist(),sum_residual=float(residual.sum()),
              correlation=correlation,curved_loss=curved_loss)
''',
5: '''# Reconstruct the delivery coefficient in the same six-column baseline model.
s = world()['stores']; x = s.lead_days.to_numpy(); y = s.baseline_rate.to_numpy()
Z = np.column_stack([np.ones(len(s)),s.urban,s.baseline_demand-100,s.promotion_share,x*s.urban])
# What remains after removing the same controls from both variables?
rx = x-Z@np.linalg.lstsq(Z,x,rcond=None)[0]
ry = y-Z@np.linalg.lstsq(Z,y,rcond=None)[0]
numerator = float(rx @ ry)  # days times percentage points
denominator = float(rx @ rx)  # days squared
partial = numerator / denominator
# The interaction stays in Z. Compare the coefficient of delivery days alone.
X = np.column_stack([np.ones(len(s)),x,s.urban,s.baseline_demand-100,s.promotion_share,x*s.urban])
b,V,e = fit_ols(X,y)
assert np.isclose(partial,b[1])
# How much does the covariance change the urban slope’s standard error?
variance_parts = [float(V[1,1]),float(V[5,5]),float(2*V[1,5])]
urban_slope = float(b[1]+b[5])
se = float(np.sqrt(sum(variance_parts)))
# Compare two shortcuts. Adding standard errors assumes perfect positive correlation.
sum_of_errors = float(np.sqrt(V[1,1]) + np.sqrt(V[5,5]))
se_ignoring_covariance = float(np.sqrt(V[1,1]+V[5,5]))
assert se < se_ignoring_covariance  # the covariance is negative in these data
assert np.isclose(se,np.sqrt(np.array([0,1,0,0,0,1])@V@np.array([0,1,0,0,0,1])))
answer = dict(partial=partial,full=float(b[1]),variance_parts=variance_parts,
              residual_product_sum=numerator,delivery_square_sum=denominator,
              sum_of_standard_errors=sum_of_errors,interaction=float(b[5]),
              se_ignoring_covariance=se_ignoring_covariance,
              urban_slope=urban_slope,se=se,low=urban_slope-1.96*se,high=urban_slope+1.96*se,
              first_rows=[[str(s.iloc[i].store_id),float(rx[i]),float(ry[i])] for i in range(3)])
''',
6: '''# Which forecasts were available when the weekly list was made?
rows = world()['panel'].query('3<=week<=16').copy()
development = rows.query('week<=13'); final = rows.query('week>=14').copy()
selection,depth = prediction_analysis()
fitted = fit_forecast(development,selection['selected'],depth['alpha'])
final['model'] = predict_forecast(fitted,final)
final['lag_only'] = final.lag_rate
assert len(final) == 450
assert not final.duplicated(['week','store_id']).any()
# Verify the lag using the previous week, including week 13 for the first list.
actual = rows.set_index(['store_id','week']).stockout_rate
prior_keys = pd.MultiIndex.from_arrays([final.store_id, final.week - 1])
assert np.allclose(final.lag_only, actual.loc[prior_keys].to_numpy())
# Compare errors on all rows and shortages on five picks per week
metrics = []
for name in ['model','lag_only']:
    selected = pd.concat([g.sort_values([name,'store_id'],ascending=[False,True]).head(5)
                          for _,g in final.groupby('week')])
    assert selected.groupby('week').size().tolist() == [5, 5, 5]
    assert selected.exposure.eq(140).all()
    weekly = selected.groupby('week').stockout_days.sum().astype(int).tolist()
    rate = 100 * selected.stockout_days.sum() / selected.exposure.sum()
    assert np.isclose(rate, selected.stockout_rate.mean())
    metrics.append(dict(rule=name,rmse=float(np.sqrt(np.mean((final.stockout_rate-final[name])**2))),
                        reviewed=len(selected),weekly_stockouts=weekly,burden=int(sum(weekly)),
                        mean_rate=float(selected.stockout_rate.mean()),
                        share=float(selected.stockout_days.sum()/final.stockout_days.sum())))
# Separate simulation at x = 0 with true mean x² and noise variance one
rng = np.random.default_rng(6112); grid = np.linspace(-2,2,20)
predictions = {1:[],2:[]}
for repeat in range(500):
    y = grid**2+rng.normal(size=len(grid))
    for degree in predictions:
        predictions[degree].append(float(np.polynomial.polynomial.polyfit(grid,y,degree)[0]))
# Does lower squared bias compensate for higher variance?
decomposition = []
for degree,values in predictions.items():
    values = np.array(values); bias2=float(values.mean()**2); variance=float(values.var(ddof=0))
    assert np.isclose(np.mean(values**2),bias2+variance)
    decomposition.append(dict(degree=degree,bias2=bias2,variance=variance,expected_loss=bias2+variance+1))
answer = dict(winner=selection['selected'],metrics=metrics,decomposition=decomposition,
              all_stockouts=int(final.stockout_days.sum()))
''',
7: '''# Separate 100-store trial with ten missing reports
# 50 offered: 40 observed at 12%, 10 missing. 50 controls: all observed at 15%.
offer_observed_mean = 12.; control_mean = 15.
complete_case_reduction = control_mean-offer_observed_mean
# Outcome bounds 0%-100%; no missing-at-random claim is assumed.
offer_low = (40*12+10*0)/50
offer_high = (40*12+10*100)/50
reduction_bounds = [control_mean-offer_high,control_mean-offer_low]
# If a documented sensitivity assumption restricts missing outcomes to 12%-20%:
sensitivity = [control_mean-(40*12+10*m)/50 for m in [20,12]]
# Which missing mean would leave a two-point reduction?
minimum_gain = 2.
missing_mean_at_threshold = ((control_mean-minimum_gain)*50 - 40*offer_observed_mean)/10
assert np.isclose(missing_mean_at_threshold,17)
assert np.allclose(reduction_bounds, [-14.6,5.4]) and np.allclose(sensitivity,[1.4,3.0])
# Six reports arrive. How much room is left for the remaining four?
remaining_limit = (10*missing_mean_at_threshold - 6*16) / 4
def gain_after_recovery(m):
    return control_mean - (40*offer_observed_mean + 6*16 + 4*m) / 50
assert np.isclose(gain_after_recovery(remaining_limit), minimum_gain)
answer = dict(complete_case_reduction=complete_case_reduction,bounds=reduction_bounds,
              remaining_limit=remaining_limit, gains_at_18_and_19=[gain_after_recovery(m) for m in (18,19)],
              missing_mean_at_threshold=missing_mean_at_threshold,
              sensitivity=sensitivity,observed_fraction=.8)
''',
8: '''# Enumerate backdoor paths in two small, explicitly specified competing stories.
# A: measured baseline workload W causes both offer D and outcome Y.
# B: unrecorded ability U also causes D and Y; recorded W is just one measured cause.
paths_a = [['D','W','Y']]
paths_b = [['D','W','Y'],['D','U','Y']]
def open_fork_paths(paths,controls):
    # This helper handles only these noncollider fork paths, not arbitrary DAGs.
    return [path for path in paths if not set(path[1:-1]).intersection(controls)]
assert open_fork_paths(paths_a,{'W'})==[]
assert open_fork_paths(paths_b,{'W'})==[['D','U','Y']]
# A separate lottery. Each row is one worker, columns are offer, attendance and score.
workers = np.array([[1,1,90], [1,1,90], [1,0,70], [1,0,70],
                    [0,0,90], [0,0,90], [0,0,70], [0,0,70]])
offer, attend, score = workers.T
usual = score[offer == 0].mean()
assigned_gap = score[offer == 1].mean() - usual
attendee_gap = score[attend == 1].mean() - usual
assert assigned_gap == 0 and attendee_gap == 10
answer = dict(story_a_open=open_fork_paths(paths_a,{'W'}),
              offer_gap_points=float(assigned_gap),attendee_gap_points=float(attendee_gap),
              story_b_open=open_fork_paths(paths_b,{'W'}),identified_from_W_alone=[True,False])
''',
9: '''# How likely was adoption given the baseline measurements?
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
w = world(); covariates = ['lead_days','urban','baseline_rate']
v = w['stores'].query("cohort=='Voluntary'")[['store_id','offer']+covariates].sort_values('store_id').reset_index(drop=True)
model = make_pipeline(StandardScaler(),LogisticRegression(C=1.,max_iter=1000))
score = model.fit(v[covariates],v.offer).predict_proba(v[covariates])[:,1]
v['logit'] = np.log(score/(1-score)); caliper=.2*v.logit.std(ddof=1)
# Restrict the pool before looking for the closest score. Leave controls available for reuse.
treated=v[v.offer==1]; controls=v[v.offer==0]; pairs=[]
for i,row in treated.iterrows():
    candidates=controls[controls.urban==row.urban]
    if candidates.empty: continue
    j=nearest_score_match(candidates,row.logit)
    if abs(candidates.loc[j,'logit']-row.logit)<=caliper: pairs.append((i,j))
kept=[i for i,j in pairs]; used=[j for i,j in pairs]
# Count each control once per appearance when checking balance.
excluded = treated.loc[~treated.index.isin(kept)]
reuse = v.loc[used,'store_id'].value_counts()
assert reuse.sum() == len(pairs)
balance=[]
for col in covariates:
    scale=np.sqrt((treated[col].var(ddof=1)+controls[col].var(ddof=1))/2)
    gap = v.loc[kept,col].mean() - v.loc[used,col].mean()
    balance.append(dict(variable=col,gap=float(gap),scale=float(scale),smd=float(gap/scale)))
assert all(v.loc[i,'urban']==v.loc[j,'urban'] for i,j in pairs)
# Keep the pairs fixed. Does each store have eight follow-up weeks?
followup=w['public'].query("cohort=='Voluntary' and 17<=week<=24")
assert not followup.duplicated(['store_id','week']).any()
assert followup.groupby('store_id').size().eq(8).all()
outcome=followup.groupby('store_id').stockout_rate.mean()
assert set(outcome.index) == set(v.store_id)
# Fit all 50 stores. Change only adoption status when predicting each profile twice.
v['y']=v.store_id.map(outcome); X=voluntary_design(v,v.offer.to_numpy())
b,V,e=fit_ols(X,v.y.to_numpy())
C=voluntary_design(v,np.zeros(len(v)))-voluntary_design(v,np.ones(len(v)))
c=C[kept].mean(axis=0); adjusted=float(c@b); se=float(np.sqrt(c@V@c))
matched=float(np.mean([v.loc[j,'y']-v.loc[i,'y'] for i,j in pairs]))
# Compare targets using the same fitted coefficients.
all_adopters = float(C[treated.index].mean(axis=0) @ b)
answer=dict(retained=len(kept),excluded=len(excluded),unique_controls=len(reuse),
            excluded_by_days={str(k):int(n) for k,n in excluded.lead_days.value_counts().items()},
            reuse_counts=reuse.to_dict(),all_adopters=all_adopters,
            first_pair=[v.loc[kept[0],'store_id'],v.loc[used[0],'store_id'],float(v.loc[used[0],'y']-v.loc[kept[0],'y'])],
            balance=balance,matched=matched,adjusted=adjusted,se=se,
            low=adjusted-1.96*se,high=adjusted+1.96*se,
            effective_controls=float(reuse.sum()**2/(reuse@reuse)),
            max_reuse=int(reuse.max()),caliper=float(caliper))
''',
10: '''# Why can a reduction appear when nobody received alerts?
before=np.array([18.,18.,10.,10.]); after=np.array([14.,14.,14.,14.]); D=np.array([1,1,0,0])
did=(after[D==1]-before[D==1]).mean()-(after[D==0]-before[D==0]).mean()
assert did==-8  # apparent reduction of 8 points even though nobody receives treatment
# What can we conclude when only store A reports again?
pre=np.array([20.,10.]); post=np.array([18.,np.nan]); observed_post=np.isfinite(post)
unpaired=float(post[observed_post].mean()-pre.mean())
paired=float((post-pre)[observed_post].mean())
# Solve (18 + B) / 2 = 15. Neither example value is a recovered record.
b_for_no_change = float(2*pre.mean() - post[0])
possible_means = [(float(post[0])+b)/2 for b in (8,16)]
assert possible_means[0] < pre.mean() < possible_means[1]
# How much of the week 4 reduction could staffing explain?
rates = np.array([[18.,17.,16.,12.], [12.,11.,10.,9.]])
gap = rates[0] - rates[1]
placebo = gap[2] - gap[:2].mean()
rollout_gain = gap[:3].mean() - gap[3]
after_staffing = rollout_gain - 1
# Separate regression check. Can the model recover a known three-point reduction?
# Four stores start at different rates. All would rise by two points each period.
# Only the first two receive alerts in the last period.
period=np.tile([0,1,2],4); store=np.repeat(np.arange(4),3); treated=np.repeat(D,3)
y=np.repeat([10.,12.,14.,16.],3)+2*period-3*treated*(period==2)
design=np.column_stack([np.ones(12),pd.get_dummies(store,drop_first=True,dtype=float),
                        pd.get_dummies(period,drop_first=True,dtype=float),treated*(period==2)])
coef=np.linalg.lstsq(design,y,rcond=None)[0]
assert np.isclose(coef[-1],-3)
answer=dict(false_reduction=-float(did),unpaired_change=unpaired,paired_change=paired,
            b_for_no_change=b_for_no_change,possible_means=possible_means,
            placebo=float(placebo),rollout_gain=float(rollout_gain),after_staffing=float(after_staffing),
            fixed_effect=float(coef[-1]))
'''
}

# Prompt, flawed reasoning, transfer task, and explicit marking criteria.
TASKS = {
1: ('In a separate export, A has 10 stockouts in 100 product-days. B monitored 50 product-days but lost the count. Two reports for the same 40 product-days at C disagree. One says 8 stockouts and the other says 12. Assume one is correct.\n\nPool A and C under each possibility. Then include B and find the lowest and highest possible percentages across all 190 product-days. How many stockouts does a 10% limit allow in 190 product-days? For each report at C, decide whether B could bring the chain within the limit and give the largest count at B that would work, if any.',
    'A colleague fills B with zero and adds both C rows because every source row must count. Compute the rate this gives. Why would its apparent verdict be unreliable?',
    'Two clinics report 4 failures in 20 visits and 9 in 180. Compare the visit-weighted and clinic-weighted rates. Which describes a randomly selected visit?',
    'A and C cover 100 + 40 = 140 product-days. Their combined rate is 18/140 ≈ 12.9% or 22/140 ≈ 15.7%. Including B adds 50 product-days in either case. The lowest possible rate is (10 + 0 + 8)/190 ≈ 9.5%. The highest is (10 + 50 + 12)/190 ≈ 37.9%. At most 19 stockouts are allowed in 190 product-days. If C recorded 8, B can have at most one for the chain to meet the limit. If C recorded 12, A and C alone exceed 19. We cannot decide from the export alone.\n\nThe colleague gets (10 + 0 + 8 + 12)/230 ≈ 13.0% and might wrongly rule out meeting the limit. Zero is one possibility for B. Entering it as fact would treat every unknown day as fully stocked. Counting C twice invents 40 extra product-days. Report the range while you request B’s count and check which C report is correct.\n\nPooling visits gives (4 + 9)/(20 + 180) = 6.5%. The clinic rates are 20% and 5%, so their simple average is 12.5%. Use 6.5% for a random visit because 180 of the 200 visits came from the clinic with the lower rate.'),
2: ('In a separate example, each of 100 product-days belongs to one delivery group. Short waits have 54 available and 6 out-of-stock product-days. Long waits have 28 available and 12 out of stock. Pick one product-day uniformly at random.\n\nFind the probability of a stockout overall, then within each group. Use each group’s share of product-days to check that the two rates recombine to the overall probability.',
    'Someone divides 12 by 100 and calls it P(stockout | long delivery). Explain the denominator mistake and what 12/100 actually measures. Now reverse the question. Given a stockout, how likely was a long wait?',
    'Suppose 75% of product-days involve long waits. Stockout rates remain 10% for short waits and 30% for long waits. Calculate the new rate and explain whether shortening waits would necessarily help.',
    'Short waits give 6 ÷ 60 = 10% and long waits give 12 ÷ 40 = 30%. Weight by product-days. The two contributions are 0.60 × 10% = 6 points and 0.40 × 30% = 12 points. Together they give 18%, matching (6 + 12) ÷ 100. A simple average of 20% would assume equal group sizes.\n\nAll three fractions count the same 12 stockouts. Out of all 100 product-days, 12% involved both a long wait and a stockout. Restrict attention to the 40 long-wait product-days and 30% had a stockout. Start instead with the 18 stockouts and 12 ÷ 18 ≈ 66.7% had a long wait.\n\nThe new rate is 0.25 × 10% + 0.75 × 30% = 25%, up 7 percentage points. More checks now fall in the higher-risk group. Busy stores might both face delays and sell out more often. Investigate those stores before promising that faster deliveries will prevent shortages.'),
3: ('For a separate audit in a large chain, assume independent stores and a standard deviation of 4 percentage points across store rates. Each store costs 25 currency units (CU) to audit.\n\nUse the approximate 95% margin 1.96 × 4 ÷ √n. How many stores and how much money would a margin of at most one percentage point require? Check the margin one store below your proposed size. What margin would 1,000 CU buy? If the one-point requirement is fixed, how much extra funding would you request?',
    'An analyst treats 140 product-days at each of 30 stores as 4,200 independent stores. Explain what uncertainty this would miss.',
    'Plan a randomized trial with two equal groups of independent stores and no losses. The standard deviation is 4 percentage points in each group. For 80% power and a two-sided 5% test, use 2 × [(1.96 + 0.84) × 4 ÷ 2]² stores per group to detect a two-point improvement. Round up. What changes if stores share a delivery team?',
    'The audit needs 62 stores, costing 1,550 CU. A budget of 1,000 CU covers 40 stores and gives a margin of about 1.24 points. Request another 550 CU for the 22 extra stores or report the wider margin explicitly.\n\nThe 140 checks within a store share deliveries and demand. A single late truck could affect many shelves. Compute one rate per store and use the spread of the 30 independent rates. Treating all 4,200 checks as independent could make the interval too narrow.\n\nThe normal approximation gives 63 stores per trial arm. If stores share delivery teams, check how many independent teams you have and how strongly outcomes within teams move together. If a team changes deliveries for everyone it serves, randomise whole teams to limit spillovers and redo the power calculation with team-level variation.'),
4: ('In a separate example, X takes the values −2, −1, 0, 1 and 2 equally often. The corresponding outcomes are 4, 1, 0, 1 and 4.\n\nFit a straight line with an intercept. For each rule (0, 2 or 2 + X), subtract its predictions from the five outcomes, square each error and add. Which rule has the lowest total? Does it match your fitted line?',
    'A colleague says that a zero sum of residuals proves the straight line captures the mean outcome at every X. List the five residuals in order. Which mistakes cancel, and what shape would you try next?',
    'Use the five values to calculate Pearson correlation and the total squared error of the rule X². Now consider a separate service desk. At loads X = −2, 0 and 2 relative to normal, a line predicts 12 minutes each and a curve predicts 14, 10 and 14 minutes. Fresh service times are 13, 11 and 15 minutes. Which forecast would you test further? Compare mean squared errors and explain why correlation alone could mislead.',
    'Predicting 0 gives squared errors 16 + 1 + 0 + 1 + 16 = 34. Predicting 2 gives 4 + 1 + 4 + 1 + 4 = 14. The rule 2 + X predicts 0, 1, 2, 3, 4 and scores 16 + 0 + 4 + 4 + 0 = 24. The horizontal line at 2 wins. If the computer reports a slope near 2 × 10⁻¹⁶, that tiny difference from zero comes from finite numerical precision. It also fits best among all straight lines because opposite X values have equal outcomes and the mean outcome is 2.\n\nSubtract 2 from each outcome to get 2, −1, −2, −1, 2. The line predicts too little at both ends and too much in the middle. The errors add to zero because the positive and negative misses cancel. A plot of residuals against X reveals the curve.\n\nSketch the points (−2, 4), (−1, 1), (0, 0), (1, 1), (2, 4). Each pair at opposite X values contributes equal and opposite amounts to the covariance, so the correlation is zero. Yet X² predicts all five outcomes exactly. At the desk the line misses by +1, −1 and +3 minutes. Its mean squared error is (1 + 1 + 9) ÷ 3 ≈ 3.67 minutes squared. The curve misses by −1, +1 and +1 minutes, averaging 1 minute squared. Test the curve on more shifts. Just three cases give little evidence about how often each load occurs.'),
5: ('Use one row per store for the 150 baseline stores in weeks 1 to 8. The columns in Z are a constant, the urban flag, demand minus 100, promotion share and delivery days times the urban flag.\n\nRegress delivery days and stockout percentage separately on Z. Divide the sum of paired residual products by the sum of squared delivery residuals. Compare with the delivery coefficient from the full model containing Z and delivery days. Report both sums with units. Calculate the slope for urban stores. If delivery takes two extra days, how much more does the fitted rate rise in an urban store than in a nonurban store, holding other inputs fixed?',
    'An analyst adds the standard errors of the delivery and interaction coefficients to get the city slope’s standard error. Use the HC1 covariance matrix V returned by fit_ols. In the starter column order, delivery and interaction have Python indices 1 and 5. Which two diagonal entries and which off-diagonal entry do you need? Compare three numbers. Add the two standard errors, take the square root of the sum of variances, then include twice the covariance under that square root. Which calculation should you use for a 95% interval? Report the urban slope plus and minus 1.96 times that standard error.',
    'The same stores are observed for 12 weeks. Which uncertainty method would allow within-store dependence, and what must still hold between stores?',
    'The same controls leave a residual product sum of 134.282 day × percentage points and a squared delivery sum of 87.715 days². Dividing gives 1.531 percentage points per day, the fitted nonurban slope. For city stores, another day changes both the delivery term and its interaction with location. Add 0.228 to obtain 1.759 percentage points per day. Over two days the urban rate rises by about 3.52 points and the nonurban rate by 3.06. The difference is twice the interaction, about 0.46 percentage points.\n\nAdding the standard errors gives 0.282. Squaring that sum would make the covariance equal to the product of the two standard errors, as if the estimates moved together perfectly. Here they tend to move in opposite directions. Use V[1,1] for delivery variance and V[5,5] for interaction variance. Their covariance appears in both orders. V[1,5] is about −0.01483. Double the unrounded value to obtain −0.02965. In variance_parts the last entry already includes this factor of two. The variance is 0.01471 + 0.02593 − 0.02965 = 0.01099. Its square root gives a standard error of 0.105 percentage points per day. Ignoring the negative covariance would give about 0.202, overstating uncertainty. Using unrounded estimates, the approximate 95% interval is 1.75923 ± 1.96 × 0.10484, or 1.554 to 1.965 percentage points per extra delivery day.\n\nIf a delivery disruption lasts several weeks, the same store can miss its forecast repeatedly. Cluster standard errors by store so those 12 errors can move together. This needs many independent stores. If a shared depot disrupts several stores, check whether there are enough independent depots to cluster at that level instead.'),
6: ('Fit the validation winner on weeks 3 to 13. Keep that fit fixed. Forecast weeks 14 to 16 one week at a time, using the previous week’s observed rate (lag_rate) as the competing forecast. For each rule, subtract the forecast from stockout_rate, square each error, average across all 450 store-weeks and take the square root (RMSE). Each week rank stores from highest to lowest predicted rate, breaking ties by ascending store ID. Report stockout_days for each set of five picks by week. Each pick covers 140 product-days. Across all three weeks, what percentage of selected product-days had stockouts? What share of all stockout product-days did each list capture? Which week contributed most to the difference?',
    'A manager claims that visiting the five stores picked each week by the better ranking would have prevented every extra stockout product-day it located. Explain the missing causal and cost information.',
    'A hospital office can review five bookings each morning. The following day it records whether required paperwork is missing for each booking. Specify when inputs become available, how to compare rankings and how to test whether reviews reduce missing forms.',
    'In weeks 14, 15 and 16, linear regression locates 110, 115 and 127 stockout product-days. Last week’s rate locates 100, 110 and 95. Week 16 accounts for 32 of the 47 extra stockout product-days. Check more weeks before expecting that advantage to persist. Each list gets 5 × 3 = 15 store-weeks. Each rule selects 15 × 140 = 2,100 product-days. The model finds 352 ÷ 2,100 ≈ 16.76% unavailable, against 305 ÷ 2,100 ≈ 14.52% for last week’s ranking. That is 47 more stockout product-days, a gap of 2.24 percentage points. For coverage, divide those same counts by all 7,262 stockout product-days. The lists capture 4.85% and 4.20% respectively. With only five slots, even the better list misses most shortages. Its RMSE is also lower by 4.16 − 2.96 = 1.20 percentage points across all 450 store-weeks. RMSE includes errors far down the list, so a rule can win on average and still miss the worst shortages.\n\nNo visits took place. The 47 extra stockout product-days measure problems located. Some shortages may be impossible to prevent during a visit, while others might be resolved without one. To estimate prevention, draw five stores by lottery from a larger eligible shortlist. Compare later stockout rates for stores assigned a visit and those assigned usual practice over the same week. Compare the value of avoided shortages with visit costs before expanding.\n\nReplay past mornings using booking time and form status as recorded at opening. A correction logged at noon would leak later information into the morning forecast. Count next-day paperwork failures among each rule’s five picks, using records for all bookings. To test the review itself, randomly assign comparable offices to five daily reviews or usual practice. Compare next-day failure rates across all eligible bookings by assigned office, allowing for shared conditions within each office.'),
7: ('Of 50 stores randomly offered alerts, 40 report stockout rates averaging 12%. All 50 comparison stores report, averaging 15%. Weight stores equally.\n\nWrite the reduction (comparison minus offered) as a function of the ten missing rates’ mean. Find its range if that mean lies anywhere from 0% to 100%, then from 12% to 20%. What is the highest missing mean consistent with a reduction of at least two percentage points? Six missing reports now arrive and average 16%. How high could the remaining four average while still meeting the threshold?',
    'Drop offered stores that did not use alerts and compare the remaining users with controls. Explain why random assignment no longer protects this comparison.',
    'A warehouse is considering training its packing teams. Design a trial. Define eligibility, the unit to randomise, the outcome and timing. How will you handle absences and missing records? Propose a worthwhile reduction and a rule for expansion.',
    'Let m be the ten missing stores’ average in percent. The offered mean is (40 × 12 + 10 × m) ÷ 50 = 9.6 + 0.2m. Subtract from 15 to get 5.4 − 0.2m percentage points. At m = 0 the reduction is 5.4 points. At m = 100 it is −14.6 points, meaning more stockouts. The broad range allows harm or benefit. Using m = 12 and 20 gives 3.0 and 1.4 points. The narrower range implies some benefit but includes gains below two points. For at least two points, 5.4 − 0.2m ≥ 2 requires m ≤ 17%. Across the ten missing stores the sum of rates can therefore reach 170. Six account for 6 × 16 = 96, leaving 74 for four. Their mean must be at most 74 ÷ 4 = 18.5%.\n\nKeep stores in their assigned groups. A store can decline alerts and still report its outcome, or use alerts and fail to report. Dropping nonusers selects on behaviour after the lottery. Seek missing reports in both groups and show how unresolved gaps affect the conclusion.\n\nFor example, list all active teams without prior training and randomly offer half a place. For each team divide incorrectly packed orders by all orders it packed over the next four weeks. Compare group averages of team percentages by original assignment, including teams that skipped training. Recover missing order logs and flag teams with no orders for separate review. Suppose costs require two percentage points. Expand only if the lower 95% confidence limit for the reduction reaches two points even under plausible missing outcomes.'),
8: ('In story A, workload W affects a coaching offer D and later performance Y. The offer also affects performance. Story B adds unrecorded ability U as a cause of both D and Y. Assume these are the only arrows and both offer groups occur at each workload.\n\nList the backdoor paths in each story. Which remain open after adjusting for W?',
    'An analyst says a high R² for the performance model rules out bias from unrecorded ability. Explain why prediction accuracy cannot settle this.',
    'A manager uses private knowledge of ability when offering coaching. Design a lottery to estimate the effect of an offer. How will you handle workers who decline? Test your plan in a separate eight-worker lottery at one workload. Both groups score 90, 90, 70 and 70 out of 100. Only the two offered workers scoring 90 attended. Assume coaching changed nobody’s score. Compare all offered workers with all controls, then attendees with all controls. Why do the estimates differ?',
    'In A, draw W → D, W → Y and D → Y. Comparing workers with the same W blocks the only backdoor path, D ← W → Y. The direct effect path D → Y stays open. In B, add U → D and U → Y. The path D ← U → Y bypasses W, so workload alone suffices only in A.\n\nEven if workload explains most performance differences, a manager might favour workers with greater prior ability within each workload group. If that ability also improves performance, some of their advantage could be wrongly credited to the offer. A high R² measures fit and cannot rule this out.\n\nWithin each workload group, randomly offer coaching to half the eligible workers. Measure everyone’s performance after the same four weeks. Compare by original offer within each group, then weight the differences by each group’s share of eligible workers. Keeping decliners in the offer group estimates the effect of offering coaching. In the small lottery both groups average (90 + 90 + 70 + 70) ÷ 4 = 80, so the offer gap is zero. Attendees average 90. Comparing them with all controls produces a 10-point advantage by dropping the two lower scores on just one side. Use the original groups to judge the offer.'),
9: ('Use the 50 voluntary stores. Here offer = 1 means the manager adopted alerts.\n\nFit logistic regression with C = 1 to predict adoption from standardised delivery days, urban status and the stockout rate in weeks 1 to 8. Convert probabilities p to log odds ln[p/(1−p)]. Match each adopter to the closest nonadopter of the same urban status, allowing reuse. For distances within 0.00000001 of the minimum, take the lowest store ID. Reject distances above 0.2 times the sample standard deviation of all 50 log odds. Before opening outcomes, count retained adopters, tabulate excluded adopters by delivery time and count uses of each control. Check balance with repeated controls included once per match. For each variable divide the paired adopter-minus-control mean difference by the square root of the average of the two original group sample variances. Freeze the pairs.\n\nUse each store’s average stockout percentage in weeks 17 to 24 to calculate the mean control-minus-adopter gap. Fit the outcome regression on all 50 stores using a constant, adoption, delivery days minus 3.5, urban status, baseline rate and adoption interactions with centred days and urban status. Predict each store twice. Subtract its prediction with alerts from its prediction without alerts. Average first over retained adopters, then over all adopters. Which average gives a fair comparison with matching?',
    'An analyst treats three appearances of the same control as three independent outcomes. Compare its contribution to the variance of the control mean with that of an equally variable control used once. Assume equal pair weights and independent stores.',
    'A director wants to apply the matched estimate to stores with five-day deliveries. Check the excluded profiles. Whose experience does the comparison cover? What would you need to learn about the rest?',
    'There are 26 − 8 = 18 pairs using 10 distinct controls. Average delivery time and city status balance exactly. The prior stockout gap is negative, so the control mean is higher by 0.079 standard deviations. The raw gap is about 11.657 − 11.845 = −0.188 percentage points. Divide by the square root of the average of the two original variances, about 2.375 points. A gap of 0.079 standard deviations does not mean 0.079 percentage points. After fixing the pairs, subtract the adopter rate from the control rate in each pair. For example, control S051 exceeds adopter S054 by 4.375 points. The 18 gaps average 2.67 percentage points. For those same 18 adopters the regression gives 2.98 points. Comparing against 3.38 for all 26 would also change whose experience counts.\n\nOne store supplies one outcome with weight 3/18. A store used once has weight 1/18. With equal outcome variances, their contributions to the variance of the control mean are in the ratio (3/18)² ÷ (1/18)² = 9. Treating the three appearances as independent would count only three contributions of that size and overstate precision.\n\nSix excluded adopters have five-day deliveries, one has four days and one has two. All six five-day stores in the voluntary group adopted, so there is no five-day control. A regression can still predict a no-alert rate for them, but it must extrapolate from shorter waits. The comparison targets the 18 matched adopters. A causal reading still requires comparable untreated outcomes after adjustment. Seek more nonadopters with the excluded stores’ location and risk profiles, or test alerts in similar stores by lottery. Report the eight exclusions until you have evidence for them.'),
10: ('Four stores start at 18%, 18%, 10% and 10% stockouts. All finish at 14%. Nobody receives alerts. Label the first two stores as if they had adopted because their rates started unusually high.\n\nCompute their change minus the other stores’ change, then express it as a reduction. Why would attributing that reduction to alerts be wrong?',
     'A starts at 20% and B at 10%. Only A reports again, at 18%. A manager concludes that stockouts rose at both stores because the reported mean rose. Compare the change in available means with the change for complete pairs. Find the later rate for B that leaves the two-store mean unchanged. Try 8% and 16% for B. What decision can the export support?',
     'In a separate example, alerts start in week 4. Weekly stockout percentages are 18, 17, 16, 12 for adopters and 12, 11, 10, 9 for comparisons. Track the adopter-minus-comparison gap. Compare week 3 with the average of weeks 1 and 2 as a placebo. How much does the gap shrink in week 4 relative to weeks 1 to 3? What remains if extra staffing independently reduced adopter stockouts by one point in week 4? Describe what store and week effects absorb, how to run a placebo check and how to investigate missing stores and staffing changes. Why would a nonsignificant placebo result leave parallel trends uncertain?',
     'The selected stores change by 14% − 18% = −4 points. The others change by 14% − 10% = +4 points. The signed difference is −4 − (+4) = −8 percentage points, an apparent reduction of 8 points. Selecting stores during temporary shortages can make a return to usual levels look like success even without alerts.\n\nThe starting mean is (20% + 10%) ÷ 2 = 15%. The later export shows only A at 18%, suggesting a rise of 3 points. A itself fell 2 points. If B ended at 8%, the mean fell to (18 + 8) ÷ 2 = 13%. If B ended at 16%, it rose to (18 + 16) ÷ 2 = 17%. B would need 12% to leave the mean unchanged. Recover B’s report before claiming a chain-wide change. Only A’s improvement is observed. Treating the missing rate as zero would invent a fully stocked store and drive the mean down to 9%.\n\nStore effects absorb stable differences and week effects absorb shared changes. The gaps are 6, 6, 6 and 3 percentage points. The week 3 placebo gives 6 − (6 + 6) ÷ 2 = 0. The week 4 reduction is 6 − 3 = 3 points. The group means alone give no standard error for a significance test. A small sample can hide diverging trends. Even identical earlier trends cannot exclude a new shock. Compare store IDs by group each week and follow up missing reports. Check staffing rosters. Under the stated assumption, 3 − 1 = 2 points remain. Attributing those two points to alerts still requires parallel untreated trends after accounting for staffing and no other differential shocks.')
}

@lru_cache(maxsize=10)
def evidence(n):
    import retail_case
    scope=dict(retail_case.__dict__)
    exec(compile(WORK[n],f'course-practice-{n}','exec'),scope)
    return scope['answer']

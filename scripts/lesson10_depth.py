"""Follow the DiD identification argument through one balanced rollout panel."""
from functools import lru_cache

CALCULATIONS = '''# Build one before and one after outcome for each rollout store.
l10_w = world()
l10_rows = l10_w['panel'].query("cohort=='Rollout' and 17<=week<=32").copy()
assert len(l10_rows)==800 and not l10_rows.duplicated(['store_id','week']).any()
assert l10_rows.groupby('store_id').offer.nunique().eq(1).all()
l10_rows['after'] = (l10_rows.week>=25).astype(int)
assert (l10_rows.active==l10_rows.offer*l10_rows.after).all()
assert l10_rows.groupby(['store_id','after']).size().eq(8).all()
l10_periods = l10_rows.groupby(['store_id','offer','after']).stockout_rate.mean().reset_index()
assert len(l10_periods)==100 and not l10_periods.duplicated(['store_id','after']).any()
l10_v = l10_periods.pivot(index=['store_id','offer'],columns='after',values='stockout_rate')
l10_v = l10_v.rename(columns={0:'pre',1:'post'}).reset_index().sort_values('store_id')
assert len(l10_v)==50 and not l10_v.isna().any().any()
l10_v['change'] = l10_v['post']-l10_v['pre']
l10_v = l10_v.merge(l10_w['stores'][['store_id','lead_days','urban','baseline_rate']],on='store_id',validate='one_to_one')
l10_a = l10_v[l10_v.offer==1]; l10_c = l10_v[l10_v.offer==0]
assert len(l10_a)==len(l10_c)==25
l10_effect = difference(l10_c.change,l10_a.change)
l10_counterfactual = l10_a.pre.mean()+l10_c.change.mean()
l10_saved = lesson_result(10)
# The saturated interaction model reconstructs all four means.
l10_X = np.column_stack([np.ones(100),l10_periods.offer,l10_periods.after,l10_periods.offer*l10_periods.after])
l10_beta = np.linalg.lstsq(l10_X,l10_periods.stockout_rate,rcond=None)[0]
l10_F = np.column_stack([np.ones(50),l10_v.offer])
l10_fd,l10_Vfd,_ = fit_ols(l10_F,l10_v.change)
l10_cells = np.array([[1,0,0,0],[1,1,0,0],[1,0,1,0],[1,1,1,1]])
l10_predictions = l10_cells@l10_beta
assert np.allclose(l10_predictions,[l10_c.pre.mean(),l10_a.pre.mean(),l10_c.post.mean(),l10_a.post.mean()])
assert np.isclose(-l10_beta[3],l10_effect['value']) and np.isclose(-l10_fd[1],l10_effect['value'])
assert np.isclose(l10_effect['value'],l10_saved['effect']['value'])
# Independent store changes supply Welch uncertainty.
l10_variances = [l10_c.change.var(ddof=1),l10_a.change.var(ddof=1)]
l10_parts = np.array(l10_variances)/25
l10_se = np.sqrt(l10_parts.sum())
l10_df = l10_parts.sum()**2/np.sum(l10_parts**2/24)
l10_critical = t.ppf(.975,l10_df)
l10_ci = l10_effect['value']+np.array([-1,1])*l10_critical*l10_se
assert np.allclose(l10_ci,[l10_saved['effect']['low'],l10_saved['effect']['high']])
# Cluster the two period rows of each store; retain the finite-sample correction.
l10_resid = l10_periods.stockout_rate.to_numpy()-l10_X@l10_beta
l10_bread = np.linalg.inv(l10_X.T@l10_X); l10_meat = np.zeros((4,4))
for _,l10_g in l10_periods.groupby('store_id'):
    l10_idx = l10_g.index; l10_score = l10_X[l10_idx].T@l10_resid[l10_idx]
    l10_meat += np.outer(l10_score,l10_score)
l10_cluster = (50/49)*(99/96)*l10_bread@l10_meat@l10_bread
l10_C = np.column_stack([np.ones(50),l10_v.offer,l10_v.lead_days,l10_v.urban,l10_v.baseline_rate])
l10_controlled,l10_Vc,_ = fit_ols(l10_C,l10_v.change)
assert np.isclose(-l10_controlled[1],l10_saved['depth']['controlled']['value'])
# Fixed baseline priority weights define a new weighted comparison.
l10_weights = np.where(l10_v.lead_days>=4,2.,1.)
l10_group_weights = [float(l10_weights[l10_v.offer==j].sum()) for j in [0,1]]
l10_weighted_changes = [float(np.average(l10_v.loc[l10_v.offer==j,'change'],weights=l10_weights[l10_v.offer==j])) for j in [0,1]]
l10_weighted_sums = [a*b for a,b in zip(l10_group_weights,l10_weighted_changes)]
l10_wls = np.linalg.lstsq(l10_F*np.sqrt(l10_weights[:,None]),l10_v.change*np.sqrt(l10_weights),rcond=None)[0]
assert np.isclose(-l10_wls[1],l10_weighted_changes[0]-l10_weighted_changes[1])
assert np.isclose(-l10_wls[1],l10_saved['depth']['priority_weighted'])
# A pre-period placebo compares weeks 17-20 with weeks 21-24.
l10_early = l10_rows[l10_rows.week<=24].assign(later=lambda x:(x.week>=21).astype(int))
l10_early = l10_early.groupby(['store_id','offer','later']).stockout_rate.mean().unstack('later').reset_index()
l10_early['change'] = l10_early[1]-l10_early[0]
l10_placebo = difference(l10_early[l10_early.offer==0].change,l10_early[l10_early.offer==1].change)
assert np.isclose(l10_placebo['value'],l10_saved['depth']['placebo']['value'])
l10_subgroups = []
for l10_u,l10_g in l10_v.groupby('urban'):
    l10_est = difference(l10_g[l10_g.offer==0].change,l10_g[l10_g.offer==1].change)
    l10_subgroups.append(dict(urban=int(l10_u),**l10_est))
l10_threshold = 20/(140*.01*6)
l10_shock = l10_effect['value']-l10_threshold
l10_saving = 8.4*l10_effect['value']-20
assert np.isclose(l10_saving,l10_saved['savings']['value'])
# Log extension uses the same positive store-period outcomes and equal weights.
assert (l10_v[['pre','post']]>0).all().all()
l10_log_change = np.log(l10_v['post'])-np.log(l10_v['pre'])
l10_log_beta = np.linalg.lstsq(l10_F,l10_log_change,rcond=None)[0]
l10_log_ratio = np.exp(l10_log_beta[1])
l10_geometric_ratios = [float(np.exp(l10_log_change[l10_v.offer==j].mean())) for j in [0,1]]
assert np.isclose(l10_log_ratio,l10_geometric_ratios[1]/l10_geometric_ratios[0])
assert np.isclose(100*np.expm1(-.179),-16.38941006029645)
'''

CODE_TITLES = [
 'Validate eight weeks per store before forming the two period averages',
 'Create complete store changes and calculate the adopter comparison',
 'Recover the four means with interaction and first-difference regressions',
 'Calculate Welch uncertainty from variation across independent store changes',
 'Cluster repeated period rows and fit the baseline-adjusted change model',
 'Reconstruct weighted changes and prepare the pre-period placebo',
 'Check the placebo and connect subgroup effects to the spending rule',
 'Convert the same positive store outcomes into a log-change comparison',
]
DETAIL_TITLES = [
 'No anticipation lets observed baseline outcomes enter the identification argument',
 'A complete panel preserves the same units across the two dates',
 'The two fitted equations recover identical point contrasts on this sample',
 'Welch uncertainty uses two variances and their store counts',
 'Store clustering preserves dependence between the two period residuals',
 'Baseline adjustment permits changes to depend on starting conditions',
 'Priority weights change the target rather than measuring error precision',
 'A log contrast compares proportional changes in geometric means',
 'The same positive retail outcomes support a separate log-scale comparison',
 'A fixed dose and a changing dose define different comparisons',
 'An unrelated favorable shock reduces the effect attributed to alerts',
]

@lru_cache(maxsize=1)
def evidence():
    import retail_case
    scope=dict(retail_case.__dict__)
    exec(compile(CALCULATIONS,'lesson10-worked-calculations','exec'),scope)
    return scope

def counterfactual_figure(r):
    sy=lambda y:265-25*(y-8)
    a,b,c,e=(r[k] for k in ['adopter_pre','adopter_post','comparison_pre','comparison_post'])
    cf=r['counterfactual'];gap=r['effect']['value']
    return f'''<figure><svg viewBox="0 0 760 350" role="img" aria-label="The no-alert benchmark is 14.97 percent, above the observed 10.39 percent"><title>The missing no-alert path supplies the DiD comparison</title><desc>Period means for weeks 17–24 and 25–32. Adopters move from {a:.2f} to {b:.2f}; comparison stores from {c:.2f} to {e:.2f}. The dashed adopter benchmark ends at {cf:.2f}. Its gap from the observed adopter mean is {gap:.2f} percentage points.</desc>
<line x1="95" y1="280" x2="545" y2="280" stroke="#536576"/><line x1="95" y1="55" x2="95" y2="280" stroke="#536576"/>
<text x="95" y="28" font-size="17">Stockout rate (%)</text><line x1="325" y1="50" x2="325" y2="280" stroke="#aab6b0" stroke-dasharray="3 5"/><text x="325" y="47" text-anchor="middle" font-size="15">Week 25 rollout</text>
<path d="M120 {sy(c):.1f} L515 {sy(e):.1f}" stroke="#3259a2" stroke-width="3" fill="none"/>
<path d="M120 {sy(a):.1f} L515 {sy(b):.1f}" stroke="#276451" stroke-width="4" fill="none"/>
<path d="M120 {sy(a):.1f} L515 {sy(cf):.1f}" stroke="#9b421e" stroke-width="3" stroke-dasharray="8 5" fill="none"/>
<path d="M530 {sy(cf):.1f} h12 M536 {sy(cf):.1f} V{sy(b):.1f} M530 {sy(b):.1f} h12" stroke="#9b421e" stroke-width="2" fill="none"/>
<text x="112" y="{sy(a)-10:.1f}" text-anchor="end" font-size="16">{a:.2f}</text><text x="112" y="{sy(c)-10:.1f}" text-anchor="end" font-size="16">{c:.2f}</text>
<text x="550" y="{sy(cf)+4:.1f}" font-size="16">{cf:.2f} without alerts</text><text x="550" y="{sy(b)+5:.1f}" font-size="16">{b:.2f} observed</text><text x="370" y="{sy(e)-12:.1f}" font-size="16">Comparisons: {e:.2f}</text>
<text x="555" y="{(sy(cf)+sy(b))/2:.1f}" font-size="17" fill="#9b421e">{gap:.2f}-point gap</text>
<text x="120" y="305" text-anchor="middle" font-size="16">Before</text><text x="515" y="305" text-anchor="middle" font-size="16">After</text><text x="120" y="328" text-anchor="middle" font-size="14">Weeks 17–24</text><text x="515" y="328" text-anchor="middle" font-size="14">Weeks 25–32</text>
</svg><figcaption>Green: observed adopters. Blue: observed comparisons. Dashed brown: the adopters’ no-alert benchmark under parallel trends. Lines connect period means.</figcaption></figure>'''

def restore(c):
    from retail_ui import table,formula,p,chart
    from retail_content import section
    from curriculum_content import teach,bullets
    from slide_titles import Tree,visual_frames
    d=evidence();r=d['l10_saved'];v=d['l10_v'];depth=r['depth'];f=lambda x:f'{x:.2f}'
    c['authored_sections']=True;c['sections']=[]
    c['headlines']={k:val for k,val in c['headlines'].items() if k in {'main','decision-brief','memo','big-picture'}}
    def block(title,visual,*notes):
        return teach(title,visual.replace('\n','<br>') if 'class="calculation"' in visual else visual,list(notes))
    def put(key,title,body,phase='General theory'):
        c['sections'].append(dict(**section(key,title,body),phase=phase))
        c['headlines'][key]=[t for t,_ in visual_frames(Tree(body).root,title)]
    c['brief']='In the opening example, better deliveries explained part of the drop in shortages. What if the stores without alerts got worse instead? In week 25, the chain introduced alerts at 25 of the 50 stores in a separate rollout group. The director sees a fall of 3.35 percentage points at those 25 stores. Could the benefit be larger than the fall?'

    put('did-theory','Separate persistent differences from changes over time',
      block('A before-and-after improvement includes both treatment and background movement',bullets('Warm-up • a second example with better deliveries','Alert stores (D = 1) • stockout rate falls from 14% to 10%','Comparison stores (D = 0) • rate falls from 11% to 9%','How much of the four-point fall might have happened anyway?'),
        'Suppose a supplier improves deliveries for both groups. Stores without alerts improve by two percentage points. If the alert stores would have improved by the same amount without alerts, their rate would have reached 12%. They reached 10%, leaving two points attributable to alerts under that assumption. We follow the same stores in both periods, a balanced panel. Keep the outcome definition and observation windows consistent. What could make the two groups follow different trends even without alerts?')+
      block('Two subtractions remove the group level and the common time change',table(['Group mean','Before','After','Change'],[['Comparison','a','a+c','c'],['Treated','a+b','a+b+c+τ','c+τ'],['Treated − comparison','b','b+τ','τ']], 'Additive mean model: b is a persistent level gap; c is a shared change'),
        'In the illustration, the comparison group starts at a = 11% and the treated group starts b = 3 percentage points higher. Read down the change column. Subtracting the shared change c = −2 from the treated change of −4 leaves τ = −2 points. Now read across the bottom row. The gap shrinks from 3 points to 1, again giving 1 − 3 = −2. The table assumes the same average background change. Individual stores can still move differently.')+
      block('The conventional DiD is the treated change minus the comparison change',formula('DiD = (Ȳ₁,after − Ȳ₁,before) − (Ȳ₀,after − Ȳ₀,before)'),
        'The subscripts identify groups. Follow group 1, the stores that eventually receive alerts, through both periods. Do the same for group 0, the comparison stores. Subtract the second change from the first. A negative difference-in-differences (DiD) means the treated rate fell more or rose less. With stockouts, a signed effect of −2 percentage points translates to a positive reduction of 2 points.'))
    put('identify-att','Identify the missing untreated change for the treated population',
      block('Potential outcomes reveal the comparison that the data cannot show',formula('ATT = E[Yafter(1) − Yafter(0) | D=1]\nMissing quantity: E[Yafter(0) | D=1]'),
        'The average treatment effect on the treated (ATT) compares the same treated stores in the same later weeks under two policies. We observe their rate with alerts. What would their rate have been in those weeks without alerts? The earlier rate gives a starting point if stores did not change behaviour in anticipation. Consistency links the observed rate to the specified policy. The comparison stores must continue usual practice without spillovers from the rollout.')+
      block('The observed difference in changes equals ATT plus untreated-trend bias',formula('DiD = ATT + δ\nδ = E[ΔY(0) | D=1] − E[ΔY(0) | D=0]'),
        'Split the treated group’s observed change into two steps. Move from its baseline to where it would have ended without alerts. Then move from that missing level to its observed outcome with alerts. The second step is the treatment effect. Subtracting the comparison group’s change cancels the first step only if the two groups would have changed equally without alerts. Any remaining difference is δ. The appendix shows the algebra.')+
      block('Parallel trends sets the remaining bias term to zero',formula('E[ΔY(0) | D=1] = E[ΔY(0) | D=0]\nTherefore δ=0 and DiD identifies ATT'),
        'Return to the illustration. If treated stores would also have improved by two points without alerts, their missing rate is 14% − 2 points = 12%. The observed 10% then gives an effect of −2 points. Parallel trends allows the starting levels to differ. Earlier trends and operating history help assess this assumption, but we cannot observe that missing 12% to verify it. Even if the assumption holds, other stores might benefit differently.'))
    put('regression-theory','Express the same contrast through two fitted equations',
      block('The group-by-period interaction recovers the four-cell contrast',formula('Yᵢₜ = a + bDᵢ + cAfterₜ + d(Dᵢ×Afterₜ) + eᵢₜ'),
        'Set both indicators to zero to get the comparison baseline a. Switching D to 1 adds the initial gap b. Now switch After to 1 in each group. Comparisons gain c and adopters gain c + d, so subtracting changes leaves d. Four coefficients for four cells make this model saturated. It fits each cell mean exactly under the same weights, even if parallel trends fails.')+
      block('First differences remove a unit’s persistent level and leave one change',formula('ΔYᵢ = α + βDᵢ + uᵢ\nα = comparison change; β = signed DiD'),
        'Give each store its own starting level. Subtract its before equation from its after equation. Both the starting level and the fixed group term cancel. After rises by one, while D × After rises by D. This leaves a shared change and an extra change for adopters. With the same complete pairs and fixed weights, β equals d. Each store now contributes one change.')+
      block('Controls and weights answer specified questions about changes and populations',bullets('Suppose delays are getting worse on long delivery routes','More adopters than comparison stores use those routes','Would comparing stores on similar routes help?','Whose experience counts more if we weight by store size?'),
        'Suppose stores with slow deliveries would deteriorate faster even without alerts. Comparing stores with similar lead times may help if both groups are represented and their untreated trends would then agree. Choose controls by timing and causal role as in Lesson 8. Priority or exposure weights specify whose experience counts most. Inverse-variance weights give more influence to precise observations under a stated error model.'))
    app='Worked application'
    put('read-data','Build one complete change for each rollout store',
      block('Eight hundred weekly records become fifty complete store changes',table(['Step','Rows / units','Definition'],[['Keep S101–S150, weeks 17–32','800 weekly rows','50 stores × 16 weeks'],['Average within store and period','100 period rows','8 weeks before; 8 after'],['Pair by store ID and subtract','50 changes','After − before'],['Split by future adoption','25 + 25 stores','Fixed group membership']], 'No store is excluded from this balanced rollout panel'),
        'Now use the actual rollout records from the fictional chain. In weeks 17–24 each store contributes 8 × 140 = 1,120 monitored product-days. The same holds in weeks 25–32. With a constant denominator, averaging weekly percentages gives the pooled rate. If exposure varied, a busy week would count more in the pooled rate. The lab checks unique store-week records, eight weeks per window, complete pairs and one baseline record per store.')+
      block('Group membership exists before treatment becomes active',table(['Store group / period','D','After','D×After'],[['Comparison, before',0,0,0],['Adopter, before',1,0,0],['Comparison, after',0,1,0],['Adopter, after',1,1,1]], 'D is the offer field; active equals D×After in this window'),
        'Follow S101 across the boundary. In week 24 it belongs to the adopter group (D = 1), but alerts are off (After = 0). In week 25 only the time indicator changes, so D × After switches from 0 to 1. Coding D as active would erase the adopter label before rollout and make it impossible to estimate the initial gap separately.')+
      block('Each store’s two averages produce the change used by the analysis',table(['Store','D','Before %','After %','Change'],[[x.store_id,int(x.offer),f(x.pre),f(x.post),f(x.change)] for x in v.head(5).itertuples()], 'First five paired stores; changes are percentage points'),
        'S101 records 146 stockout product-days before and 114 after. With 1,120 monitored product-days per period, its change is 100 × (114 − 146) ÷ 1,120 = −2.857143 percentage points. S103 improves too, without alerts. How much did comparison stores change on average? Use all 50 pairs. If a period is missing, flag the incomplete pair before deciding which stores to include.'),app)
    series=r['weekly'];weekly=chart([x['week'] for x in series],{'Later adopters':[x['adopters'] for x in series],'Comparison stores':[x['usual'] for x in series]},'Observed stockout paths before and after the rollout')
    weekly_figure=weekly.split('<div class="table-scroll"',1)[0].replace('exact values follow in the table.','exact weekly values are in the technical appendix.')
    marker=70+600*(25-1)/31
    weekly_figure=weekly_figure.replace('</svg>',f'<line x1="{marker:.1f}" x2="{marker:.1f}" y1="30" y2="250" stroke="#536576" stroke-dasharray="3 4"/><text x="{marker-7:.1f}" y="24" text-anchor="end" font-size="14">Week 25 rollout</text></svg>')
    put('observed-paths','Locate the intervention in the observed history',block('The rollout begins at week twenty-five after distinct starting levels',weekly_figure,
        'Locate week 25, then look left. Was the gap already shrinking in weeks 17–24? Earlier weeks give context for that question. Look right at weeks 25–32 and ask whether deliveries or staffing changed for just one group at rollout. The chart shows observed rates. To estimate where adopters would have ended without alerts, we need a specific assumption about the gap. The appendix lists all 32 weeks.'),app)
    put('calculate','Construct the missing no-alert benchmark from four means',
      block('Comparison stores worsen while adopter stores improve',table(['Group','Before %','After %','Change'],[['Adopters',f(r['adopter_pre']),f(r['adopter_post']),f(r['adopter_change'])],['Comparisons',f(r['comparison_pre']),f(r['comparison_post']),f(r['comparison_change'])]], 'Mean of twenty-five store outcomes per group and period'),
        'Each cell covers 25 × 1,120 = 28,000 monitored product-days. Adopter stockouts fall from 3,845 to 2,908 product-days, a drop of 937. Comparison stockouts rise from 2,900 to 3,247, an increase of 347. Divide each signed change by 28,000 and multiply by 100 to obtain −3.346429 and +1.239286 percentage points. Keeping the same 25 stores in each group gives each store equal weight.')+
      block('Subtracting the background change gives a 4.59-point stockout reduction',formula('Signed DiD = −3.346429 − 1.239286 = −4.585714\nReported reduction = −DiD = 4.585714 points\nNo-alert benchmark = 13.732143 + 1.239286 = 14.971429%'),
        'The comparison stores recorded 347 more stockout product-days. Can we add 347 directly to the adopters’ earlier count? Here we can because each group has 28,000 product-days in each period. Under parallel trends, expect 3,845 + 347 = 4,192 without alerts. We observed 2,908. The estimated 1,284 avoided stockout product-days include both the drop of 937 and the rise of 347 that adopters avoided. With unequal exposure, transfer the change in rates instead.')+
      block('The dashed no-alert path makes the missing comparison visible',counterfactual_figure(r),
        'Trace the dashed line from the adopter baseline. Its slope copies the comparison change, preserving the initial gap of 3.375 percentage points. At the right edge, read down from the inferred 14.97% to the observed 10.39%. This vertical distance estimates the reduction. Each line joins two period averages, so it cannot tell us which week the change began.'),app)
    put('did-regression','Recover the same result through regression',
      block('Four fitted coefficients reconstruct the entire before-and-after table',table(['Coefficient','Value','Meaning'],[['a',f'{d["l10_beta"][0]:.6f}','Comparison before mean'],['b',f'{d["l10_beta"][1]:.6f}','Initial adopter gap'],['c',f'{d["l10_beta"][2]:.6f}','Comparison change'],['d',f'{d["l10_beta"][3]:.6f}','Additional adopter change']], 'Y = a + bD + cAfter + d(D×After)'),
        'The 100 store-period rows give an initial gap b of 13.732143 − 10.357143 = 3.375 percentage points. After rollout the gap reverses to about −1.21 points. The interaction d measures that shift from above to below the comparison rate. Its negative sign reflects the direction of the shift. A fall in stockouts benefits stores, so we report the reduction as −d.')+
      block('Substituting each indicator combination recovers its observed cell mean',table(['Cell','Fitted sum','Predicted %'],[['Comparison before','a','10.357143'],['Adopter before','a+b','13.732143'],['Comparison after','a+c','11.596429'],['Adopter after','a+b+c+d','10.385714']], 'The saturated regression reproduces all four equally weighted means'),
        'For adopters after rollout, stop first at a + b + c. This gives the 14.971429% benchmark under parallel trends. Adding d brings the fitted rate to 10.385714% using unrounded coefficients. Reproducing all four observed means checks the arithmetic. Even a model that fits them perfectly cannot tell us whether an unrelated change affected adopters alone.')+
      block('Regressing fifty store changes produces the same signed effect',formula('ΔŶ = 1.239286 − 4.585714D\nD=0: +1.239286; D=1: −3.346429'),
        'Set D = 0 to predict a rise of 1.24 points. Set D = 1 and the additional fall of 4.59 points turns that rise into a fall of 3.35 points. Both regressions use the same stores and weights. The change regression makes the next question easier to see. How much do individual store changes vary around their group predictions?'),app)
    put('interpret','Use stores as the units of uncertainty',block('Variation across fifty store changes gives the 3.92–5.25 interval',formula(f'SE = √(s²comparison/25 + s²adopter/25) = {d["l10_se"]:.5f}\n95% interval = 4.58571 ± {d["l10_critical"]:.4f} × 0.33178\n= [3.91830, 5.25313] percentage points'),
        'Eight weeks help measure a store’s rate, but the same delivery problem can persist across weeks. Keep the weeks together and calculate the variance of the 25 store changes in each group. Assuming independent stores, divide each variance by 25 and add to obtain the variance estimate for the difference. Welch’s 47.107 degrees of freedom give the t multiplier. The appendix compares this with clustering the 100 period rows by store. Neither approach measures bias from a competing policy.'),app)
    put('diagnostics','Check the comparison and show the adjusted result',
      block('A pre-period placebo compares two windows before alerts began',formula('Early window: weeks 17–20; later window: weeks 21–24\nPlacebo reduction: −0.13571 points\n95% interval: [−1.39189, 1.12047]'),
        'Pretend alerts began in week 21 and repeat the calculation using only weeks 17–24. A negative reduction means future adopters did slightly worse relative to comparisons. The interval includes zero and also a relative improvement of one point. This check could miss a meaningful difference. Even a perfectly stable earlier gap would miss an adopter-only staffing change starting in week 25.')+
      block('Baseline adjustment asks whether starting conditions explain different changes',formula('ΔY = α + βD + γL + ηU + κB + u\nAdjusted reduction −β = 4.00 points\n95% HC1 normal interval: [2.66, 5.34]'),
        'Compare stores with the same delivery lead time in days (L), urban status (U) and stockout rate in weeks 1–8 (B). The model assumes one common adjusted contrast β. Its estimated reduction is 0.59 points smaller than the raw estimate. For a causal reading, check that comparable stores exist in both groups, the model captures how these characteristics predict changes, and untreated trends would agree within profiles. The appendix explains the HC1 uncertainty calculation.')+
      block('Subgroup effects remain attached to their smaller comparison samples',table(['Location','Adopters','Comparisons','Reduction','95% interval'],[['Urban' if x['urban'] else 'Other',x['adopters'],x['comparison'],f(x['value']),f'{x["low"]:.2f}–{x["high"]:.2f}'] for x in depth['subgroups']], 'Separate equal-store comparisons; percentage points'),
        'Only six urban comparison stores estimate the background change for 16 urban adopters. A single unusual change therefore has more influence on the urban benchmark than on the benchmark from 19 other comparison stores. To ask whether alerts work better in urban stores, estimate the difference between the two reductions and its uncertainty. Testing each reduction against zero asks a different question.'),app)
    put('weighted-comparison','Make the weighting target visible before fitting weighted least squares',
      block('Doubling long-lead stores creates an explicit planning-weighted comparison',table(['Group','Sum of weights','Sum of weighted changes','Weighted change'],[[name,f'{w:.0f}',f'{total:.5f}',f'{mean:.5f}'] for name,w,total,mean in zip(['Comparison','Adopter'],d['l10_group_weights'],d['l10_weighted_sums'],d['l10_weighted_changes'])], 'Weight 2 if baseline lead time is at least four days; otherwise weight 1'),
        'Start with one vote per store and give a second vote to each store waiting at least four days for delivery. Nine comparison stores qualify, so their group has 25 + 9 = 34 votes. For adopters the total is 25 + 23 = 48. Divide each weighted sum by its own vote total. The extra votes express a planning priority. They add no independent stores.')+
      block('Weighted least squares reproduces the weighted difference in changes',formula('Weighted mean change = ΣwᵢΔYᵢ / Σwᵢ\nWeighted reduction = 1.234244 − (−3.351935)\n= 4.586178 percentage points'),
        'With D = 0 the fitted change is the weighted comparison mean. With D = 1 it is the weighted adopter mean. Subtract the latter from the former using unrounded values. The priority rule barely moves the reduction here, but it changes whose experience matters and requires parallel trends for that weighted population. Weighting by monitored product-days gives exactly the equal-store result because exposure is constant.'),app)
    put('sensitivity','Translate differential-trend bias into the spending decision',
      block('An unrelated favorable adopter shock would inflate the reported reduction',formula('Let s = a separate favorable adopter change in points\nReduction attributable to alerts = 4.585714 − s\nAccounting saving = 8.4 × (4.585714 − s) − 20'),
        'Suppose a separate staffing programme would have lowered adopter stockouts by one point even without alerts. The no-alert benchmark falls from 14.97% to 13.97%, while the observed outcome stays fixed. The staffing benefit is positive (s = 1), but it lowers the untreated stockout rate (δ = −1). That leaves an estimated alert reduction of 3.585714 points, worth 10.12 currency units per adopter-week after service and holding costs. If alerts themselves prompted staff to act, that response belongs to the total alert effect.')+
      block('The estimated saving disappears just above 2.20 points of unrelated improvement',formula('Break-even reduction = 20 / (140×0.01×6) = 2.380952\nPoint-estimate break-even shock = 4.585714 − 2.380952\n= 2.204762 points'),
        'One percentage point means 140 × 0.01 = 1.4 avoided stockout product-days per store-week. At 6 currency units each, that saves 8.40. Covering the weekly cost of 20 (12 for alerts and 8 for holding stock) takes about 2.38 points. That leaves about 2.20 of the estimated 4.59 points for a competing explanation.',
        'Keep the extra decimals near break-even. At exactly 2.20 points the estimated weekly saving is still 0.04 per adopter. At 2.21 it is a small loss. The threshold tells us which changes would matter. To find out how much staffing really changed, check its timing and coverage.'),app)
    put('act','Complete the expansion recommendation with traceable evidence',block('The rollout supports staged expansion for comparable stores with continued measurement',bullets('Later-adopter reduction: 4.59 points; interval 3.92–5.25','Accounting saving: 18.52 CU per adopter-week','Preserve dates, store IDs and the monitoring basket','Review simultaneous changes and the next target population'),
        'Check the saving directly. The 25 adopters contribute 25 × 8 = 200 store-weeks. At 6 CU each, the estimated 1,284 avoided stockout product-days are worth 7,704 CU. Deduct 200 × 20 = 4,000 CU and divide the remaining 3,704 CU by 200. That gives 18.52 CU per adopter-week, with a 95% interval of 12.91 to 24.13 under the stated assumptions. Would the next stores face the same delivery delays and staffing changes? Use the synthesis exercise to decide which stores to include.'),app)
    next(s for s in c['sections'] if s['id']=='calculate')['body']+='<p><a href="lesson-10-appendix.html#calculation">Follow this calculation further →</a></p>'
    c['memo']='For the 25 adopters in weeks 25 to 32, parallel trends imply a reduction of 4.59 percentage points (95% interval 3.92 to 5.25) and net savings of 18.52 currency units per store-week. Every point explained by an unrelated improvement cuts that saving by 8.40. At about 18.52 ÷ 8.40 ≈ 2.20 points, the estimated saving disappears. Check staffing changes and their timing before expanding.'
    c['question']='Suppose an unrelated staffing change lowered stockout rates by one percentage point at adopter stores alone. What happens to the estimated alert reduction and accounting saving?'
    c['answer']='The extra staff would have prevented some shortages even without alerts. Subtract that one point, leaving 4.585714 − 1 = 3.585714 percentage points attributable to alerts under this assumption. The net saving is about 3.585714 × 8.40 − 20 = 10.12 currency units per adopter-week. Check by subtracting 8.40 from 18.52. If alerts prompted the extra work, keep its benefit in the total effect and count any extra labour cost.'
    c['presentation_points']={'memo':['Later adopters • 4.59 percentage points fewer stockouts','Estimated saving • 18.52 CU per adopter-week','Which stores should join the next stage?'],'question':['Estimated reduction • 4.585714 percentage points','An unrelated staffing change accounts for one point among adopters alone','Each point saves 8.40 CU and alerts cost 20 CU per store-week','How much would alerts alone save?'],'answer':['Subtract one point to get 3.585714 percentage points','8.40 × 3.585714 − 20 = 10.12 CU per adopter-week, rounded','Would you subtract that point if alerts prompted the staffing change?']}
    c['headlines']['memo']=['The memo connects the rollout contrast to a population and spending rule','How would a separate one-point improvement change the rollout recommendation?']

    c['bigger']='Difference-in-differences turns an operating history into an explicit missing comparison. The two subtractions remove persistent levels and a shared change; the untreated-trend argument gives the remaining contrast its causal meaning. Across business settings, keep the population, dates, unit and target weights visible from the raw records to the decision.'
    c['transfer_points']=['Two differences isolate a contrast in changes','The untreated-trend argument determines its causal meaning','Units, dates and target weights carry through to the decision']
    c['code']=CALCULATIONS
    c['technical']=['Follow rollout stores S101 to S150 for weeks 17 to 32. Each contributes eight weeks before week 25 and eight after the rollout begins, with 140 product-days per week. Check each store and week appears once. The 800 records give 100 period means and 50 paired changes. D labels future adopters even before rollout. Only D × After marks an active alert.',
      'Subtract before from after within each store. Comparison stores rose by 1.2393 points and adopters fell by 3.3464. The interaction coefficient is the adopter change minus the comparison change, or −4.5857 points. Report the reduction with the opposite sign. Check l10_counterfactual against the adopter starting rate plus 1.2393 points. Then inspect how adjustment, priority weights and the earlier placebo window change the comparison.',
      'The Welch interval compares 25 store changes in each group. The period regression instead keeps two rows per store. Clustering by store allows the two errors to move together. The CR1 correction counts 50 clusters. The adjusted change regression uses one row per store, HC1 covariance and a normal multiplier. When two intervals differ, check both the model and how it counts independent observations.',
      '1. The rollout comparison suggests a reduction of 4.585714 percentage points (95% interval 3.918300 to 5.253128). Suppose extra staffing would have cut stockouts by two points for adopters alone, even without alerts. Should you add or subtract those points to isolate the alerts?\n2. Each point saves 8.40 CU per adopter-week. Alerts cost 20 CU per adopter-week including holding costs. Find the remaining net saving and its interval, treating the staffing contribution as fixed.\n3. How large a staffing contribution would erase the estimated saving? If management requires a positive lower endpoint, should it expand at two points? What if staffing cut rates by two points for adopters and one for comparison stores? What if both gained two points? If the extra gain for adopters could be anywhere from 1 to 2.5 points, would the estimated saving stay positive throughout?']
    c['extension_code'] = """effect = lesson_result(10)['effect']
points = np.array([effect[k] for k in ['low', 'value', 'high']])
print("Staffing gains in points | net CU per adopter-week [low, estimate, high]")
for adopter_gain, comparison_gain in [(0, 0), (2, 0), (2, 1), (2, 2)]:
    extra_gain = adopter_gain - comparison_gain
    savings = 8.40 * (points - extra_gain) - 20
    print(adopter_gain, comparison_gain, savings.round(2))
# How sensitive is the decision to an unknown extra gain?
for extra_gain in [1, 2.5]:
    net = 8.40 * (points - extra_gain) - 20
    print("Extra points", extra_gain, "Net estimate", round(net[1], 2),
          "Lower endpoint positive?", net[0] > 0)
print("Staffing differences that erase each saving (points)", points - 20 / 8.40)"""
    c['extension_check']=('1. The comparison already credits alerts with any extra improvement in adopting stores. 2. Apply the same correction to each endpoint. 3. Divide the cost by the saving per point. For each scenario subtract the comparison staffing gain from the adopter staffing gain. Which end of the range leaves least credit for alerts? The optional cell runs after the shared setup.',
        '1. Subtract the extra improvement. Of the 4.585714 points attributed to alerts, two would have occurred anyway. That leaves 2.585714 points. The observed stockout counts stay the same.',
        '2. Net saving is 8.40 × 2.585714 − 20 ≈ 1.72 CU per adopter-week. Both endpoints fall by 2 × 8.40 = 16.80 CU, giving a 95% interval from −3.89 to +7.33 CU per adopter-week. The width stays the same because we treated the staffing effect as known. The interval omits uncertainty about that assumption.',
        '3. Alerts need 20 ÷ 8.40 ≈ 2.381 points to cover costs. The estimated saving reaches zero at 4.585714 − 20/8.40 ≈ 2.205 points of extra improvement. The lower endpoint reaches zero sooner, at 3.918300 − 20/8.40 ≈ 1.537 points. At two points, defer expansion under the stricter rule. With staffing gains of two and one, only one point is extra. The lower endpoint becomes 12.91 − 8.40 = 4.51 CU per adopter-week, so the rule permits expansion. Equal gains cancel and restore the original lower endpoint of 12.91 CU. Across extra gains of 1 to 2.5 points, the estimated net saving falls from +10.12 to −2.48 CU per adopter-week. This range compares assumptions. It has no assigned confidence level. Check staffing records in both groups before committing.')
    details=[
      (formula('DiD = E[Yafter(1)−Ybefore(0)|D=1] − E[ΔY(0)|D=0]\nAdd and subtract E[Yafter(0)|D=1]\n= E[Yafter(1)−Yafter(0)|D=1] + E[ΔY(0)|D=1] − E[ΔY(0)|D=0]\n= ATT + δ'),
       'Read the second line as inserting zero. The same missing mean appears once with each sign. Pair its negative copy with the treated after mean to form ATT. Pair its positive copy with the treated baseline to form the untreated change, assuming no anticipation and consistency. Subtracting the untreated comparison change leaves δ alongside ATT. Selecting stores by persistent levels can leave δ at zero. Selecting stores because a temporary crisis is about to end can make δ negative.'),
      (bullets('Assert unique store-week and store-period keys','Verify both period averages before subtracting','Use one-to-one baseline joins and fixed group labels','Sort dates before any alternative grouped diff operation'),
       'The lab pivots on an explicit before/after indicator, avoiding dependence on input order. A grouped diff implementation should first sort by store and time and verify the two dates. A count of two rows alone does not prove one observation at each date when duplicate keys are possible. If logs are used, form the positive complete-pair sample first and use exactly that sample in both descriptive tables and regression.'),
      (formula('Ŷ = 10.357143 + 3.375D + 1.239286After − 4.585714D×After\nΔŶ = 1.239286 − 4.585714D'),
       'Set After to 1 and then to 0 in the first equation and subtract. Both 10.357143 and 3.375D cancel because each store keeps its group label. What remains is the second equation. The 100 period rows have become 50 changes. The same stores and equal weights make the two estimates agree. If a descriptive table drops a different set of nonpositive or missing observations, or uses different weights, it no longer supplies an exact check of the regression.'),
      (formula(f's²comparison = {d["l10_variances"][0]:.6f}; s²adopter = {d["l10_variances"][1]:.6f}\nSE² = s²comparison/25 + s²adopter/25\nν = (v₀+v₁)² / (v₀²/24+v₁²/24) = {d["l10_df"]:.6f}\nwhere vⱼ=s²ⱼ/25; t₀.₉₇₅,ν = {d["l10_critical"]:.6f}'),
       'These are sample variances of store changes, using divisor 24 within each group. The interval is estimate plus or minus the t multiplier times SE. There are fifty independent store units under this sampling model. Additional weekly observations can improve each store-period measurement, but do not create independent policy assignments.'),
      (formula('Cluster score sᵢ = Xᵢ′eᵢ for each store’s two rows\nV = (X′X)⁻¹(Σᵢsᵢsᵢ′)(X′X)⁻¹ × (50/49)×(99/96)\nCluster CR1 SE(d) = 0.333468\nFirst-difference HC1 SE(β) = 0.331779'),
       'First combine the two rows of each store into one score. Taking the outer product after adding the rows retains cross-products between the before and after residual contributions. Summing over stores assumes independence across stores. The CR1 correction G/(G−1) × (N−1)/(N−K) uses 50 clusters, 100 rows and four coefficients. HC1 on changes uses 50/(50−2). These corrections explain the small difference in standard errors. The main interval uses Welch’s t method.'),
      (table(['Term in change regression','Coefficient'],[[name,f'{value:.6f}'] for name,value in zip(['Intercept','D','Delivery days L','Urban U','Baseline rate B'],d['l10_controlled'])], 'Same fifty changes; HC1 covariance'),
       'The adjusted treatment coefficient is −3.997935. The HC1 normal interval for its negative is [2.657488,5.338382]. Baseline rate comes from weeks 1–8, before either evaluation window. This additive model allows changes associated with the recorded starting variables and imposes a constant adjusted D contrast. A conditional parallel-trends argument and a suitable model are needed for its causal interpretation.'),
      (formula('wᵢ = 2 if baseline delivery lead time ≥4; otherwise 1\nΔ̄ⱼ,w = ΣDᵢ=j wᵢΔYᵢ / ΣDᵢ=j wᵢ\nWLS minimizes Σᵢwᵢ(ΔYᵢ−α−βDᵢ)²'),
       'With an intercept and a binary D, the normal equations set the two fitted values equal to the group weighted means. The signed coefficient is their treated-minus-comparison difference. Priority weights, exposure weights and inverse-variance weights have different motivations. Fix baseline target weights before the intervention; post-treatment weights can change with treatment and alter the comparison. This example reports a weighted point contrast rather than borrowing the unweighted interval.'),
      (formula('βlog = Δmean(log Y|D=1) − Δmean(log Y|D=0)\nexp(βlog) = (GM₁,after/GM₁,before) / (GM₀,after/GM₀,before)\nExact proportional contrast = 100[exp(βlog)−1]\nIllustration: βlog=−0.179 gives −16.39%, approximately −17.9%'),
       'GM is the geometric mean, obtained by exponentiating the mean log. The approximate conversion 100β is accurate only for sufficiently small magnitudes; label it as an approximation. These quantities are not automatically ratios of arithmetic means. A causal interpretation on the log scale requires an appropriate parallel-trends argument for untreated log outcomes, which is not implied by parallel trends in levels. The −0.179 value is an illustrative conversion of the original deck’s displayed coefficient, not the retail estimate.'),
      (formula(f'Use log(after store mean) − log(before store mean)\nComparison geometric ratio: {d["l10_geometric_ratios"][0]:.6f}\nAdopter geometric ratio: {d["l10_geometric_ratios"][1]:.6f}\nRatio of ratios = {d["l10_log_ratio"]:.6f}; proportional contrast = {100*(d["l10_log_ratio"]-1):.2f}%'),
       'Average the eight weekly rates first, then take the log of each positive period mean. All 50 stores qualify. Subtracting logs turns a ratio into a difference. Exponentiating the group average gives a geometric mean ratio. A comparison ratio above one signals deterioration and an adopter ratio below one signals improvement. Dividing those ratios measures proportional change. The accounting rule needs percentage points because it prices avoided product-days.'),
      (table(['Specification','Exposure definition','Coefficient meaning'],[['ΔY = α+βx+u','Fixed baseline exposure x','Outcome change per unit of x'],['ΔY = α+βΔx+u','Exposure change after−before','Outcome change per unit of Δx']], 'Two continuous-exposure formulations; neither is fitted to an invented retail dose'),
       'A baseline-dose-by-After interaction in levels becomes the first equation after differencing. Differencing a level model with a time-varying exposure can produce the second. Define the units, timing, functional form and comparison argument before interpreting either coefficient as an effect gradient. The binary rollout does not record continuous alert intensity, so no continuous-dose effect is claimed.'),
      (formula('Signed contrast = ATT + δ\nA separate favorable adopter shift s implies δ=−s\nTrue policy reduction in this scenario = observed reduction − s\nBreak-even s = 4.585714 − 20/8.4 = 2.204762'),
       'The scenario shifts the effect attribution, not the observed table. At s=1 the attributed reduction is 3.585714 and the saving is 10.12. At the break-even value the point-estimate saving is zero. This calculation does not estimate the probability or size of the competing shock. Its purpose is to turn an identifying assumption into a concrete management question about simultaneous operations.')
    ]
    refs='<p>Further reading: <a href="https://www.jonathandroth.com/assets/files/roth_pretrends_testing.pdf">Roth: pre-trend diagnostics and pretesting</a>. Related lessons: <a href="lesson-7.html">potential outcomes and assignment</a>; <a href="lesson-8.html">choosing controls by causal role</a>; <a href="lesson-4.html">log transformations</a>.</p>'
    c['appendix_extra']='<section id="did-worked"><h2>Trace identification, estimation and extensions</h2>'+''.join(block(t,vis,note) for t,(vis,note) in zip(DETAIL_TITLES,details))+refs+'</section>'
    c['appendix_extra']+='<section id="weekly-values"><h2>Inspect the complete observed weekly series</h2>'+table(['Week','Adopters %','Comparison %'],[[x['week'],f(x['adopters']),f(x['usual'])] for x in series], 'Observed rollout-cohort means; weeks 17–24 and 25–32 form the main contrast')+p('Each weekly value averages twenty-five stores in its group. The vertical marker in the main chart identifies week 25. These are observed paths, not the constructed counterfactual line used in the two-period diagram.')+'</section>'
    return c

"""Audience cues paired with the existing lesson prose, never a second deck.

The build embeds these cues in the relevant reading block. Presentation mode
uses the cues on screen and that block's original paragraphs as teaching notes.
"""
from html import escape
import re


def outline(points,kind='outline'):
    assert 1 <= len(points) <= 5
    assert all(len(point.split()) <= 25 for point in points),points
    return '<template data-slide-'+kind+'><ul>'+''.join('<li>'+escape(point)+'</li>' for point in points)+'</ul></template>'


def annotate_sections(html,points):
    def add(match):
        key=match.group(1)
        return match.group(0)+(outline(points[key]) if key in points else '')
    return re.sub(r'<section[^>]*\bid="([^"]+)"[^>]*><h2>.*?</h2>',add,html)


def lesson_points(n,r):
    f=lambda x:f'{x:.2f}'
    if n==1:
        main=dict(
            brief=['Proposed action: replenishment alerts','First decision: establish the scale of stockouts','Deliverable: a reconciled baseline and repair log'],
            **{'read-data':['20 products × 7 days = 140 product-days','One row: one store in one week','Unique key: store_id + week'],
            'calculate':[f"{r['raw']:,} exported rows → {r['clean']:,} store-weeks",f"Remove {r['duplicates']} duplicates; recover {r['flagged']} flagged counts",'Keep genuine zeros and record every repair'],
            'interpret':[f"{r['total_stockouts']:,} stockout product-days out of {r['total_exposure']:,} monitored",f"Observed rate {f(r['rate'])}% against a 10% limit",'How many stockout product-days exceeded the allowance?'],
            'act':['Hand over the cleaned data, definitions, and repair log','Join store attributes without multiplying weekly rows','Next: locate the largest service burdens'],
            'memo':[f"{r['clean']:,} store-weeks × 140 checks = {r['total_exposure']:,} product-days",f"{r['total_stockouts']:,} stockouts ÷ {r['total_exposure']:,} checks ≈ {f(r['rate'])}%",'The limit is 10% of product-days'],
            'big-picture':['A useful metric starts with a measurement agreement','Define the count, opportunities, and decision','A shared baseline lets teams compare evidence'],
            'question':['One more store-week adds 140 checks to the original 168,000','The new count is blank. The original count was 21,407.','Could any count from 0 to 140 bring the combined rate down to 10%?'],
            'answer':['Even with zero new stockouts, 21,407 ÷ 168,140 ≈ 12.73%','The chain exceeds 10% even in the best case','Flag the blank and verify the count before updating the rate'],
            'truth':['Remove 12 duplicate rows from the 1,212 exported rows','Use the ledger to repair 8 blanks and 4 negative counts','Check every store-week against the original records']})
        technical=[['Identify each report by store ID and week','20 products × 7 days = 140 product-days','A valid count is a whole number from 0 to 140'],['Remove verified copies and match the ledger by store and week','Replace only the flagged counts','Check for 1,200 distinct keys and 168,000 product-days'],['1,200 reports × 140 checks = 168,000 product-days','In a pooled rate, how much weight should 70 checks get relative to 140?'],[
            'Store A has 14 stockouts in 280 product-days, B has 28 in 140',
            'Give each store equal weight. Does the mean meet a 10% limit?',
            'Pool all product-days. Does the decision change?',
            'Which measure describes the risk on a randomly chosen product-day?']]
    elif n==2:
        main=dict(brief=['Decision: where should operations investigate first?','Use all 150 baseline store profiles','Deliverable: a review shortlist with operating context'],
            **{'read-data':['Average eight weekly rates within each store',f"Mean: {f(r['mean'])}%; median: {f(r['median'])}%",f"Middle half: {f(r['q1'])}%–{f(r['q3'])}%"],
            'calculate':['Usual delivery time • 2 to 3 days or 4 to 5 days','Mean rate • how often were products missing?','Share above 10% • how many stores in every hundred missed the limit?'],
            'interpret':['Chain average across weeks • 12.38% to 12.98%','Could a steady chain average hide a gap between groups?','Compare long and short waits within each week'],
            'act':['Use the five highest store rates to plan visits','Ask which products ran out and when deliveries arrived','How much could a smaller audit tell us about all 150 stores?'],
            'memo':[f"Baseline mean: {f(r['mean'])}%",'Report the spread, group coverage, and store IDs','Direct attention to the observed service burden'],
            'big-picture':['Averages summarize; distributions guide resource allocation','Count how many stores miss the target','Consider both frequency and severity'],
            'question':['79 of 150 stores usually wait four or five days','78 of those 79 stores exceed the 10% limit','What does dividing 78 by 150 tell us? What does 78 divided by 79 tell us?'],
            'answer':['78 of 150 • 52% of all stores have long waits and miss the limit','78 of 79 • about 99% of long-wait stores miss the limit'],
            'truth':['Above 10% • 78 of 79 long waits and 52 of 71 short waits','How many stores need review across both groups?','Why would averaging the two percentages give a different answer?']})
        technical=[['Eight weeks × 140 product-days = 1,120 checks per store','How many rates should enter the store ranking?'],['79 stores have long waits','78 exceed the 10% limit and one meets it','What is the mean of 78 ones and a zero?'],['All 150 stores reported in weeks 1 to 8','Can we count exactly how many missed the target?','What changes if we audit only 30 stores next time?'],[
            '30 visits for 150 stores • visit each store strictly above the cutoff',
            'Stores above each limit (long waits + short waits)',
            '10% (78 + 52)  •  12% (66 + 22)  •  15% (28 + 1)',
            '1. Which is the lowest limit you can cover?',
            '2. Two stores are exactly at 15%. Include both. How far does the share flagged rise? Who gets a visit?']]
    elif n==3:
        main=dict(brief=['Decision: is a 30-store audit informative enough?','Fresh shelf checks in week 16','Compare the estimated rate with the 10% target'],
            **{'read-data':['Week 16 • 30 stores × 140 checks = 4,200 checks','S030 • 21 stockout product-days out of 140','Which observations share a delivery schedule?'],
            'calculate':[f"Mean of 30 store rates • {f(r['mean'])}%",f"Spread across stores • SD of {f(r['sd'])} percentage points",f"Estimated spread of audit means • SE of {f(r['se'])} percentage points"],
            'interpret':[f"95% interval for the mean • {f(r['low'])}% to {f(r['high'])}%",'How far is the lower endpoint above the 10% limit?','S030 recorded 15%. Should that worry us?'],
            'act':['Keep the 30 store IDs for follow-up','Would more checks change the decision to investigate?','Return to weeks 1 to 8 to study differences between stores'],
            'memo':[f"Week-16 audit: {f(r['mean'])}% stockouts",f"95% interval: {f(r['low'])}%–{f(r['high'])}%",'Proceed with investigating replenishment'],
            'big-picture':['Information has value when it changes an action','Compare uncertainty with the decision threshold','Choose sample size for the decision at hand'],
            'question':['For the standard error, count stores or product-days?'],
            'answer':['Use 30 store rates for the approximate standard error','Checks within a store share staffing and deliveries'],
            'truth':[f"Audit mean {f(r['mean'])}% • Expected rate {f(r['truth'])}%",f"Approximate 95% interval • {f(r['low'])}% to {f(r['high'])}%","Where do the expected rate and the 10% limit fall?"]})
        technical=[['30 stores selected without replacement','140 fresh product-day checks per store','Target • mean expected store rate in week 16'],['Calculate the SD of 30 store rates','Divide by √30 for the approximate SE','Why does the t multiplier use 29 degrees of freedom?'],['A new audit can select different stores','A fresh check can also change a selected store’s count','Which variation would remain if we visited all 150 stores?'],[
            '1. Choose 30 or 60 stores for an SE of at most 0.50 percentage points',
            'Use 3.44 ÷ √n points. Does doubling visits halve the SE?',
            '2. All 150 stores get 140 fresh checks each. Can the mean vary?',
            'Compare reusing all 150 counts with resampling 30 rates with replacement.']]
    elif n==4:
        main=dict(brief=['Decision: how does delivery time relate to stockout pressure?','Return to the same 150 baseline stores','Fit a line; inspect predictions and residuals'],
            **{'read-data':['150 stores, one stockout rate per store for weeks 1 to 8','Delivery times range from two to five days','Do the group means rise by the same amount each day?'],
            'calculate':[f"Intercept • {f(r['intercept'])}%",f"Slope • {f(r['slope'])} percentage points per extra day",'Which is safer to interpret, a prediction at four days or at zero?'],
            'interpret':['S002 and S003 both wait three days','Their rates are 9.02% and 14.20% against a fitted 11.81%','Which store sits above the line? By roughly how much?'],
            'act':['Check the larger positive misses first','Ask about promotions and replenishment schedules','Should city and nonurban stores share one benchmark?'],
            'memo':[f"Fitted slope: {f(r['slope'])} points per delivery day",'Use the relationship to describe operating pressure','Add store context to the next comparison'],
            'big-picture':['Explain the model in business units','Trace a prediction for a recognizable store','Add complexity to answer a concrete question'],
            'question':['Positive residual and positive slope: what does each mean?'],
            'answer':['Residual: this store’s actual rate exceeds its prediction','Slope: fitted rates rise with delivery time'],
            'truth':['One more day adds 1.40 percentage points outside cities and 1.70 in cities',f"Fitted slope across stores • {f(r['slope'])} points per day",'What else might differ between stores with different waits?']})
        technical=[['One row per store for weeks 1 to 8','For a four-day store the row of X is [1, 4]','What does the first column contribute?'],['Multiply X by the fitted coefficients','Subtract each fitted value from its observed rate','Why square those differences before adding them?'],['RMSE uses 150 stores in the denominator','The residual standard deviation uses 148','Where did the other two degrees of freedom go?'],[
            '1. Four days • observed 13.14%, fitted 13.43%. Find observed minus fitted.',
            '2. Mean residuals in percentage points for waits of 2, 3, 4 and 5 days',
            'Line (+0.04, +0.10, −0.29, +0.16) • Curve (−0.08, +0.20, −0.19, +0.07)',
            'Where does the curve help? Training RMSE falls from 1.605 to 1.602 points. Switch?',
            '3. Errors (+2, −2) or (+1, −1) points. Compare the means and RMSEs.']]
    elif n==5:
        main=dict(brief=['Decision: compare stores with different operating conditions','Add location, demand, and promotion exposure','Allow delivery slopes to differ by location'],
            **{'read-data':['Same baseline outcome and 150 stores','Inputs: lead time, location, demand, promotion share','Define indicator codes and reference values'],
            'calculate':['Interaction: lead × urban','Nonurban slope: b₁; urban slope: b₁ + b₅','Specify every input before calculating a profile'],
            'interpret':['Hold demand and promotion share fixed','Change delivery time and location','Compare the resulting predicted rates'],
            'act':['Use profiles to make the comparison concrete','Investigate stores above their fitted benchmark','Next: test predictions on later observations'],
            'memo':[f"Nonurban slope: {f(r['rural_slope'])} points/day",f"Urban slope: {f(r['urban_slope'])} points/day",'Compare fully specified operating profiles'],
            'big-picture':['“Holding other factors fixed” needs an explicit comparison','Show the inputs and predicted outcomes','Use operating context to explain the model'],
            'question':['Why does the urban delivery slope include two coefficients?'],
            'answer':['For urban stores, both lead and lead × urban change','Add the main delivery slope and the interaction coefficient','For nonurban stores, the interaction is zero'],
            'truth':['Urban minus nonurban slope • 0.30 percentage points per day in the simulation','Estimated difference • 0.23 with a 95% interval from −0.09 to 0.54','Does this interval rule out equal slopes?']})
        technical=[['150 store profiles from the same eight weeks','Fix the demand index at 100 and promotion share at 0.25','Compare urban and nonurban stores at the same wait'],['For a four-day store, lead × urban is 0 or 4','Which two terms change when the location flag switches on?'],['Two new stores share the same profile. Will their actual rates agree?','Which interval should be wider, one for the mean or one for a single store?'],[
            'Urban minus nonurban gap at equal demand and promotion share',
            '1. At three days 1.682 points, at four days 1.910. Centre at four. What gap follows at five?',
            '2. Find the daily change and its 95% interval using ±1.96 × 0.161 points per day',
            '3. Equal slopes p = 0.156 • Identical lines p < 0.001',
            'At 5%, can we ignore location? Can we conclude the gap grows?']]
    elif n==6:
        main=dict(brief=['Decision: which stores need attention next week?','Use information available before the week begins','Choose a procedure through validation'],
            **{'read-data':['One store-week is one forecast case','Inputs must be known at the forecast date','Target: next week’s stockout rate'],
            'calculate':['First fit • weeks 3 to 7','Validate in two-week rounds from week 8 to week 13','Refit through week 13 and test on weeks 14 to 16'],
            'interpret':[f"Final test RMSE: {f(r['rmse'])} points",'Read error in the same units as the operating target','Judge forecast usefulness on later weeks'],
            'act':['Build a review queue from predicted stockout risk','Track forecast errors as new weeks arrive','Next: test whether alerts improve outcomes'],
            'memo':['Keep training, validation, and test periods separate',f"Final RMSE: {f(r['rmse'])} points",'Use forecasts to prioritize attention'],
            'big-picture':['Prediction turns available information into a planning rule','Validate the rule where it will be used','A useful forecast still needs an effective action'],
            'question':['Can next week’s realized demand be used in today’s forecast?'],
            'answer':['Use only information available at prediction time','Use the planned demand forecast, not future realized demand'],
            'truth':['Example • Demand forecast 100, actual demand 110','Each extra index unit adds 0.0005 to stockout probability','Which value was available before the week began?']})
        technical=[['150 stores, one forecast per store each week','Which inputs for week 8 were available at the end of week 7?'],['Fit on weeks 3 to 7, then score weeks 8 and 9','Expand the training window and repeat','Pool 900 squared errors before taking the square root of their mean'],['Weeks 14 to 16 yield 450 forecasts from 150 stores','Why might errors from the same store move together?'],[
            '1. Validation RMSE on 900 store-weeks • 2.7798 points with last week’s rate, 2.7892 without',
            'Drop the costly input if the increase is at most 0.02 points. What about 0.005?',
            'Weeks 12–13 alone score 2.6895 vs 2.7128. Does every window pass 0.02?',
            '2. Can you use week 8 results for week 9 at the end of week 7?',
            '3. Weeks 14 to 16 are already scored. Alerts start in week 17. Where can we test without alerts?']]
    elif n==7:
        main=dict(brief=['Decision: do alerts improve service enough to cover their cost?','Randomly offer alerts to 25 of 50 pilot stores','Compare eight-week store averages'],
            **{'read-data':['Unit of assignment: store','Follow-up: weeks 17–24','Weekly cost: 6 CU per stockout product-day + 20 CU for alerts'],
            'calculate':[f"Estimated reduction: {f(r['effect']['value'])} percentage points",f"95% interval: {f(r['effect']['low'])}–{f(r['effect']['high'])} points",'Compare groups created by random assignment'],
            'interpret':['One percentage point saves 8.40 CU per store-week','Break-even reduction: 20 ÷ 8.40 = 2.38 points',f"Estimated weekly saving: {f(r['savings']['value'])} CU per store"],
            'act':['Fund a measured next phase','Track implementation, staff effort, and inventory','Keep the same service and cost definitions'],
            'memo':[f"Pilot reduction: {f(r['effect']['value'])} points",f"Estimated saving: {f(r['savings']['value'])} CU per store-week",'Expand in stages and keep measuring'],
            'big-picture':['Evaluation asks what changes because the business acts','Random assignment supplies the policy comparison','A cost threshold turns the effect into a spending decision'],
            'question':['Why must the break-even reduction exceed zero?'],
            'answer':['Alerts cost 20 CU per store-week','Service savings must cover that cost','Break-even improvement: 2.38 percentage points'],
            'truth':[f"Expected reduction • {f(r['truth'])} percentage points",f"Both simulated outcomes for each store • {f(r['depth']['ate'])} points",f"Observed groups • {f(r['effect']['value'])} points. Which result changes if we redraw only the lottery?"]})
        technical=[['25 offers and 25 controls, each tracked for eight weeks','How many times does each store enter the lottery?'],['Subtract the offered mean from the usual-practice mean','Use a Welch interval across store averages'],['Add the two group variances of the means, then take the square root','95% reduction interval • 2.3552 to 4.6162 percentage points','Does the interval clear the 2.381-point break-even threshold?'],[
            'Fee rises to 22 CU plus 8 CU holding cost per offered store-week',
            'Each percentage point saves 8.40 CU per offered store-week',
            'Estimated reduction 3.485714 points • 95% interval 2.3552 to 4.6162',
            'Find the net saving and its interval. What fee breaks even at the estimate?',
            'Which whole-CU fee keeps the lower endpoint positive? Assume unchanged service.']]
    elif n==8:
        main=dict(brief=['Decision: what can voluntary adopters teach us?','Reconstruct selection before estimating an effect','Deliverable: a comparison design and target population'],
            **{'read-data':['Cohort: S051–S100; adoption starts in week 17','Starting conditions affect adoption and later stockouts','Build comparisons from pre-policy characteristics'],
            'calculate':['Compare adopters and nonadopters within delivery groups','Keep both options represented in each group','Calculate usual rate − adopter rate'],
            'interpret':['Target: all 50 stores in this cohort','Weight each group by its share of those stores',f"Delivery-standardized reduction: {f(r['standardized'])} points"],
            'act':['Record eligibility, timing, outcome, and target population','Name the starting conditions behind selection','Carry the design into the fuller adjustment'],
            'memo':['Managers chose whether to adopt alerts',f"Common delivery mix • {f(r['standardized'])} percentage points fewer stockouts among adopters",'Who could stand in for a store waiting five days?'],
            'big-picture':['Choose controls from the order of business events','Connect operating knowledge with the statistical comparison','Define the target before calculating the final estimate'],
            'question':['Delivery time can influence both sign-up and shortages','Alerts can trigger emergency orders that prevent shortages','Which variable would you hold fixed to estimate the total effect?'],
            'answer':['Compare stores with similar starting delivery times','Keep the benefit that flows through emergency orders','Also check location, earlier shortages and overlap'],
            'truth':['Baseline rates • 12.78% for future adopters and 11.25% for others','Does grouping by delivery time guarantee similar starting rates?']})
        technical=[['50 stores choose whether to adopt','Use one follow-up average per store for weeks 17 to 24'],['Subtract adopter rates from nonadopter rates within each delivery group','Weight the two gaps by the target group’s delivery mix'],['Can a narrow interval rule out an unmeasured common cause?','Check the graph before interpreting precision'],[
            'Nonadopter minus adopter rates • long waits 3.31101 points, short waits 2.06278 points',
            'Compare 18 long waits in 50 stores with 6 in 24 nonadopters',
            'What share breaks even? Would 7 long waits in 24 clear it?',
            'Each point saves 8.40 CU. Subtract 20 CU per store-week. Round only the final savings.',
            'Which mix should guide expansion?']]
    elif n==9:
        main=dict(brief=['Decision: estimate the gain for all 50 voluntary-cohort stores','Predict both policy options for the same stores','Average the paired reductions over the spending population'],
            **{'read-data':['One analysis row per voluntary-cohort store','Outcome: average rate in weeks 17–24','Starting fields: delivery, location, baseline rate'],
            'calculate':['Fit adoption, starting characteristics, and interactions','Copy each store: set adoption to zero, then one','Subtract the predictions; average across target stores'],
            'interpret':[f"All-store adjusted reduction: {f(r['estimate'])} points",f"Adopter-target reduction: {f(r['att'])} points",'Match the reported average to the proposed rollout'],
            'act':['Match adopters to similar nonadopters','Compare estimates for the same adopter population','Inspect actual matches and model specifications'],
            'memo':[f"All-store estimate: {f(r['estimate'])} points",f"Adopter estimate: {f(r['att'])} points",'Carry the target and calculation into the budget decision'],
            'big-picture':['An average effect belongs to a named population','Two predictions per store make the comparison visible','Changing the rollout mix can change the average gain'],
            'question':['Which model average belongs beside the matching estimate?'],
            'answer':['Average model reductions for the retained adopters','Check which adopters found a match','For expansion, focus on current nonadopters'],
            'truth':[f"All 50 stores • expected {f(r['truth'])} percentage points, regression {f(r['estimate'])}",f"26 adopters • expected {f(r['truth_att'])} points, regression {f(r['att'])}",f"Matching gives {f(r['matching_att'])} points for adopters. Which benchmark applies?"]})
        technical=[['26 adopters and 24 nonadopters, each observed for eight weeks','Average weeks 17 to 24 within each store','Which earlier weeks supply the baseline rate?'],['Predict each store twice, with and without alerts','Subtract the alert rate from the usual rate','Whose differences belong in the average?'],['All 50 predictions share seven fitted coefficients','Average the contrast rows before applying the HC1 covariance matrix','Which sources of bias could a narrow interval still miss?'],[
            '18 of 26 adopters matched to 10 distinct controls',
            'Mean control minus adopter rate across 18 pairs is 2.669 percentage points',
            'S064 and S060 each appear three times. Only S064’s rate was overstated by one point.',
            'Correct S064 with pairs fixed. How far does the matched estimate move?',
            'The model for these adopters moves from 2.980 to 2.933 points. Does the gap narrow?']]
    else:
        main=dict(brief=['Decision: what improved beyond the network’s existing trend?','25 selected adopters; 25 comparison stores','Compare before-and-after changes'],
            **{'read-data':['Cohort: S101–S150; rollout starts in week 25','Before: weeks 17–24; after: weeks 25–32','Keep one before value, after value, and change per store'],
            'calculate':['Calculate each group’s change','Reduction = comparison change − adopter change',f"Estimated reduction: {f(r['effect']['value'])} percentage points"],
            'interpret':['Use the comparison trend to construct the missing path','Judge parallel trends using history and operating knowledge','Read the effect together with its uncertainty'],
            'act':['Combine pilot, voluntary-adoption, and rollout evidence','Retain each study’s target population and comparison','Use the common cost rule to plan the next phase'],
            'memo':[f"Rollout reduction: {f(r['effect']['value'])} points",f"Estimated weekly saving: {f(r['savings']['value'])} CU per store",'Recommend a measured expansion with clear review criteria'],
            'big-picture':['A useful recommendation connects measurement, prediction, and evaluation','Combine evidence around the same business decision','State the next action and how it will be reviewed'],
            'question':['Why does before-and-after improvement differ from the policy reduction?'],
            'answer':['Comparison stores changed over the same period','Subtract their movement from the adopter movement','Use that trend to construct the no-rollout benchmark'],
            'truth':[f"Expected reduction for 25 adopters • {r['truth']:.3f} points",'Both simulated paths • 4.600 points',f"Using comparison stores • {r['effect']['value']:.4f} points"]})
        technical=[['Weeks 17 to 24 and 25 to 32 • 140 product-days per week','Pair each store’s two averages before taking the change','Which indicator marks an active alert in week 25?'],['Calculate four group-period means','Recover the same contrast from store-level changes'],['The change analysis uses 25 stores per group','The period regression uses 100 rows from the same 50 stores','Why cluster both rows for each store together?'],[
            'Estimated reduction 4.585714 percentage points • 95% interval 3.918300 to 5.253128',
            '1. Extra staffing alone saves adopters two points. What remains for alerts?',
            '2. Each point saves 8.40 CU. Subtract 20 CU per adopter-week.',
            '3. Expand only if the lower endpoint is positive. Do we expand?',
            'Compare staffing gains of 2 vs 1 and 2 vs 2 points. What if the extra gain ranges from 1 to 2.5?']]
    appendix=dict(zip(['data','calculation','uncertainty','extension'],technical))
    appendix.update({'generation':[
        'Alerts start in week 17 for pilot and voluntary participants, week 25 for rollout participants.',
        'Each active store pays 12 CU for alerts plus 8 CU for extra stock each week.',
        'In this example, a draw below 0.150 means a stockout without alerts. With alerts the cutoff falls to 0.108.',
        'Which stockouts disappear? Test the same draws under both policies (0.120, 0.080 and 0.108).'],
        'known-answer':main['truth']})
    return main,appendix


EXTRA_POINTS={
    'probability':['Add probabilities for distinct counts. For a continuous measure, find the area under its density curve.','A loss of 6 CU with probability 0.15 and zero otherwise costs 0.90 CU on average.','Which probabilities come from observed frequencies? Which come from the model?'],
    'inference-details':['Match the test to the observation structure','Unbiasedness asks whether estimates average to the target. Consistency asks whether they converge to it as samples grow.','Compare efficiency by asking which unbiased estimator varies less across samples of the same size.'],
    'regression-details':['Derive coefficients from the same store profiles','Read curvature through the predicted curve or marginal association','Return log predictions to the intended business scale'],
    'multiple-regression-details':['Solve least squares using the specified design matrix','Distinguish a fitted mean from an individual prediction','Read coefficient changes against their held-fixed variables'],
    'prediction-details':['Penalties balance fit and model complexity','Scale and tune inside the training process','Keep validation and final evaluation separate'],
    'potential-outcomes':['Each store has two potential policy outcomes','Only the assigned path is normally observed','Use known outcomes to check the stated target'],
    'graph-details':['Block common-cause paths','Keep mediating paths when estimating the total effect','Conditioning on a collider can create a misleading comparison'],
    'matching-details':['Choose the similarity rule and target population','Track exclusions and reused comparison stores','Resolve numerical ties by the lowest store ID'],
    'did-details':['First differences recover the two-period contrast','Preserve the store as the independent unit','State the weighting rule and trend model']}


GENERATION_REVEAL=[
    '0.080 falls below both cutoffs. The product runs out either way.',
    'Alerts prevent stockouts at 0.120 and 0.108. Only draws strictly below the cutoff count as stockouts.',
    'With uniform draws, the chance of preventing a stockout is 0.150 − 0.108 = 0.042, or 4.2%.',
    'Over 140 product-days, expect 140 × 0.042 = 5.88 fewer stockout product-days per store-week.']

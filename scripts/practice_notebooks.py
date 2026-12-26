"""Readable worked cells, separate unfinished tasks, and executed answer notebooks."""
import ast,contextlib,io,json,re
from html import escape
from course_practice import WORK,TASKS,evidence
from python_walkthrough import PracticeGuide, nbcode

def md(id,text):
    # Narrow notebook viewers reserve a gutter for the execution number.
    # Break long prose expressions at operations without adding characters
    # to the text students copy. Never touch executable or output cells.
    def small_code(value):
        value = re.sub(r'(?<=[\w\]\)])(?=[.\[])|(?<=[,(@=])(?=[^\s)])', '<wbr>', value)
        return '<code style="white-space:pre-wrap;overflow-wrap:anywhere">'+value+'</code>'
    if id.startswith(('stage-note-', 'p-')):
        text = re.sub(r'\x60([^\x60\n]+)\x60',
                      lambda m:small_code(escape(m[1])) if len(m[1])>=25 else m[0], text)
    text = re.sub(r'<code>([^<\n]{25,})</code>', lambda m:small_code(m[1]), text)
    text = re.sub(r'<table><caption>.*?</tbody></table>',
                  lambda m:'<div style="max-width:100%;overflow-x:auto">'+m[0]+'</div>', text, flags=re.S)
    return dict(cell_type='markdown',id=id,metadata={},source=text.splitlines(keepends=True))

def code(id,text,count=None,output='',hidden=False):
    return dict(cell_type='code',id=id,metadata={'jupyter':{'source_hidden':True}} if hidden else {},
                source=text.splitlines(keepends=True),execution_count=count,
                outputs=[dict(output_type='stream',name='stdout',text=output.splitlines(keepends=True))] if output else [])

def split_steps(source):
    """Keep exact bytes and top-level syntax intact; divide at comment-led stages."""
    lines=source.splitlines(keepends=True);tree=ast.parse(source)
    occupied=set()
    for node in tree.body:
        occupied.update(range(node.lineno+1,node.end_lineno+1))
    starts=[0]
    for i,line in enumerate(lines):
        if i and line.startswith('# ') and (i+1) not in occupied and i-starts[-1]>=4:
            starts.append(i)
        elif i and i-starts[-1]>=14 and (i+1) not in occupied and line.strip():
            starts.append(i)
    starts.append(len(lines))
    return [''.join(lines[a:b]) for a,b in zip(starts,starts[1:]) if b>a]

def title_for(part,i):
    first=part.splitlines()[0]
    return first[2:] if first.startswith('# ') else f'Calculation stage {i}'

# Each prompt is paired with the calculation directly below it.
STAGE_GUIDES = {
    1: [
        ("Which rows count twice?",
         "Expect eight weeks for each of 150 stores. Compare `len(raw)` and `len(clean)`. Why check the full list of store-week keys as well?",
         "Removing 12 exact copies leaves 1,200 rows. A missing week and a second report for a different week could cancel in that total. The key check catches both. If two reports for the same week give different counts, check the original records before choosing one."),
        ("Which counts need evidence?",
         "Would a zero trigger a repair? After this cell, inspect `flag.sum()` and `clean.loc[flag, key]`. Do this before the next cell sorts and renumbers the rows.",
         "Twelve distinct store-weeks need repairs. Eight counts are missing and four are negative. A zero records a fully stocked week and stays in the data. The ledger supplies evidence for each replacement. The flag refers to the old row positions. To check repairs after sorting, save the affected store IDs and weeks before running the next cell."),
        ("Did the chain meet the 10% limit?",
         "Predict the denominator from the row count and weekly exposure. Compare `clean.exposure.sum()` with that prediction, then inspect `worked_rate`.",
         "The chain recorded 21,407 stockouts in 1,200 × 140 = 168,000 product-days, or 12.74%. That exceeds the limit by 2.74 percentage points. The simulated original lets us check each repair. A real audit would need independent records."),
        ("Does a change of layout change the evidence?",
         "Two stores each report two measures over two weeks. Sketch the columns of `wide`. Why should adding store attributes to `joined` leave its row count unchanged?",
         "Each store has two stockout columns and two exposure columns. Try `wide['stockout_days'].sum(axis=1)` to add the weeks within each row. In the full join, many weeks can refer to one store profile. Repeated profiles could multiply the weeks, while missing profiles would leave unmatched rows."),
        ("Who was responsible in week 5?",
         "Compare `pairs` with `assigned` for S001. Find the last week for M01 and the first week for M02.",
         "The store-only join pairs each S001 week with both managers. Restricting dates assigns week 4 to M01 and week 5 to M02. The 24 candidates become 16 store-weeks across two stores, each assigned once."),
        ("Which stores can we compare fairly?",
         "In this separate extract, require at least six reporting weeks. Compare the lowest rates in `summary` and `eligible`. The worked notebook prints the full baseline results separately.",
         "S002 reports just two weeks at 7.5%. S005 has the lowest eligible rate, 157 ÷ 1,120 ≈ 14.02%. Check the missing weeks before praising S002. A reporting minimum alone cannot rule out selective reporting.")
    ],
    2: [
        ("Who would a delivery-only rule miss?",
         "Inspect `visits[10]` and `summary`. Count stores strictly above 10% and compare the share within each delivery group. Where does a store at exactly 10% belong?",
         "The limit allows exactly 10%. Of 130 stores above it, 78 have long waits and 52 have short waits. Dividing 78 by 79 gives the share of long-wait stores above target. Dividing by 130 answers a different question about the composition of the visit list."),
        ("Why divide covariance by two spreads?",
         "Imagine reporting demand in dozens. What would happen to `covariance`, the demand standard deviation and `correlation`?",
         "Demand deviations shrink by a factor of 12. Covariance and the demand standard deviation both shrink by that factor, which cancels in the ratio. The correlation remains about 0.354. Higher demand tends to accompany higher stockout rates."),
        ("Does the relationship persist within groups?",
         "Inspect both entries in `group_checks`. Does grouping stores by delivery time remove the positive association? For the bands defined by `pd.cut`, where do rates of exactly 10% and 15% go?",
         "Correlations remain positive at about 0.428 for long waits and 0.379 for short waits. Other store differences could still explain the pattern. Each band includes its right endpoint. A store at 10% belongs in the first band and one at 15% in the second. Only the third band counts towards a visit rule of strictly above 15%."),
        ("When can we average group means?",
         "Check `binned.groupby('bin', observed=True).size()`. Why can we average the five demand groups equally here? For the separate rate histogram, what should sum to one?",
         "Each demand group contains 30 stores. Unequal groups would need weights such as 79/150 and 71/150 for the delivery groups. In the rate histogram, multiply each density by its bin width in percentage points. These areas sum to one for either width.")
    ],
    3: [
        ("Is the mean above the limit?",
         "Check `len(a)` before computing the standard error. Compare both ends of `worked_interval` with 10%.",
         "Thirty store rates give a standard error of 3.44 ÷ √30 ≈ 0.63 percentage points. The 95% interval for the mean runs from 10.22% to 12.78%. Investigate the excess while checking whether the audited stores represent the intended population."),
        ("What does a repeat audit look like?",
         "The original audit sampled 30 distinct stores. Each bootstrap sample draws 30 rates from those records with replacement. What stays fixed if the same store appears twice? Compare `percentile_interval` with the earlier interval. Why does the test use the upper tail?",
         "A repeated store contributes the same measured rate each time. The middle 95% of 2,000 resampled means run from about 10.36% to 12.74%. The prespecified concern is a mean above 10%. At the boundary of 10%, the upper-tail probability of a t statistic at least this large is about 0.012 under the test assumptions."),
        ("Do the two records refer to the same store?",
         "Inspect `paired.head()`. If the audit reports 15% and the system reports 17.14%, which sign should the difference have?",
         "For S030 the audit minus the system gives about −2.14 percentage points. Joining on the store identifier keeps the two readings together even if one file is reordered."),
        ("Could discrepancies cancel?",
         "Compare `differences.mean()` with `paired_se`. Why count departures in both directions for this question?",
         "Either method could read higher. The mean difference of +0.26 points is less than half a standard error from zero. A two-sided p-value near 0.66 gives little evidence of a systematic shift. Large individual gaps can still cancel."),
        ("Can we pair urban and nonurban stores?",
         "Each group has 15 stores. Would sorting the two groups create meaningful pairs? Inspect `v1` and `v0` before interpreting `welch_se`.",
         "Each store belongs to one group. For independent groups, the two variance contributions add even though we subtract the means. The urban mean is 1.76 points higher with a standard error of 1.23 points. The 95% interval includes zero, so keep both groups under review."),
        ("How many stores missed the target?",
         "Compare `phat` with the mean stockout rate. What does the Wilson interval estimate when each store supplies one yes or no?",
         "Nineteen of 30 stores exceeded 10%. The estimated share is 63.3%, with a 95% Wilson interval of about 45.5% to 78.1%. The earlier 11.5% averages the stockout rates themselves."),
        ("Which discrepancy merits a follow-up?",
         "Inspect `paired.loc[differences.idxmax()]`. Would a histogram ending at +9 percentage points include every difference?",
         "S079 has an audit rate of 18.57% and a system rate of 9.29%. The unrounded gap is about +9.29 points. Extending the bins to +11 keeps that store visible. Check its products and recording times before treating the two sources as interchangeable.")
    ],
    4: [
        ("Did the line overpredict for S001?",
         "S001 waited four days and recorded a 9.20% stockout rate. Use the intercept and slope in `beta` to predict the rate. Which sign should `residual[0]` have?",
         "The fitted rate is 6.958 + 4 × 1.619 ≈ 13.43%. Subtracting the fitted rate from the observed rate gives −4.24 percentage points using unrounded values. The line overpredicts for S001. Its slope compares stores with different delivery times, so it cannot promise a saving from faster delivery."),
        ("What does the line explain?",
         "Compare the total squared deviations around the mean, `sst`, with the squared errors around the line, `sse`. In the second fit, why multiply the exponentiated predictions by `smearing`?",
         "The line accounts for 1 − 386.39/854.61 ≈ 54.8% of the variation in these rates. For the log model, exponentiating a mean log gives a geometric mean. Multiplying by the average exponentiated log residual, about 1.0086, estimates the arithmetic mean if that correction applies across delivery times."),
        ("Can a zero error total hide a pattern?",
         "Compare `slope_manual` with `beta[1]`. Then inspect `stores.assign(error=residual).groupby('lead_days').error.mean()`. Must each group average zero?",
         "Covariance divided by delivery variance gives the same 1.619 percentage points per day. Least squares with an intercept balances residuals overall. Four-day stores average 13.14% against a fitted 13.43%, so they still show a mean error near −0.29 points."),
        ("Which equation fits best on the rate scale?",
         "Inspect `[v[2] for v in form_fits]`. The four rows log neither variable, the outcome only, delivery only or both. Why convert every prediction back before comparing errors?",
         "Root mean squared errors are 1.605, 1.602, 1.635 and 1.618 percentage points. Raw log errors have different units. The log-outcome model beats the straight line by only about 0.003 points here. The appendix fits a separate quadratic in delivery days with a similar score. Check the predictors and outcome scale when naming a model. Compare both on fresh stores before switching."),
        ("Does a third power earn its place?",
         "The predictor now changes to demand. What does an index of 110 become in `z`? Inspect `[curve_fits[k][3] for k in (1,2,3)]` to see how much each extra power buys.",
         "An index of 110 becomes (110 − 100)/10 = 1. Training errors fall from 2.233 to 2.213 to 2.212 percentage points. Each larger model can reproduce the previous fit by setting its new coefficient to zero. The last improvement alone gives little reason to forecast with a cubic."),
        ("Does the rate jump at 110?",
         "Evaluate the extra term `max(z-1, 0)` at demand indices 100, 110 and 120. Use `spline_coef` to compare the fitted increases over the two ten-point steps.",
         "The extra term takes values 0, 0 and 1. Both segments meet at 12.339 + 1.125 ≈ 13.46%. The first step adds 1.125 percentage points. The second adds 1.125 − 0.964 ≈ 0.161 points. Only the slope changes at 110."),
        ("How far should a local fit reach?",
         "Compare `smooth35[0]` and `smooth65[0]` at the smallest demand index. Why does the first coefficient in each local line give the forecast at the chosen point?",
         "Subtracting the chosen index makes the local predictor zero there, leaving the intercept. The 35% neighbourhood gives 10.12% and the 65% neighbourhood gives 9.69%. At the boundary, all other observations lie on one side. Check how much the choice of neighbourhood affects a decision there."),
        ("Does one record drive the delivery slope?",
         "Return to delivery days. Inspect `stores.iloc[influential].store_id` and `leave_slopes[influential]`. Does the association reverse when this store is left out?",
         "Leaving out S081 changes the slope from 1.619 to 1.587 percentage points per day, the largest absolute change. The direction holds. Verify the store’s data and retain a valid observation even if it has more influence than others."),
        ("What can four delivery groups establish?",
         "Compare the four means in `stores.groupby('lead_days').baseline_rate.mean()` with the cubic predictions. Does agreement guarantee accurate forecasts for individual stores or a six-day wait?",
         "Four coefficients can reproduce four distinct group means exactly. S001 still lies below its four-day group mean of 13.14%. No store here waited six days. Use the observed group means for description and seek evidence at longer waits before extrapolating.")
    ],
    5: [
        ("Which slope applies to a city store?",
         "Hold demand and promotion share fixed. When delivery goes from three to four days, how does the last column of `X` change for urban and nonurban stores?",
         "Delivery days times the urban flag stays zero outside cities and rises by one in cities. The nonurban slope is 1.531 percentage points per day. The urban slope adds 0.228 to give 1.759. The interaction measures the difference between slopes."),
        ("How precisely do we know the slope difference?",
         "Compare `robust_se[5]` and `classical_se[5]`. Inspect `ci95[5]`. Is zero a plausible difference even though both fitted slopes are positive?",
         "The HC1 interval for the difference runs from −0.087 to +0.544 percentage points per day. The data allow equal slopes. HC1 allows the error spread to vary across profiles while still assuming independent stores. It changes the uncertainty calculation and leaves the fitted slopes intact."),
        ("Are we predicting a mean or a single store?",
         "After forming the 99% intervals the code returns to the delivery-only model. Compare `mean_se4` with `prediction_se4`. Which would you use to plan for a single new four-day store?",
         "Both forecasts centre on 13.43%. The mean has a standard error of 0.142 points. Adding the individual error variance before taking the square root gives a prediction standard error of 1.622 points. Use the wider prediction interval for one store under the assumed common error variance."),
        ("Why does adding location raise the slope?",
         "In this comparison only delivery and location enter alongside the intercept. Check the signs of `bl[2]` and `sorting[1]`. Predict the sign of their product before inspecting `ovb_product`.",
         "Urban stores have a fitted premium of 1.923 points. The urban share falls by about 0.0344 per extra delivery day in the fitted sorting equation. Their product contributes −0.066 points per day to the simple slope. Thus 1.685 − 0.066 ≈ 1.619. This identity describes the sample, without establishing causation."),
        ("Where should the two lines be compared?",
         "Return to the full model. Compare `bc[2]` with `contrasts[1]`, the row for three days. Why does moving the reference day change the urban coefficient? Use the daily slope difference to predict the gap at five days before checking the last row.",
         "The uncentred coefficient compares stores at zero days, outside the sample. At three days the urban minus nonurban gap is 0.997 + 3 × 0.228 ≈ 1.682 percentage points using unrounded values. Centring makes that gap the urban coefficient. Every fitted rate stays fixed. Two more days add approximately 2 × 0.228 points to the gap, giving about 2.14 points at five days."),
        ("Can the lines differ even with equal slopes?",
         "Inspect the two rows of `R`. Which terms must vanish for the lines to coincide? Compare `wald_p` and `F_p` with the earlier interval for the interaction alone.",
         "Coincidence requires both the urban coefficient and the interaction to be zero. Both the robust Wald and classical F tests give p-values below 0.001 for this joint hypothesis. Parallel lines with a vertical gap could explain why a test of the slope difference alone was inconclusive."),
        ("Does a smaller training error justify a new model?",
         "Inspect `fit_rows[-2:]`. The columns give the model, coefficient count, R², adjusted R² and root mean squared error. Which measure penalises an extra coefficient?",
         "Adding squared demand lowers training error from 1.002 to 0.991 percentage points. Adjusted R² divides residual variation by the remaining degrees of freedom and can fall when extra terms help little. Here it rises from 0.818 to 0.820. Test the gain on later data before adopting the curve."),
        ("How much of a predictor can the other columns reproduce?",
         "In vif_values, divide the total squared variation of a predictor by the squared error left after fitting the other columns. What ratio would you get if those columns explained 90% of its variation?",
         "Only 10% remains. The variance inflation factor is 1 ÷ 0.10 = 10. Under constant error variance, the coefficient variance is ten times what it would be with the same predictor spread and no correlation with other predictors. A large factor can coexist with precise predictions for some profiles."),
        ("Would centring change a store’s forecast?",
         "Compare `raw_vif[1]` and `centered_vif[1]` for the urban flag. Then subtract the two four-day predictions using `profiles[6][2] - profiles[2][2]`. Hold demand at 100 and promotion share at 25%.",
         "The urban variance inflation factor falls from 11.85 to 1.29 because the flag is less predictable from the other columns after centring. The coefficient now describes a different reference day. The four-day gap remains 14.11% − 12.20% ≈ 1.91 percentage points. Use this gap for comparable profiles and validate forecasts before allocating resources.")
    ],
    6: [
        ("Which weeks may choose the forecast?",
         "Check `FORECAST_FOLDS`. Each triple gives the last training week and the first and last validation weeks. How many errors go into each score? Why square the three fold scores before pooling? If a window lost half its cases, should it still get one third of the weight for an average over cases?",
         "The first fit uses weeks 3 to 7. The three validation windows cover weeks 8–9, 10–11 and 12–13. Each contains 150 stores × 2 weeks = 300 errors. Squaring each root mean squared error (RMSE) recovers the mean squared error. Pool all 900 squared errors before taking one square root. With 300, 300 and 150 cases, the smaller window would contribute 150/750 = 20% of the squared errors. Linear regression wins at 2.780 percentage points. Leave weeks 14 to 16 out of that choice."),
        ("What stays fixed when a new week arrives?",
         "Inspect `final_test.loc[final_test.store_id == 'S001', ['week','lag_rate']]`. When can you first make the week 16 prediction? Which inputs does `features` allow?",
         "The fit uses 1,650 store-weeks through week 13. The coefficients stay fixed, but week 16 needs the observed week 15 rate. The batch calculation replays three successive one-week forecasts. Its RMSE is 2.963 points on 450 rows. The 18-column basis checks a separate quadratic candidate. The winning line uses the five original inputs."),
        ("Whose median fills the gap?",
         "In this copy, two stores lose demand forecasts during training and one during validation. Predict `quality_valid.demand_missing.sum()`. Why save the flag before filling the gaps?",
         "S001 loses two forecasts, one for each validation week. Both receive the training median of about 106.835 demand-index units. The flag distinguishes these replacements from genuine observations. Using later weeks to choose the median or the scale would give the earlier fit information it could not have had."),
        ("Why add one back before correcting a forecast?",
         "The model fits log(1 + rate). Inspect `log_fit[2]`, the average exponentiated training residual. Which quantity should this factor multiply?",
         "The inverse transformation first recovers 1 + rate. Multiply that quantity by about 1.0217, then subtract one. Multiplying the rate alone would miss the correction on the added unit. A single factor assumes the same average multiplicative correction applies across forecast profiles."),
        ("Should we choose the sparsest model?",
         "Compare `depth['alpha']` and `depth['retained']` with the coefficient paths. What decides the penalty and what decides whether LASSO is used?",
         "Validation chooses a penalty of 0.01 among the LASSO candidates. Ten coefficients remain above the numerical cutoff in absolute value. The 25 plotted penalties illustrate shrinkage. The competition across methods still favours the line, with validation RMSE about 2.780 versus 2.782 points. A narrow win deserves monitoring."),
        ("When does a coefficient reach zero?",
         "In this separate example, each squared predictor equals one and the centred outcome equals twice the predictor. Predict the coefficient for penalties 0.5, 2 and 3.",
         "The average predictor–outcome product is 2. Shrinking its magnitude by the penalty gives 1.5, 0 and 0. The zero floor stops a large penalty from reversing the sign. This exact shortcut uses one standardised predictor."),
        ("Why can two model scores disagree?",
         "Compare the first two rows of `depth['criteria']`. Lower scores win. How much does each extra parameter cost under AIC and BIC? In the separate five-trial example, which probability best fits three successes?",
         "The quadratic adds 13 parameters and improves minus twice the log likelihood by 35.83. AIC charges 26, so it prefers the quadratic. BIC charges 13 × log(1,650) ≈ 96.31 and prefers the line. Keep the prespecified time-based validation choice. In the separate example, p = 3/5 maximises p³(1 − p)².")
    ],
    7: [
        ("Why is the treated minus control gap positive?",
         "C and D receive treatment. Average their outcomes under each policy. How much of the observed gap would remain if they received control instead?",
         "C and D average 7.5 under either policy. A and B average 5.5 under control. All two units of the observed gap would remain. This assignment puts units with higher untreated outcomes in the treated group."),
        ("Does the gap survive averaging over the lottery?",
         "In this four-unit example, subtract control from treatment. Compare `gap` with `att`, the mean effect on assigned units. Inspect `assignments` to see every possible pair.",
         "Across six equally likely assignments the gap averages −0.25, the mean effect for all four units. Each unit appears three times in each arm. Its treated and untreated outcomes therefore carry equal weight with opposite signs. Randomisation balances the comparison on average, even though one draw can give a positive gap."),
        ("How many independent assignments were made?",
         "The retail pilot reports a reduction as control minus offered. Compare `len(panel)` with `len(stores)`. What would go wrong if each week counted as a fresh lottery? At 8.40 CU saved per point and 20 CU cost per offered store-week, does the lower limit cover costs?",
         "The lottery assigned 25 stores to each arm. Eight weeks give 400 records but only 50 store averages. Repeated rates can move together within a store. The estimated reduction is 11.936% − 8.450% = 3.486 percentage points, with a 95% Welch interval of 2.355 to 4.616 points. At the lower limit, 2.355 × 8.40 ≈ 19.78 CU. The interval allows a loss of about 0.22 CU per offered store-week even though it excludes zero reduction."),
        ("Does a smaller stockout rate guarantee a saving?",
         "Compare `beta[1]` with `reduction`. Each percentage point avoids 1.4 stockout product-days per store-week at 6 currency units (CU) each. With a weekly cost of 20 CU, does the lower endpoint cover costs?",
         "The regression subtracts control from offered, giving −3.486 points. HC2 adjusts for leverage and recovers the same standard error as Welch here. Multiply the positive reduction by 8.40 and subtract 20. Estimated net saving is 9.28 CU per offered store-week, with an interval from −0.22 to 18.78 CU. If expansion requires a positive lower endpoint, gather more evidence first."),
        ("Do more clicks imply more actions?",
         "In this separate advertising example, each arm has one million independent opportunities. Convert the two gaps in `advertising` to counts per million. Which two-sided intervals exclude zero?",
         "A leads B by 195 clicks and 11 actions per million. At the individual 95% level only the click interval excludes zero. The action counts are small, so the normal approximation warrants care. A campaign judged on actions still needs evidence on that outcome."),
        ("How close was the pilot estimate to its simulated target?",
         "Write down your expansion decision before opening the simulated outcomes. Compare `pilot_att` and `pilot_atu`, the reductions for offered and comparison stores. Why can we check both here?",
         "The simulation supplies both paths for each store. Equal group sizes give (3.607 + 3.832)/2 ≈ 3.72 points across these realised paths. The observed reduction is 3.607 − 0.121 ≈ 3.486 points because the groups differ slightly under usual practice. The generator’s 3.808-point expected reduction also averages over random stockout draws. Real pilots reveal only the assigned path.")
    ],
    8:[
        ("Which nodes belong in the search?",
         "Draw B → A ← C and A → R. Define edges as [('B','A'),('C','A'),('A','R')]. Predict l8_ancestors(edges, {'B','C'}) before adding R to the starting set.",
         "Follow arrows backwards. B and C have no parents, so the first search keeps just B and C. Starting with B, C and R also brings in A through R. This step determines which shared children can connect their parents in the next step."),
        ("When should we connect two parents?",
         "Use the same edges. Compare l8_neighbors(edges, {'B','C'}) with l8_neighbors(edges, {'B','C','A','R'}). Which neighbours does B gain?",
         "B starts with no neighbours. Keeping A gives B a link to A and another to C because both point into A. This extra link is a device for testing separation. It makes no claim that B causes C. Removing R now leaves B and C connected."),
        ("Does knowing a descendant open the path?",
         "Sketch B → A ← C and A → R. Can knowing R connect B and C? Define the function, then compare `l8_separated([('B','A'),('C','A'),('A','R')], 'B', 'C', [])` with the same call ending in `['R']`.",
         "True means separated. Without conditioning, only B and C survive the ancestor search. Adding R brings in A and its parents. The algorithm joins parents of a shared child before removing conditioned nodes. B and C remain connected even when R is removed. This extra edge represents an association that conditioning can induce."),
        ("Can a second control close a path?",
         "In A ← C → B → E ← D, arrows meet at E. Predict the last two answers in `l8_queries` when we hold E fixed, then hold both E and C fixed. Check the final entry of each tuple.",
         "Holding E fixed opens the path through the collider E, so separation is False. Fixing C as well blocks the fork at C, giving True. A separation check tells us what follows from the proposed arrows. We still need evidence for the arrows themselves."),
        ("How can a positive effect look negative?",
         "In a separate example, T = 0.5X + u and Y = T − 5X + e. X, u and e are independent with unit variance. If T rises by one unit, how much higher is fitted X? Inspect `l8_sorting` and `l8_short`.",
         "T has variance 0.25 + 1 = 1.25 and covariance 0.5 with X. The slope of X on T is 0.4. Omitting X mixes a direct gain of 1 with −5 × 0.4 = −2, giving a fitted change of −1 outcome unit per unit of T."),
        ("What can go wrong when we add a control?",
         "Start fresh with Y = 2T + e and C = 5T + Y + v. T, e and v are independent, and e and v each have variance 0.04. After removing T linearly, what do Y and C still share? Predict the sign of `l8_collider_slope`.",
         "The residuals e and e + v share e. The slope on C given T is 0.04/0.08 = 0.5. C rises by 7 per unit of T on average, so holding C fixed leaves 2 − 7 × 0.5 = −1.5. The final two checks concern precision in separate models. Coefficient variance scales with residual outcome noise variance divided by remaining treatment variance. Cutting the numerator from 5 to 1 gives a factor of 0.2. Cutting the denominator from 5 to 1 gives a factor of 5."),
        ("Who gives the long waits most weight?",
         "Return to the stores. Compare the long-delivery shares among all stores, adopters and nonadopters using `l8_strata`. Which group should have the largest weighted gap? Inspect `l8_estimates`. Which groups clear a break-even threshold of 20 ÷ 8.40 percentage points?",
         "Long waits have a 3.31-point gap versus 2.06 for short waits, measured as usual minus alert stockout rates. Long waits count for 12/26 among adopters (ATT), 18/50 overall (ATE) and 6/24 among nonadopters (ATU). Weighting gives 2.64, 2.51 and 2.37 percentage points respectively. The threshold is about 2.381 points. Only the nonadopter mix falls below it, and these are precisely the stores the manager wants to reach. Using the overall average would reverse the spending decision. A causal interpretation needs comparable potential outcomes within delivery groups, both choices represented and consistent treatment without spillovers."),
        ("Which adjustment recovers the total reduction?",
         "Each simulation has a true reduction of 3 points. Before inspecting `l8_saved['depth']['simulations']`, choose among review effort caused by the offer, prior pressure causing both offer and outcome, and escalation caused by both.",
         "Adjusting for prior pressure closes a backdoor path and moves the estimate from 1.13 to 3.09 points. Holding review effort fixed blocks the mechanism that delivers the gain. Conditioning on escalation opens a path and lowers the estimate to 2.19. These simulations illustrate possible mechanisms. They cannot establish which one generated the store comparisons.")
    ],
    9:[
        ("Which rows represent separate adoption decisions?",
         "Compare `l9_post.shape` and `l9_v.shape`. Each week covers 140 scheduled product-days. When does averaging the eight weekly percentages give the pooled rate?",
         "Equal exposure gives each week weight 1/8. Each of 50 stores contributes 1,120 product-days and one adoption decision. The 400 weekly records yield 26 adopter and 24 nonadopter means. With unequal exposure, pool counts and divide by total exposure for a product-day rate."),
        ("Whose predictions answer the expansion question?",
         "Inspect `l9_v.iloc[0]`. Subtract the alert prediction from the usual prediction. Which entries change when you switch adoption? Compare the three averages in `l9_targets`.",
         "For S051, 11.658% − 8.654% gives a predicted reduction of 3.004 percentage points. Change adoption and every interaction containing it while preserving the store profile. The three averages cover all stores, adopters and nonadopters in that order. Use the third for the 24 potential new users, and check whether similar stores adopted before trusting the predictions."),
        ("How close is the nearest store?",
         "Read `l9_candidate` for the first adopter, S053. Why scale each difference before squaring it? Does the closest match agree on all three starting measures?",
         "Dividing by each variable’s standard deviation prevents a change of units from changing the ranking. S052 is also urban but waits four days versus five and starts at 13.84% versus 17.50%. Even a nearest neighbour can be distant. This rule accepts a match for every adopter."),
        ("Who disappears when the criteria tighten?",
         "Compare the first two entries in `l9_comparisons`. Which stores can supply a comparison if you also require the same five-percentage-point baseline band? Inspect `l9_groups[1]` for cells with no controls.",
         "A 14.9% store and a 15.0% store fall in different bands. An adopter without a control in its cell drops out. Each retained adopter contributes one gap against its cell’s control mean. Compare match and model within each entry because the retained population can change across entries."),
        ("What does a close score mean?",
         "The model predicts adoption from starting conditions. Convert probabilities 0.5 and 0.6 to log odds with ln[p/(1−p)]. Would this pair pass `l9_caliper`?",
         "The gap is ln(1.5) − ln(1) ≈ 0.405, above the limit of 0.173 log-odds units. The limit uses one fifth of the sample standard deviation across 50 stores. Even identical scores can result from different combinations of starting conditions."),
        ("How many different controls supply the pairs?",
         "Compare `len(l9_used)` with `len(set(l9_used))`. How many adopters did the score limit exclude from the original 26? Why might the appendix extension retain fewer even at the same limit?",
         "The score limit keeps 19 adopters and excludes seven. Ten distinct controls supply 19 comparisons. Reuse adds weight to a recorded outcome. The appendix extension first requires the same urban status, so the nearest eligible score can be farther away. That rule keeps 18 adopters. Check membership before comparing their results."),
        ("Did matching improve urban balance?",
         "Inspect `l9_urban_counts` and the urban row of `l9_balance`. Why count a reused urban store each time it appears? Compare absolute standardised gaps before and after matching.",
         "The matched list has 11 urban adopters and 16 urban control appearances. Reuse matters because each appearance contributes to the estimate. Adopter minus control is negative and the absolute gap grows. Keeping the original scale fixed makes that deterioration visible. Reconsider the design before using the outcome gap."),
        ("Would you extend alerts to the remaining stores?",
         "Compare `l9_comparisons[-1]` with `l9_targets[2]`. A one-point reduction saves 8.40 currency units per store-week and alerts cost 20. Which estimate belongs in the budget? What evidence is missing?",
         "The break-even reduction is 20/8.40 ≈ 2.38 percentage points. The model predicts about 2.60 points for nonadopters, just above break-even. Matched adopters answer a different question. Check overlap and unmeasured reasons for adoption, and test the saving in a pilot among comparable nonadopters before committing.")
    ],
    10:[
        ("How many changes can we measure?",
         "Inspect `l10_periods.shape` and `l10_v.shape`. Why do we check for duplicate weeks before counting eight records per period?",
         "A duplicate could hide a missing week. With one row per store-week, the 800 records give 100 period averages and 50 paired changes. A negative change means the stockout percentage fell."),
        ("What would have happened without alerts?",
         "Rollout starts in week 25. Compare weeks 17 to 24 with weeks 25 to 32. Reconstruct `l10_counterfactual` before inspecting the estimate.",
         "Eight weekly percentages give one mean per period per store. Add the 25 comparison stores’ mean change to the 25 rollout stores’ starting mean. Subtract the rollout group’s observed final mean to measure a reduction in percentage points. This assumes both groups would have changed equally on average without alerts, with no anticipation or spillovers."),
        ("Why does the regression reverse the sign?",
         "Read `l10_predictions` as comparison before, rollout before, comparison after and rollout after. Predict the sign of the interaction if stockouts fall further in rollout stores.",
         "The interaction subtracts the comparison change from the rollout change. A larger fall gives a negative coefficient. Regressing each store’s change on rollout membership gives the same slope because taking differences removes each starting level. Negate either slope to report a positive reduction."),
        ("What varies across stores?",
         "Inspect `l10_parts`. Why divide each sample variance by 25? Explain what the endpoints of `l10_ci` leave out.",
         "Each group mean averages 25 independent store changes. Add their two variance contributions and take the square root for the standard error in percentage points. The Welch interval allows different group variances. A staffing change confined to rollout stores can bias the estimate even with a narrow interval."),
        ("Which observations can move together?",
         "Compare `np.sqrt(l10_cluster[3,3])` with `l10_se`. Why combine two rows before forming the outer product? Does adding baseline variables do the same job?",
         "The two rows share a store. Summing first retains their cross-products, allowing dependence within stores. Finite-sample corrections can make the two standard errors differ slightly. Adding baseline predictors changes the fitted comparison itself and still requires a credible assumption about untreated changes."),
        ("Whose shortages receive priority?",
         "Read `l10_group_weights`. What happens to a store’s influence when its delivery time rises from three days to four under this rule?",
         "Four or more days earns weight two instead of one. Divide each weighted sum of changes by its own group’s total weight before subtracting. The result gives long waits extra importance. The extra weight supplies no new independent observations."),
        ("Could another improvement erase the saving?",
         "Use weeks 21 to 24 as a pretend rollout after weeks 17 to 20. Can this check detect extra staffing introduced in week 25? Compare `l10_shock` with `l10_ci[0] - l10_threshold`. Which limit would a two-point staffing advantage cross?",
         "The placebo can flag earlier divergence but cannot detect a later shock. One point saves 140 × 0.01 × 6 = 8.40 currency units per store-week. A weekly cost of 20 requires about 2.38 points. The estimate can lose 4.586 − 2.381 ≈ 2.205 points before savings vanish. The lower endpoint can lose only 3.918 − 2.381 ≈ 1.537 points. Two points would leave a positive estimate but a negative lower endpoint."),
        ("Would the same percentage fall save the same amount?",
         "Compare a fall from 10% to 8% with one from 20% to 16%. Which comparison does `l10_log_ratio` make? Why check positivity first?",
         "Both rates fall by 20% relative to their starting levels, but the drops are two and four percentage points. Logs require positive rates. Exponentiating the interaction divides the rollout group’s geometric mean after/before ratio by the comparison group’s ratio. Use 100 × (ratio − 1) for the relative change. Budget calculations need the absolute point reduction.")
    ]
}

def extension_hints(text):
    """Keep decimal values and week numbers inside their original hints."""
    parts = re.split(r' (?=[23]\. [A-Z])', text)
    assert all(item.startswith(f'{i}. ') for i,item in enumerate(parts,1)), text
    return parts

def extension_note(n, questions, check, snippet, guide):
    """Keep the optional experiment separate from the reproducible lab output."""
    hint, *answers = check
    instructions = ('Copy the Python below into a new code cell at the end of this notebook. '
                    'Run it in the same session as the worked example.')
    blocks = [snippet]
    if n == 9:
        boundary = '# Inspect balance before running the remaining lines.'
        first, second = snippet.split(boundary)
        blocks = [first.rstrip(), second.lstrip()]
        instructions = ('Copy the two blocks into separate code cells. Run the first and check who '
                        'was matched and how often. Decide whether the groups are comparable before '
                        'running the second block to see outcomes.')
    hints = extension_hints(hint)
    # A single numbered answer can continue across several paragraphs.
    def numbered(lines):
        items = []
        for line in lines:
            if line.startswith(f'{len(items)+1}. '):
                items.append(escape(line[3:]))
            else:
                assert items and not re.match(r'^[0-9]+[.] ', line), (n, line)
                items[-1] += '<p>'+escape(line)+'</p>'
        assert len(items) == len(hints), n
        return '<ol>'+''.join('<li>'+item+'</li>' for item in items)+'</ol>'
    # Keep each block intact and copyable even on a phone.
    examples = [nbcode(part) for part in blocks]
    return md(f'extension-{n}', '\n\n'.join([
        '## Optional extension',
        'Predict the result before opening the hint. Give your recommendation with units and one assumption.',
        numbered(questions.splitlines()),
        '<details><summary>Hints by question</summary>'+numbered(hints)+'</details>',
        '<details><summary>Try the optional Python</summary>',
        instructions, *examples, '</details>',
        guide,
        '<details><summary>Check the extension and decision</summary>'+numbered(answers)+'</details>\n'
    ]))

def worked_cells(source,tail,n,technical,namespace,walk=None):
    cells=[md(f'intro-{n}',f'# Lesson {n} · Worked example\n\nUse this notebook to learn the method. Open the separate practice file for an independent problem. Predict each result and run the whole cell with Shift + Enter. Open **Read the Python line by line** below the cell for help. Insert the short print check in a new cell and compare your output. The final cell prints the complete reference results, followed by an optional extension.\n'),
           md(f'setup-note-{n}','## Shared setup\n\nUse Python 3.12 with NumPy, pandas, SciPy and scikit-learn. No data download is needed. Run the folded cell below even if you see saved results. It defines the case generator and usually prints nothing. To check setup, run `print(world()["panel"].shape[0])` in a new code cell. Expect 150 stores × 32 weeks = 4,800 rows before filtering. After a restart, rerun all code cells from the top.\n'),
           code(f'setup-{n}',source+'\n',1,hidden=True),
           md(f'worked-note-{n}','## Reconstruct the analysis\n\n'+technical+'\n')]
    if walk is not None:
        walk.shared.bind(source)
        cells[1]['source'].extend(('\n'+walk.intro(notebook=True)).splitlines(keepends=True))
    steps=split_steps(tail)
    guides=STAGE_GUIDES.get(n)
    if guides is not None:
        assert len(guides)==len(steps), f'Review stage guidance for lesson {n}'
    for i,part in enumerate(steps,1):
        if guides is None:
            note='### '+title_for(part,i)+'\n\nBefore running: identify the observation unit and predict which objects this stage will create. After running: inspect those objects and explain each check.\n'
        else:
            title,prompt,feedback=guides[i-1]
            note=(f'### {i}. {title}\n\n{prompt}\n\n'
                  f'<details><summary>Check after running the cell</summary>\n\n{feedback}\n\n</details>\n')
        cells.append(md(f'stage-note-{n}-{i}',note))
        captured=io.StringIO()
        with contextlib.redirect_stdout(captured):exec(compile(part,f'lesson{n}-stage-{i}','exec'),namespace)
        cells.append(code(f'stage-{n}-{i}',part,i+1,captured.getvalue()))
        if walk is not None:
            explanation=walk.record(i,part,namespace,title,prompt)
            cells.append(md(f'walkthrough-{n}-{i}',explanation))
            if i==walk.figure.step:
                walk.figure.attach(cells[-1])
    return cells

STARTERS={
1:"extract = pd.DataFrame({'store':['A','B','C','C'], 'count':[10,np.nan,8,12], 'exposure':[100,50,40,40]})\n# Report percentages. Use C = 8 first, then C = 12.\ncomplete_record_rates = None\nfull_extract_bounds = None\n# Subtract known stockouts from the allowed total for each report.\nallowance_for_B = None\nprint(complete_record_rates, full_extract_bounds, allowance_for_B)\n",
2:"counts = np.array([[54,6],[28,12]])\n# Rows: short/long delivery. Columns: available/stockout.\noverall_probability = None\nconditional_probabilities = None\nrecombined_mean = None\nprint(overall_probability, conditional_probabilities, recombined_mean)\n# Question 3. Which tickets remain in each draw?\njoint_long_stockout = None\nlong_given_stockout = None\nprint(joint_long_stockout, long_given_stockout)\n",
3:"from scipy.stats import norm\nsigma, margin = 4.0, 1.0\nbudget, cost_per_store = 1000, 25\nrequired_stores = None\naudit_cost = None\nmargin_with_one_fewer = None\nbudget_n = None\nbudget_margin = None\nextra_funding = None\nprint(required_stores, audit_cost, margin_with_one_fewer)\nprint(budget_n, budget_margin, extra_funding)\n",
4:"x = np.array([-2.,-1.,0.,1.,2.]); mean_y = np.array([4.,1.,0.,1.,4.])\nX = np.column_stack([np.ones(5),x])\n# Fit, calculate residuals, then inspect totals AND their pattern.\n# np.linalg.lstsq(X, mean_y, rcond=None)[0] returns intercept and slope.\n# Use X @ beta for the five predictions.\nbeta = None\nresidual = None\n# Predictions for the three rules, one row per rule.\nrules = np.vstack([np.zeros_like(x), np.full_like(x, 2), 2+x])\n# Return one sum of squared errors per row.\nrule_totals = None\nprint(beta, residual, rule_totals)\n",
5:"s = world()['stores']; x=s.lead_days.to_numpy(); y=s.baseline_rate.to_numpy()\nZ=np.column_stack([np.ones(len(s)),s.urban,s.baseline_demand-100,s.promotion_share,x*s.urban])\n# Regress x and y separately on Z. Save both residual vectors.\n# For the full fit use X = np.column_stack([Z[:,0], x, Z[:,1:]]).\n# fit_ols(X, y) returns coefficients, the HC1 covariance matrix and residuals.\n# For a vector v, Z @ np.linalg.lstsq(Z, v, rcond=None)[0] gives its fitted values.\nrx = None\nry = None\nresidual_product_sum = None\ndelivery_square_sum = None\npartial_slope = None\n# Fit the full model and keep V for question 3.\nfull_slope = None\ncity_slope = None\ntwo_day_difference = None\nprint(residual_product_sum, delivery_square_sum, partial_slope, full_slope)\nprint(city_slope, two_day_difference)\n# Question 3. Compare the shortcuts with the estimate using covariance.\nsum_of_standard_errors = None\nse_ignoring_covariance = None\ncity_se = None\ncity_interval = None\nprint(sum_of_standard_errors, se_ignoring_covariance, city_se, city_interval)\n",
6:"rows=world()['panel'].query('3<=week<=16').copy()\ndevelopment=rows.query('week<=13'); final=rows.query('week>=14').copy()\n# Recover the validation choice. Keep the final outcomes out of model selection.\nselection, depth = prediction_analysis()\nmodel = fit_forecast(development, selection['selected'], depth['alpha'])\n# Each row already carries the rate known before that week began.\n# Use predict_forecast(model, final) and final.lag_rate as the two forecasts.\n# Rank within each week, then use stockout_days to score the selected rows.\nfinal_predictions = None\n# For a forecast column called score, sort by week, score, store_id\n# with ascending=[True, False, True], then group by week and take head(5).\n# Check that each list has five stores per week before counting shortages.\nmodel_rmse = None\nlag_rmse = None\n# For each rule report counts in weeks 14, 15 and 16, in order.\nweekly_stockouts = None\nselected_rate_percent = None\nshare_of_all_stockouts = None\nprint(model_rmse, lag_rmse, weekly_stockouts)\nprint(selected_rate_percent, share_of_all_stockouts)\n",
7:"n_offered, n_observed, offered_mean, control_mean = 50,40,12.,15.\n# Fill missing outcomes with each stated bound before averaging all assigned stores.\nn_missing = n_offered - n_observed\n# Return each pair as [lowest reduction, highest reduction].\nworst_case_reduction_bounds = None\nrestricted_reduction_bounds = None\n# If the minimum worthwhile reduction is two points, what missing mean just meets it?\nmissing_mean_at_threshold = None\n# Six of the ten missing stores now report an average of 16%.\nremaining_limit = None\nprint(worst_case_reduction_bounds, restricted_reduction_bounds)\nprint(missing_mean_at_threshold, remaining_limit)\n",
8:"# Write each backdoor path as a list of variable names from D to Y.\npaths_a = None\npaths_b = None\n# Now list the paths still open after adjusting for W.\nopen_paths_a = None\nopen_paths_b = None\nprint(open_paths_a, open_paths_b)\n",
9:"w=world(); covariates=['lead_days','urban','baseline_rate']\nv=w['stores'].query(\"cohort=='Voluntary'\")[[\"store_id\",\"offer\"]+covariates].sort_values('store_id').reset_index(drop=True)\n# Here offer records voluntary adoption. Fit scores before opening outcomes.\nfrom sklearn.pipeline import make_pipeline\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.linear_model import LogisticRegression\nmodel = make_pipeline(StandardScaler(), LogisticRegression(C=1., max_iter=1000))\nprobabilities = None\ncaliper = None\n# Require identical urban status and a logit gap within 0.2 sample SD.\n# Keep outcomes out of this design table until you freeze pairs and inspect balance.\npairs = None\nbalance = None\nretained_target = None\nexcluded_by_days = None\nreuse_counts = None\nprint(retained_target, excluded_by_days, reuse_counts, balance)\n",
10:"before=np.array([18.,18.,10.,10.]); after=np.array([14.,14.,14.,14.]); D=np.array([1,1,0,0])\n# No unit receives a treatment in this labelled counterexample.\nselected_change = None\ncomparison_change = None\napparent_did = None\napparent_reduction = None\nprint(selected_change, comparison_change, apparent_did, apparent_reduction)\n# Separate export. The second store has no observed later outcome.\nstart = np.array([20.,10.]); end = np.array([18.,np.nan])\navailable_change = None\npaired_change = None\n# Solve (18 + B) / 2 = starting mean. Test a value on each side.\nb_for_no_change = None\ntwo_possible_final_means = None\nprint(available_change, paired_change, b_for_no_change, two_possible_final_means)\ninterpretation = ''\n"
}

def publish_practice(write,n,source,metadata):
    guide=PracticeGuide(n)
    prompt,flaw,transfer,criteria=TASKS[n]
    # Put the observations before the prediction, using the same data in both notebooks.
    if n==6:
        case=('Each week a team can visit five of 150 stores. Replay weeks 14 to 16 before any visits took place. '
              'At the start of each week, compare a model chosen on earlier weeks with a rule that ranks stores by their last observed stockout rate. '
              'The previous week’s reports are complete when the team chooses its list.')
    else:
        case,prompt=prompt.split('\n\n',1)
    if n==1:
        case+=' The chain wants a pooled stockout rate of at most 10%.'
    if n==5:
        case+=' The urban flag is 1 for a city store and 0 otherwise. The full model includes Z and delivery days to predict the stockout percentage.'
    if n==9:
        case+=(' Compare adopters and nonadopters using delivery days, urban status and the baseline stockout rate. '
               'The original rule allowed a city store to match a nonurban store with a similar adoption score. '
               'Now each pair must also agree on urban status.')
    setup=('Use a Python notebook with NumPy, pandas, SciPy and scikit-learn installed. The data and functions are included. '
           'Run the folded setup cell first. It normally prints nothing. Saved output can remain visible after Python restarts, but the variables are gone. Rerun the cells in order before checking a result.')
    intro=(f'# Lesson {n}: independent practice\n\n{case}\n\n'
           'Write your prediction before running code. To answer in words, double-click a response cell, edit it and press Shift+Enter. '
           'Press Shift+Enter to run each code cell in order. Save your attempt before checking the separate solutions.\n')
    review={
        1:'Check that C contributes its exposure once. Show both possible totals for A and C, compare the full range with the limit, and say what the clinic calculation counts.',
        2:'Label the denominator of each fraction. Compare your pooled and weighted answers. In the new mix, which quantities changed? Explain why the difference alone cannot predict the effect of speeding up deliveries.',
        3:'Show your audit margin in percentage points and your budget in CU. Distinguish the total audit size from the number needed in each trial arm. Which stores might share a shock?',
        4:'List the five errors for each rule before squaring. Does your fitted line leave a visible pattern when you put the residuals in order of X?',
        5:'Check that both residual regressions use identical controls and rows. Label the units of the city slope and show how you used the covariance matrix.',
        6:'Report which weeks you used for fitting and scoring, the number of weekly picks and both error and shortage units. What evidence would support a claim about prevention?',
        7:'Account for every assigned store. Which missing mean produces each endpoint? State which sign favours the offer and whether the decision depends on the range you chose.',
        8:'Trace every path entering the offer variable. Mark which variables you can observe. Explain how you would compare assigned groups if some workers decline.',
        9:'Report retained adopters and distinct comparison stores separately. Check balance before inspecting outcomes. Explain what repeated use of one store does to its weight.',
        10:'Show each group change before subtracting. Label the sign of a reduction. In the missing-store example, list which stores contribute to each mean and explain what the placebo can test.'
    }[n]
    explain={
        1:'What does one monitored product-day represent? Why can we count the days monitored at B even though we cannot count its stockouts? State the assumption about C that lets you calculate a range.',
        2:'Imagine drawing a ticket for one product-day. Which tickets remain eligible once you learn the delivery took a long time? How does this change the denominator? Explain what the draw can tell you about risk.',
        3:'The audit aims to estimate the mean store rate. What varies by four percentage points? Explain why a larger sample can improve precision and which assumption lets you count each store separately.',
        4:'For the five equally likely X values, predict what happens to the fitted slope if the outcomes at opposite values of X are equal. Could knowing X still help you predict the outcome? Explain how you would check.',
        5:'Imagine extending delivery by one day in the fitted equation while holding demand and promotion share fixed. Which predictor columns change for a nonurban store? Which change for an urban store? State the units of each slope.',
        6:'At the start of week 15, which observed rate can you use to rank stores? Explain why the team might care about stockouts in its five picks even if it already knows the average forecast error.',
        7:'This separate trial assigns 100 stores. Who belongs in the offered mean if ten outcomes are missing? Explain why using alerts and reporting an outcome are two separate decisions.',
        8:'Draw the two coaching stories above. What causes the offer in each? Mark the variables recorded before the offer. Why might two workers with equal workload still differ in expected performance without coaching?',
        9:'Which store characteristics are available before adoption? Explain why requiring the same urban status could rule out a pair accepted under the original rule. What do you expect to happen to urban balance?',
        10:'In the four-store example, what makes the first two stores stand out before follow-up? Predict what happens to their rates if a temporary disruption ends. Which change would you need to observe to isolate the effect of alerts?'
    }.get(n,'Write the target population, outcome unit and main assumption in your own words. State what a successful calculation would establish and what it would leave unresolved.')
    transfer_code={1:'failures = np.array([4, 9])\nvisits = np.array([20, 180])\n# Give both rates as percentages.\nvisit_rate = None\nmean_clinic_rate = None\nprint(visit_rate, mean_clinic_rate)\n',
                   2:'new_shares = np.array([0.25, 0.75])  # short, long\nnew_probability = None\nchange_in_percentage_points = None\nprint(new_probability, change_in_percentage_points)\n',
                   3:'target_difference = 2.0  # percentage points\ntrial_per_arm = None\ntotal_trial_stores = None\nprint(trial_per_arm, total_trial_stores)\n',
                   4:'# Use the five example values to illustrate your reasoning.\n# Compare correlation with the errors from your curved rule.\ncorrelation = None\ncurved_predictions = None\ncurved_loss = None\nprint(correlation, curved_loss)\n# Fresh observations in minutes. Rows are line, then curve.\nminutes = np.array([13., 11., 15.])\nforecasts = np.array([[12., 12., 12.], [14., 10., 14.]])\ndesk_mse = None\nprint(desk_mse)\n',
                   5:'# Separate scenario with 12 observations per store.\n# Describe the grouping in words. No new data are required.\ncluster_unit = None\nshared_shock_example = None\n',
                   6:'# Write a short plan in words for each time point.\nmorning_inputs = None\nnext_day_ranking_check = None\nrandomised_comparison = None\n',
                   7:'# Outline the packing-team trial in words.\neligibility_and_assignment = None\noutcome_and_deadline = None\nnonattendance_and_missing_records = None\nminimum_gain_and_decision = None\n',
                   8:'# Write the lottery plan in words.\nassignment_within_workload = None\nperformance_measure_and_window = None\ncomparison_including_decliners = None\nweights_for_eligible_population = None\n# Columns are offer, attendance and performance score.\nworkers = np.array([[1,1,90], [1,1,90], [1,0,70], [1,0,70],\n                    [0,0,90], [0,0,90], [0,0,70], [0,0,70]])\noffer, attend, score = workers.T\n# Use score[offer == 0].mean() as the reference for both gaps.\nassigned_gap = None\nattendee_gap = None\nprint(assigned_gap, attendee_gap)\n',
                   9:'# Describe the scope of your estimate and propose a follow-up.\nrepresented_stores = None\nexcluded_profiles = None\nevidence_needed_before_expansion = None\n',
                   10:'# Separate rollout. Rows are adopter and comparison rates in percent.\nrates = np.array([[18.,17.,16.,12.], [12.,11.,10.,9.]])\ngap = None\nplacebo = None\nrollout_gain = None\nafter_staffing = None\nprint(gap, placebo, rollout_gain, after_staffing)\n# Describe the checks in words.\nstore_and_week_effects = None\nplacebo_dates_and_comparison = None\nmissing_store_check = None\nstaffing_check_and_limits = None\n'}
    # Preserve the question without its hint for the separate answer notebook.
    reconstruction = prompt
    if n==9:
        prompt,outcome_prompt=prompt.split('\n\n',1)
        prompt=prompt.replace('Before opening outcomes,','\n\nBefore opening outcomes,')
        outcome_prompt=outcome_prompt.replace('Fit the outcome regression','\n\nFit the outcome regression')
    hints={
        1:"Keep B’s 50 monitored days in the full denominator. Try every day stocked, then every day out of stock. For the clinic comparison, ask whether a clinic with nine times as many visits should get nine times the weight.",
        2:"Use `counts.sum(axis=1)` to total each row and `counts[:, 1]` to select the stockout column. To reverse a conditional probability, cover the other column instead of the other row. Multiply a difference in probabilities by 100 to get percentage points.",
        3:"Isolate √n before squaring both sides. Use `np.ceil` for a minimum required count and integer division `//` for the number you can afford. In the trial, the formula returns the size of just one group.",
        4:"In the code, lowercase `x` holds the five values. Uppercase `X` adds a column of ones for the intercept. Use `np.corrcoef(x, mean_y)[0, 1]` for Pearson correlation. For the desk, average squared errors across each row of forecasts.",
        5:"For two residual vectors, `rx @ ry` multiplies entries in matching positions and sums the products. Keep the interaction in both regressions. When the urban flag is zero, changing delivery days leaves the interaction at zero. What if the flag is one?",
        6:"Save the forecast as a column in `final` before sorting. For each rule, group the picks by week and sum `stockout_days`. For the selected rate, count all product-days in the picks. For coverage, count only stockout product-days across the entire test set.",
        7:"Start with the largest possible offered mean. Subtracting it gives the smallest reduction. For the follow-up, write the original missing mean as a weighted average of the six recovered rates and the four still missing.",
        8:"Trace paths starting with an arrow into D. In the lottery, first circle everyone assigned an offer. Then circle only attendees. Who disappears, and does the comparison group change?",
        9:"Use `model.fit(v[covariates], v.offer).predict_proba(v[covariates])[:, 1]` for adoption probabilities. Set `v['logit']` before splitting the table. For each adopter, pass only controls of the same urban status to `nearest_score_match(candidates, row.logit)`. It returns a row index. Check the distance and store the two indices. A repeated control must appear repeatedly in `v.loc[used]`.",
        10:"Separate the sign of a change from the size of an improvement. If the gap falls, later minus earlier is negative. In the missing report example, `np.isfinite(end)` identifies stores to keep at both dates. In the rollout, `gap[:2]` contains weeks 1 and 2."
    }
    if n in hints:
        prompt += '\n\n<details><summary>Hint if you get stuck</summary>\n\n'+hints[n]+'\n\n</details>'
    work=STARTERS[n]
    diagnose_marker={2:'# Question 3.',5:'# Question 3.',10:'# Separate export.'}
    if n in diagnose_marker:
        split=work.index(diagnose_marker[n])
        work,diagnose_work=work[:split],work[split:]
    cells=[md(f'p-intro-{n}',intro),
           md(f'p-explain-{n}','## 1. Explain\n\n'+explain+'\n'),
           md(f'p-explain-response-{n}','Your explanation: …\n'),
           md(f'p-setup-note-{n}','## Shared support code\n\n'+setup+' If a later cell says a name is undefined, run setup and the preceding work cells again.\n'),
           code(f'p-setup-{n}',source+'\n',hidden=True),
           md(f'p-reconstruct-{n}','## 2. Reconstruct\n\n'+prompt+'\n\nReplace `None` with your calculation. Inspect your outputs and include units.\n\n'+guide.start()),
           code(f'p-work-{n}',work),
           md(f'p-interpret-{n}','Interpret your result here. What does it tell you, and which assumption matters most? …\n'),
           md(f'p-diagnose-{n}','## 3. Diagnose\n\n'+flaw+'\n\nName the mistaken step, show its consequence, and write a corrected version.\n'),
           md(f'p-diagnose-response-{n}','Your diagnosis and correction: …\n'),
           md(f'p-transfer-{n}','## 4. Transfer\n\n'+transfer+'\n\nUse the numbers where provided. For a design question, describe what you would measure and why. You can write your plan in the response cell below or enter it as quoted text in the code.\n'),
           code(f'p-transfer-work-{n}',transfer_code.get(n,'# Use this space for your transfer calculation or a small counterexample.\n')),
           md(f'p-transfer-response-{n}','Your recommendation and limits: …\n'),
           md(f'p-check-{n}','## 5. Review after attempting\n\n'+review+'\n\nCompare with the separate solution notebook. Correct your answer in a different paragraph and explain what changed. A justified request for more evidence can earn full credit.\n')]
    def save(kind,content):
        nb=dict(cells=content,metadata=metadata,nbformat=4,nbformat_minor=5)
        write(f'assets/lesson{n}-{kind}.ipynb',json.dumps(nb,indent=2,ensure_ascii=False)+'\n')
    if n == 9:
        # Keep outcomes in a later cell so the learner can inspect the design first.
        pos = next(i for i,c in enumerate(cells) if c['id']=='p-interpret-9')
        cells[pos:pos] = [
            md('p-freeze-9', '### Which stores will the comparison represent?\n\nRecord the pairs and balance before continuing. Keep them fixed even if the outcome surprises you.\n\n'+outcome_prompt+'\n'),
            code('p-outcome-9', """followup = w['public'].query("cohort=='Voluntary' and 17<=week<=24")
# Average stockout_rate by store_id. Use v.store_id.map(means) to align the rows.
means = None
matched_reduction = None
# X = voluntary_design(v, v.offer.to_numpy()) builds the seven columns.
# b, V, e = fit_ols(X, y) fits all 50 store means in v order.
# For predictions, replace adoption with np.zeros(len(v)) and np.ones(len(v)).
# Subtract the two prediction vectors before choosing whose rows to average.
model_reduction_retained = None
model_reduction_all_adopters = None
print(matched_reduction, model_reduction_retained, model_reduction_all_adopters)
""")]
    if n in diagnose_marker:
        pos=next(i for i,c in enumerate(cells) if c['id']==f'p-diagnose-response-{n}')
        cells.insert(pos,code(f'p-diagnose-work-{n}',diagnose_work))
    save('practice',cells)
    import retail_case
    scope=dict(retail_case.__dict__)
    concepts={
        1:'One product-day is one product monitored for one day. B lost the outcome count but recorded the exposure. We assume exactly one of the two reports for C is correct.',
        2:'Keep only the 28 + 12 = 40 long-wait tickets. These 40 replace the original 100 in the denominator. The draw now describes risk within that group. Changing the group of tickets cannot tell us what changing delivery time would do.',
        3:'Four percentage points is the standard deviation of individual store rates. Independent stores supply separate information, so the standard error of their mean falls in proportion to 1/√n.',
        4:'The slope should be zero. Each positive X has a negative partner with the same outcome, so their contributions to the covariance cancel. Inspect the residuals in order of X to see whether the magnitude of X still predicts the outcome.',
        5:'With urban coded 0, only delivery days change for a nonurban store. For an urban store the interaction also increases by one. Both slopes measure percentage points of stockout rate per extra day.',
        6:'Week 14 outcomes are known at the start of week 15. An error that swaps the fifth and sixth stores can change a visit. An equally large error near the bottom may leave all five picks unchanged. RMSE gives both squared errors the same weight.',
        7:'All 50 offered stores belong in the target mean. An offer can be declined and the outcome still reported. A store can also use alerts and lose its report.',
        8:'Workload is recorded before assignment in both stories. In B the manager can also use unrecorded ability, so two equally busy workers may differ in both offer probability and performance.',
        9:'Delivery time, urban status and baseline rates precede adoption. A close score across locations can pass the original rule and fail the new one. Every accepted pair now agrees on urban status.',
        10:'The first two stores start unusually high. When the disruption ends their rates may fall on their own. We need their average change without alerts to separate recovery from an alert effect.'
    }
    parts = criteria.split('\n\n')
    assert len(parts)==3, n
    reasoning = '## Reasoning and transfer criteria\n'
    for i,(label,question,response) in enumerate(zip(
            ['Explain','Reconstruct','Diagnose','Transfer'],
            [explain,reconstruction,flaw,transfer],[concepts[n],*parts]),1):
        reasoning += f'\n### {i}. {label}\n\n<details><summary>Review the question</summary>\n\n{question}\n\n</details>\n\n{response}\n'
    solutions=[md(f's-intro-{n}',f'# Lesson {n} · Practice solutions\n\nTry the practice notebook first. Run the cells in order or read the saved results. Open **Read the Python line by line** for a calculation and its output check. The numbered answers follow the final report.\n\n{case}\n\n{setup}\n'),
               code(f's-setup-{n}',source+'\n',1,hidden=True)]
    chunks=split_steps(WORK[n])
    assert len(chunks)==len(guide.steps), (n,len(chunks))
    for i,part in enumerate(chunks,1):
        title=guide.steps[i-1]['title']
        solutions.extend([md(f's-note-{n}-{i}',f'## {i}. {title}\n'),code(f's-work-{n}-{i}',part,i+1)])
        exec(compile(part,f'practice-solution-{n}-{i}','exec'),scope)
        solutions.append(md(f's-guide-{n}-{i}',guide.solution(i,part,scope)))
    output=json.dumps(scope['answer'],indent=2,allow_nan=False)+'\n'
    solutions.append(md(f's-report-{n}','## Full report\n\nThe last cell turns the dictionary `answer` into text. `indent=2` groups related results visually. `allow_nan=False` stops if any number is missing or infinite. Follow the named fields below to check your reasoning.\n'))
    solutions.extend([code(f's-result-{n}',"print(json.dumps(answer, indent=2, allow_nan=False))\n",sum(c['cell_type']=='code' for c in solutions)+1,output),
                      md(f's-reasoning-{n}',reasoning+'\n### Reading the output\n\n'+SOLUTION_NOTES[n]+'\n')])
    save('practice-solutions',solutions)
    write(f'assets/lesson{n}-practice-solutions.py',source+'\n'+WORK[n]+"\nprint(json.dumps(answer, indent=2, allow_nan=False))\n")
    write(f'assets/lesson{n}-practice-results.json',output)

SOLUTION_NOTES={
1:'In `allowance_for_B`, −3 means A and C already exceed the limit by three stockouts. A negative count at B is impossible. The extra result `equal_store_low` gives A and C equal weight when C reports eight stockouts. It averages 10% and 20% to get 15%. A product-day drawn from A and C is more likely to come from A, which explains the lower pooled rate of 12.9%. The range reflects unresolved records. A confidence interval would address sampling uncertainty. The 6.5% rate describes visits. If patients can visit repeatedly, we need patient identifiers to count distinct people. The 12.5% mean gives both clinics equal weight.',
2:'The code reports probabilities as fractions. Read 0.18 as 18 stockouts per 100 product-days. The original long-wait share rises from 40% to 75%. Moving 35% of the weight across a 20-point risk gap raises the overall rate by 0.35 × 20 = 7 points. The table does not establish what would happen if delivery were changed. To infer a population probability from a sample, Lesson 3 adds a sampling model and uncertainty.',
3:'The four-point standard deviation describes variation across store rates. With independent stores the standard error of their mean shrinks as 4 ÷ √n. Solving 1.96 × 4 ÷ √n ≤ 1 gives n ≥ 61.4656. Rounding down to 61 would leave the margin just above one point. Keep the margins unrounded when comparing them with 1. The trial formula adds the variation of two independent group means, which explains the factor of two. Using the stated rounded quantiles gives 62.72 per arm, so budget for 126 stores in total. The code uses unrounded normal quantiles, which give the same whole-store counts.',
4:'The fitted line has a total squared error of 14. The rule x² fits these five values exactly. Divide each total by five to compare mean squared errors of 2.8 and 0. Equal weighting works because each value is equally likely. A U shape alone need not give zero correlation if observations concentrate on one side.',
5:'In first_rows, S001 has a delivery residual of +0.379 days and a rate residual of −1.497 percentage points. Their product contributes negatively to the numerator even though the total is positive. Removing the same controls makes the remaining delivery variation orthogonal to every column of Z. That is why the part of the rate fitted by Z contributes zero to the residual product sum. The approximate 95% interval for the urban slope is 1.554 to 1.965 percentage points per day. It describes an adjusted association. A policy change could also affect demand or promotions.',
6:'Updating the previous week’s rate leaves the fitted coefficients unchanged. In the output, `mean_rate` is a percentage and `share` is a fraction. Multiply the latter by 100 to report coverage as a percentage.\n\n**Separate simulation.** Each of 500 new samples gives a line and a quadratic. At x = 0 each prediction equals its fitted intercept. The true mean there is zero, so squaring the average prediction gives estimated squared bias. The quadratic has higher variance but much less squared bias, so adding the same noise variance of one gives expected squared errors near 1.11 versus 3.22 for the line.\n\nA successful paperwork review may prevent a missing form. A low count after reviews begin could therefore reflect effective action. Score competing lists on the same historical mornings before the new reviews started. In the trial, keep the definition of a missing form and the next-day recording deadline identical across offices.',
7:'The 3-point complete-case comparison would describe all offered stores if the ten missing stores also averaged 12%. After recovering six reports, check both sides of the new threshold. At 18% for the last four stores, the reduction is 2.04 points. At 19% it is 1.96 points. Both round to 2.0, so compare before rounding. Recover the last four reports before deciding. These bounds describe possible missing values. Sampling uncertainty is a separate question.',
8:'The helper removes a path when we hold its middle variable fixed. That works here because the middle variable causes both endpoints. The lottery adds a different path, D → attendance ← U → Y, if ability affects participation. Both arrows point into attendance, making it a collider. The path is closed until we condition on attendance. The helper only handles common causes and cannot analyse this path. In the example no controls attend, so a comparison within attendees is impossible.',
9:'Controls S060 and S064 each appear three times. Four others appear twice and four appear once. Their weights sum to one because (2 × 3 + 4 × 2 + 4 × 1) ÷ 18 = 1. Squaring the counts gives 2 × 9 + 4 × 4 + 4 × 1 = 38. Under equal independent control variances the weighted mean has the precision of 18²/38 ≈ 8.53 equally weighted controls. Check the direction of each subtraction. For baseline balance, use adopter minus control. For a reduction in stockouts, use control minus adopter. The regression interval of 2.36 to 3.59 points applies to the model average for the 18 retained adopters. It assumes a suitable mean model and independent store errors with the profiles held fixed. It cannot quantify the uncertainty of the matched estimate or rule out bias from unmeasured causes.',
10:'The output uses positive numbers for reductions in `false_reduction` and `rollout_gain`. The regression coefficient `fixed_effect` reports a signed change in a separate example.\n\nIn the three-period code example, each store’s stockout rate would rise by two percentage points per period. At the final date the first two stores instead fall one point. Their change minus the others’ change is −1 − 2 = −3 points. This illustration has two baseline periods. For the separate week 4 rollout, all three earlier weeks are available for checking trends.'
}

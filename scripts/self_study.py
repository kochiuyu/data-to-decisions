"""Short, hand-checkable examples alongside the complete lecture and retail analysis."""
from typing import NamedTuple
from retail_ui import esc, formula


class Lesson(NamedTuple):
    goal: str
    idea: str
    example: str
    given: str
    calculation: str
    meaning: str
    hint: str
    theory: str
    case: str
    takeaway: str


STUDY = {
    1: Lesson(
        'Calculate the share of days a product was out of stock, even when stores report different numbers of days.',
        'One product on one day counts as one opportunity. Count each opportunity once. A blank means the count is unknown, so check the source before including that row.',
        'How often was a product unavailable?',
        'Store A had 2 stockouts in 10 product-days. Store B had 3 in 40.',
        '(2 + 3) ÷ (10 + 40) = 5 ÷ 50 = 10%',
        'Five of the 50 product-days had a stockout. Averaging the two store percentages gives each store equal weight, even though B contributed four times as many days.',
        'Add the stockout counts. Then add all the product-days. Which of those totals goes on the bottom?',
        'Measurement, sampling and data cleaning',
        'How the retailer checked 1,200 store-weeks',
        'Choose what counts as one observation before you average. The average store and the average product-day can tell different stories.'),
    2: Lesson(
        'Find the stockout rate within a group and explain why it can differ from the overall rate.',
        'A distribution shows how often each outcome occurs. When a question says “among”, first narrow the data to that group. A conditional probability is the share with the outcome inside that group.',
        'What does “among late deliveries” change?',
        'Of 50 deliveries, 20 came late. Four of the late deliveries were followed by a stockout.',
        'Among late deliveries, 4 ÷ 20 = 20%',
        'Across all deliveries, 4 ÷ 50 = 8% were both late and followed by a stockout. The four cases stayed the same. The question changed which deliveries count.',
        'Focus on the slow deliveries. How many deliveries remain after you set the quick ones aside?',
        'Distributions, probability and correlation',
        'How stockout rates vary across 150 stores',
        'Name the group behind each percentage. Different group sizes can change the overall rate even when every group’s own rate stays fixed.'),
    3: Lesson(
        'Plan how many stores to audit for a chosen margin of error.',
        'Different samples give different estimates. A confidence interval shows how precise an estimate is. For independent stores, quadrupling the sample roughly halves the margin of error.',
        'How many independent stores are enough?',
        'Suppose the standard deviation across stores is 5 percentage points. For a 95% interval with a margin of 2 points, use the normal approximation. Multiply the standard deviation by 1.96, divide by the margin and square.',
        '(1.96 × 5 ÷ 2)² = 24.01',
        'Round up to 25 stores. At 24 stores the planned margin is still slightly above 2 points.',
        'Use 4 for the standard deviation and 2 for the margin. Square the whole ratio before rounding up.',
        'Sampling, intervals and hypothesis tests',
        'How the audit compares with the service target',
        'Count the independent units. Many observations in one store can tell you a lot about that store and very little about variation between stores.'),
    4: Lesson(
        'Use a fitted line to predict a rate and spot where the prediction misses.',
        'The slope tells you how much the predicted rate changes per extra day of delivery time. A residual is the actual rate minus the predicted rate. Its sign tells you which way the prediction missed.',
        'Did the line predict too much or too little?',
        'A fitted line starts at 6% and adds 2 percentage points per delivery day. A store waits three days and records 10% stockouts.',
        'Prediction = 6% + 3 × 2% = 12%',
        'The residual is 10% − 12% = −2 percentage points. The line predicted too much. Look for repeated misses like this at similar delivery times.',
        'Start with the actual rate. If the observation is above the fitted line, what sign should the residual have?',
        'Fitted lines, errors and model fit',
        'How delivery time relates to stockouts',
        'Plot residuals against the predictor. A clear pattern can reveal a missed curve even when the residuals average zero.'),
    5: Lesson(
        'Compare stores with the same starting conditions and calculate a separate delivery slope for each location.',
        'Multiple regression compares stores while holding the other included predictors fixed. An interaction lets a slope change between groups. Start with the reference slope and add the change for the group of interest.',
        'Does one extra delivery day mean the same thing everywhere?',
        'A model gives nonurban stores a slope of 1.5 percentage points per day. Its urban interaction adds 0.3 points per day.',
        'Urban slope = 1.5 + 0.3 = 1.8 points per day',
        'For two otherwise similar urban stores, one extra delivery day corresponds to 1.8 points more predicted stockouts. The 0.3 is the difference between the slopes.',
        'The urban indicator is 1. Add the signed interaction to the reference slope, keeping its minus sign.',
        'Controls, interactions and uncertainty',
        'How the two delivery slopes were estimated',
        'Describe the store you mean before you interpret a coefficient. Check whether the data support both the comparison and its precision.'),
    6: Lesson(
        'Choose a forecast that helps a manager decide which five stores to review each week.',
        'Test forecasts on later weeks using only information available when predictions were made. Compare average errors and what each rule finds with the same number of reviews.',
        'Which two stores would you review?',
        'Suppose you can review two stores. Rule A picks stores that later record 7 and 5 stockout days. Rule B picks stores with 6 and 3.',
        'A finds 7 + 5 = 12 days. B finds 6 + 3 = 9 days.',
        'A locates three more stockout days with two reviews. To learn how many a review could prevent, you would need to test the action itself.',
        'Hold both the review dates and the number of slots per week fixed. Compare only outcomes in those slots.',
        'Forecast errors, validation and model choice',
        'How the five-store review queue performed',
        'Evaluate the ranking at the capacity the team actually has. Finding a problem and preventing it are separate questions.'),
    7: Lesson(
        'Estimate the effect of offering alerts when some stores choose not to use them.',
        'Random assignment makes the two groups comparable on average. To evaluate the offer, keep each store in its assigned group. The decision to use an alert can depend on how much help a store needs.',
        'Whose outcomes belong in the comparison?',
        'Twenty stores were offered alerts. Only twelve used them. The average for all twenty was 11%, compared with 14% in the group with no offer.',
        'Estimated reduction = 14% − 11% = 3 percentage points',
        'The offer reduced the rate by an estimated 3 points. Comparing only the twelve users with controls would mix the effect of the offer with differences in who took it up.',
        'Which group membership was decided by chance, and which was a later choice by a manager?',
        'Random assignment and treatment effects',
        'What the pilot tells us about service and cost',
        'Keep the original groups when estimating an offer’s effect. If outcomes go missing, show how much those missing values could change the decision.'),
    8: Lesson(
        'Choose what to adjust for by tracing the causes of adoption and stockouts.',
        'A common cause affects both the decision to adopt alerts and the outcome. It can make groups differ before alerts begin. A step caused by the alert itself may carry part of its effect.',
        'Which difference should we account for?',
        'Stores with long delivery times are more likely to adopt alerts. They also run out of stock more often.',
        'Adoption ← delivery time → stockouts',
        'Compare stores with similar delivery times to block this path. If alerts prompt earlier orders, adjusting for those orders would remove part of the total effect you want to measure.',
        'Trace each path into the offer and out to performance. Which one never passes through workload?',
        'Causal paths and adjustment rules',
        'How the starting mix changes the comparison',
        'Draw the arrows before choosing controls. A measured cause can block a path. An unmeasured cause can leave another path open.'),
    9: Lesson(
        'Decide whether matched stores make a fair comparison and whose effect the comparison describes.',
        'Matching pairs adopters with similar non-adopters using information from before adoption. Check that the groups now look similar on those starting measures. A control can appear in several pairs.',
        'How many distinct controls do three pairs contain?',
        'Three adopters match to stores B, B and C. B has a 12% stockout rate and C has 9%.',
        'Matched control mean = (12% + 12% + 9%) ÷ 3 = 11%',
        'There are two distinct controls. B carries twice the weight of C because it represents two adopters. Repeating B adds no new observation.',
        'Write down the control ID for each pair. How many different IDs are on the list?',
        'Regression adjustment, adoption scores and matching',
        'Which matches improved the starting balance',
        'Count who was retained and who was reused. Compare estimates for the same stores and check balance before drawing a conclusion.'),
    10: Lesson(
        'Separate a change after rollout from the change stores might have seen anyway.',
        'Difference-in-differences compares how much two groups changed. It assumes parallel trends, meaning the groups would have changed by the same amount on average without alerts.',
        'How much of the fall would we expect anyway?',
        'Adopters fall from 18% to 11%. Other stores fall from 13% to 10%. Their 3-point drop suggests adopters would have reached 15% without alerts.',
        'Estimated reduction = 15% − 11% = 4 percentage points',
        'You get the same answer by subtracting the 3-point comparison drop from the 7-point adopter drop. A second change affecting only adopters could distort the result.',
        'Find each group’s drop from its own starting rate. Subtract the comparison group’s drop from the adopters’ drop.',
        'Parallel trends, panel data and regression',
        'How the rollout estimate changes under other assumptions',
        'Compare the same stores over time. Check what else changed at rollout and whether the groups were selected after an unusual week.')
}


def example(n):
    s = STUDY[n]
    return f"""<section id="example" class="short-example" tabindex="-1">
    <p class="eyebrow">Worked example</p><h2>{esc(s.example)}</h2>
    <p>{esc(s.given)}</p>{formula(s.calculation)}
    <p>{esc(s.meaning)}</p></section>"""


def depth_start(n, kind):
    s = STUDY[n]
    label = ('Full method · '+s.theory) if kind == 'method' else ('Retail case · '+s.case)
    return (f'<details id="full-{kind}" class="lesson-depth"><summary>'
            f'{esc(label)}</summary>')

# Each paper exercise supplies its own inputs. Programming extensions remain in the notebooks.
class Exercise(NamedTuple):
    data: str
    first: str
    second: str
    third: str
    hint: str


EXERCISES = {
    1: Exercise(
        'A reports 10 stockouts in 100 product-days. B has 50 days and a blank count. C reports either 8 or 12 stockouts for the same 40 days.',
        'Find both rates for A and C together. What are the lowest and highest possible rates including B?',
        'What goes wrong if you enter zero for B and add both reports for C?',
        'Two clinics record 4 failures in 20 visits and 9 in 180. Compare the rate per visit with the average of the two clinic rates.',
        'Use 140 days for A and C together. For all 190 days, try both extremes for B. For the clinics, calculate once by pooling visits and once by weighting each clinic equally.'),
    2: Exercise(
        'Short deliveries account for 6 stockouts in 60 product-days. Long deliveries account for 12 in 40.',
        'Calculate both group rates and the overall rate. Can you recover the overall rate by weighting the groups?',
        'What does 12 ÷ 100 measure? Which denominator answers “among long deliveries”?',
        'Suppose long deliveries make up 75% of days. Keep each group’s rate fixed. What changes, and can you infer a cause?',
        'Multiply each group’s rate by its share of all days, then add. In the new mix the short-delivery share is 25%.'),
    3: Exercise(
        'Assume independent stores with a standard deviation of 4 percentage points. An audit costs 25 currency units per store.',
        'How many stores give a 95% margin of 1 point? Compare the cost and margin with a budget of 1,000.',
        'If 30 stores each report 140 product-days, why would counting 4,200 independent observations be risky?',
        'For a trial, how many stores per group would detect a 2-point change at 80% power? What if stores share delivery teams?',
        'For the audit, use (1.96 × 4 ÷ margin)² stores. For a fixed budget, the margin is 1.96 × 4 ÷ √stores. For two equal groups, a two-sided 5% test and no losses, use 2 × [(1.96 + 0.84) × 4 ÷ 2]² per group. Round sizes up.'),
    4: Exercise(
        'For X values −2, −1, 0, 1, 2, the outcomes are 4, 1, 0, 1, 4. Give each point the same weight.',
        'Find the best straight line. Compare the total squared errors for predictions 0, 2 and 2 + X.',
        'List the residuals for the best line. Does a zero sum prove that a straight line fits the pattern?',
        'How could a U-shaped service-time curve be predictable with zero correlation? What would you plot?',
        'The two ends mirror each other. Try a horizontal line at the mean. For each candidate, subtract each prediction from its outcome, square the five differences and add.'),
    5: Exercise(
        'After adjusting for the other predictors, the sum of delivery × stockout residual products is 134.282. The sum of squared delivery residuals is 87.715. The urban interaction adds 0.228 points per day.',
        'Divide the two sums. Does the result match the nonurban slope of 1.531? Find the urban slope.',
        'The two coefficient variances are 0.01471 and 0.02593. Twice their covariance is −0.02965. Find the urban slope’s standard error.',
        'If each store contributes 12 weeks, how could you allow for weeks in the same store moving together?',
        'Add the interaction to the nonurban slope. For its uncertainty, add both variances and twice the covariance, then take the square root.'),
    6: Exercise(
        'Over three weeks, each rule picks five stores per week. The forecast finds 352 stockout days with a typical error (RMSE) of 2.96 points. Last week’s rate finds 305 with an error of 4.16.',
        'Which rule finds more stockout days for the same number of reviews? Which has lower error?',
        'Can the retailer claim those extra stockout days would be prevented? What else would you need to know?',
        'A hospital can review five cases daily. When would you gather inputs, how would you score the list and how would you test the review itself?',
        'Count the weekly slots across all three weeks. Separate the outcomes that appeared on the list from the outcomes that changed because someone acted.'),
    7: Exercise(
        'Of 50 stores offered alerts, 40 report a mean of 12%. All 50 controls report a mean of 15%.',
        'Find the possible reductions if the ten missing stores average anywhere from 0% to 100%. Try again with 12% to 20%.',
        'Would dropping stores that ignored the offer preserve random assignment?',
        'Design a staff training trial. Who gets the offer, when will you measure results and what improvement would justify expansion?',
        'Let m be the missing stores’ mean in percent. The full offered group averages (40 × 12 + 10 × m) ÷ 50. Subtract that value from 15 for each endpoint.'),
    8: Exercise(
        'Workload W affects a coaching offer D and performance Y. Coaching affects performance. In a second team, unrecorded ability U also affects both the offer and performance.',
        'Draw the paths into the offer and out to performance. When is adjusting for workload enough?',
        'If the model predicts performance very well, can you rule out bias from ability?',
        'How could the manager change the study if ability matters?',
        'Start each path with an arrow pointing into D. Cross out paths through W. Check whether you can still reach Y along a common cause.'),
    9: Exercise(
        'Of 26 adopters, 8 lack a suitable match. The remaining pairs use 10 distinct controls. After matching, the group differences in standard deviation units are 0 for delivery time, 0 for urban status and −0.079 for baseline stockouts.',
        'How many adopters remain? Which measured difference remains, and how large is it?',
        'One control appears three times. How many outcomes does it supply? How does reuse affect precision?',
        'Whose effect can you report? What would you need to include the excluded stores?',
        'Count distinct stores separately from pairs. A difference of zero means equal group means for that variable. A control with triple weight contributes nine times its single-weight variance term.'),
    10: Exercise(
        'No stores receive alerts. Unusually high stores fall from 18% to 14%, while others rise from 10% to 14%.',
        'What apparent reduction would you calculate? How could selecting an unusual week create it?',
        'In a separate file, A and B start at 20% and 10%. Only A reports again, at 18%. Compare the change in the reported average with A’s own change.',
        'Before a real rollout, how would you check earlier trends, missing stores and other changes affecting just one group?',
        'Treat a rise as a negative drop. For the second question, first average both starting rates. Then use only the store observed twice.')
}


# Evidence is visible before students make a decision. The original memo follows the reveal.
DECISIONS = {
    1: ('The cleaned file has 1,200 store-weeks. Each covers 20 products for seven days. The overall stockout rate is 12.74%.', 'Another store reports a blank count. Can you include that week in the rate?'),
    2: ('The mean rate across 150 stores is 12.74%. You want to know how common poor service is among stores with long delivery times.', 'To find the share above target in that group, which stores belong in the denominator?'),
    3: ('The audit of 30 randomly selected stores puts stockouts at 11.50%. Its 95% interval runs from 10.22% to 12.78%, above the 10% target.', 'Each store reports 140 product-days. Should the calculation of precision treat these as 4,200 independent observations?'),
    4: ('The fitted rate rises by about 1.62 percentage points per extra delivery day. One store has a positive residual.', 'What does the residual tell you about that store? How is that different from the slope?'),
    5: ('The delivery slopes are 1.53 and 1.76 points per day. A joint test finds a difference between the lines, yet the test of slopes alone is inconclusive.', 'Could both results be right? Think about where each line starts.'),
    6: ('The curved model fits earlier weeks better. The straight-line model makes smaller errors on later validation weeks.', 'Which model should you choose before opening the final test results?'),
    7: ('The pilot estimates a 3.49-point stockout reduction. Its 95% interval spans 2.36 to 4.62 points. Alerts pay for themselves at about 2.38 points.', 'How strong is the evidence that service improves? How sure are you that the retailer saves money?'),
    8: ('Managers chose whether to adopt alerts. After an alert arrives, a store may place an emergency order that prevents a stockout.', 'To measure the total effect of alerts, should you adjust for those emergency orders?'),
    9: ('Matching suggests a 3.54-point reduction for 19 adopters, but the groups now differ more in urban location. Regression gives 3.38 points for all 26 adopters.', 'Can the director take the larger estimate as stronger evidence? Which stores should be compared?'),
    10: ('The estimated reduction is 4.59 points. Each point is worth 8.40 currency units per store per week. Alerts cost 20 per week.', 'Suppose a separate change helped only adopters by 1 point. Roughly how much of the reduction and weekly saving would you still credit to alerts?')
}

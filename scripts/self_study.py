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
    follow_up: str


STUDY = {
    1: Lesson(
        'You can visit one store today to help prevent empty shelves. Store A reported 2 days without milk. Store B reported 3. Would you pick B?',
        'A ran out on 2 of 10 days (20%). B ran out on 3 of 40 (7.5%). Visit A first. Its rate was higher.',
        'Did the stores keep stockouts at or below 10% overall?',
        'One product in one store on one day is a product-day. If it’s unavailable, that’s a stockout.',
        '(2 + 3) ÷ (10 + 40) = 5 ÷ 50 = 10%',
        'Yes. Milk was missing on 5 of 50 checks. B made four times as many checks as A, so its rate gets four times the weight.',
        'How many stockouts did both stores report? How many product-days did they check altogether?',
        'Measurement, sampling and data cleaning',
        'Which store reports can we trust?',
        'Ask “Out of how many?” Count each check once. Verify blanks before choosing where to visit.',
        'Out of how many days?'),
    2: Lesson(
        'You’re investigating late deliveries. Two managers agree on four stockouts but report different percentages. Who’s right?',
        'Of 50 deliveries, 20 were late. One manager counts all 50. The other asks what happened among those 20. That narrower question gives a conditional probability.',
        'Which figure describes late deliveries?',
        'Of 50 deliveries, 20 arrived late. Stockouts followed 4 late deliveries.',
        'Among late deliveries, 4 ÷ 20 = 20%',
        'Use 20%. The 8% (4 of 50) counts deliveries that were both late and followed by a stockout. Can we compare this with on-time deliveries? We know 30 arrived on time, but still need the number followed by a stockout.',
        'Count only the slow deliveries. How many of those came before a stockout?',
        'Distributions, probability and correlation',
        'Which stores most often miss the target?',
        'A change in the mix of deliveries can move the overall rate even when neither group’s rate changes.',
        'Which deliveries did each manager count?'),
    3: Lesson(
        'Checking all 150 stores is expensive. Would doubling your visits halve the margin of error?',
        'Different random samples give different averages. A margin of error shows how far the interval extends either way. Halving it takes about four times as many independent stores.',
        'Will 24 stores give a two-point margin?',
        'Assume a standard deviation of 5 percentage points across stores. For a 95% interval, use the normal approximation. Multiply by 1.96, divide by the margin and square.',
        '(1.96 × 5 ÷ 2)² = 24.01',
        'Round up to 25. With 24 stores the margin would still exceed two points.',
        'Use 4 for the standard deviation and 2 for the margin. Round up only after squaring.',
        'Sampling, intervals and hypothesis tests',
        'Is the chain still above its 10% limit?',
        'Count independent stores. Checks within one store share conditions and give less information about other stores.',
        'What does another visit buy you?'),
    4: Lesson(
        'A store waits three days for deliveries. Before sending help, how does its 10% compare with similar stores?',
        'Use a fitted line as a benchmark. Its slope is the predicted change per extra delivery day. The residual is the actual rate minus the prediction.',
        'Did the store beat its benchmark?',
        'A store waited three days and recorded 10% stockouts. The line starts at 6% and adds 2 percentage points per day.',
        'Prediction = 6% + 3 × 2% = 12%',
        'Yes. The residual is 10% − 12% = −2 points. Look for positive residuals to spot unexpectedly high rates.',
        'Subtract the prediction from the actual rate. If the store sits above the line, which sign should you get?',
        'Fitted lines, errors and model fit',
        'Does one line fit all 150 stores?',
        'One big miss can flag a store. A pattern of misses can flag a poor benchmark.',
        'What would you expect for a three-day wait?'),
    5: Lesson(
        'Two stores wait four days. The city store runs more promotions and sells out more often. Why?',
        'Multiple regression compares stores at the same demand and promotion levels. An interaction lets an extra delivery day matter differently in each location.',
        'What does another day mean in the city?',
        'Suppose the predicted rate rises 1.5 points per extra day outside the city. The city adjustment adds 0.3.',
        'Urban slope = 1.5 + 0.3 = 1.8 points per day',
        'For similar city stores, another day corresponds to 1.8 more percentage points. The 0.3 is the difference between slopes.',
        'Start with 1.2. Add the city adjustment with its minus sign.',
        'Controls, interactions and uncertainty',
        'Can we tell whether the slopes differ?',
        'Compare similar stores. Two lines can differ in height even when their slopes are equal.',
        'How could you make the comparison fairer?'),
    6: Lesson(
        'Two forecasts disagree. One fits past weeks better. Would you trust it with all five visits?',
        'Replay past Mondays using only information available then. Rank five stores a week for review. First try a smaller example with two stores per list.',
        'Which list spotted more shortages?',
        'Replay one week without visits. Count one shop-day when milk runs out at one shop on one day. A’s two shops recorded 7 and 5 such days. B’s recorded 6 and 3.',
        'A finds 7 + 5 = 12 shop-days. B finds 6 + 3 = 9 shop-days.',
        'A spotted three more shop-days of shortages with the same number of picks. We still need a test to learn whether visits prevent stockouts.',
        'Give both lists the same weeks and the same number of visits. Which performance could you observe later?',
        'Forecast errors, validation and model choice',
        'Which forecast earned the five visits?',
        'Test forecasts on later weeks at real capacity. Finding a problem leaves open whether visiting helps.',
        'How can you rehearse next Monday’s decision?'),
    7: Lesson(
        'You pay for weekly alerts. In a trial, only 12 of 20 stores offered alerts use them. Should the other eight count?',
        'Yes. You pay to offer alerts. If a lottery assigned the offer, keep each store in its original group. Users may already differ from nonusers.',
        'How much did the offer help?',
        'The 20 stores offered alerts averaged 11% stockouts. Those randomly assigned no offer averaged 14%.',
        'Estimated reduction = 14% − 11% = 3 percentage points',
        'The estimated benefit is 3 points. Dropping the eight nonusers would undo the fair comparison.',
        'Which decision did the lottery make? Which decision did managers make?',
        'Random assignment and treatment effects',
        'Did the pilot save enough to cover the cost?',
        'Measure the offer using the original groups. Check whether the benefit covers its cost.',
        'What exactly are you paying for?'),
    8: Lesson(
        'In this example, stores that signed up ran out more often. Could slower deliveries make helpful alerts look harmful?',
        'Long waits could encourage sign-up and leave shelves empty. Draw an arrow from this shared cause to each outcome.',
        'Which stores should you compare?',
        'Adoption means choosing alerts. The arrows show what the wait might affect.',
        'Adoption ← delivery time → stockouts',
        'Compare stores with similar waits. That blocks this path. Adjusting for earlier orders prompted by alerts could hide part of the benefit.',
        'Trace paths from coaching back to a shared cause and on to performance. Which path avoids workload?',
        'Causal paths and adjustment rules',
        'How much does delivery time explain?',
        'Check the timing. A shared cause can distort a comparison. A response to alerts can be part of their benefit.',
        'What could affect both sign-up and stockouts?'),
    9: Lesson(
        'You want a comparison for each of three stores using alerts. Two searches pick the same shop. Is that fair?',
        'Match to a store without alerts, called a control, using conditions before sign-up. Reuse is allowed. Check similarity and count distinct controls.',
        'How much weight does each store get?',
        'The matches are B, B and C. B recorded 12% stockouts and C recorded 9%. Give each adopter one vote.',
        'Matched control mean = (12% + 12% + 9%) ÷ 3 = 11%',
        'B counts twice in the average. Counting its second appearance as independent evidence would overstate precision.',
        'List the four control store names. How many different names do you see?',
        'Regression adjustment, adoption scores and matching',
        'Did matching make the comparison fairer?',
        'Check who dropped out, who counted twice and which differences remain. Compare methods on the same stores.',
        'What makes a useful match?'),
    10: Lesson(
        'Imagine stockouts fell from 18% to 11% after alerts began. Should you pay to expand based on all seven points?',
        'Other stores improved from 13% to 10%. Use that three-point drop if both groups would have changed equally without alerts. That’s the parallel trends assumption.',
        'How much did alerts add?',
        'Without alerts we’d expect a fall from 18% to 15%. We observed 11%.',
        'Estimated reduction = 15% − 11% = 4 percentage points',
        'Subtracting the two drops gives the same four points. This is difference-in-differences. What else might have helped only the alert stores?',
        'Find each group’s drop and subtract the drop in stores without alerts.',
        'Parallel trends, panel data and regression',
        'Would a second improvement change the spending decision?',
        'Follow the same stores. Check whether another change helped just one group before expanding.',
        'What happened where alerts never arrived?'),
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
        'A reports 10 stockouts in 100 product-days. B’s count is blank for 50 product-days. C reports both 8 and 12 for the same 40.',
        'Find both combined rates for A and C. What range is possible with B?',
        'Why not enter zero for B and count C twice?',
        'Two clinics report 4 failures in 20 visits and 9 in 180. Compare the rate per visit with the average clinic rate.',
        'A and C cover 140 product-days. B’s blank means we don’t know the count. Try 0 and 50 to find the extremes. For the clinics, compare counting each visit equally with counting each clinic equally.'),
    2: Exercise(
        'Short waits account for 6 stockouts in 60 product-days. Long waits account for 12 in 40.',
        'Find each rate. Can you recover the total rate by weighting the groups?',
        'What does 12 ÷ 100 measure? What about 12 ÷ 40?',
        'If long waits now cover 75% of days, with both rates unchanged, what happens? Can you infer a cause?',
        'Multiply each group’s rate by its share of all days, then add. In the new mix the short-delivery share is 25%.'),
    3: Exercise(
        'Each independently sampled store costs 25 currency units to audit. Store rates have a standard deviation of 4 percentage points. Use the normal approximation.',
        'What would a one-point margin cost at 95% confidence? What margin would 1,000 buy?',
        'Are 140 checks in each of 30 stores equivalent to 4,200 independent visits?',
        'For a separate trial, assume equal groups, independent stores and no losses. With a two-sided 5% test and 80% power, how many stores per group would detect a two-point difference? What if stores share delivery teams?',
        'For the audit, use (1.96 × 4 ÷ margin)² stores. For a fixed budget, the margin is 1.96 × 4 ÷ √stores. For two equal groups, a two-sided 5% test and no losses, use 2 × [(1.96 + 0.84) × 4 ÷ 2]² per group. Round sizes up.'),
    4: Exercise(
        'At X = −2, −1, 0, 1, 2 the outcomes are 4, 1, 0, 1, 4. Weight them equally.',
        'Which line minimizes squared errors? Compare totals for 0, 2 and 2 + X.',
        'List the winning line’s residuals. Does a zero sum mean a good fit?',
        'How can a U-shaped relationship be predictable with zero correlation? Sketch it.',
        'The ends match. Try a horizontal line at the mean. For each line, subtract each prediction from the actual value, square the differences and add. A zero sum can hide opposite errors.'),
    5: Exercise(
        'After adjustment, delivery and stockout residuals have a product sum of 134.282. Squared delivery residuals sum to 87.715.',
        'Divide the sums. Does the nonurban slope match 1.531? Add 0.228 for the city.',
        'The estimated nonurban slope and city adjustment have variances of 0.01471 and 0.02593, respectively. Twice the covariance is −0.02965. What is the city slope’s standard error?',
        'How would you allow for 12 weeks from one store moving together?',
        'The residuals are what remains after accounting for other predictors. Divide the totals to get the adjusted slope. For the sum of two slopes, add both variances and twice the covariance. Take the square root. For repeated weeks, treat stores as clusters.'),
    6: Exercise(
        'Replay three weeks of records. Each rule flags five stores per week for possible visits. Each store tracks 140 product-days per week, counting each product on each day. The forecast flagged stores with 352 stockout product-days in total. Ranking by last week’s rate captured 305. Across all 450 store-weeks (150 stores × 3 weeks), forecast errors (RMSE) were 2.96 and 4.16 percentage points, respectively.',
        'How many more stockout product-days did the forecast identify? Which rule had lower error?',
        'How could you test whether visits prevent stockouts?',
        'A hospital can review five cases daily. When would you gather inputs, score the list and test whether reviews help?',
        'Compare the two totals for 15 slots each. For prediction error, smaller is better. Did the replay test an intervention?'),
    7: Exercise(
        'Of 50 stores offered alerts, 40 report an average of 12%. All 50 controls average 15%.',
        'Find the range of reductions if the missing ten average 0% to 100%. Then try 12% to 20%.',
        'Would dropping nonusers preserve random assignment?',
        'Design a training trial. Who gets the offer, when do you measure results and what gain would justify expansion?',
        'Let m be the missing stores’ mean in percent. The full offered group averages (40 × 12 + 10 × m) ÷ 50. Subtract that value from 15 for each endpoint.'),
    8: Exercise(
        'Workload W affects coaching D and performance Y. Coaching affects performance. In another team, unrecorded ability U also affects D and Y.',
        'Draw both graphs. When does adjusting for workload suffice?',
        'Can accurate predictions rule out bias from ability?',
        'How could the manager redesign the study?',
        'Start each path with an arrow pointing into D. Cross out paths through W. Check whether you can still reach Y along a common cause.'),
    9: Exercise(
        'The redesigned rule requires the same urban status. Of 26 adopters, 8 lack a match. The rest share 10 controls. After matching, standardized gaps are 0 for delivery, 0 for location and −0.079 for prior stockouts.',
        'How many adopters remain? Which gap persists, and how large is it?',
        'One control appears three times. How many outcomes does it supply? What happens to precision?',
        'Whom can you speak for? What would help include the others?',
        'Count distinct controls separately from pairs. For a control used three times, its weight enters the mean three times. Its contribution to the variance depends on the square of that weight.'),
    10: Exercise(
        'Nobody gets alerts. High rates fall from 18% to 14%. Others rise from 10% to 14%.',
        'How large is the apparent benefit? Could choosing an unusual week create it?',
        'In another file, A and B start at 20% and 10%. Only A reports again, at 18%. Compare the average change with A’s own change.',
        'How would you check earlier trends, missing stores and events affecting just one group?',
        'Treat a rise as a negative drop. For the second question, first average both starting rates. Then use only the store observed twice.')
}


# Evidence is visible before students make a decision. The original memo follows the reveal.
DECISIONS = {
    1: ('The chain’s stockout rate is 12.74%, above its 10% limit.', 'A weekly report lists 140 product-days but leaves stockouts blank. Should you enter zero?'),
    2: ('Of 79 stores with long waits, 78 missed the 10% target. With shorter waits, 52 of 71 missed it.', 'Which group missed more often? Why not divide by 150?'),
    3: ('A random audit of 30 stores found 11.50% stockouts. The 95% interval is 10.22% to 12.78%.', 'Is the interval above 10%? Should we use 30 or 4,200 to judge precision?'),
    4: ('The chain’s fitted line rises 1.62 points per extra delivery day. A store has a positive residual.', 'Would you check that store? Does a positive residual tell you why it ran out?'),
    5: ('The slopes are 1.53 and 1.76 points per day. The lines differ, yet the slope difference is uncertain.', 'Can both findings be right? Consider two parallel lines at different heights.'),
    6: ('The curve fits past weeks better. The straight line wins on later validation weeks.', 'Which rule would you lock in before the final test? Why?'),
    7: ('The chain’s pilot suggests a 3.49-point reduction. Its 95% interval runs from 2.36 to 4.62 points. Alerts pay for themselves at 2.38 points.', 'Does that range support better service? Does it rule out a loss?'),
    8: ('An alert prompts an emergency order that prevents a stockout.', 'What benefit could you miss by holding orders fixed?'),
    9: ('Return to the original propensity-score match, before requiring the same urban status. It suggests a 3.54-point reduction for 19 adopters, but location balance worsened. Regression gives 3.38 points for all 26 adopters.', 'Which stores should you compare before judging the methods? What still needs checking?'),
    10: ('For this calculation use the rollout estimate of 4.585714 percentage points. Round only the final saving to two decimals. Each point saves 8.40 currency units per store per week. Alerts cost 20.', 'A separate change helped adopters alone by one point. What reduction and weekly saving remain?'),
}

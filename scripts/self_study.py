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
        'A checked on 10 days and B on 40. B had four times as many chances to report an empty shelf. Divide each count by the days that shop checked. A ran out on 2 of 10 days (20%) and B on 3 of 40 (7.5%). If the priority is the higher observed rate, visit A first.',
        'Did the stores keep stockouts at or below 10% overall?',
        'A was out of milk on 2 of 10 checks and B on 3 of 40. Each check covers one product at one store on one day, called a product-day. For the overall rate, count each product-day once.',
        '(2 + 3) ÷ (10 + 40) = 5 ÷ 50 = 10%',
        'Yes. Milk was missing on 5 of 50 checks. B made four times as many checks as A, so its rate gets four times the weight.',
        'How many stockouts did both stores report? How many product-days did they check altogether?',
        'Measurement, sampling and data cleaning',
        'Which store reports can we trust?',
        'Ask “Out of how many?” Count each check once. Verify blanks before choosing where to visit.',
        'How many chances did each store have to report a shortage?'),
    2: Lesson(
        'You’re investigating late deliveries. Two managers count the same four late deliveries followed by stockouts. One reports 8%, the other 20%. Could both be right?',
        'Of 50 deliveries, 20 were late. One manager counts all 50. The other asks what happened among those 20. That narrower question gives a conditional probability.',
        'Your delivery is already late. How often did a stockout follow in similar cases?',
        'Of 50 deliveries, 20 arrived late. Stockouts followed 4 of those 20. Since you already know your delivery is late, set the 30 on-time deliveries aside.',
        'Among late deliveries, 4 ÷ 20 = 20%',
        'Use 20%. The 8% (4 of 50) counts deliveries that were both late and followed by a stockout. Can we compare this with on-time deliveries? We know 30 arrived on time, but still need the number followed by a stockout.',
        'Set the quick deliveries aside. Of the slow deliveries, how many were followed by a stockout?',
        'Distributions, probability and correlation',
        'Which stores most often miss the target?',
        'Name the group before you divide. The share of long-wait stores above target tells you how widespread the problem is in that group. It cannot tell you how much faster deliveries would help.',
        'Which deliveries did each manager count?'),
    3: Lesson(
        'Checking all 150 stores is expensive. If you double the number of randomly selected stores, will you halve the margin of error?',
        'Imagine sending two teams to audit different random samples. Their averages will usually differ. The margin of error describes the uncertainty around one estimate. With independent stores and the same spread and confidence level, it shrinks in proportion to one divided by the square root of the sample size.',
        'Will 24 stores give a two-point margin?',
        'For this planning example, treat stores as independent draws from a large population. The standard deviation across stores is 5 percentage points. For a 95% interval, approximate the margin by 1.96 × 5 divided by the square root of the store count. To get a margin of 2 points, solve for that square root, then square it.',
        '(1.96 × 5 ÷ 2)² = 24.01',
        'With 24 stores the margin is about 2.0004 points. Rounding it to 2.00 hides a small shortfall. Round the store count up to 25 for a margin of 1.96 points.',
        'Divide 1.96 × 4 by the target margin of 2 points. This gives the minimum square root of the store count. Square it before rounding up.',
        'Sampling, intervals and hypothesis tests',
        'Is the chain still above its 10% limit?',
        'Count independent stores. Checks within one store share conditions and give less information about other stores.',
        'How much precision do extra stores buy?'),
    4: Lesson(
        'A store waits three days for deliveries and has a 10% stockout rate. Before sending help, what rate would you expect at that delivery time?',
        'A 10% rate is high for a store expected to have 8% stockouts and low for one expected to have 12%. A fitted line gives each wait time its own benchmark. Subtract that benchmark from the observed rate to find the residual.',
        'Did the store beat its benchmark?',
        'A store waited three days and recorded 10% stockouts. For this small example, use a line that starts at 6% and adds 2 percentage points per delivery day.',
        'Prediction = 6% + 3 × 2% = 12%',
        'Yes. The residual is 10% − 12% = −2 percentage points. The minus sign means fewer stockouts than expected. To investigate unusually frequent shortages, look for large positive residuals.',
        'Subtract the prediction from the actual rate. If the store sits above the line, which sign should you get?',
        'Fitted lines, errors and model fit',
        'Does one line fit all 150 stores?',
        'One big miss can flag a store. A pattern of misses can flag a poor benchmark.',
        'What would you expect for a three-day wait?'),
    5: Lesson(
        'Two stores wait four days for deliveries. The city store runs more promotions and sells out more often. Would its forecast still be higher if both ran the same promotions?',
        'First compare the two locations at the same demand, promotion level and wait. Then add one day to the wait in both forecasts. Does the gap change? Multiple regression lets us hold the other factors fixed. An interaction lets the gap change with the wait.',
        'What does another day mean in the city?',
        'For this example, suppose both forecasts are 10% at a four-day wait. Keep demand and promotions fixed. Moving to five days adds 1.5 percentage points outside the city. The city increase is 0.3 points larger.',
        'Urban slope = 1.5 + 0.3 = 1.8 points per day',
        'The five-day forecasts are 11.5% outside the city and 11.8% in the city. The city rate rose by 1.8 points. The gap between locations grew by only 0.3 points.',
        'Start with 1.2. Add the city adjustment with its minus sign.',
        'Controls, interactions and uncertainty',
        'Can we tell whether the slopes differ?',
        'Compare similar stores. Two lines can differ in height even when their slopes are equal.',
        'How could you make the comparison fairer?'),
    6: Lesson(
        'Two forecasts disagree about which five stores to visit next week. One fits past weeks better. How could you test whether it will also pick out future shortages?',
        'Imagine sealing each list on Monday morning. Open it on Sunday and count the shortages recorded at the listed stores. Both forecasts get the same number of picks. Try two picks here before moving to five in the full case.',
        'Which list spotted more shortages?',
        'Replay one week without visits. Count one shop-day of shortage if any product runs out at a shop that day. A’s two shops recorded 7 and 5 such days. B’s recorded 6 and 3.',
        'A finds 7 + 5 = 12 shop-days. B finds 6 + 3 = 9 shop-days.',
        'A wins this week by 12 − 9 = 3 shop-days. A higher count is useful here because the aim is to locate existing problems. Nobody visited the stores, so the records cannot tell us how many shortages a visit would prevent.',
        'Give both lists the same weeks and the same number of visits. Which performance could you observe later?',
        'Forecast errors, validation and model choice',
        'Which forecast earned the five visits?',
        'Test forecasts on later weeks at real capacity. Finding a problem leaves open whether visiting helps.',
        'How can you rehearse next Monday’s decision?'),
    7: Lesson(
        'You pay for every store offered weekly alerts. In a small example, only 12 of 20 stores offered alerts use them. Should the other eight count when judging the offer?',
        'The lottery decided who received an offer. Managers decided whether to act on it. If the chain buys the service again, some managers may ignore it again. Keep those stores in the offer group to estimate what the chain can expect for its money.',
        'How much did the offer help?',
        'The 20 stores offered alerts averaged 11% stockouts. Those randomly assigned no offer averaged 14%.',
        'Estimated reduction = 14% − 11% = 3 percentage points',
        'Offering alerts reduced the estimated rate by 3 points. Dropping the eight nonusers would select managers who chose to act. They might also be quicker to reorder even without alerts.',
        'Which decision did the lottery make? Which decision did managers make?',
        'Random assignment and treatment effects',
        'Did the pilot save enough to cover the cost?',
        'Measure the offer using the original groups. Check whether the benefit covers its cost.',
        'What exactly are you paying for?'),
    8: Lesson(
        'Suppose stores that chose alerts ran out more often than stores without alerts. Could slow deliveries make a useful service look harmful?',
        'Imagine removing the alerts. The stores with slower deliveries would still face a longer wait for stock. Comparing them with faster stores could confuse the effects of the wait and the alert.',
        'Which stores should you compare?',
        'Read both arrows starting at delivery time. A long wait may prompt a manager to sign up for alerts and may also leave shelves empty before the next shipment.',
        'Adoption ← delivery time → stockouts',
        'Compare stores with and without alerts that had similar waits before sign-up. This addresses one source of bias. Let order timing after sign-up vary, because ordering sooner may be how alerts help.',
        'Trace paths from coaching back to a shared cause and on to performance. Which path avoids workload?',
        'Causal paths and adjustment rules',
        'How much does delivery time explain?',
        'Check the timing. A shared cause can distort a comparison. A response to alerts can be part of their benefit.',
        'What could affect both sign-up and stockouts?'),
    9: Lesson(
        'You want a comparison for each of three stores using alerts. Two searches pick the same shop. Is that fair?',
        'For each store that adopted alerts, look for a store without them that had similar demand and delivery times before sign-up. That comparison store is called a control. If B is the closest match twice, forcing a different match may make the second comparison less fair.',
        'How much weight does each store get?',
        'The matches are B, B and C. B recorded 12% stockouts and C recorded 9%. Give each adopter one vote.',
        'Matched control mean = (12% + 12% + 9%) ÷ 3 = 11%',
        'B supplies two thirds of the average. If B revises its rate from 12% to 15%, two entries rise by 3 points. The average rises by (2 × 3) ÷ 3 = 2 percentage points. The three matches draw on only two distinct records.',
        'Write down the control store ID for each pair. Count the different IDs.',
        'Regression adjustment, adoption scores and matching',
        'Did matching make the comparison fairer?',
        'Check who dropped out, who counted twice and which differences remain. Compare methods on the same stores.',
        'What makes a useful match?'),
    10: Lesson(
        'Imagine stockouts fell from 18% to 11% after alerts began. Should you pay to expand based on all seven points?',
        'Ask where the alert stores would have ended up without the service. We can observe the change in other stores. Assuming the same change would have occurred in the alert stores is called parallel trends.',
        'How much did alerts add?',
        'Alert stores fell from 18% to 11%. Other stores fell from 13% to 10%. Assume both groups would have improved by the same number of points without alerts. Apply the other stores’ 3-point drop to the alert stores’ own starting rate. That gives 18% − 3 points = 15%.',
        'Estimated reduction = 15% − 11% = 4 percentage points',
        'You can also compare the two drops directly. Alert stores improved by 7 points and other stores by 3, leaving 7 − 3 = 4 points. This is difference-in-differences. If only alert stores hired extra staff, how much of that difference could you still attribute to alerts?',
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
        'Each product-day can record at most one stockout. Store A reports 10 in 100 product-days. B’s count is blank for 50 product-days. For the same 40 product-days at C, one report says 8 and the other says 12. Assume one is correct.',
        'Combine A and C twice, once using 8 and once using 12 for C. If you include B as well, what are the lowest and highest possible rates across all three stores?',
        'Why not enter zero for B and count C twice?',
        'Two clinics report 4 failures in 20 visits and 9 in 180. Calculate the overall failure rate per visit and the average of the two clinic rates. Which describes a visit drawn at random from all 200 visits?',
        'A and C cover 140 product-days. B’s blank means we don’t know the count. Try 0 and 50 to find the extremes. For the clinics, compare counting each visit equally with counting each clinic equally.'),
    2: Exercise(
        'Of 100 product-days, 60 involved short waits and 40 involved long waits. Stockouts occurred on 6 short-wait and 12 long-wait product-days.',
        'Find the stockout rate in each group. Combine the rates using each group’s share of product-days, then check by pooling the counts.',
        'What does 12 ÷ 100 measure? What about 12 ÷ 40?',
        'In another month, 75% of product-days involve long waits. Rates remain 10% for short waits and 30% for long waits. What is the new overall rate? Would shortening waits necessarily prevent stockouts?',
        'For each fraction, name the product-days you are counting out of. For the new month, sketch 100 product-days and split them into two groups before applying the rates.'),
    3: Exercise(
        'For this planning exercise, assume a large population of independent stores. Each audit costs 25 currency units per store. Store rates have a standard deviation of 4 percentage points in the audit and in both trial groups. Use the normal approximation.',
        'How much would a margin of at most one percentage point cost at 95% confidence? What margin would 1,000 currency units buy instead?',
        'A separate audit makes 140 checks at each of 30 independent stores. Why would treating all 4,200 checks as independent give misleading precision for the mean store rate?',
        'Plan a trial with two equal groups of independent stores, a standard deviation of 4 percentage points in each group and no losses. For a two-sided 5% test with 80% power to detect a two-point difference, how many stores are needed per group? What if stores share delivery teams?',
        'For the audit, use (1.96 × 4 ÷ margin)² stores. For a fixed budget, the margin is 1.96 × 4 ÷ √stores. For two equal groups, a two-sided 5% test and no losses, use 2 × [(1.96 + 0.84) × 4 ÷ 2]² per group. Round sizes up.'),
    4: Exercise(
        'At X = −2, −1, 0, 1, 2 the outcomes are 4, 1, 0, 1, 4. Weight them equally.',
        'Try three prediction rules. Always predict 0, always predict 2, or predict 2 + X. For each rule, sum the five squared errors. Which rule gives the lowest total?',
        'List the winning line’s residuals in order of X. Where does it predict too little or too much? What would you miss by checking only their sum?',
        'Sketch the points for X = −2, −1, 0, 1, 2 and outcomes 4, 1, 0, 1, 4. Why is the linear correlation zero? Find a curved rule that predicts every point.',
        'Write one prediction under each outcome. Subtract the prediction from the outcome before squaring. For the sketch, compare the heights at X and −X.'),
    5: Exercise(
        'Regress delivery days and stockout percentages separately on the same controls (a constant, urban status, demand minus 100, promotion share and delivery days times urban status). For each store, multiply its two residuals. The sum of these products is 134.282 day × percentage points. Squared delivery residuals sum to 87.715 days².',
        'Divide the first sum by the second to get the nonurban slope. The city interaction adds 0.228 percentage points per day. What are the two slopes to three decimal places?',
        'The estimated variances of the nonurban slope and city adjustment are 0.01471 and 0.02593 in (percentage points per day)². Twice their covariance is −0.02965. Find the city slope’s standard error in percentage points per day. What happens if you ignore the covariance?',
        'Suppose each store reports 12 weeks of data. How would you account for errors that move together within a store? What if several stores share a delivery depot?',
        'The units of the slope should reduce to percentage points per day. For a sum, add the two variances and twice the covariance before taking the square root. For repeated weeks, ask which observations could share a supply disruption.'),
    6: Exercise(
        'Replay three weeks without visits. Each rule picks five stores each week. At each store, staff check 20 products daily for seven days. The model’s picks recorded 352 stockout product-days. Picks based on last week’s rate recorded 305. Across all 450 store-weeks, root mean squared error (RMSE) was 2.96 percentage points for the model and 4.16 for last week’s rate.',
        'Which rule found more stockout product-days, and by how many? What percentage of each list’s product-days had stockouts? Which rule had the lower RMSE? Explain why the two comparisons use different numbers of store-weeks.',
        'Can you count that difference as shortages prevented? Design a test of whether store visits help.',
        'A hospital office can review five bookings each morning for missing paperwork. The next day it records which bookings lacked a required form. How would you test a ranking rule, then test whether reviews reduce missing forms?',
        'Multiply the number of weekly slots by three weeks, then by the number of product-days per slot. For RMSE, include even the stores no one picked. For the bookings, separate what you knew when making the list from what you learned the next day.'),
    7: Exercise(
        'A lottery assigned 50 stores to receive an offer and 50 to receive none. Only 40 offered stores reported stockout rates. Their mean was 12%. All 50 controls reported, averaging 15%. A missing report does not necessarily mean the store ignored the offer.',
        'Measure the reduction as the control mean minus the mean for all 50 offered stores. Find its range if the ten missing rates average anywhere from 0% to 100%. Repeat for 12% to 20%. What would a negative reduction mean?',
        'Would dropping stores that declined alerts preserve the lottery comparison? Is declining the same as failing to report?',
        'Design a trial of training to reduce packing errors. Who gets the offer? What will you measure and when? How will you handle absences and missing records? What gain would justify expansion?',
        'Let m be the missing stores’ mean in percent. The full offered group averages (40 × 12 + 10 × m) ÷ 50. Subtract that value from 15 for each endpoint.'),
    8: Exercise(
        'A manager offers coaching (D) to some workers. In story A, prior workload (W) affects both the offer and later performance (Y). The offer affects Y. In story B, unrecorded ability (U) also affects D and Y. Assume these are the only arrows and that both offered and unoffered workers exist at each workload.',
        'Draw each graph. Trace every path from D to Y that starts with an arrow into D. In which story does comparing workers with the same workload block all those paths?',
        'Suppose workload predicts performance very accurately. Does that settle whether ability biases the comparison? Explain.',
        'A manager uses private knowledge of ability when offering coaching. Design a lottery to estimate the effect of an offer. If some workers decline, whose results will you compare?',
        'Keep the direct arrow from offer to performance separate. For the other paths, ask what can still differ between workers with the same workload. For the lottery, distinguish an offer from attendance.'),
    9: Exercise(
        'Match each adopter to one nonadopter with the same city status and a similar estimated chance of signing up. Of 26 adopters, 8 find no match. The others share 10 controls. Standardised differences (adopter minus control, in standard deviations) are 0 for delivery time, 0 for city status and −0.079 for prior stockouts.',
        'How many pairs remain? Which group had the higher average starting stockout rate? Give the gap and its units.',
        'Each pair counts equally and distinct stores are independent. One control appears three times. How many outcomes does it supply? Compare its contribution to the variance of the control mean with that of an equally variable control used once.',
        'A stricter match retains 18 of 26 adopters. Which stores does the estimate cover? How could you learn about the eight excluded stores without assuming they benefit equally?',
        'A negative gap means the adopter mean is lower. Count each distinct store once, then give it a weight equal to its share of pairs. For independent controls, multiply each outcome variance by its squared weight before adding.'),
    10: Exercise(
        'No store receives alerts. Pretend the stores with the highest first-week stockout rates received them. Their mean falls from 18% to 14%, while the other stores’ mean rises from 10% to 14%.',
        'Calculate the signed difference in changes (selected minus other stores). What reduction would you report if you mistook this for a rollout? Explain how selection could produce it.',
        'In a separate export, stores A and B start at 20% and 10%. Only A reports again, at 18%. Compare the change in the reported mean with the change for A alone. Give two possible follow-up rates for B that would make the two-store mean move in opposite directions.',
        'Some stores start alerts in week 4. Others continue as usual. With records from week 1 onward, what differences could store and week effects absorb? How would you check earlier trends, missing stores and staffing changes? Could similar earlier trends prove the comparison is valid?',
        'Subtract before from after within each group. A negative stockout effect means a reduction. For the export, write the store IDs beside each mean. For the rollout, try a pretend start before week 4.')
}


# Evidence is visible before students make a decision. The original memo follows the reveal.
DECISIONS = {
    1: ('The chain recorded 21,407 stockouts in 168,000 product-days (12.74%). One additional store-week has 140 checks but a blank stockout count.', 'Could the combined rate meet the 10% limit even if every new check found stock? How would you report the missing count?'),
    2: ('Of 79 stores with long waits, 78 missed the 10% target. With shorter waits, 52 of 71 missed it.', 'Which group would you investigate first based on the share of stores above 10%? What would 78 ÷ 150 measure instead?'),
    3: ('In week 16, auditors checked 140 product-days at each of 30 randomly selected stores. The average store stockout rate was 11.50%, with a 95% confidence interval from 10.22% to 12.78%.', 'Would you investigate a breach of the 10% limit? Which count matters for the precision of the average store rate, 30 stores or 4,200 product-days?'),
    4: ('The chain’s fitted line rises by 1.62 percentage points per extra delivery day. A store has a positive residual.', 'What does the sign tell you about this store? What would you check before giving it priority?'),
    5: ('In the chain data, each extra day adds 1.53 percentage points to the forecast outside the city and 1.76 in the city. The 95% interval for the city slope minus the outside slope runs from −0.09 to +0.54 points per day.', 'How much faster does the city forecast rise in the fitted model? Could location matter even if the true slopes are equal?'),
    6: ('Compare forecast errors using root mean squared error (RMSE) in percentage points. Lower is better. Across three rounds, the curve scores 2.756 on training data and the straight line 2.790. On the later validation weeks the curve scores 2.800 and the line 2.780. Weeks 14–16 are reserved for testing.', 'Which model would you choose for next week? Why keep weeks 14–16 out of that choice?'),
    7: ('The chain’s pilot randomly assigned 25 stores to an offer and 25 to usual operations. The estimated stockout reduction is 3.49 percentage points, with a 95% interval from 2.36 to 4.62. Each point saves 8.40 currency units per store per week. Covering 12 for the service and 8 for extra inventory takes 20 ÷ 8.40 ≈ 2.38 points.', 'Compare the interval first with zero and then with the break-even reduction. Would you fund a wider trial?'),
    8: ('In the chain data, adopters had fewer stockouts despite longer waits. A manager wants to compare stores with similar delivery times before sign-up and the same number of emergency orders afterward. Alerts can trigger those orders.', 'Which comparison would you keep to estimate the total benefit? What could the other one hide?'),
    9: ('Matching on estimated sign-up probability suggests a reduction of 3.54 percentage points for 19 of the 26 adopters. The matched groups differ more in their share of city stores than before matching. Regression estimates a reduction of 3.38 points for all 26 adopters.', 'Can you attribute the gap to the methods? Which stores would you use for a fair comparison, and how would you improve the matches?'),
    10: ('In the rollout, stockout rates rose by about 1.24 points at comparison stores and fell by 3.35 points at alert stores. Avoiding that rise adds to the observed drop. Use 4.585714 percentage points for the estimated reduction. Each point saves 8.40 currency units per store per week. Each store with alerts costs an extra 12 for the service and 8 for holding stock each week.', 'Suppose extra staff would have cut stockouts by one percentage point at alert stores alone, even without alerts. What reduction and net weekly saving per store remain? Round only the final saving to two decimals.'),
}

"""Student navigation and short self-checks. These are independent of slide numbering."""
from retail_ui import esc
from theory_content import TITLES
from retail_content import MAP
from self_study import STUDY, EXERCISES
from lesson_questions import CHECK, NEXT

CHECKPOINT = {
    3: ('Measurement and audit memo', 'Write a one-page memo explaining the measurement, data repairs and audit plan.'),
    6: ('Forecast and operating protocol', 'Document your forecast, validation schedule and plan for five reviews a week.'),
    10: ('Expansion and evaluation plan', 'Prepare a two-page recommendation and a reproducible analysis appendix.'),
}


def brief_url(n):
    return 'synthesis.html#capstone' if n == 10 else f'study-guide.html#assignment-{n}'


def next_step(n):
    if n in CHECKPOINT:
        return brief_url(n), 'Open the final assignment' if n == 10 else f'Open assignment {1 if n==3 else 2}'
    return f'lesson-{n+1}.html', f'Continue to Lesson {n+1}'


def course_map(questions):
    groups=[]
    for (question,desc),numbers in zip(questions,[(1,2,3),(4,5,6),(7,8,9),(10,)]):
        rows=[]
        for n in numbers:
            rows.append(f'<li><a class="map-row" href="lesson-{n}.html">'
                        f'<span class="map-number">Lesson {n}</span><span><strong>{esc(TITLES[n])}</strong>'
                        f'<span class="map-question">{esc(MAP[n-1][0])}</span></span><span aria-hidden="true">→</span></a></li>')
            if n in CHECKPOINT:
                rows.append(f'<li><a class="map-task" href="{brief_url(n)}"><strong>After Lesson {n}</strong>'
                            f'<span>Assignment · {CHECKPOINT[n][0]} →</span></a></li>')
        groups.append(f'<div class="map-group"><div><h3>{esc(question)}</h3><p>{esc(desc)}</p></div>'
                      f'<ul>{"".join(rows)}</ul></div>')
    return '<section id="learning-map" class="study-map"><h2 id="big-questions">Course map</h2>'+''.join(groups)+'</section>'


def steps(n):
    items=[('decision-brief','Read'),('example','Example'),('practice','Practice'),
           ('check','Check'),('memo','Decide')]
    links=''.join(f'<a href="#{key}">{label}</a>' for key,label in items)
    return (f'<nav class="study-path" aria-label="Lesson {n} steps"><div class="wrap">'
            f'<a href="index.html#learning-map" class="path-index" aria-label="Lesson {n} of 10, return to course map"><span>Lesson </span>{n}<span> of </span><i>/</i>10</a>{links}</div></nav>')


# Each choice gets a specific explanation. The complete solution is also readable without JS.
# Format: short scenario, question, choices with feedback, correct index, worked solution, review anchor.
QUIZ = {
    1: ('Count one product checked for one day as one product-day. Checking four products on the same day counts as four. A reports 4 stockouts in 20 product-days and B reports 8 in 80.',
        'What is the new rate across both stores?',
        [('15%', 'That gives each store equal weight. Try counting each product-day equally.'),
         ('12%', 'You counted each product-day once. The stores missed their 10% target this time.'),
         ('10%', 'That’s B’s rate. Add A’s stockouts and product-days too.')], 1,
        'There were 4 + 8 = 12 stockouts in 20 + 80 = 100 product-days. That’s 12%, above the 10% target. Averaging A’s 20% and B’s 10% gives 15%, the average of the two store rates.', 'reasoning-worked'),
    2: ('Of 100 deliveries, 40 were slow and 60 were quick. Stockouts followed 8 slow deliveries and 6 quick ones.',
        'How often did a stockout follow a slow delivery?',
        [('8%', 'That is the share of all deliveries that are both slow and followed by a stockout.'),
         ('14%', 'That is the overall rate across both groups. Restrict the denominator to slow deliveries.'),
         ('20%', 'The question limits the comparison to the 40 slow deliveries.')], 2,
        'The slow group had 8 ÷ 40 = 20%, the quick group 6 ÷ 60 = 10%. Start by investigating slow deliveries, but check what else differs before blaming the delay.', 'reasoning-foundations'),
    3: ('The standard deviation is now 4 percentage points. Use 1.96 for 95% confidence and a two-point margin. Each independent visit costs 25 currency units.',
        'How many stores do you need now?',
        [('16', 'You rounded the required sample size upward to meet the target.'),
         ('15', 'Rounding down leaves a margin slightly above 2 points.'),
         ('4', 'The margin depends on the square root of the sample size. Square the ratio before rounding.')], 0,
        'The required size is at least (1.96 × 4 ÷ 2)² = 15.3664. Round up to 16 stores. At 25 CU per store, the audit costs 400 CU.', 'reasoning-worked'),
    4: ('A second store records 11% stockouts. The line predicts 8%.',
        'How far above or below the line is this store?',
        [('−3 percentage points', 'The subtraction is reversed. A higher observation than prediction gives a positive residual.'),
         ('+3 percentage points', 'The store is 3 points above the fitted line.'),
         ('+37.5 percentage points', '37.5% is a relative increase over 8%. A residual uses the original scale.')], 1,
        'Subtract the fitted value from the observation. The difference is 11% − 8% = 3 percentage points. This compares one store with its fitted prediction.', 'residual-patterns'),
    5: ('A different model gives nonurban stores a slope of 1.2 points per day. For city stores the interaction is −0.4.',
        'What is the city slope if the adjustment is negative?',
        [('1.2 points per day', 'That is the slope when the indicator is zero.'),
         ('−0.4 points per day', 'That term is the difference between the two slopes.'),
         ('0.8 points per day', 'You included both the reference slope and the urban difference.')], 2,
        'Add the signed adjustment. The city slope is 1.2 − 0.4 = 0.8 points per extra day. Outside the city the slope stays at 1.2.', 'reasoning-worked'),
    6: ('Replay three weeks with five review slots per week. Each store tracks 140 product-days per week. Both forecasting rules are fixed before the test.',
        'How should you compare the two lists?',
        [('Compare stockout product-days in each model’s top five every week.', 'The comparison uses the same dates and capacity for each model.'),
         ('Use the five highest forecasts over all three weeks.', 'That uses five slots in total and can concentrate work in just one week.'),
         ('Retune both models on these three weeks.', 'That would reuse the test outcomes to choose the models.')], 0,
        'Compare five stores per week for three weeks. That gives each rule 15 slots. A good list locates more stockout product-days. We need a separate test to find out how many we could prevent.', 'reasoning-worked'),
    7: ('A lottery picks stores to receive alerts. Some ignore them. You have results for every store.',
        'Who counts when you test the offer?',
        [('Users versus all other stores', 'Stores choose whether to use the alerts. That choice may reflect their initial risk.'),
         ('All stores offered alerts versus all stores assigned to no offer', 'Keeping each store in its assigned group preserves the randomised comparison.'),
         ('Users versus stores that declined', 'Both groups received the offer and may differ in their reasons for using it.')], 1,
        'Compare outcomes by original assignment, including stores that declined. This estimates the effect of the offer. The effect of actually using alerts needs additional assumptions.', 'reasoning-worked'),
    8: ('Workload W and unrecorded ability U each affect coaching D and performance Y. Both come before coaching.',
        'Which path stays open if you adjust for workload?',
        [('D ← W → Y', 'Conditioning on the common cause W blocks this path.'),
         ('Neither path', 'Workload only blocks the path that passes through workload.'),
         ('D ← U → Y', 'Unrecorded ability is still a common cause of coaching and performance.')], 2,
        'Adjusting for W leaves the path through U open. A randomised coaching offer could identify the effect of an offer. A good fit alone cannot remove this concern.', 'reasoning-foundations'),
    9: ('Four stores using alerts all match to the same store without alerts. Each pair has equal weight.',
        'How many distinct control outcomes do you have?',
        [('One', 'One store provides the comparison for all four adopters.'),
         ('Four', 'There are four comparisons, but they reuse the very same outcome.'),
         ('Five', 'The other four stores are adopters. Count unique controls only.')], 0,
        'One control supplies all four comparisons. Treating four appearances as independent makes the estimate look too precise. Report reuse and check balance before interpreting outcomes.', 'reasoning-worked'),
    10: ('Stockouts fell from 16% to 10% in stores adopting alerts and from 12% to 10% elsewhere. Assume parallel trends.',
        'Both groups ended at 10%. How much did alerts help?',
         [('6 percentage points', 'This is the full drop among adopters. Subtract the improvement among comparisons.'),
          ('4 percentage points', 'You removed the two-point reduction also seen in the comparison group.'),
          ('0 percentage points', 'Equal final rates miss the different starting levels.')], 1,
         'The alert stores improved by 6 points and the comparison stores by 2. The extra improvement was 4 points. Comparing only the final 10% rates would miss it.', 'reasoning-worked'),
}


def practice(n):
    scenario,question,choices,correct,solution,anchor=QUIZ[n]
    options=''.join(
        f'<label><input type="radio" name="practice-{n}" value="{i}" data-feedback="{esc(feedback)}" '
        f'data-correct="{int(i==correct)}"><span>{esc(label)}</span></label>'
        for i,(label,feedback) in enumerate(choices))
    return f'''<aside class="quick-study" id="practice" tabindex="-1" aria-labelledby="practice-title">
    <p class="eyebrow">Lesson {n} · Practice</p>
    <h2 id="practice-title">{esc(question)}</h2>
    <p id="practice-scenario">{esc(scenario)}</p>
    <fieldset aria-labelledby="practice-title" aria-describedby="practice-scenario">{options}</fieldset>
    <p class="reply" role="status" aria-live="polite"></p>
    <details class="hint"><summary>Hint</summary><p>{esc(STUDY[n].hint)}</p></details>
    <details class="worked-answer"><summary>Worked answer</summary><p>{esc(solution)}</p></details>
    <nav class="action-row" aria-label="After the question"><a class="button" href="#independent-practice">Try it yourself ↓</a>
    <a href="#example">Review the example</a><button type="button" class="reset-quiz" hidden>Try again</button></nav>
    </aside>'''


def files(n):
    return f'''<div class="file-list">
    <a href="assets/lesson{n}-practice.ipynb" download>Download practice notebook (.ipynb)</a>
    <a href="resources.html#notebooks">How to open a notebook</a>
    <details><summary>Solutions and lab files</summary>
    <a href="assets/lesson{n}-practice-solutions.ipynb" download>Practice solutions (.ipynb)</a>
    <a href="assets/lesson{n}-lab.ipynb" download>Worked reference notebook (.ipynb)</a>
    <a href="assets/lesson{n}-lab.py" download>Standalone Python lab (.py)</a>
    <a href="assets/lesson{n}-results.json">Calculated results (.json)</a></details></div>'''


def self_check(n,criteria):
    parts=criteria.split('\n\n')
    assert len(parts)==3
    if n==3:
        parts[0]='(1.96 × 4 ÷ 1)² = 61.47, so plan for 62 stores at a cost of 1,550. The budget covers 40 stores. Their margin is about 1.96 × 4 ÷ √40 = 1.24 points.'
        parts[2]='Two equal groups need about 2 × [(1.96 + 0.84) × 4 ÷ 2]² = 62.72 stores each. Round up to 63. Shared delivery teams could make store outcomes move together, reducing the independent information.'
    elif n==4:
        parts[0]='The pairs at opposite X values have identical outcomes, so the slope is zero. The intercept is their overall mean, 2. The three squared error totals are 34, 14 and 24. The horizontal line at 2 wins.'
    elif n==5:
        parts[0]='134.282 ÷ 87.715 ≈ 1.531 points per day, matching the nonurban slope. For an urban store, add 0.228 to get 1.759 points per day.'
        parts[1]='The variance of the sum is 0.01471 + 0.02593 − 0.02965 = 0.01099. Its square root is about 0.105. Both estimates use the same data. When one rises across samples, the other tends to fall. Their negative covariance reduces the uncertainty of the sum. Ignoring it would overstate the standard error.'
    elif n==6:
        parts[0]='The forecast identifies 352 − 305 = 47 more stockout product-days across 15 slots per rule. Its RMSE is also lower across all 450 store-weeks (2.96 versus 4.16 percentage points).'
        parts[1]='Finding a problem does not tell us whether a visit will help. Randomly assign eligible stores to a visit or usual practice. Compare later stockouts by original assignment.'
        parts[2]='Rank tomorrow’s cases using only information available today. Count events among each rule’s top five. To test whether review helps, randomly assign eligible teams to the review policy or usual practice and compare outcomes.'
    elif n==7:
        parts[0]='The offered mean is 9.6 + 0.2 × the missing mean, in percent. Subtract it from 15. The reduction ranges from −14.6 to 5.4 points. A negative reduction means an increase. At the worst extreme, the offered group averages 29.6%, or 14.6 points above controls. With the narrower assumptions it ranges from 1.4 to 3.0 points.'
        parts[2]='For example, randomly offer training to half the eligible teams. Compare errors after four weeks by original assignment, follow up absences and record missing outcomes. Set a minimum worthwhile reduction, such as 2 points, before the trial.'
    elif n==8:
        parts[0]="A. D ← W → Y and D → Y. Adjusting for workload W blocks the only shared cause shown. With comparable coached and uncoached workers at each workload, this suffices under graph A."
        parts[1]="B. D ← W → Y, D ← U → Y and D → Y. Adjusting for W still leaves the path through ability U open. Accurate predictions cannot rule out this bias."
    elif n==9:
        parts[0]='26 − 8 = 18 adopters remain. Their mean starting rate is 0.079 standard deviations below the comparison mean. Similar measured averages still leave room for unmeasured differences.'
        parts[1]='The control supplies one outcome. Tripling its weight multiplies its variance contribution by nine, all else equal. Ten distinct controls give less independent information than eighteen separate controls of similar variability.'
    elif n==10:
        parts[0]='The selected stores drop 4 points. The others rise 4, so the apparent reduction is 4 − (−4) = 8 points. Selecting temporary highs and lows can produce this pattern as both groups return to normal.'
        parts[1]='The reported mean rises from (20% + 10%) ÷ 2 = 15% to 18%, up 3 points. A alone falls 2 points. Losing B changes the comparison.'
        parts[2]='Try a pretend rollout date in the earlier weeks and check for a spurious effect. Compare store IDs across weeks and investigate any event that affected one group. Similar past trends cannot guarantee future ones.'
    feedback=''.join(f'<li><p>{esc(part)}</p></li>' for part in parts)
    rebuild={5:'Recreate the two sums using the 150 stores. Remove urban status, demand, promotions and the delivery-by-urban interaction from both variables first. Include an intercept.',
             9:'Recreate the matches using delivery time, urban status and baseline rate. Match within urban status with replacement, allowing a distance of 0.2 standard deviations of the fitted log odds.'}
    extra=f'<p>{esc(rebuild[n])}</p>' if n in rebuild else ''
    return f'''<aside id="check" class="study-check" tabindex="-1">
    <h2>{esc(CHECK[n])}</h2>
    
    <details data-exercise-answer><summary>Check answers</summary><div class="solution-copy"><ol>{feedback}</ol></div></details>
    <nav class="action-row" aria-label="After self-check"><a class="button" href="#memo">Decide ↓</a>
    <a href="#independent-practice" data-retry>Try again</a></nav>
    <details class="extra-files"><summary>Practise in Python</summary>{extra}{files(n)}</details></aside>'''


def finish(n):
    previous=f'<a href="lesson-{n-1}.html">← Lesson {n-1}</a>' if n>1 else ''
    url,label=next_step(n)
    if n in CHECKPOINT:
        eyebrow=f'Assignment · {CHECKPOINT[n][0]}'
        alternative=(f'<a href="lesson-{n+1}.html">Continue to Lesson {n+1} →</a>'
                     if n<10 else '<a href="index.html#learning-map">Back to the course map</a>')
    else:
        eyebrow=f'Up next · Lesson {n+1}'
        alternative='<a href="#practice">Return to practice</a>'
    return f'''<section id="finish" tabindex="-1" class="finish-panel">
    <p class="eyebrow">{esc(eyebrow)}</p>
    <h2>{esc(NEXT[n])}</h2>
    <nav class="action-row" aria-label="Continue the course">
    <a class="button" data-onward href="{url}">{label} →</a>{alternative}</nav></section>
    <nav class="route-foot" aria-label="Review and further study">
    {previous}<a href="index.html#learning-map">All lessons</a>
    <a href="lesson-{n}-appendix.html">Optional technical appendix ↗</a></nav>'''


def deck_end(n,appendix=False):
    url,label=next_step(n)
    if appendix:
        return f'<div class="deck-end" hidden><a href="lesson-{n}.html#practice">Go to Lesson {n} practice →</a></div>'
    return (f'<div class="deck-end" hidden>'
            f'<a href="{url}">{label} →</a></div>')


def exercise(n,body):
    task=EXERCISES[n]
    return (f'<p class="exercise-input">{esc(task.data)}</p>'
            +body+f'<nav class="action-row" aria-label="Exercise help">'
            f'<details class="hint"><summary>Hint</summary><p>{esc(task.hint)}</p></details>'
            '<a class="button" href="#check">Show solution ↓</a></nav>')

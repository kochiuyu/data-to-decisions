"""Student navigation and short self-checks. These are independent of slide numbering."""
from retail_ui import esc
from theory_content import TITLES
from retail_content import MAP
from self_study import STUDY, EXERCISES
from lesson_questions import CHECK, NEXT

CHECKPOINT = {
    3: ('Measurement and audit memo', 'In one page, compare the repaired eight-week rate and the week 16 audit interval with the 10% limit. Explain what the audit budget allows.'),
    6: ('Forecast and operating protocol', 'Write a weekly plan for five reviews. Compare forecast errors across all stores, then count the stockouts each shortlist would have found in weeks 14 to 16.'),
    10: ('Expansion and evaluation plan', 'In two pages, recommend whether to expand alerts. Weigh weekly savings against costs and specify what would change your decision. Include a reproducible analysis appendix.'),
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
    1: ('A product-day is one product checked at one store on one day. Store A reports 4 stockouts in 20 product-days and B reports 8 in 80. The chain’s limit is 10%.',
        'What percentage of all product-days had a stockout?',
        [('15%', 'That averages the two stores equally. B contributed four times as many product-days as A. Try adding the counts first.'),
         ('12%', 'The pooled rate exceeds the limit by 2 percentage points. Store B alone meets the limit exactly.'),
         ('10%', 'That’s B’s rate. Add A’s stockouts and product-days too.')], 1,
        'There were 4 + 8 = 12 stockouts in 20 + 80 = 100 product-days. That’s 12%, above the 10% target. Averaging A’s 20% and B’s 10% gives 15%, the average of the two store rates.', 'reasoning-worked'),
    2: ('Of 100 deliveries, 40 were slow and 60 were quick. Stockouts followed 8 slow deliveries and 6 quick ones.',
        'Among slow deliveries, what percentage were followed by a stockout?',
        [('8%', '8 ÷ 100 counts slow deliveries followed by stockouts among all deliveries. Which deliveries belong in the denominator here?'),
         ('14%', 'Adding 8 and 6 includes stockouts after quick deliveries. Set those 60 deliveries and their outcomes aside.'),
         ('20%', 'Of the 40 slow deliveries, 8 were followed by stockouts. The other 32 still count in the denominator.')], 2,
        'The slow group had 8 ÷ 40 = 20%, the quick group 6 ÷ 60 = 10%. Start by investigating slow deliveries, but check what else differs before blaming the delay.', 'reasoning-foundations'),
    3: ('Sample independent stores from a large population. The standard deviation of store rates is 4 percentage points. For a 95% interval, use a margin of 1.96 × 4 ÷ √n points, where n counts stores. Each visit costs 25 currency units (CU).',
        'What is the smallest sample that gives a margin of at most 2 percentage points?',
        [('16', 'With 16 stores the margin is 1.96 × 4 ÷ 4 = 1.96 points. Check the next smaller sample against the two-point limit.'),
         ('15', 'With 15 stores, 1.96 × 4 ÷ √15 ≈ 2.02 points. That exceeds the limit.'),
         ('4', 'The margin depends on the square root of the sample size. Square the ratio before rounding.')], 0,
        'The required size is at least (1.96 × 4 ÷ 2)² = 15.3664. Round up to 16 stores. At 25 CU per store, the audit costs 400 CU.', 'reasoning-worked'),
    4: ('A store records stockouts on 11% of product-days. The fitted line predicts 8% for its delivery time.',
        'How far above or below the line is this store?',
        [('−3 percentage points', 'The subtraction is reversed. A higher observation than prediction gives a positive residual.'),
         ('+3 percentage points', 'The observed rate exceeds the fitted rate by 3 points. The line underpredicts stockouts here.'),
         ('+37.5 percentage points', 'Dividing the 3-point gap by 8% gives a relative increase of 37.5%. A residual keeps the original scale.')], 1,
        'Subtract the fitted value from the observation. The difference is 11% − 8% = 3 percentage points. This compares one store with its fitted prediction.', 'residual-patterns'),
    5: ('Holding demand and promotions fixed, the fitted stockout rate outside the city rises by 1.2 percentage points per extra delivery day. The city interaction is −0.4 points per day.',
        'How much does the fitted city stockout rate change per extra delivery day?',
        [('1.2 points per day', 'That is the slope outside the city. What adjustment applies when the store is in the city?'),
         ('−0.4 points per day', 'The negative interaction tells you how much less steep the city line is. Start with the nonurban slope.'),
         ('0.8 points per day', 'The city forecast rises more slowly. A negative adjustment can still leave a positive slope.')], 2,
        'Add the signed adjustment. The city slope is 1.2 − 0.4 = 0.8 points per extra day. Outside the city the slope stays at 1.2.', 'reasoning-worked'),
    6: ('Replay three weeks without visits. Each week, each rule ranks stores by predicted stockout rate before outcomes arrive. You have five review slots and each store tracks 140 product-days per week. Keep both rules fixed throughout.',
        'Which comparison measures how well each rule finds shortages with the available weekly slots?',
        [('Compare stockout product-days in each model’s top five every week.', 'Both rules get 15 slots on the same dates. Count actual stockout product-days after making the lists.'),
         ('Use the five highest forecasts over all three weeks.', 'This leaves ten slots unused and could put all five picks in a single week.'),
         ('Retune both models on these three weeks.', 'Using these outcomes to tune the models would let them learn from the weeks meant to test them.')], 0,
        'Compare five stores per week for three weeks. That gives each rule 15 slots. A good list locates more stockout product-days. We need a separate test to find out how many we could prevent.', 'reasoning-worked'),
    7: ('A lottery picks stores to receive alerts. Some ignore them. You have results for every store.',
        'Who counts when you test the offer?',
        [('Users versus all other stores', 'Stores choose whether to use the alerts. That choice may reflect their initial risk.'),
         ('All stores offered alerts versus all stores assigned to no offer', 'Keeping each store in its assigned group preserves the randomised comparison.'),
         ('Users versus stores that declined', 'Both groups received the offer and may differ in their reasons for using it.')], 1,
        'Compare outcomes by original assignment, including stores that declined. This estimates the effect of the offer. The effect of actually using alerts needs additional assumptions.', 'reasoning-worked'),
    8: ('Before any coaching offers, workload W and unrecorded ability U each influence who gets an offer D and how well workers later perform Y.',
        'Which common-cause path remains open after you compare workers with the same workload?',
        [('D ← W → Y', 'Conditioning on the common cause W blocks this path.'),
         ('Neither path', 'Workers with identical workloads can still differ in ability. Follow the arrows through U.'),
         ('D ← U → Y', 'Unrecorded ability is still a common cause of coaching and performance.')], 2,
        'Within one workload group, a manager might offer coaching to workers already likely to do well. Their later advantage could partly reflect prior ability. Randomising offers within each workload group would break that selection link.', 'reasoning-foundations'),
    9: ('Four stores using alerts all match to the same store without alerts. Each pair uses that store’s stockout rate for the same eight weeks.',
        'How many distinct control outcomes do you have?',
        [('One', 'One store supplies the same eight-week rate four times. An error in that rate moves all four comparisons together.'),
         ('Four', 'There are four comparisons, but they reuse the very same outcome.'),
         ('Five', 'The other four stores are adopters. Count unique controls only.')], 0,
        'If that control’s recorded rate is one point too high, all four estimates of the reduction (control minus adopter) are one point too high. Averaging cannot cancel that shared error. Count unique stores and track how often each one appears.', 'reasoning-worked'),
    10: ('Stockout rates fell from 16% to 10% at stores adopting alerts and from 12% to 10% elsewhere. Assume adopters would have seen the same change as the other stores without alerts.',
        'Both groups ended at 10%. What reduction do you attribute to alerts?',
         [('6 percentage points', 'This is the full drop among adopters. Subtract the improvement among comparisons.'),
          ('4 percentage points', 'The comparison group improved by 2 points. Under the stated assumption, adopters would have reached 16% − 2 points = 14% without alerts. They reached 10%.'),
          ('0 percentage points', 'Equal final rates miss the different starting levels.')], 1,
         'Without alerts, the same two-point fall would have taken adopters from 16% to 14%. They reached 10%, four percentage points below that benchmark. You get the same reduction by subtracting the two drops, 6 − 2 = 4.', 'reasoning-worked'),
}


def practice(n):
    scenario,question,choices,correct,solution,anchor=QUIZ[n]
    options=''.join(
        f'<label><input type="radio" name="practice-{n}" value="{i}" data-feedback="{esc(feedback)}" '
        f'data-correct="{int(i==correct)}"><span>{esc(label)}</span></label>'
        for i,(label,feedback) in enumerate(choices))
    return f'''<aside class="quick-study" id="practice" tabindex="-1" aria-labelledby="practice-title">
    <p class="eyebrow">Lesson {n} · Choose one answer</p>
    <h2 id="practice-title">{esc(question)}</h2>
    <p id="practice-scenario">{esc(scenario)}</p>
    <fieldset aria-labelledby="practice-title" aria-describedby="practice-scenario">{options}</fieldset>
    <p class="reply" role="status" aria-live="polite"></p>
    <details class="hint"><summary>Hint</summary><p>{esc(STUDY[n].hint)}</p></details>
    <details class="worked-answer"><summary>Worked answer</summary><p>{esc(solution)}</p></details>
    <nav class="action-row" aria-label="After the question"><a class="button" href="#independent-practice">Try three questions ↓</a>
    <a href="#example">Review the example</a><button type="button" class="reset-quiz" hidden>Try again</button></nav>
    </aside>'''


def files(n):
    return f'''<div class="file-list">
    <a href="lesson-{n}-appendix.html#python">Read the Python step by step</a>
    <a href="assets/lesson{n}-practice.ipynb" download>Download practice notebook (.ipynb)</a>
    <a href="resources.html#notebooks">How to open a notebook</a>
    <details><summary>Solutions and lab files</summary>
    <a href="assets/lesson{n}-practice-solutions.ipynb" download>Practice solutions (.ipynb)</a>
    <a href="assets/diagram-practice.pdf" download>Diagram practice · page {n} and answer on page {n+10} (PDF)</a>
    <a href="assets/diagram-practice.ipynb" download>Diagram practice · run example {n} without setup (.ipynb)</a>
    <a href="assets/lesson{n}-lab.ipynb" download>Worked reference notebook (.ipynb)</a>
    <a href="lesson-{n}-appendix.html#extension">Open the appendix exercise</a>
    <a href="assets/lesson{n}-lab.py" download>Standalone Python lab (.py)</a>
    <a href="assets/lesson{n}-results.json">Calculated results for the worked lab (.json)</a></details></div>'''


def self_check(n,criteria):
    parts=criteria.split('\n\n')
    assert len(parts)==3
    if n==3:
        parts[0]='(1.96 × 4 ÷ 1)² = 61.47, so plan for 62 stores at a cost of 1,550. The budget covers 1,000 ÷ 25 = 40 stores. Their margin is 1.96 × 4 ÷ √40 ≈ 1.24 points. Meeting the one-point goal costs 550 more currency units.'
        parts[2]='Two equal groups need about 2 × [(1.96 + 0.84) × 4 ÷ 2]² = 62.72 stores each. Round up to 63 stores per group, or 126 overall. Both group means vary, which explains the factor of two. If stores on the same team tend to move together, count the distinct teams and estimate within-team correlation before setting the sample size.'
    feedback=''.join(f'<li><p>{esc(part)}</p></li>' for part in parts)
    rebuild={5:'Recreate the two sums using the 150 stores. Remove urban status, demand, promotions and the delivery-by-urban interaction from both variables first. Include an intercept.',
             9:'Recreate the matches using delivery time, urban status and baseline rate. Match within urban status with replacement, allowing a distance of 0.2 standard deviations of the fitted log odds.'}
    extra=f'<p>{esc(rebuild[n])}</p>' if n in rebuild else ''
    return f'''<aside id="check" class="study-check" tabindex="-1">
    <h2>{esc(CHECK[n])}</h2>
    
    <details data-exercise-answer><summary>Check answers 1 to 3</summary><div class="solution-copy"><ol>{feedback}</ol></div></details>
    <nav class="action-row" aria-label="After self-check"><a class="button" href="#memo">Decide ↓</a>
    <a href="#independent-practice" data-retry>Try again</a></nav>
    <details class="extra-files"><summary>Practise in Python</summary>{extra}{files(n)}</details></aside>'''


def finish(n, *, bridge=None):
    previous=f'<a href="lesson-{n-1}.html">← Lesson {n-1}</a>' if n>1 else ''
    url,label=next_step(n)
    short=bridge is not None
    anchor='quick-next' if short else 'finish'
    heading=bridge if short else NEXT[n]
    eyebrow=f'Up next · Lesson {n+1}'
    alternative=('<a href="#quick-practice">Review the short exercise</a>' if short else
                 '<a href="#practice">Review the quiz</a>')
    instructions=''
    if n in CHECKPOINT:
        title,task=CHECKPOINT[n]
        eyebrow=f'Assignment · {title}'
        instructions=f'<p>{esc(task)}</p>'
        if short:
            instructions+=f'<p>{esc(bridge)}</p>'
            heading=title
            eyebrow='Assignment'
        if n<10:
            alternative=f'<a href="lesson-{n+1}.html">Continue to Lesson {n+1} →</a>'
    return f'''<section id="{anchor}" tabindex="-1" class="finish-panel">
    <p class="eyebrow">{esc(eyebrow)}</p>
    <h2>{esc(heading)}</h2>{instructions}
    <nav class="action-row" aria-label="Continue the course">
    <a class="button" data-onward href="{url}">{label} →</a>{alternative}</nav></section>
    <nav class="route-foot" aria-label="Review and further study">
    {previous}<a href="index.html#learning-map">All lessons</a>
    <a href="lesson-{n}-appendix.html">Optional technical appendix ↗</a></nav>'''


def deck_end(n,appendix=False):
    url,label=next_step(n)
    if appendix:
        return f'<div class="deck-end" hidden><a href="lesson-{n}.html#practice">Try the Lesson {n} quiz →</a></div>'
    return (f'<div class="deck-end" hidden>'
            f'<a href="{url}">{label} →</a></div>')


def exercise(n,body):
    task=EXERCISES[n]
    return (f'<p class="exercise-input">{esc(task.data)}</p>'
            +body+f'<nav class="action-row" aria-label="Exercise help">'
            f'<details class="hint"><summary>Hint</summary><p>{esc(task.hint)}</p></details>'
            '<a class="button" href="#check">Check all three answers ↓</a></nav>')

"""Student navigation and short self-checks. These are independent of slide numbering."""
from retail_ui import esc
from theory_content import TITLES
from retail_content import MAP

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
    items=[('decision-brief','Read'),('read-data','Example'),('practice','Practice'),
           ('check','Check'),('finish','Finish')]
    links=''.join(f'<a href="#{key}">{label}</a>' for key,label in items)
    return (f'<nav class="study-path" aria-label="Lesson {n} steps"><div class="wrap">'
            f'<a href="index.html#learning-map" class="path-index" aria-label="Lesson {n} of 10, return to course map"><span>Lesson </span>{n}<span> of </span><i>/</i>10</a>{links}</div></nav>')


# Each choice gets a specific explanation. The complete solution is also readable without JS.
# Format: short scenario, question, choices with feedback, correct index, worked solution, review anchor.
QUIZ = {
    1: ('Store A records 4 stockouts in 20 product-days. Store B records 8 in 80 product-days.',
        'What share of all product-days had a stockout?',
        [('15%', 'That gives each store equal weight. The question asks about product-days.'),
         ('12%', 'You counted each product-day once. Store B contributes 80 of the 100 product-days.'),
         ('10%', 'That is the rate for Store B alone. Include Store A as well.')], 1,
        'Pool the 12 stockouts across 100 product-days to get 12%. Averaging the store rates of 20% and 10% gives 15%, the rate for the average store.', 'reasoning-worked'),
    2: ('Among 100 deliveries, 40 are slow and 60 are quick. Stockouts occur after 8 slow deliveries and 6 quick ones.',
        'What is the stockout rate among slow deliveries?',
        [('8%', 'That is the share of all deliveries that are both slow and followed by a stockout.'),
         ('14%', 'That is the overall rate across both groups. Restrict the denominator to slow deliveries.'),
         ('20%', 'The question limits the comparison to the 40 slow deliveries.')], 2,
        'Of 40 slow deliveries, 8 have a stockout. Dividing 8 by 40 gives 20%. A difference between delivery groups alone cannot establish cause.', 'reasoning-foundations'),
    3: ('Plan an audit of independent stores. The standard deviation is 4 percentage points. Use 1.96 for a 95% normal interval and aim for a margin of at most 2 points.',
        'How many stores should you audit?',
        [('16', 'You rounded the required sample size upward to meet the target.'),
         ('15', 'Rounding down leaves a margin slightly above 2 points.'),
         ('4', 'The margin depends on the square root of the sample size. Square the ratio before rounding.')], 0,
        'The required size is at least (1.96 × 4 ÷ 2)² = 15.3664. Round up to 16 stores. At 25 CU per store, the audit costs 400 CU.', 'reasoning-worked'),
    4: ('A fitted line predicts 8% stockouts for a store. The actual rate is 11%.',
        'What is the residual for this store?',
        [('−3 percentage points', 'The subtraction is reversed. A higher observation than prediction gives a positive residual.'),
         ('+3 percentage points', 'The store is 3 points above the fitted line.'),
         ('+37.5 percentage points', '37.5% is a relative increase over 8%. A residual uses the original scale.')], 1,
        'Subtract the fitted value from the observation. The difference is 11% − 8% = 3 percentage points. This compares one store with its fitted prediction.', 'residual-patterns'),
    5: ('In a fitted model, delivery time has slope 1.2 points per day. The coefficient on delivery time multiplied by the urban indicator is −0.4. Urban stores have indicator 1.',
        'Holding the other predictors fixed, what is the urban slope?',
        [('1.2 points per day', 'That is the slope when the indicator is zero.'),
         ('−0.4 points per day', 'That term is the difference between the two slopes.'),
         ('0.8 points per day', 'You included both the reference slope and the urban difference.')], 2,
        'For an urban store, add 1.2 and −0.4 × 1 to get 0.8 points per day. For a nonurban store, the interaction contributes zero.', 'reasoning-worked'),
    6: ('Two forecasts are frozen before the test period. The team can review five stores in each of three weeks.',
        'How can you compare the queues fairly?',
        [('Compare observed stockout days in each model’s top five every week.', 'The comparison uses the same dates and capacity for each model.'),
         ('Use the five highest forecasts over all three weeks.', 'That uses five slots in total and can concentrate work in just one week.'),
         ('Retune both models on these three weeks.', 'That would reuse the test outcomes to choose the models.')], 0,
        'Use 15 review slots for each model, five per week. The total observed burden captured tells you about prioritisation. Prevented harm needs separate evidence about the intervention.', 'reasoning-worked'),
    7: ('An alert offer is randomised. Some stores offered alerts never use them. Outcomes are recorded for every store.',
        'Which comparison estimates the effect of offering alerts?',
        [('Users versus all other stores', 'Stores choose whether to use the alerts. That choice may reflect their initial risk.'),
         ('All stores offered alerts versus all stores assigned to no offer', 'Keeping each store in its assigned group preserves the randomised comparison.'),
         ('Users versus stores that declined', 'Both groups received the offer and may differ in their reasons for using it.')], 1,
        'Compare outcomes by original assignment, including stores that declined. This estimates the effect of the offer. The effect of actually using alerts needs additional assumptions.', 'reasoning-worked'),
    8: ('Workload W and unrecorded ability U each influence both coaching D and performance Y. Neither is caused by coaching.',
        'Which path remains open after controlling for workload?',
        [('D ← W → Y', 'Conditioning on the common cause W blocks this path.'),
         ('Neither path', 'Workload only blocks the path that passes through workload.'),
         ('D ← U → Y', 'Unrecorded ability is still a common cause of coaching and performance.')], 2,
        'Adjusting for W leaves the path through U open. A randomised coaching offer could identify the effect of an offer. A good fit alone cannot remove this concern.', 'reasoning-foundations'),
    9: ('Four adopters are matched to the same comparison store. Each pair receives the same weight.',
        'How many distinct control outcomes do these four pairs provide?',
        [('One', 'The same observation appears four times and carries all the control weight.'),
         ('Four', 'There are four comparisons, but they reuse the very same outcome.'),
         ('Five', 'The other four stores are adopters. Count unique controls only.')], 0,
        'One control supplies all four comparisons. Treating its four appearances as independent understates the dependence. Report reuse and check balance before interpreting outcomes.', 'reasoning-worked'),
    10: ('Stockouts fall from 16% to 10% in adopting stores and from 12% to 10% in comparison stores.',
         'Under parallel untreated trends, what reduction is attributable to the rollout?',
         [('6 percentage points', 'This is the full drop among adopters. Subtract the improvement among comparisons.'),
          ('4 percentage points', 'You removed the two-point reduction also seen in the comparison group.'),
          ('0 percentage points', 'Equal final rates miss the different starting levels.')], 1,
         'The adopter reduction is 6 points. Comparisons improve by 2 points. Subtracting gives a 4-point reduction, equivalent to a signed change in the rate of −4 points.', 'reasoning-worked'),
}


def practice(n):
    scenario,question,choices,correct,solution,anchor=QUIZ[n]
    options=''.join(
        f'<label><input type="radio" name="practice-{n}" value="{i}" data-feedback="{esc(feedback)}" '
        f'data-correct="{int(i==correct)}"><span>{esc(label)}</span></label>'
        for i,(label,feedback) in enumerate(choices))
    return f'''<aside class="quick-study" id="practice" tabindex="-1" aria-labelledby="practice-title">
    <p class="eyebrow">Lesson {n} · Practice example</p>
    <h2 id="practice-title">Try it yourself</h2>
    <p>{esc(scenario)}</p>
    <fieldset><legend>{esc(question)}</legend>{options}</fieldset>
    <p class="reply" role="status" aria-live="polite"></p>
    <details><summary>Show the worked answer</summary><p>{esc(solution)}</p></details>
    <nav class="action-row" aria-label="After the question"><a class="button" href="#independent-practice">Try the full exercise ↓</a>
    <a href="#{anchor}">Review the example</a></nav>
    <p class="guidance">Keep your answers in your own notes. This site does not save or submit them.</p></aside>'''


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
    extra={
        5:'The delivery coefficient is about 1.53. The urban slope is about 1.76 and its standard error is 0.105.',
        6:'The model captures 47 more stockout days with the same 15 reviews and reduces RMSE by 1.20 points.',
        9:'The redesign retains 18 adopters and uses 10 controls, with one used three times. Standardised differences are 0 for delivery, 0 for urban status and about −0.079 for baseline rate.',
    }
    criteria=(extra.get(n,'')+' '+criteria).strip()
    return f'''<aside id="check" class="study-check" tabindex="-1">
    <p class="eyebrow">Lesson {n} · Self-check</p><h2>Check your work</h2>
    <p>Compare your calculation and reasoning. Note one assumption and explain how it affects your recommendation.</p>
    <details><summary>Check the full exercise</summary><p>{esc(criteria)}</p></details>
    <nav class="action-row" aria-label="After self-check"><a class="button" href="#memo">Update your decision memo ↓</a>
    <a href="#practice" data-retry>Try again</a></nav>
    {files(n)}</aside>'''


def finish(n):
    previous=f'<a href="lesson-{n-1}.html">← Lesson {n-1}</a>' if n>1 else ''
    url,label=next_step(n)
    if n in CHECKPOINT:
        title,task=CHECKPOINT[n]
        heading=f'Assignment · {title}'
        alternative=(f'<a href="lesson-{n+1}.html">Already done? Continue to Lesson {n+1} →</a>'
                     if n<10 else '<a href="index.html#learning-map">Back to the course map</a>')
    else:
        heading=f'Up next · {TITLES[n+1]}'
        task=MAP[n][0]
        alternative='<a href="#practice">Return to practice</a>'
    return f'''<section id="finish" tabindex="-1" class="finish-panel">
    <p class="eyebrow">After Lesson {n} of 10</p><h2>{esc(heading)}</h2><p>{esc(task)}</p>
    <nav class="action-row" aria-label="Continue the course">
    <a class="button" data-onward href="{url}">{label} →</a>{alternative}</nav></section>
    <nav class="route-foot" aria-label="Review and further study">
    {previous}<a href="index.html#learning-map">All lessons</a>
    <a href="lesson-{n}-appendix.html">Optional technical appendix ↗</a></nav>'''


def deck_end(n,appendix=False):
    url,label=next_step(n)
    if appendix:
        return f'<div class="deck-end" hidden><a href="lesson-{n}.html#practice">Go to Lesson {n} practice →</a></div>'
    return (f'<div class="deck-end" hidden><p>Already finished the practice?</p>'
            f'<a href="{url}">{label} →</a></div>')


# Include the inputs at the point of use, including for students arriving from slides.
INPUTS = {
    1: 'In this separate extract, A reports 10 stockouts in 100 opportunities. B has 50 opportunities and a missing count. C reports 8 or 12 stockouts for the same 40 opportunities.',
    2: 'Use 100 product-days. Short delivery has 54 available days and 6 stockout days. Long delivery has 28 available days and 12 stockout days.',
    3: 'Use 1.96 for the 95% interval and 0.84 for 80% power. For the two-arm calculation assume equal variances, independent stores and no loss to follow-up.',
    4: 'Use X = −2, −1, 0, 1, 2 with mean outcomes 4, 1, 0, 1, 4. Compare total squared errors for predictions 0, 2 and 2 + X.',
    5: 'Use the 150 stores in the practice notebook. Regress both delivery time and baseline stockout rate separately on a constant, urban status, baseline demand minus 100, promotion share and delivery time × urban status.',
    6: 'In weeks 14–16 the model has RMSE 2.96 and captures 352 stockout days. Last week’s rate has RMSE 4.16 and captures 305. Each rule selects five stores weekly.',
    7: 'In a separate trial, 40 of 50 offered stores report a mean rate of 12%. All 50 controls report a mean of 15%. Let the missing offered-store mean range from 0% to 100%, then from 12% to 20%.',
    8: 'In story A, workload W causes both offer D and outcome Y. D also affects Y. Story B adds unobserved ability U as a second cause of both D and Y.',
    9: 'Use the voluntary cohort in the practice notebook. Estimate adoption from delivery time, urban status and baseline rate. Match within urban status, with replacement, using a maximum distance of 0.2 standard deviations of the fitted log odds.',
    10: 'No rollout occurs. High stores go from 18% to 14%, comparisons from 10% to 14%. In a separate file, two stores start at 20% and 10%. Only the first reports a follow-up rate, 18%.',
}


def exercise(n,body):
    resource=(f' <a href="assets/lesson{n}-practice.ipynb" download>Practice notebook (.ipynb)</a>'
              ' · <a href="resources.html#notebooks">Opening instructions</a>' if n in (5,9) else '')
    return (f'<p class="exercise-input"><strong>Use these inputs.</strong> {esc(INPUTS[n])}{resource}</p>'
            +body+'<nav class="action-row"><a class="button" href="#check">Check your work ↓</a></nav>')

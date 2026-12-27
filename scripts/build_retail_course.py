"""Build the continuing retail case and its executable, self-contained labs."""
from pathlib import Path
import argparse,contextlib,io,json,sys
import retail_case
from retail_case import SPEC,world,all_results
from retail_content import MAP,lesson
from retail_ui import esc,p,table,formula,shell,EXTRA_CSS,presentation_launch,presentation_dialog
from curriculum_content import enrich
from presentation_content import outline,annotate_sections,lesson_points,EXTRA_POINTS,GENERATION_REVEAL
from slide_titles import apply_titles
from skim_titles import add_skim_outline
from lecture_structure import reorganize
import student_route as route
from short_lessons import short_lesson
from learning_art import PLATES, illustration, replace_points, guide_existing_figures
from visual_cases import illustrate
from appendix_examples import illustrate_opening
from refreshers import review, prerequisites
from python_walkthrough import Walkthrough
from additional_guides import ExtensionGuide
from lesson_questions import SECTIONS, CHECK, NEXT, CALCULATION, appendix_questions
from self_study import STUDY, DECISIONS, example, depth_start
from practice_notebooks import worked_cells,publish_practice,extension_note,extension_hints

ROOT=Path(__file__).resolve().parents[1];DIST=ROOT/'dist';ASSETS=DIST/'assets'
def write(name,text):
    target=DIST/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(text,encoding='utf-8',newline='\n')
# Keep one copyable code listing. Each marked span is a complete slide
# and belongs to the same numbered stage as the worked notebook.
LAB_BREAKS = {
    1: {},
    2: {1: 'rates = stores.baseline_rate.to_numpy()', 4: 'binned = stores.assign('},
    3: {5: 'welch_df = '},
    4: {2: 'assert np.isclose(1-sse/sst', 4: 'assert np.allclose([v[2]', 5: 'for degree in', 7: 'smooth35, smooth65 ='},
    5: {2: 'p = X.shape'},
    6: {1: 'result, depth = '},
    7: {3: 'v0 = control.var'},
    8: {7: 'l8_estimates = '},
    9: {},
    10: {1: 'l10_periods = ', 7: 'l10_threshold = '},
}

# A cell may span two frames. The first should ask only about visible inputs.
LAB_PAUSES = {
    (5,2): ('Which column allows the two lines to tilt differently?', 'The last column is delivery days times the urban flag. Its coefficient measures the slope difference in percentage points per day. The last diagonal entry of V is its estimated variance. Take the square root before comparing the uncertainty with the coefficient.'),
    (6,1): ('When can we use the observed week 8 rate to forecast week 9?', 'At the end of week 8. The fitted coefficients stay fixed after week 7, but inputs update each week. These are two successive one-week forecasts. The first window supplies 150 × 2 = 300 errors. How should they enter the score across windows?'),
    (7,3): ('Why change the subtraction order for the pilot?', 'The toy gap was treated minus control. Here fewer shortages are desirable, so a positive reduction is control minus offered. Each store contributes one eight-week mean. Count 25 values in each arm before calculating uncertainty.'),
    (8,7): ('Why keep three counts alongside each delivery gap?', 'For long waits, 18 stores include 12 adopters and 6 nonadopters. The relevant denominator depends on whose outcome we want. To assess expansion, divide 6 by the 24 nonadopters, giving long waits a quarter of the weight.'),
    (10,1): ('Does offer = 1 imply that a store paid for alerts in week 24?', 'The group label stays fixed. Alerts start only in week 25, when after switches to one. Check eight weeks on each side before taking averages. How many changes can 800 weekly records supply?'),
    (10,7): ('Would a placebo comparison reveal extra staffing introduced in week 25?', 'Both placebo windows end before staffing changes. An earlier gap can warn of unequal trends, but a small gap cannot exclude a later shock. Comparing urban and nonurban stores also cannot isolate staffing. Next find how large a shock would erase the saving.'),
    (2,1): ('Who gets a visit at exactly 10%?', 'The strict > test leaves that store out. Read the 10 column downwards to count 78 long waits and 52 short waits. Which denominator gives the share within each group?'),
    (2,4): ('If a four-point bin contains 30 of 150 stores, what height gives the right area?', 'The share is 30 ÷ 150 = 0.20. Divide by four to get a density of 0.05 per percentage point. Multiplying by the width recovers 0.20. Next, hold group size fixed and let the widths vary.'),
    (3,5): ('Can we subtract two means but add their variances?', 'Yes. For independent groups the covariance vanishes. Squaring the minus sign gives a positive contribution from the second mean. The square root returns the standard error to percentage points. Which reference distribution should we use?'),
    (4,2): ('Of 854.61 squared points of total variation, 386.39 remain unexplained. How much does the line account for?', 'Subtract to get 468.22 squared percentage points. Divide by 854.61 to get about 54.8%. Next ask what happens to the units if we fit log rates.'),
    (4,4): ('Which two fits need a correction before comparing their errors?', 'The second and fourth use log rates. Exponentiate and apply the smearing factor to return to percentages. Logging delivery days alone leaves the outcome scale unchanged. Compare the last entry of each tuple next.'),
    (4,5): ('What is the difference between the 150 observations and the 121 grid positions?', 'The stores supply the outcomes used for fitting. The grid gives evenly spaced demand values for drawing the fitted curve. Use the store predictions to score errors.'),
    (4,7): ('Why multiply both the design and the outcome by the square root of the weight?', 'Least squares squares each transformed residual. Its contribution is therefore weight times squared error. Centring demand at the target makes the intercept the local estimate. Next vary the fraction of nearby stores.'),
}

def lab_listing(n,source):
    assert n in LAB_BREAKS, f'Review slide boundaries for lab {n}'
    import ast
    from practice_notebooks import split_steps, STAGE_GUIDES
    steps=split_steps(source)
    guides=STAGE_GUIDES[n]
    assert len(steps)==len(guides)
    spans=[]
    for i,(cell,(title,prompt,feedback)) in enumerate(zip(steps,guides),1):
        marker=LAB_BREAKS[n].get(i)
        cuts=[0,cell.index(marker),len(cell)] if marker else [0,len(cell)]
        for start,end in zip(cuts,cuts[1:]):
            fragment=cell[start:end]
            assert ast.parse(fragment).body, (n,i)
            assert 1 <= len(fragment.rstrip().splitlines()) <= 12, (n,i)
            if end < len(cell):
                question,answer=LAB_PAUSES[n,i]
                note=p(f'Lab {n}, step {i}. {question}',answer)
            else:
                label=f'Lab {n}, step {i}. {title}'
                note=p(label,prompt.replace('`',''),feedback.replace('`',''))
            # Only invite a live check after the last fragment of a complete cell.
            finished=' data-complete-cell' if end == len(cell) else ''
            spans.append(f'<span data-lab-step="{i}" data-lab-note="{esc(note)}"{finished}>{esc(fragment)}</span>')
    return ''.join(spans)

def publish_lesson(n,result):
    c=reorganize(n,enrich(n,lesson(n,result),result)); sections=c['sections']
    main_points,appendix_points=lesson_points(n,result)
    main_points['brief']=c['motivation'];main_points['big-picture']=c['transfer_points']
    if c.get('authored_sections'):
        for item in sections: main_points.pop(item['id'],None)
    main_points.update(c.get('presentation_points',{}))
    study=STUDY[n]
    heading=MAP[n-1][0]
    topic=c["title"]
    questions=SECTIONS[n]
    assert set(questions)=={s['id'] for s in sections} | {'memo','big-picture'}, n
    # Build the contents from the very questions displayed in reading order.
    entries=[('decision-brief',study.follow_up)]
    for s in sections:
        key=s['id']
        if key=='read-data':entries.append(('example',study.example))
        if key=='independent-practice':entries.append(('practice',route.QUIZ[n][1]))
        entries.append((key,questions[key]))
    entries.extend([('check',CHECK[n]),('memo',questions['memo']),
                    ('big-picture',questions['big-picture']),('finish',NEXT[n])])
    roadmap=''.join(f'<li><a href="#{key}">{esc(question)}</a></li>' for key,question in entries)
    body=f'''<main id="main" class="student-lesson" data-number="{n}">{route.steps(n)}
    <div class="hero wrap" data-teaching-phase="Business motivation"><p class="eyebrow">Lesson {n} of 10 · {esc(topic)}</p><h1>{esc(heading)}</h1><p class="lead">{esc(study.goal)}</p>
    {presentation_launch()}</div>
    <div class="lesson-layout wrap"><aside class="roadmap"><details><summary>Lesson contents</summary>
    <ol>{roadmap}</ol></details><!--outline--></aside>
    <article><div class="brief" id="decision-brief" data-teaching-phase="Business motivation"><h2>{esc(study.follow_up)}</h2>{p(study.idea)}</div>'''
    body+=review(n)+depth_start(n,'method')+f'<div class="case-background">{p(c["inherited"],c["brief"])}</div>'
    reminders=prerequisites(n,sections)
    for s in sections:
        if s['id']=='read-data':
            body+='</details>'+example(n)+depth_start(n,'case')
        if s['id']=='independent-practice':
            body+='</details>'+route.practice(n)
        content=route.exercise(n,s['body']) if s['id']=='independent-practice' else s['body']
        content=reminders.get(s['id'],'')+replace_points(n,s['id'],content)
        body+=f'<section class="lesson-step" data-present-source data-teaching-phase="{s["phase"]}" id="{s["id"]}"><h2>{esc(questions[s["id"]])}</h2><p class="lecture-phase">{s["phase"]}</p>{content}</section>'
    body+=route.self_check(n,c['practice_criteria'])
    if n==9:
        body+='<details class="method-sources"><summary>Sources for the matching method</summary><p>The score uses the documented inverse penalty setting in <a href="https://scikit-learn.org/1.8/modules/generated/sklearn.linear_model.LogisticRegression.html">scikit-learn LogisticRegression</a>. For why ordinary bootstrap inference can fail for fixed-neighbor matching, see <a href="https://www.nber.org/papers/t0325">Abadie and Imbens, On the Failure of the Bootstrap for Matching Estimators</a>.</p></details>'
    body+=f'<section class="lesson-step" id="memo"><h2>{esc(questions["memo"])}</h2><div class="memo">{p(DECISIONS[n][0])}</div><aside class="check"><h3>Your decision</h3>{outline(main_points["question"])}{p(DECISIONS[n][1])}<details><summary>Compare your reasoning</summary><div>{p(c["answer"],c["memo"])}</div></details></aside></section>'
    body+=f'<section class="lesson-step" id="big-picture"><h2>{esc(questions["big-picture"])}</h2>{p(study.takeaway)}<details><summary>Compare with the simulated result</summary><div>{p(c["truth"],c["bigger"])}</div></details></section>{route.finish(n)}</article></div></main>'
    body=body.replace('class="lesson-step" id="memo"','class="lesson-step" data-present-source data-teaching-phase="Decision and synthesis" id="memo"').replace('class="lesson-step" id="big-picture"','class="lesson-step" data-present-source data-teaching-phase="Synthesis" id="big-picture"')
    body=annotate_sections(body,main_points)
    from short_lessons import READINGS
    reading=READINGS[n-1]
    cue=reading['cue']
    body=body.replace('<p class="lead">',outline([*c['scope'][:-1],cue])+'<p class="lead">',1)
    opening=outline(main_points['brief'])
    if n in PLATES:
        opening=illustration(n,opening.split('>',1)[1].removesuffix('</template>'))
    body=body.replace('</h2>','</h2>'+opening,1)

    body=body.replace('<summary>Compare your reasoning</summary>','<summary>Compare your reasoning</summary>'+outline(main_points['answer'],'answer'))
    body=body.replace('<summary>Compare with the simulated result</summary>','<summary>Compare with the simulated result</summary>'+outline(main_points['truth'],'answer'))
    body=body.replace(p(study.idea),p(study.idea)+p(reading['link']),1)
    body=body.replace(presentation_launch(),'<template class="opening-note">'+p(reading['link'])+'</template>'+presentation_launch(),1)
    body=apply_titles(body,n,titles=c['headlines'])
    if n==1:
        from reading_examples import explain_reading
        body=explain_reading(body)
    if n in PLATES:
        assert body.count('class="lesson-art"') == 2, (n, 'Check opening and method illustrations')
    body=add_skim_outline(body,n)
    body=guide_existing_figures(n,body)
    body=illustrate(n,body)
    raw=f'<a href="lesson-{n}-appendix.html#calculation">'
    assert body.count(raw)==1, (n,'Expected the original appendix link')
    body=body.replace(raw,f'<a href="lesson-{n}-appendix.html#python">Read the Python step by step</a> · '+raw)
    body=body.replace(route.steps(n),short_lesson(n)+route.steps(n),1)
    assert 'id="quick"' in body
    page=shell(c['title'],body+presentation_dialog(n),f'lesson-{n}.html');write(f'lesson-{n}.html',page);write(f'lesson-{n}-guide.html',page)
    technical=c['technical']
    app=f'<main id="main"><div class="hero wrap"><p class="eyebrow">Lesson {n} of 10 · Optional technical appendix</p><h1>{esc(c["title"])}</h1>{outline([c["stage"],CALCULATION[n]])}<p class="stage-note">{esc(c["stage"])}</p><p><a href="lesson-{n}.html#calculate">← Return to the worked analysis</a></p></div><div class="content wrap">'
    app+=f'<section id="data"><h2>Use the same analysis rows</h2>{p(technical[0])}<p>The seed {SPEC["seed"]} sets the starting point for the random draws. Running the same generator with this seed reproduces the store histories. Two labs can use different weeks from the same stores, so check the date range before comparing results. <a href="resources.html#dictionary">Read the shared data dictionary</a>.</p></section>'
    app+=f'<section id="calculation"><h2>Reproduce the calculation</h2>{p(technical[1])}<pre><code>{lab_listing(n,c["code"])}</code></pre><p><a href="lesson-{n}.html#calculate">← Resume the worked analysis in Lesson {n}</a></p><p>The listing assumes you ran the shared setup. For a complete example, open the <a href="assets/lesson{n}-lab.ipynb" download>worked notebook</a> and run its cells from the top. The optional extension follows the results. Prefer a script? <a href="resources.html#reproduce">Run the standalone lab</a> to print the original results.</p></section>'
    app+=f'<section id="uncertainty"><h2>Read the model and uncertainty</h2>{p(technical[2])}</section><section id="extension"><h2>Change one analytical choice</h2>{p(*technical[3].splitlines())}</section>'
    if 'extension_check' in c:
        hint,*answers=c['extension_check']
        app+=f'<details><summary>Hint for the extension</summary><div>{p(*extension_hints(hint))}</div></details><details data-extension-answer><summary>Check the extension and decision</summary><div>{p(*answers)}</div></details>'
    app+=f'<section id="generation"><h2>How this case is generated</h2>{p("Each of 150 stores contributes 32 weeks of 140 product-days. The offer field identifies membership in the alert group throughout a store’s history. The active field tells you whether alerts were running that week.","Each study has 50 stores. From week 17, alerts run at 25 randomly selected pilot stores and at the voluntary adopters, whose choices depend on delivery time, location and baseline performance. In the rollout group, the 25 stores with the highest rates in weeks 1 to 8 start in week 25. A selected rollout store has offer = 1 in both weeks 24 and 25. Which week incurs the extra 20 CU? With three stockout product-days each week, week 24 costs 3 × 6 = 18 CU. Only week 25 has active = 1, so it costs 18 + 12 for alerts + 8 for holding stock = 38 CU.")}<ul><li>Suppose an urban store waits four days for delivery. Compare the same random number under both policies. A stockout occurs below 0.150 without alerts and below 0.108 with alerts.</li><li>Try 0.120 and 0.080. Which stockout would alerts prevent? What happens exactly at 0.108?</li></ul><details><summary>Inspect the numerical mechanism</summary><div>{p("The draw of 0.120 produces a stockout only without alerts. The draw of 0.080 produces one under both policies. At 0.108 the draw equals the alert threshold, so it falls below only the larger threshold. Alerts prevent that stockout too. For one product-day, p0 is the stockout probability without alerts and p1 is the probability with alerts. Lead counts delivery days. Urban and promotion are indicators, with 1 meaning yes. Demand is the realised index, unavailable before the week starts. The store effect is a persistent difference and the sine term varies by week.")}{formula("p0 = 0.055 + 0.014 × lead + 0.0005 × (demand − 100) + 0.018 × urban + 0.003 × (lead − 3) × urban + 0.020 × promotion + store effect + 0.006 × sin(week / 4)")}{formula("Expected reduction = 0.006 + 0.008 × lead + 0.004 × urban; p1 = p0 − reduction")}{p("For an urban store with a four-day wait, the expected reduction is 0.006 + 0.008 × 4 + 0.004 = 0.042, or 4.2 percentage points. If p0 is 0.150, then p1 is 0.150 − 0.042 = 0.108. Across 140 product-days the expected reduction is 140 × 0.042 = 5.88 stockout product-days. A single week can only have a whole number.","The generator draws one uniform number between 0 and 1 for each product-day and compares it with both probabilities. Only draws from 0.108 up to, but excluding, 0.150 change the outcome in this example. Sharing draws rules out a stockout caused by alerts here because the alert threshold is always lower. Real records cannot establish that assumption. The operating record uses only the count for the policy in force.","How many stockout product-days must alerts prevent to cover 20 CU in one week? At 6 CU each, three leave a loss of 2 CU and four save 4 CU. The expected saving across comparable weeks is 5.88 × 6 − 20 = 15.28 CU per store-week before any extra labour cost. Rounding 5.88 to six would overstate that average.")}</div></details><p><a href="assets/retail_case.py" download>Read the shared generator and analysis source</a></p></section>'
    app+=f'<section id="known-answer"><h2>Compare with the known answer</h2>{p(c["truth"])}</section>{route.files(n)}<nav class="action-row"><a class="button" href="lesson-{n}.html#practice">Return to Lesson {n} practice →</a><a href="lesson-{n}.html#finish">What’s next</a></nav></div></main>'
    app=app.replace('</div><div class="content wrap">',presentation_launch(True)+'</div><div class="content wrap">',1)
    app=app.replace('<section id=','<section data-present-source id=')
    app=app.replace('<section data-present-source id="generation">',c.get('appendix_extra','')+'<section data-present-source id="generation">')
    app=app.replace('<section id=','<section data-present-source id=')
    app=app.replace('</div></main>','<details class="coverage-info"><summary>Original slide coverage</summary>'+c.get('coverage','')+'</details></div></main>')
    app=appendix_questions(n,app)
    app=annotate_sections(app,{**appendix_points,**EXTRA_POINTS})
    app=illustrate_opening(n,app)
    for page in (body,app):
        assert '<template data-slide-outline>' in page.split('<h1>',1)[1].split('</div>',1)[0], f'Lesson {n} needs an opening slide'
    app=app.replace('<summary>Inspect the numerical mechanism</summary>','<summary>Inspect the numerical mechanism</summary>'+outline(GENERATION_REVEAL,'answer'))
    app=apply_titles(app,n,appendix=True)
    app=add_skim_outline(app,n,appendix=True)
    source=(ROOT/'scripts/retail_case.py').read_text(encoding='utf-8')
    tail=c['code']+f'\nprint(json.dumps(lesson_result({n}), indent=2, allow_nan=False))\n'
    namespace=dict(retail_case.__dict__)
    dependencies = (ROOT/'requirements.txt').read_text(encoding='utf-8').splitlines()
    packages = ' '.join(line for line in dependencies if line.startswith(('numpy==','pandas==','scipy==','scikit-learn==')))
    header = (f'# Lesson {n} worked example. Python 3.12, no external data files.\n'
              f'# Install once in your course environment: python -m pip install {packages}\n'
              f'# Run from the download folder: python lesson{n}-lab.py\n'
              f'# Compare the printed values with lesson{n}-results.json before rounding.\n'
              '# The optional exercise is in the worked notebook and the lesson appendix.\n')
    lab_source = header + source
    walk=Walkthrough(n)
    cells=worked_cells(lab_source,tail,n,technical[0],namespace,walk)
    extension=ExtensionGuide(n,c['extension_code'],namespace)
    assert app.count('<details data-extension-answer>')==1
    app=app.replace('<details data-extension-answer>',extension.render()+'<details data-extension-answer>')
    # A reading section outside the presentation sources keeps the deck length fixed.
    guide=walk.html()
    anchor='<section data-present-source id="calculation"'
    assert app.count(anchor)==1 and guide
    app=app.replace(anchor,guide+anchor)
    app=app.replace('<a class="button" href="#data">','<a class="py-jump" href="#python">Python guide</a><a class="button" href="#data">',1)
    write(f'lesson-{n}-appendix.html',shell(c['title']+' — technical continuation',app+presentation_dialog(n,True)))
    cells.append(extension_note(n,technical[3],c['extension_check'],c['extension_code'],extension.render(True)))
    output=''.join(''.join(o['text']) for cell in cells for o in cell.get('outputs',[]))
    assert json.loads(output)==result
    write(f'assets/lesson{n}-lab.py',lab_source+'\n'+tail)
    write(f'assets/lesson{n}-results.json',output)
    notebook=dict(cells=cells,metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python','version':sys.version.split()[0]}},nbformat=4,nbformat_minor=5)
    write(f'assets/lesson{n}-lab.ipynb',json.dumps(notebook,indent=2,ensure_ascii=False)+'\n')
    publish_practice(write,n,source,notebook['metadata'])
    return c

def publish_data():
    w=world();stores=w['stores'][['store_id','cohort','lead_days','urban','baseline_rate','baseline_demand','promotion_share','risk_group']]
    data={'stores.csv':stores,'store-weeks.csv':w['public'],'raw-baseline.csv':w['raw'],'baseline-repairs.csv':w['repairs'],
        'baseline.csv':w['public'].query('week<=16').drop(columns=['offer','active']),
        'shelf-audit.csv':w['audit'][['store_id','exposure','stockout_days','stockout_rate']]}
    for name,frame in data.items(): write('assets/'+name,frame.to_csv(index=False,float_format='%.8f',lineterminator='\n'))
    write('assets/retail_case.py',(ROOT/'scripts/retail_case.py').read_text(encoding='utf-8'))
    (ASSETS/'python-by-hand.pdf').write_bytes((ROOT/'static/python-by-hand.pdf').read_bytes())
    (ASSETS/'diagram-practice.pdf').write_bytes((ROOT/'static/diagram-practice.pdf').read_bytes())
    from diagram_practice import publish_diagram_notebook
    publish_diagram_notebook(write)
    write('assets/requirements.txt',(ROOT/'requirements.txt').read_text(encoding='utf-8'))
    write('assets/case-spec.json',json.dumps(dict(**SPEC,data_fingerprint=w['fingerprint']),indent=2,ensure_ascii=False)+'\n')
    write('assets/course-results.json',json.dumps(all_results(),indent=2,ensure_ascii=False,allow_nan=False)+'\n')

def build(selected=None):
    result=all_results();publish_data();write('assets/retail.css',EXTRA_CSS)
    for name in ['app.js','style.css','presentation.js','presentation.css','student.css']:
        write('assets/'+name,(ROOT/'static'/name).read_text(encoding='utf-8'))
    for n in selected or range(1,11):
        publish_lesson(n,result[n]);print(f'Built retail lesson {n}',flush=True)
    if selected is None:
        from retail_pages import publish_pages
        publish_pages(write,result)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--pilot',action='store_true');args=parser.parse_args()
    build([1,6,9] if args.pilot else None)

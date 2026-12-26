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
from lesson_questions import SECTIONS, CHECK, NEXT, CALCULATION, appendix_questions
from self_study import STUDY, DECISIONS, example, depth_start
from practice_notebooks import worked_cells,publish_practice

ROOT=Path(__file__).resolve().parents[1];DIST=ROOT/'dist';ASSETS=DIST/'assets'
def write(name,text):
    target=DIST/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(text,encoding='utf-8',newline='\n')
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
    body+=depth_start(n,'method')+f'<div class="case-background">{p(c["inherited"],c["brief"])}</div>'
    for s in sections:
        if s['id']=='read-data':
            body+='</details>'+example(n)+depth_start(n,'case')
        if s['id']=='independent-practice':
            body+='</details>'+route.practice(n)
        content=route.exercise(n,s['body']) if s['id']=='independent-practice' else s['body']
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
    body=body.replace('</h2>','</h2>'+outline(main_points['brief']),1)

    body=body.replace('<summary>Compare your reasoning</summary>','<summary>Compare your reasoning</summary>'+outline(main_points['answer'],'answer'))
    body=body.replace('<summary>Compare with the simulated result</summary>','<summary>Compare with the simulated result</summary>'+outline(main_points['truth'],'answer'))
    body=body.replace(p(study.idea),p(study.idea)+p(reading['link']),1)
    body=body.replace(presentation_launch(),'<template class="opening-note">'+p(reading['link'])+'</template>'+presentation_launch(),1)
    body=apply_titles(body,n,titles=c['headlines'])
    body=add_skim_outline(body,n)
    body=body.replace(route.steps(n),short_lesson(n)+route.steps(n),1)
    assert 'id="quick"' in body
    page=shell(c['title'],body+presentation_dialog(n),f'lesson-{n}.html');write(f'lesson-{n}.html',page);write(f'lesson-{n}-guide.html',page)
    technical=c['technical']
    app=f'<main id="main"><div class="hero wrap"><p class="eyebrow">Lesson {n} of 10 · Optional technical appendix</p><h1>{esc(c["title"])}</h1>{outline([c["stage"],CALCULATION[n]])}<p class="stage-note">{esc(c["stage"])}</p><p><a href="lesson-{n}.html#calculate">← Return to the worked analysis</a></p></div><div class="content wrap">'
    app+=f'<section id="data"><h2>Use the same analysis rows</h2>{p(technical[0])}<p>Case seed: {SPEC["seed"]}. All ten labs use the same store IDs and underlying records. <a href="resources.html#dictionary">Read the shared data dictionary</a>.</p></section>'
    app+=f'<section id="calculation"><h2>Reproduce the calculation</h2>{p(technical[1])}<pre><code>{esc(c["code"])}</code></pre><p><a href="lesson-{n}.html#calculate">← Resume the worked analysis in Lesson {n}</a></p><p>The code runs after the shared setup in the notebook. The downloadable script includes that setup and runs on its own.</p></section>'
    app+=f'<section id="uncertainty"><h2>Read the model and uncertainty</h2>{p(technical[2])}</section><section id="extension"><h2>Change one analytical choice</h2>{p(technical[3])}</section>'
    app+=f'<section id="generation"><h2>How this case is generated</h2>{p("The shared world contains 150 stores followed for 32 weeks. Delivery time, location, demand, promotions, store differences, and a common time pattern generate the probability of a stockout. Each store-week contains 140 product-days. The generator draws their availability and records both policy paths using the same underlying draws.","The expected alert reduction varies with delivery time and location. Offers are randomized only within the 50-store pilot cohort. Voluntary adoption uses measured starting conditions in a separate cohort. The final cohort starts a selected rollout in week 25. These are distinct studies inside the same business history.")}<details><summary>Inspect the numerical mechanism</summary><div>{formula("p0 = 0.055 + 0.014 × lead + 0.0005 × (demand − 100) + 0.018 × urban + 0.003 × (lead − 3) × urban + 0.020 × promotion + store effect + 0.006 × sin(week / 4)")}{formula("Expected reduction = 0.006 + 0.008 × lead + 0.004 × urban; p1 = p0 − reduction")}{p("The probabilities are converted to counts by comparing 140 uniform draws with p0 or p1. Cost is 6 CU per stockout product-day plus 20 CU per week when alerts are offered. These costs are the stated management accounting scenario. The complete assignment rules, random streams, and calculations are in the shared source.")}</div></details><p><a href="assets/retail_case.py" download>Read the shared generator and analysis source</a></p></section>'
    app+=f'<section id="known-answer"><h2>Compare with the known answer</h2>{p(c["truth"])}</section>{route.files(n)}<nav class="action-row"><a class="button" href="lesson-{n}.html#practice">Return to Lesson {n} practice →</a><a href="lesson-{n}.html#finish">What’s next</a></nav></div></main>'
    app=app.replace('</div><div class="content wrap">',presentation_launch(True)+'</div><div class="content wrap">',1)
    app=app.replace('<section id=','<section data-present-source id=')
    app=app.replace('<section data-present-source id="generation">',c.get('appendix_extra','')+'<section data-present-source id="generation">')
    app=app.replace('<section id=','<section data-present-source id=')
    app=app.replace('</div></main>','<details class="coverage-info"><summary>Original slide coverage</summary>'+c.get('coverage','')+'</details></div></main>')
    app=appendix_questions(n,app)
    app=annotate_sections(app,{**appendix_points,**EXTRA_POINTS})
    for page in (body,app):
        assert '<template data-slide-outline>' in page.split('<h1>',1)[1].split('</div>',1)[0], f'Lesson {n} needs an opening slide'
    app=app.replace('<summary>Inspect the numerical mechanism</summary>','<summary>Inspect the numerical mechanism</summary>'+outline(GENERATION_REVEAL,'answer'))
    app=apply_titles(app,n,appendix=True)
    app=add_skim_outline(app,n,appendix=True)
    write(f'lesson-{n}-appendix.html',shell(c['title']+' — technical continuation',app+presentation_dialog(n,True)))
    source=(ROOT/'scripts/retail_case.py').read_text(encoding='utf-8')
    tail=c['code']+f'\nprint(json.dumps(lesson_result({n}), indent=2, allow_nan=False))\n'
    namespace=dict(retail_case.__dict__)
    cells=worked_cells(source,tail,n,technical[0],namespace)
    output=''.join(''.join(o['text']) for cell in cells for o in cell.get('outputs',[]))
    assert json.loads(output)==result
    write(f'assets/lesson{n}-lab.py',source+'\n'+tail)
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
    write('assets/requirements.txt',(ROOT/'requirements.txt').read_text(encoding='utf-8'))
    write('assets/case-spec.json',json.dumps(dict(**SPEC,data_fingerprint=w['fingerprint']),indent=2,ensure_ascii=False)+'\n')
    write('assets/course-results.json',json.dumps(all_results(),indent=2,ensure_ascii=False,allow_nan=False)+'\n')

def build(selected=None):
    result=all_results();publish_data();write('assets/retail.css',EXTRA_CSS)
    for name in ['presentation.js','presentation.css','student.css']:
        write('assets/'+name,(ROOT/'static'/name).read_text(encoding='utf-8'))
    for n in selected or range(1,11):
        publish_lesson(n,result[n]);print(f'Built retail lesson {n}',flush=True)
    if selected is None:
        from retail_pages import publish_pages
        publish_pages(write,result)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--pilot',action='store_true');args=parser.parse_args()
    build([1,6,9] if args.pilot else None)

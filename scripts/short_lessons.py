"""Short readings share the course navigation but stay outside the slide manuscript."""
from pathlib import Path
import json
from student_route import finish
from theory_content import TITLES
from retail_ui import esc
from refreshers import review

READINGS=json.loads((Path(__file__).resolve().parents[1]/'content/short-lessons.json').read_text(encoding='utf8'))

# Offer a fresh case only once the learner has checked the short exercise.
PRACTICE_LINK = {
    1: 'Pool the checks from two stores of different sizes',
    2: 'Compare stockout risk after slow and quick deliveries',
    3: 'Plan an audit with a two-point margin',
    4: 'Compare a store’s actual rate with its forecast',
    5: 'Try a city adjustment with a negative sign',
    6: 'Test two forecasts with five review slots each week',
    7: 'Choose whom to count when some stores ignore the offer',
    8: 'Trace the effect of hidden ability on a coaching comparison',
    9: 'Count the controls behind four matched pairs',
    10: 'Explain how two groups could finish at the same rate',
}

def short_lesson(n):
    r=READINGS[n-1]
    assets=Path(__file__).resolve().parents[1]/'static'
    css=(assets/'experiment.css').read_text(encoding='utf8')
    script='experiment.js' if n in (1,3,10) else 'activities.js'
    js=(assets/'visual.js').read_text(encoding='utf8')+'\n;'+(assets/script).read_text(encoding='utf8')
    activity=f'<style>{css}</style><script>{js}</script>'
    exercise=''
    if 'records' in r:
        headers,*rows=r['records']
        head=''.join(f'<th scope="col">{esc(h)}</th>' for h in headers)
        body=''.join(f'<tr><th scope="row">{esc(name)}</th><td>{esc(w1)}</td><td>{esc(w2)}</td></tr>' for name,w1,w2 in rows)
        items=''.join(f'<li>{esc(q)}</li>' for q in r['questions'])
        exercise=f'<table style="width:100%;min-width:0;text-align:center" aria-label="Shop-days with shortages"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table><ol>{items}</ol>'
    answer='</p><p>'.join(map(esc,r['answer'].splitlines()))
    onward=finish(n, bridge=r['bridge'])
    return f'''<div id="quick" class="wrap" tabindex="-1">
    <div class="quick-tools"><a href="index.html#learning-map">Lesson {n} of 10</a>
    <label hidden><input type="checkbox" id="class-mode"> Classroom mode</label></div>
    <p class="eyebrow">{esc(TITLES[n])}</p>
    <h2 role="heading" aria-level="1">{esc(r['title'])}</h2><p>{esc(r['lead'])}</p>
    {review(n,short=True)}
    <details id="quick-example" open><summary>Worked example</summary>
    {r['example']}
    <div id="quick-practice"><p class="eyebrow">Your turn</p><p>{esc(r['task'])}</p>{exercise}
    <details><summary>Hint</summary><p>{esc(r['hint'])}</p></details>
    <details><summary>Check your decision</summary><p>{answer}</p><p><strong>Check your reasoning.</strong> {esc(r["check"])}</p>
    <p>In the full lesson, <a href="#practice">try a new case</a>. {esc(PRACTICE_LINK[n])}.</p></details></div></details>
    <details class="quick-notes"><summary>Teaching notes</summary>{r['notes']}<p><b>Before moving on.</b> {esc(r['prompt'])}</p></details>
    <div class="quick-tools"><a href="#full-reading">Show full lesson</a>
    <a href="lesson-{n}-appendix.html#python">Python guide</a>
    <a href="lesson-{n}.html?present=1&amp;slide=1">View as slides</a></div>
    {onward}{activity}</div><div id="full-reading" tabindex="-1"></div>'''

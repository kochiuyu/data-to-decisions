"""Short readings share the course navigation but stay outside the slide manuscript."""
from pathlib import Path
import json
from student_route import finish, NEXT, CHECKPOINT
from theory_content import TITLES
from retail_ui import esc

READINGS=json.loads((Path(__file__).resolve().parents[1]/'content/short-lessons.json').read_text(encoding='utf8'))

def short_lesson(n):
    r=READINGS[n-1]
    assets=Path(__file__).resolve().parents[1]/'static'
    css=(assets/'experiment.css').read_text(encoding='utf8')
    script='experiment.js' if n in (1,3,10) else 'activities.js'
    js=(assets/script).read_text(encoding='utf8')
    activity=f'<style>{css}</style><script>{js}</script>'
    onward=finish(n).replace('id="finish"', 'id="quick-next"').replace('#practice','#quick-practice')
    onward=onward.replace(esc(NEXT[n]),esc(CHECKPOINT[n][0] if n in CHECKPOINT else r['bridge']))
    if n in CHECKPOINT:
        onward=onward.replace('<h2>',f'<p>{esc(r["bridge"])}</p><h2>').replace(' · '+esc(CHECKPOINT[n][0]),'')
    return f'''<div id="quick" class="wrap" tabindex="-1">
    <div class="quick-tools"><a href="index.html#learning-map">Lesson {n} of 10</a>
    <label hidden><input type="checkbox" id="class-mode"> Classroom mode</label></div>
    <p class="eyebrow">{esc(TITLES[n])}</p>
    <h2 role="heading" aria-level="1">{esc(r['title'])}</h2><p>{esc(r['lead'])}</p>
    <details id="quick-example" open><summary>Worked example</summary>
    {r['example']}
    <div id="quick-practice"><p class="eyebrow">Your turn</p><p>{esc(r['task'])}</p>
    <details><summary>Hint</summary><p>{esc(r['hint'])}</p></details>
    <details><summary>Check your decision</summary><p>{esc(r['answer'])}</p></details></div></details>
    <details class="quick-notes"><summary>Teaching notes</summary>{r['notes']}</details>
    <div class="quick-tools"><a href="#full-reading">Show full lesson</a>
    <a href="lesson-{n}.html?present=1&amp;slide=1">View as slides</a></div>
    {onward}{activity}</div><div id="full-reading" tabindex="-1"></div>'''

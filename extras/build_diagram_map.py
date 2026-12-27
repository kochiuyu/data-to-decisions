"""Create a local two-sheet locator for the 29 additions in this review.

This is a file alongside the portable guide. It adds nothing to the menus or
the decks. The course is the authority for the destinations. The editor's
selection, questions and teaching prompts live in content/diagram-map.json.
Run from the extracted package with python extras/build_diagram_map.py.
"""
from __future__ import annotations

from collections import Counter
from functools import lru_cache
from html import escape
import json
from pathlib import Path
from html import unescape
import re


ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'dist'
ASSETS = 'dist/assets/'


def records(name):
    return json.loads((ROOT/'content'/(name+'.json')).read_text(encoding='utf8'))


@lru_cache(None)
def page(path):
    return (ROOT/path).read_text(encoding='utf8')


def question(row):
    key = row['key']
    n = row['lesson']
    kind = row['view']
    slide = row['slide']
    extension = '-appendix' if kind != 'lesson' else ''
    destination = f'dist/lesson-{n}{extension}.html'
    anchor = f'python-visual-{row["step"]}' if kind=='python' else 'visual-'+key
    body = page(destination)
    figures = re.findall(r'<figure\b[^>]+>', body)
    matched = [t for t in figures if f'id="{anchor}"' in t and f'data-art="{key}"' in t]
    assert len(matched)==1, (destination,anchor)
    counts = [len(json.loads(unescape(t[1]))) for t in re.findall(
        r'''data-slide-titles=(["'])(.*?)\1''', body, flags=re.S)]
    assert 1 <= slide <= sum(counts), (key, slide, counts)
    subject = ('Lab step '+str(row['step']) if kind=='python' else
               'Maths' if kind=='appendix' else 'Idea')
    deck = 'Appendix' if extension else 'Main'
    notation = '&amp;view=diagram' if kind=='python' else ''
    target = f'{destination}?present=1&amp;slide={slide}{notation}'
    q = escape(row['question'])
    return (
        f'<div class="row {kind}" data-key="{escape(key)}">'
        f'<span class="label">{subject}</span>'
        f'<a class="reading" href="{destination}#{anchor}">{q}</a>'
        f'<a class="project" href="{target}" '
        f'aria-label="Lesson {n}, {deck.lower()} slide {slide}. {q}">'
        f'{deck} {slide}<span aria-hidden="true">&nbsp;↗</span></a></div>'
    )


def lesson(n, topics, routes, sheets):
    rows = [r for r in routes if r['lesson']==n]
    opening = rows[0]
    sheet = sheets[n-1]
    title = escape(topics[n-1][0])
    cell = f'practice-python-{n}'
    assert opening['key']==sheet['key']
    assert f'id="{cell}"' in page(f'dist/lesson-{n}.html')
    assert len(rows)>=2 and any(r['view']=='python' for r in rows)
    prompt = escape(opening['prompt'])
    reply = escape(opening['discussion'])
    links = ''.join(question(r) for r in rows)
    return f'''<article id="lesson-{n}" aria-labelledby="topic-{n}">
    <span class="number">{n:02d}</span>
    <div class="topic">
      <div class="head"><h2 id="topic-{n}">{title}</h2>
        <div class="aux"><a href="dist/lesson-{n}.html#{cell}">Try {len(sheet['lines'])} lines of Python</a>
          <a href="{ASSETS}diagram-practice.pdf#page={n}">Sheet {n}</a></div>
      </div>
      {links}
      <p class="paper"><b>Ask</b> &nbsp;{prompt}</p>
      <details><summary>Teaching prompt<span class="for-ears"> for {title}</span></summary>
      <p><strong>{prompt}</strong> {reply}</p>
      <p><a href="dist/lesson-{n}.html#quick-notes">Teaching notes</a>
      <a href="{ASSETS}diagram-practice.pdf#page={n+10}">Worked answer on page {n+10}</a></p></details>
    </div>
    </article>'''


def render():
    topics = records('review-map')
    routes = records('diagram-map')
    sheets = records('diagram-practice')
    readings = records('figure-readings')
    assert len({x['key'] for x in routes})==len(routes)==29
    assert Counter(x['view'] for x in routes)=={'lesson':13, 'appendix':4, 'python':12}
    assert len({(r['lesson'],r['view']=='lesson',r['slide']) for r in routes})==29
    assert (ROOT/'visual-guide.html').is_file() and (SITE/'index.html').is_file()
    assert all((SITE/'assets'/('diagram-practice.'+ext)).is_file() for ext in ('pdf','ipynb'))
    for row in routes:
        assert row['key'] in readings and row['question'].endswith('?')
    styles = Path(__file__).with_name('diagram-map.css').read_text(encoding='utf8').strip()
    body = []
    for first, heading in ((1,'From measuring to modelling'),(6,'From forecasts to decisions')):
        last=first+4
        part = ''.join(lesson(n, topics, routes, sheets) for n in range(first,last+1))
        extra = '' if first==1 else ' class="paper"'
        rank = 1 if first==1 else 2
        body.append(f'''<section class="sheet">
          <header{extra}>
          <div class="intro"><p>Data to decisions</p>
          <nav aria-label="Study options">
          <a href="dist/index.html">Full course</a>
          <a href="visual-guide.html">Portable guide</a>
          <a href="dist/assets/diagram-practice.ipynb" download>Practice notebook</a>
          </nav></div>
          <h{rank}>Find a diagram by question</h{rank}>
          <p>Choose a question to read the diagram. Choose a slide number to project it. In the lab, switch between the diagram and the code on the same slide.</p>
          <p>Try a practice sheet before opening the teaching prompt. The answers start on page 11.</p>
          <p class="paper">Data to decisions &nbsp;·&nbsp; Main and Appendix give the slide numbers in each lesson. Sheet and lesson numbers match. For answers, add 10 to the sheet number.</p>
          </header>
          <p class="set">Lessons {first}–{last} &nbsp; / &nbsp; {heading}</p>
          {part}
          </section>''')
    return f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Find a diagram by question · Data to decisions</title>
<style>{styles}</style></head>
<body><main>{''.join(body)}
<footer>These 29 diagrams use simulated data and teaching examples. Extract the course archive before following the links. The full course and portable guide work offline. The slides need JavaScript.</footer>
</main></body></html>
'''


def publish(html):
    """Place the index and the self-contained reader beside each other on Pages."""
    directory = SITE / 'diagrams'
    directory.mkdir(parents=True, exist_ok=True)
    web = html.replace('href="dist/', 'href="../')
    web = web.replace('Extract the course archive before following the links. The full course and portable guide work offline.',
                      'Save the portable guide for offline study.')
    assert 'href="dist/' not in web
    assert web.count('class="reading"') == web.count('class="project"') == 29
    for link in re.findall(r'href="([^"]+)"', web):
        target = link.split('?')[0].split('#')[0]
        if target != 'visual-guide.html':
            path = (directory / target).resolve()
            assert path.is_relative_to(SITE.resolve()) and path.is_file(), link
    (directory / 'visual-guide.html').write_bytes((ROOT / 'visual-guide.html').read_bytes())
    (directory / 'index.html').write_bytes(web.encode('utf-8'))


if __name__=='__main__':
    html = render()
    publish(html)
    (ROOT/'DIAGRAMS.html').write_bytes(html.encode('utf-8'))
    print('DIAGRAMS.html · 29 diagrams, 29 matching slides, 10 short Python cells and 10 teaching prompts.')

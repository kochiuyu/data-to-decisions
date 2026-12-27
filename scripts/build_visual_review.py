"""Build an offline visual and Python companion from the tested course pages.

Run after build_all.py. Reading, highlighting and answer checks use the saved
case data. The companion never evaluates Python in the browser.
"""
from __future__ import annotations
from pathlib import Path
import base64
from html import escape
import argparse
import json
import re

from slide_titles import Tree
from learning_art import READINGS

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'dist'
STATIC = ROOT / 'static'
TOPICS = json.loads((ROOT/'content'/'review-map.json').read_text(encoding='utf-8'))


class Document:
    def __init__(self, name):
        self.html=(SITE/(name+'.html')).read_text(encoding='utf-8')
        self.root=Tree(self.html).root

    def node(self, key):
        found=self.root.find(lambda el:el.attrs.get('id')==key)
        assert found is not None, key
        return found

    def raw(self, element):
        return self.html[element.start:element.stop]

    def block(self, key):
        return self.raw(self.node(key))

    def multi(self, cls):
        return [self.raw(elem) for elem in self.root.walk() if elem.has(cls)]


def prepare(text, n):
    """Every link in this file is a route within it or a local download."""
    text=text.replace('href="#','href="#'+str(n)+'/')
    text=text.replace('href="resources.html#notebooks"','href="#0/notebooks"')
    text=text.replace('href="study-guide.html#timeline"','href="#0/timeline"')
    text=text.replace('href="python-bridge.html#python-errors"','href="#0/python-errors"')
    for label in ('four-rows','array-steps',f'symbol-{n}'):
        text=text.replace(f'href="python-bridge.html#{label}"',f'href="#0/{label}"')
    for step in (1,3):
        text=text.replace(f'href="lesson-9-appendix.html#python-split-{step}"',f'href="#9/python-split-{step}"')
    text=re.sub(r'href="lesson-(10|[1-9])-appendix\.html#(python-\d+)"',r'href="#\1/\2"',text)
    text=text.replace('href="python-bridge.html"','href="#0/begin"')
    text=re.sub(r'href="assets/([\w.-]+)" download',r'data-file="\1" download="\1"',text)
    assert not re.search(r'href="(?!#\d+/)',text), re.findall(r'href="(?!#\d+/).*?"',text)
    assert '<script' not in text
    return text


def topic(n):
    page=Document(f'lesson-{n}')
    lab=Document(f'lesson-{n}-appendix')
    name,concept,lead,advanced,why=map(escape,TOPICS[n-1])
    short=page.block('quick').rsplit('<div class="quick-tools">',1)[0]
    short=short.replace(f'<a href="index.html#learning-map">Lesson {n} of 10</a>',
                        f'<strong>Lesson {n} of 10</strong>')
    short=re.sub(r'<p>In the full lesson, <a href="#practice">.*?</p>','',short)
    short+='<p class="review-next"><a href="#figures">Follow the figures ↓</a></p></div>'
    first,second=[page.raw(e) for e in page.root.walk() if e.has('lesson-art') and not e.has('visual-case')]
    more=[]
    for x in page.root.walk():
        if x.has('visual-case'):
            story=READINGS[x.attrs['data-art']]
            # The same opening question becomes the heading in the portable reader.
            prompt=x.find(lambda e:e.has('case-prompt'))
            assert prompt is not None and prompt.text()==story['question']
            anchor=escape(x.attrs['id'])
            context=x.find(lambda e:e.has('case-context'))
            assert context.text()==story['setup']
            figure=page.raw(x).replace(page.raw(prompt),'',1).replace(page.raw(context),'',1)
            figure=figure.replace(f' id="{anchor}" tabindex="-1"','',1)
            more.append(f'<h3 id="{anchor}">{escape(story["question"])}</h3>'
                        f'<p>{escape(story["setup"])}</p>{figure}')
    # An optional numerical example precedes the longer appendix argument.
    opening=lab.multi('appendix-picture')
    if opening:
        assert len(opening)==1
        item=lab.root.find(lambda e:e.has('appendix-picture'))
        name=READINGS[item.attrs['data-art']]['name']
        more.append(f'<details class="extra-figure"><summary>{escape(name)}</summary>{opening[0]}</details>')
    _,basic,math_a,math_b=page.multi('recall')
    diagrams=f"""<section id="figures" class="fold" tabindex="-1">
        <p class="eyebrow">From the example to the method</p>
        <h2>{concept}</h2><p>{lead}</p>{first}{basic}
        <h3>{advanced}</h3><p>{why}</p>{second}
        {''.join(more)}
        <h4>Review the maths as needed</h4>{math_a}{math_b}
        <p class="review-next"><a href="#python">Trace the calculation in Python ↓</a></p>
        </section>"""
    guide=lab.block('python').rsplit('<nav class="py-nav">',1)[0]
    guide+='<nav class="py-nav"><a href="#figures">Back to the figures</a><a href="#extension">Try the extension ↓</a></nav></section>'
    start=lab.node('extension')
    stop=lab.root.find(lambda el:'data-extension-answer' in el.attrs)
    assert stop.start>start.stop
    extra=lab.html[start.start:stop.stop]
    extra=re.sub(r'<template data-slide-outline>.*?</template>','',extra,flags=re.S)
    extra=extra.replace('id="extension"','id="extension-question"',1)
    extra=f'<details id="extension" class="challenge"><summary>Try the extension</summary>{extra}</details>'
    if n==10:
        extra+=Document('synthesis').block('budget-intervals')
    files=f"""<section id="files" tabindex="-1"><h3>Practise independently</h3>
          <p>On paper, open page {n} of the <a href="assets/diagram-practice.pdf" download>illustrated worksheets (PDF)</a>.
          Check your work on page {n+10} or run example {n} in the <a href="assets/diagram-practice.ipynb" download>matching notebook</a>.
          Each example runs on its own.</p>
          <p>For the full lab and a fresh problem, use the two files below. Run the folded setup cell in each before starting.</p>
          <div class="file-links"><a href="assets/lesson{n}-lab.ipynb" download>Worked example</a>
          <a href="assets/lesson{n}-practice.ipynb" download>Practice notebook</a></div>
          <details><summary>After your attempt</summary>
          <p><a href="assets/lesson{n}-practice-solutions.ipynb" download>Practice solutions</a> include the Python steps and the checks.</p></details>
          <p><a href="resources.html#notebooks">How to open a notebook</a></p></section>"""
    block=prepare(short+diagrams+'<div class="fold">'+guide+extra+files+'</div>',n)
    onward=f'<a href="#{n+1}/quick">Lesson {n+1} · {escape(TOPICS[n][0])} →</a>' if n<10 else '<a href="#1/quick">Return to the first lesson</a>'
    return block+f'<nav class="review-foot"><a href="#{n}/quick">Back to the example</a>{onward}</nav>'


def basics():
    first=Document('python-bridge')
    hero,body=first.node('main').elements()
    content=first.raw(hero).replace('class="hero wrap"','class="review-help" id="begin" tabindex="-1"')
    content+=first.raw(body).replace('class="content wrap"','class="content"',1)
    content=content.replace('<p><a href="resources.html#labs">Choose a lesson lab →</a></p>','')
    helper=Document('resources').block('notebooks')
    helper=helper.replace('<a href="#reproduce">course libraries</a>','course libraries')
    helper=helper.replace('<p><a href="python-bridge.html">Try a first calculation</a> · <a href="#labs">Back to exercises</a></p>','')
    helper=helper.replace('</h2>','</h2><p>These examples use Python 3.12 with NumPy, pandas, SciPy and scikit-learn. '
                          'Use <a href="assets/requirements.txt" download>the course requirements file</a> for the tested library versions. '
                          'You can read the saved results without installing anything.</p>',1)
    calendar=Document('study-guide').block('timeline')
    return ('<div class="fold">'+prepare(content+calendar+helper,0)
            +'<nav class="review-foot"><a href="#0/begin">First steps</a>'
             '<a class="prior-lesson" href="#1/python">Return to Lesson 1</a></nav></div>')


def render():
    topics=[basics()]+[topic(i) for i in range(1,11)]
    files={}
    parsed=[Tree(x).root for x in topics]
    ids=[[t.attrs['id'] for t in doc.walk() if 'id' in t.attrs] for doc in parsed]
    for i,doc in enumerate(parsed):
        assert len(set(ids[i]))==len(ids[i]),(i,'repeated id')
        for c in doc.walk():
            if c.tag=='a':
                if 'data-file' in c.attrs:
                    name=c.attrs['data-file']
                    data=(SITE/'assets'/name).read_bytes()
                    files[name]=base64.b64encode(data).decode('ascii')
                    assert c.attrs['download']==name
                else:
                    unit,part=c.attrs['href'][1:].split('/')
                    assert part in ids[int(unit)],(i,c.attrs)
    assert len(files)==36 and {'python-warmup.ipynb','python-by-hand.pdf',
                               'diagram-practice.pdf','diagram-practice.ipynb'}<=files.keys()
    style='\n'.join((SITE/'assets'/f).read_text(encoding='utf-8')
                    for f in ('style.css','retail.css','student.css'))
    style+='\n'+'\n'.join((STATIC/f).read_text(encoding='utf-8') for f in ('experiment.css','companion.css'))
    script=(STATIC/'companion.js').read_text(encoding='utf-8')
    tools=(SITE/'assets'/'presentation.js').read_text(encoding='utf-8')
    anchor="  document.querySelectorAll('main figure.lesson-art,"
    choices=tools.split('// Begin shared figure choices',1)[1].split('// End shared figure choices',1)[0]
    reader_tools=choices+'\n  prepareChoices(main);\n'+tools[tools.index(anchor):tools.rindex('})();')]
    for marker,part in [('CHARTS','visual.js'),('TRIAL','experiment.js'),('CHOICES','activities.js')]:
        assert '/* '+marker+' */' in script
        script=script.replace('/* '+marker+' */',(STATIC/part).read_text(encoding='utf-8'))
    script=script.replace('/* READING */',reader_tools)
    assert '</script' not in script.lower()
    select=''.join(f'<option value="{n}">{n:02} · {escape(row[0])}</option>'
                   for n,row in enumerate(TOPICS,1))
    controls=''.join(f'<template id="unit-{i}">{body}</template>\n' for i,body in enumerate(topics))
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light">
<title>Data to decisions · Visual guide and Python</title><style>{style}</style></head>
<body class="review">
<a class="skip" href="#1/quick" id="skip-topic">Skip to content</a>
<header class="reader-head"><div class="reader-tools">
<a class="reader-brand" href="#1/quick"><span aria-hidden="true">d.</span><strong>Data to decisions</strong></a>
<label for="lesson-switch" class="for-ears">Choose a lesson</label>
<select id="lesson-switch">{select}<option value="0">First steps in Python</option></select>
<nav class="reader-nav" aria-label="Jump within this lesson"></nav></div></header>
<main id="review-main" class="student-lesson"></main>
<noscript>Open this guide in a browser with JavaScript enabled, or open dist/index.html in the course archive for the full readings.</noscript>
<footer>Data to decisions · Visual guide and Python · Simulated retail records
<br>See the full course archive for the lectures, slides and assessment tasks.</footer>
{controls}
<script id="course-files" type="application/json">{json.dumps(files)}</script>
<script>{script}</script></body></html>"""


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file',type=Path,nargs='?',default=Path('visual-guide.html'))
    out=parser.parse_args().file
    content=render()
    out.write_text(content,encoding='utf-8',newline='\n')
    print(f'{out.name} · {out.stat().st_size} bytes · ten topics and Python primer')


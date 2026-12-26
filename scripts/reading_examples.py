"""Explain the short cells embedded in the Lesson 1 reading and the data page.

These come from the main teaching materials, not from the longer lab. Match
the displayed source and run each as a learner could, with fresh variables at
the starts of the independent mini examples.
"""
import contextlib

from additional_guides import notes_for, read_example
from python_walkthrough import ROOT, esc, explain_lines, inline, paint, printed
from slide_titles import Tree


def learn(spec, block, env, part):
    # The displayed filename is relative to the user's downloads folder.
    with contextlib.chdir(ROOT / 'dist' / 'assets'):
        notes, answer = read_example(spec, block, env)
    article=(f'<div class="py-guide py-context" id="read-code-{part}">'
             f'<details class="py-help"><summary>Read the Python · {esc(spec["title"])}</summary>'
             '<dl>'+explain_lines(notes,block)+'</dl>'
             f'<div class="py-probe"><p><strong>Try this in a new cell.</strong> {inline(spec["question"])}</p>'
             f'{paint(spec["probe"],False)}<details><summary>Check the output</summary>'
             f'{printed(answer)}<p>{inline(spec["why"])}</p></details></div></details></div>')
    return article


def basic_env():
    import pandas as pd
    from retail_case import preparation_examples, world
    return dict(pd=pd,world=world,preparation_examples=preparation_examples)


def explain_reading(page):
    instructions=[
        ('Save <a download href="assets/raw-baseline.csv">raw-baseline.csv</a> beside your notebook. '
         'Already running the <a download href="assets/lesson1-lab.ipynb">Lesson 1 notebook</a>? '
         'After Shared setup, you can replace line 2 with <code>raw = world()[&#x27;raw&#x27;].copy()</code>.'),
        'Use the unedited <code>raw</code> table from the first example.',
        'Use the original <code>raw</code> table, including copies and blanks.',
        ('Run Shared setup in the <a download href="assets/lesson1-lab.ipynb">Lesson 1 notebook</a>. '
         'Use a new cell for the verified baseline.'),
        ('After <a download href="assets/lesson1-lab.ipynb">Shared setup</a>, '
         'use these two tables from the same case.'),
        ('After <a download href="assets/lesson1-lab.ipynb">Shared setup</a>, '
         'switch to a six-store example with incomplete records.'),
        'Run the preceding grouping example first to create the six-store table called <code>summary</code>.'
    ]
    candidates=[]
    for node in Tree(page).root.walk():
        if not node.has('teaching-block'):
            continue
        visual=node.find(lambda x:x.has('teaching-visual'))
        block=visual and visual.find(lambda x:x.tag=='pre')
        if block and not block.text().startswith('retail-analysis/'):
            candidates.append((node,visual,block))
    assert len(candidates)==len(instructions)==7
    specs=notes_for('reading-examples')
    changes=[]
    for i,(node,visual,block) in enumerate(candidates):
        if i in (0,3,4,5):
            env=basic_env() if i else {}
        cell=block.text()
        guide=learn(specs[i],cell,env,i+1)
        code=f'<div class="teaching-visual py-guide py-whole">{paint(cell)}</div>'
        changes.extend([
            (visual.start,visual.stop,f'<p class="py-before">{instructions[i]}</p>'+code),
            (node.stop-6,node.stop-6,guide)
        ])
        assert page[node.stop-6:node.stop]=='</div>'
    for pos,stop,body in reversed(changes):
        page=page[:pos]+body+page[stop:]
    return page


def explain_resources(page):
    cells=[k for k in Tree(page).root.walk() if k.tag=='pre']
    assert len(cells)==3
    specs=notes_for('reading-examples')
    for i in (1,0):
        cell=cells[i]
        code=cell.text()
        explanation=learn(specs[7+i],code,{},i+8)
        new=f'<div class="py-guide py-whole">{paint(code)}</div>'+explanation
        page=page[:cell.start]+new+page[cell.stop:]
    terminal=('<details><summary>How to read the two terminal commands</summary>'
              '<p>Use the terminal with the course environment active. The first word, <code>python</code>, '
              'selects the interpreter. <code>-m pip</code> asks that interpreter to run its package manager. '
              '<code>install -r requirements.txt</code> reads the list of packages and versions in the downloaded file. '
              'Installation usually needs internet access and only needs to be done once per environment.</p>'
              '<p>The second command runs a saved Python file in the current folder. The lab builds the simulated data '
              'and prints results as named values. It leaves your notebooks alone. If Python cannot find the file, '
              'check that the terminal is in the folder containing both downloads.</p></details>')
    anchor='<p>Find <code>total_exposure</code>'
    assert page.count(anchor)==1
    return page.replace(anchor,terminal+anchor)


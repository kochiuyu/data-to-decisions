"""Make a short Jupyter counterpart to the ten illustrated practice sheets.

A learner may jump straight to any case. Its code cell uses only the standard
library. Keep examples, answers and output in sync with the print version.
"""
from html import escape
import json

from python_walkthrough import ROOT, notebook_image
from visual_cases import CASES


SHEETS = json.loads((ROOT / 'content' / 'diagram-practice.json').read_text(encoding='utf8'))


def output_words(text):
    """Keep Python's printed precision, including negative signs and trailing zeros."""
    return text.translate(str.maketrans({'[': ' ', ']': ' ', ',': ' '})).split()


def output_rows(spec, record):
    """Compare the two checked runs. Fixed group identifiers become row headings."""
    before = output_words(record['output'])
    after = output_words(record['change']['output'])
    rows = []
    for label, old, new in zip(spec['rows'], before, after, strict=True):
        if not label:
            assert old == new, 'Only an unchanged group identifier may be skipped.'
            continue
        value = f'<strong>{escape(new)}</strong>' if old != new else escape(new)
        rows.append(f'<tr><th scope="row">{escape(label)}</th>'
                    f'<td>{escape(old)}</td><td>{value}</td></tr>')
    return ('<table class="practice-results">'
            f'<caption>{escape(spec["caption"])}</caption>'
            '<thead><tr><th scope="col">Result</th><th scope="col">First run</th>'
            '<th scope="col">After edit</th></tr></thead><tbody>' + ''.join(rows) +
            '</tbody></table>')


def practice_cell(n, key, spec):
    """A single optional cell next to the figure. No new slide or runtime.

    The code, explanations and edit are the ones on paper and in the notebook.
    Read the initial result and the effect of the edit separately, so a student
    can make both predictions before either result is shown.
    """
    from python_walkthrough import articles, explain_lines, inline, paint, printed

    entry = SHEETS[n - 1]
    assert key == entry['key']
    source = entry['code']
    edit = entry['change']
    notes = articles([(i, title, note) for i, (title, note) in
                      enumerate(zip(spec['labels'], entry['lines'], strict=True), 1)], source)
    count = len(notes)
    assert count == len(source.splitlines())
    revised = source.replace(edit['before'], edit['after'])
    line, = [i for i, (first, last) in
             enumerate(zip(source.splitlines(), revised.splitlines(), strict=True), 1)
             if first != last]
    changed = revised.splitlines()[line-1]
    # The single replacement is only a fragment. Keep the copy button on the
    # complete cell, never on an isolated indented line or a stored result.
    return (
        f'<details id="practice-python-{n}" class="practice-cell small-python py-guide">'
        f'<summary>Try {count} lines of Python</summary>'
        f'<p>{inline(spec["prompt"])}</p>'
        f'<div class="py-whole">{paint(source)}</div>'
        '<details class="cell-lines"><summary>Read the Python line by line</summary>'
        f'<dl>{explain_lines(notes, source)}</dl></details>'
        '<details class="small-output"><summary>Check the output</summary>'
        f'{printed(entry["output"])}<p>{escape(entry["explain"])}</p>'
        f'<p><strong>Change one thing.</strong> {escape(edit["prompt"])}</p>'
        f'<p class="cell-marker">Revised line {line}</p>'
        f'<pre class="py-fragment"><code>{escape(changed)}</code></pre>'
        '<details class="cell-change"><summary>Compare both runs</summary>'
        f'<div class="hand-data">{output_rows(spec, entry)}</div>'
        f'<p>{escape(edit["reply"])}</p></details>'
        '</details>'
        '<p class="cell-file">The results here are saved. In Jupyter, open the '
        '<a href="assets/diagram-practice.ipynb" download>diagram notebook</a>, '
        f'select example {n} and press Shift + Enter. Each example runs on its own.</p>'
        '</details>'
    )


def disclosure(title, body):
    return f'<details><summary>{escape(title)}</summary>{body}</details>'


def listing(body):
    return '<pre><code>'+escape(body)+'</code></pre>'


def markdown(uid, text=''):
    return dict(id=uid, cell_type='markdown', metadata={}, source=text.splitlines(keepends=True))


def one_case(n, record):
    key = record['key']
    art, _ = CASES[n][0].draw()
    assert art.name == key
    item = markdown(f'sheet-{n}')
    image = notebook_image(item, key, art.svg())
    questions = '\n'.join(f'{i}. {q}' for i,q in enumerate(record['questions'], 1))
    answers = ''.join('<li><p>'+escape(s)+'</p></li>' for s in record['answers'])
    solution = disclosure('Check the three decisions',
                          '<p><strong>'+escape(record['takeaway'])+'</strong></p><ol>'+answers+'</ol>')
    guidance = ''.join('<li>'+listing(line)+'<p>'+escape(note)+'</p></li>'
                       for line,note in zip(record['code'].splitlines(),record['lines'],strict=True))
    walkthrough = disclosure('Read the Python line by line', '<ol>'+guidance+'</ol>')
    intro = (f"## {n:02} · {record['topic']}\n\n### {record['headline']}\n\n"
             f"{record['setup']}\n\n{image}\n\n{record['read']}\n\n"
             f"{questions}\n\n{solution}\n\n"
             "**Try the calculation.** Predict the first result. Then run this cell with Shift + Enter.\n\n"
             f"{walkthrough}\n")
    item['source'] = intro.splitlines(keepends=True)
    yield item
    yield dict(id=f'calculate-{n}', cell_type='code', metadata={}, execution_count=None,
               outputs=[], source=record['code'].splitlines(keepends=True))
    change = record['change']
    first_result = disclosure('Compare your output', listing(record['output'])+
                              '<p>'+escape(record['explain'])+'</p>')
    trial = disclosure('Check the change', listing(change['output'])+
                       '<p>'+escape(change['reply'])+'</p><p>To restore the example, use this original line.</p>'+
                       listing(next(line for line in record['code'].splitlines() if change['before'] in line)))
    discussion = disclosure('Compare your reasoning', '<p>'+escape(record['reply'])+'</p>')
    yield markdown(f'reflect-{n}',f"{first_result}\n\n**Try one change.** {change['prompt']} "
                   f"Edit the cell above and run it again.\n\n{trial}\n\n"
                   f"**For discussion.** {record['discuss']}\n\n{discussion}\n")


def publish_diagram_notebook(write):
    first = markdown('start-here',
        "# Data to decisions · Diagram practice\n\n"
        "Choose any lesson from the notebook outline or scroll to its number. "
        "Each picture uses a simulated retail example, and every code cell "
        "works on its own in Python 3.12. You need no extra libraries or data files.\n\n"
        "1. Start with the three questions under the diagram. Write your answers before opening the check.\n"
        "2. Run the short cell with **Shift + Enter**. Use the optional line explanations if a symbol looks unfamiliar.\n"
        "3. Predict what will change. Edit one line and run the cell again. The second check includes the original line.\n\n"
        "The matching PDF has ten practice pages followed by ten worked answers. "
        "Its lesson, slide and Python step numbers refer to the full course.\n")
    cells = [first]
    for n,record in enumerate(SHEETS,1):
        cells.extend(one_case(n,record))
    book=dict(cells=cells, metadata={'kernelspec':{'name':'python3','display_name':'Python 3','language':'python'},
                                    'language_info':{'name':'python'}},nbformat=4,nbformat_minor=5)
    write('assets/diagram-practice.ipynb',json.dumps(book,indent=2,ensure_ascii=False)+'\n')

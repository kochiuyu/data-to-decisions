"""One set of explanations for the website, worked notebooks and slide notes.

The guide reads each actual cell, highlights it without changing its source,
and runs small read-only inspection prints after that cell. No browser-side
Python or external data service is needed.
"""
import ast
import base64
import contextlib
import html
import io
import json
import keyword
import re
import tokenize
from pathlib import Path

from data_diagrams import trace_data
from experiment_chart import comparison
from learning_art import READINGS, PAPER, read_figure
from python_figures import PYTHON_VIEWS, illustrated_step, make_diagram

ROOT = Path(__file__).resolve().parents[1]
esc = html.escape


def inline(s):
    """Minimal prose markup shared by the static page and notebook markdown."""
    assert s.count('`')%2 == 0, s
    return ''.join(f'<code>{esc(v)}</code>' if i%2 else esc(v)
                   for i,v in enumerate(s.split('`')))


def painted_lines(source, numbered=True):
    """Token roles, not regex guesses. Each line remains selectable as Python."""
    lines=source.rstrip('\n').split('\n')
    marks=[[] for _ in lines]
    for tok in tokenize.generate_tokens(io.StringIO(source).readline):
        (r,x),(s,y)=tok.start,tok.end
        role={tokenize.STRING:'str',tokenize.NUMBER:'num',tokenize.COMMENT:'comment'}.get(tok.type)
        if tok.type==tokenize.NAME and keyword.iskeyword(tok.string):
            role='kw'
        if tok.type==tokenize.OP and tok.string in {'.','[','(',',','@','+','-','/','*','==','='}:
            role='op'
        if role and r==s:
            marks[r-1].append((x,y,role))
    out=[]
    for i,(line,parts) in enumerate(zip(lines,marks),1):
        a=0
        buf=[]
        for b,c,role in parts:
            token_text=esc(line[b:c])
            if role=='op' and not (token_text=='(' and line[c:c+1]==')'):
                # Browsers can break long expressions between tokens without
                # injecting spaces or line endings when a reader copies the code.
                token_text=('<wbr>'+token_text if token_text in {'.','['} else token_text+'<wbr>')
            elif role!='op':
                token_text=f'<span class="py-{role}">{token_text}</span>'
            buf+=[esc(line[a:b]),token_text]
            a=c
        buf.append(esc(line[a:]))
        row=''.join(buf)
        if numbered:
            out.append(f'<span class="py-line" data-n="{i}">{row}</span>')
        else:
            out.append(row)
    return out


def paint(source, numbered=True):
    return '<pre class="py-list"><code>'+ '\n'.join(painted_lines(source, numbered))+'</code></pre>'


def nbcode(source, output=False):
    """Retain every character for copying, but let narrow notebook panes wrap."""
    # A raw blank line inside nested <details> can restart Markdown parsing.
    # nbconvert then turns a Python comment such as "# 2. Group" into a
    # heading and drops its hash. HTML line feeds retain the blank line and
    # preserve every character when students select the rendered listing.
    escaped=esc(source).replace('\n\n','&#10;&#10;')
    if output:
        return '<pre style="white-space:pre;overflow-x:auto">'+escaped+'</pre>'
    # A fragment may start inside a multi-line statement. Insert break
    # opportunities in text only, without treating it as standalone Python.
    marked=re.sub(r'(?<=[\w\]\)])(?=[.\[])|(?<=[,(@=])(?=[^\s)])', '<wbr>',escaped)
    return ('<pre style="white-space:pre-wrap;overflow-wrap:anywhere;overflow-x:auto">'
            '<code style="white-space:inherit;overflow-wrap:anywhere">'+marked+'</code></pre>')


def printed(text):
    """In a narrow reading column preserve the alignment of labelled output."""
    lines=text.splitlines()
    normal=f'<pre>{esc(text)}</pre>'
    if len(lines)<3 or not lines[1].strip() or lines[1].split()[0] not in ('store_id','offer'):
        return normal
    heads=lines[1].split()
    data=[line.split() for line in lines[2:]]
    if not all(len(row)==len(heads) for row in data):
        return normal
    th=''.join('<th scope="col">'+esc(h).replace('_','_<wbr>')+'</th>' for h in heads)
    tr=''.join('<tr>'+''.join(f'<td>{esc(c)}</td>' for c in row)+'</tr>' for row in data)
    return (f'<div class="py-verbatim">{normal}</div><div class="py-compact">'
            f'<pre>{esc(lines[0])}</pre><table aria-label="Printed rows"><thead><tr>{th}</tr></thead>'
            f'<tbody>{tr}</tbody></table></div>')


HAND = json.loads((ROOT / 'content' / 'python' / 'hand-checks.json').read_text(encoding='utf8'))


SPLITS = json.loads((ROOT / 'content' / 'python' / 'one-line.json').read_text(encoding='utf8'))


def cell_for_trace(item):
    """Copy the complete sequence. Each successive fragment uses earlier names."""
    return '\n\n'.join(f'# {i}. {p["title"]}\n{p["code"]}'
                        for i,p in enumerate(item['parts'],1))


def verify_trace(item, env):
    """Run the slow version and the one-cell version independently."""
    context=dict(env)
    for i,part in enumerate(item['parts'],1):
        name=f'lesson-{item["n"]}-step-{item["step"]}-part-{i}'
        out=io.StringIO()
        with contextlib.redirect_stdout(out):
            exec(compile(part['code'],name,'exec'),context)
        assert out.getvalue().rstrip()==part['output'], (name,out.getvalue(),part['output'])
    exec(compile(item['test'],'<slow-reading-test>','exec'),context)
    all_at_once=dict(env)
    recorded=io.StringIO()
    with contextlib.redirect_stdout(recorded):
        exec(compile(cell_for_trace(item),'<combined-cell>','exec'),all_at_once)
    assert recorded.getvalue().rstrip()=='\n'.join(p['output'] for p in item['parts'])
    exec(compile(item['test'],'<combined-test>','exec'),all_at_once)


def trace_one_line(hand, notebook, marked):
    """Show intermediate objects alongside one difficult line in that cell."""
    item=next(t for t in SPLITS if (t['n'],t['step'])==(hand['n'],hand['step']))
    number=item['step']
    title=esc(item['heading'])
    view=[f'<details class="py-split" id="python-split-{number}">'
          f'<summary>One operation at a time · {title}</summary>']
    if not notebook:
        # A direct link can put the original expression above the viewport.
        # Reuse its exact highlighted lines, including a preceding calculation
        # when it explains a result. A fragment need not run by itself.
        end=hand['line']
        start=end-1 if hand['n'] in {3,4,5,7,8,10} else end
        label=f'lines {start}–{end}' if start<end else f'line {end}'
        excerpt='\n'.join(marked[start-1:end])
        view.append(f'<div class="py-source-line" data-from="{start}" data-to="{end}">'
                    f'<b>Step {number} · {label}</b>'
                    f'<pre class="py-fragment"><code>{excerpt}</code></pre></div>')
    view.append(f'<p>{inline(item["intro"])}</p>'
                '<p>Predict each output, then compare it with the saved result. '
                f'To try it yourself, run the worked notebook from setup through step {number}. '
                'Copy <b>All parts in one cell</b> below into a new cell.</p>')
    if not notebook:
        view.append(f'<div class="py-moves" hidden role="group" aria-label="{title}">'
                    '<button type="button" class="py-prev">Back</button>'
                    '<span class="py-count" role="status"></span>'
                    '<button type="button" class="py-next">Next</button>'
                    '<button type="button" class="py-all" aria-pressed="false">Show all</button></div>')
    for i,p in enumerate(item['parts'],1):
        block=nbcode(p['code']) if notebook else paint(p['code'],False)
        output=nbcode(p['output'],True) if notebook else printed(p['output'])
        view.append(f'<div class="py-piece"><p><b>{i}. {esc(p["title"])}</b></p>{block}'
                    f'<p class="py-print-label">Output</p>{output}<p>{inline(p["read"])}</p></div>')
    source=cell_for_trace(item)
    combined=nbcode(source) if notebook else paint(source)
    view.append('<details class="py-whole"><summary>All parts in one cell</summary>'
                +combined+'</details>')
    if not notebook:
        view.append(f'<p class="py-return"><a href="#python-{number}">Back to step {number}</a> · '
                    f'<a href="#python-hand-{number}">Try it on paper</a></p>')
    return ''.join(view)+'</details>'


def worked_table(item, notebook):
    """One small numerical example alongside its own source line."""
    key = f'python-hand-{item["step"]}'
    bits = [f'<details class="py-hand" id="{key}"><summary>{esc(item["title"])}</summary>',
            f'<p><strong>{inline(item["prompt"])}</strong></p><p>{inline(item["before"])}</p>']
    for here in item['tables']:
        heading,*rows = here['rows']
        assert 2<=len(heading)<=5 and rows and all(len(r)==len(heading) for r in rows)
        labels = ''.join(f'<th scope="col">{inline(v)}</th>' for v in heading)
        body = ''.join('<tr><th scope="row">'+inline(row[0])+'</th>'+
                       ''.join(f'<td>{inline(v)}</td>' for v in row[1:])+'</tr>' for row in rows)
        table = (f'<table><caption>{inline(here["caption"])}</caption>'
                 f'<thead><tr>{labels}</tr></thead><tbody>{body}</tbody></table>')
        if not notebook:
            table = f'<div class="hand-data">{table}</div>'
        bits.append(f'{table}<p>{inline(here["after"])}</p>')
    bits.append(f'<details class="hand-answer"><summary>{inline(item["ask"])}</summary>'
                f'<p>{inline(item["answer"])}</p></details>')
    if not notebook:
        bits.append(f'<p class="hand-back"><a href="#python-{item["step"]}">Read this step from the start</a>'
                    ' · <a href="#python">All steps</a></p>')
    return ''.join(bits)+'</details>'


def explain_lines(notes, source, notebook=False, hand=None):
    """Retain exact line breaks and indentation, including in multi-line calls."""
    rows=source.splitlines()
    marked=painted_lines(source,False) if not notebook else []
    out=[]
    if hand:
        assert sum(last == hand['line'] for _, _, _, _, last in notes) == 1
    for label,name,body,first,last in notes:
        close_up=''
        if hand and hand['line']==last:
            close_up=worked_table(hand,notebook)+trace_one_line(hand,notebook,marked)
        if notebook:
            code=nbcode('\n'.join(rows[first-1:last]))
            out.append(f'<p><b>{label} · {esc(name)}</b></p>{code}<p>{inline(body)}</p>'+close_up)
        else:
            code='\n'.join(marked[first-1:last])
            out.append(f'<div class="py-explain" data-start="{first}" data-stop="{last}">'
                       f'<dt><span>{label}</span> {esc(name)}</dt>'
                       f'<dd><pre class="py-fragment"><code>{code}</code></pre>{inline(body)}{close_up}</dd></div>')
    return ''.join(out)


def articles(rows, cell):
    # A range covers consecutive source lines. Comment-only labels and blank
    # separator lines do not need a separate explanation.
    lines=cell.splitlines()
    lo=1
    out=[]
    for stop,headline,body in rows:
        while lo<=len(lines) and (not lines[lo-1].strip() or lines[lo-1].lstrip().startswith('#')):
            lo+=1
        assert lo<=stop<=len(lines), (headline,lo,stop,len(lines))
        label=f'Line {lo}' if stop==lo else f'Lines {lo}–{stop}'
        out.append((label,headline,body,lo,stop))
        lo=stop+1
    if lo<=len(lines) and lines[-1].startswith('print(json.dumps(lesson_result('):
        assert not any(l.strip() for l in lines[lo-1:-1])
        out.append((f'Line {len(lines)}','Read the final report',
                    'The last call asks the shared `lesson_result` function for the complete reference calculation. '
                    '`json.dumps` turns that result into text. `indent=2` shows the nested parts and `allow_nan=False` rejects non-finite numbers. '
                    'A change to your own working variable will not automatically change this report. Inspect that variable directly.',
                    len(lines),len(lines)))
        lo=len(lines)+1
    assert not any(l.strip() for l in lines[lo-1:]), (lo,lines[lo-1:])
    return out


def inspect_cell(source, env):
    """Rehearse the inspection in the state the reader has at this point."""
    tree=ast.parse(source)
    assert tree.body and all(isinstance(node,ast.Expr) and isinstance(node.value,ast.Call)
            and isinstance(node.value.func,ast.Name) and node.value.func.id=='print' for node in tree.body)
    captured=io.StringIO()
    with contextlib.redirect_stdout(captured):
        exec(compile(tree,'<inspection>','exec'),dict(env))
    result=captured.getvalue().rstrip()
    assert result and len(result)<1000, result
    return result


def notebook_image(cell, key, svg):
    """Embed a static image, independent of external files and notebook theme."""
    from xml.dom.minidom import parseString
    with parseString(svg) as doc:
        root = doc.documentElement
        # Leave exactly one example if an interactive choice changes the data.
        for layer in list(root.getElementsByTagName('g')):
            if layer.hasAttribute('data-scene') and layer.getAttribute('style')=='display:none':
                layer.parentNode.removeChild(layer)
        w,h = root.getAttribute('viewBox').split()[2:]
        root.setAttribute('width',w)
        root.setAttribute('height',h)
        root.setAttribute('font-family','Arial, sans-serif')
        backing = doc.createElement('rect')
        for k,v in (('width',w), ('height',h), ('fill',PAPER)):
            backing.setAttribute(k,v)
        root.insertBefore(backing,root.firstChild)
        alt = root.getAttribute('aria-label').replace('[','(').replace(']',')')
        encoded = base64.b64encode(root.toxml().encode('utf8')).decode('ascii')
    name = f'{key}.svg'
    attached = cell.setdefault('attachments',{})
    assert name not in attached
    attached[name] = {'image/svg+xml':encoded}
    return f'![{alt}](attachment:{name})'


class VisualStep:
    """Keep the short print check in the exact state used to draw the picture."""
    def __init__(self, n, i, source, env):
        self.step = i
        self.d = make_diagram(n,i,source,env)
        self.item = READINGS[self.d.name]
        self.result = inspect_cell(self.item['snippet'],env)
        assert self.result==self.item['result'], (self.d.name,self.result)

    def reading(self, notebook=False):
        s = self.item
        source = (nbcode(s['snippet']) if notebook else
                  '<div class="py-whole">'+paint(s['snippet'],False)+'</div>')
        output = nbcode(self.result,True) if notebook else printed(self.result)
        code = (f'<details class="py-picture-check"><summary>Check the example in Python</summary>'
                f'<p>Run through step {self.step}. Predict the output, then try these lines in a new cell.</p>'
                f'{source}<details><summary>Compare your output</summary>{output}'
                f'<p>{inline(s["read"])}</p></details></details>')
        return read_figure(self.d.name,code,title='Read the figure and try it')

    def html(self):
        return illustrated_step(self.step,self.d,self.reading())

    def attach(self,cell):
        svg = getattr(self.d,'paper_svg',self.d.svg)()
        image = notebook_image(cell,self.d.name,svg)
        # In Jupyter a Markdown image must be outside a raw HTML block.
        block = (f'**{self.item["question"]}**\n\n{image}\n\n'
                 f'{self.reading(notebook=True)}\n\n')
        cell['source'][:0] = block.splitlines(keepends=True)


def setup_text():
    return ('<p><strong>Run the setup once.</strong> In the worked notebook, select the code cell under '
            'Shared setup and press Shift + Enter. It loads the libraries and defines the functions for this course. '
            'A quiet cell is normal. If you restart Python, run setup and all earlier steps again.</p>'
            '<p><b>Keep the line breaks in the original.</b> A long line may wrap on screen. Let it wrap without pressing Enter. '
            'Keep the spaces at the start of a line. They tell Python which instructions belong inside a loop or function.</p>'
            '<p>Try <code>print(len(world()[\'panel\']))</code>. The function <code>world()</code> builds the same simulated records each time. '
            'Brackets select the table named <code>panel</code>. <code>len</code> counts its rows and <code>print</code> shows the number. '
            'Expect 4,800 rows from 150 stores over 32 weeks.</p>'
            '<p><strong>Read one line at a time.</strong> Try these three lines in a fresh cell after setup.</p>'
            '<pre><code>stores = world()["stores"]\nrates = stores["baseline_rate"]\nprint(len(rates), round(float(rates.mean()), 2))</code></pre>'
            '<p>The first line opens the table of stores. In <code>rates = stores[\'baseline_rate\']</code>, Python looks up a column on the right and gives it the name '
            '<code>rates</code> on the left. A single <code>=</code> stores a result. A double <code>==</code> asks whether two values are equal. '
            'A dot calls up something an object knows or can do. For example, <code>rates.mean()</code> asks that column for its average. '
            'The last line prints <code>150 12.74</code>. There are 150 stores and the average baseline stockout percentage is 12.74%. '
            '<code>float</code> gives a regular Python number and <code>round</code> keeps two decimal places for display.</p>'
            '<p><b>Use a new cell for a check.</b> In Jupyter, click once on the completed cell and press Escape, then B. '
            'Type the check in the new cell below and press Shift + Enter to run it. Keep your original cells so you can reproduce the analysis.</p>'
            '<p><code>pd</code> is the short name for pandas, which handles labelled tables. <code>np</code> stands for NumPy, which works with arrays of values. '
            'The text after <code>#</code> is a comment. A semicolon separates statements on the same line. '
            'An <code>assert</code> checks a condition and stops if it is false. If it fails, inspect the input before changing the test.</p>')


class SetupReading:
    """Show short extracts from the real shared cell. Never offer a fragment as a runnable block."""
    def __init__(self, n):
        path=ROOT/'content'/'python'/'setup-guides.json'
        self.entry=json.loads(path.read_text(encoding='utf8'))[n-1]
        assert self.entry['n']==n
        self.step=self.entry['step']
        self.parts=[]
        self.answer=None

    def bind(self, shared):
        lines=shared.splitlines()
        for part in self.entry['parts']:
            hits=[j for j,line in enumerate(lines) if line.strip()==part['first']]
            assert len(hits)==1, (part['first'],hits)
            offset=hits[0]
            seq=lines[offset:offset+part['lines'][-1][0]]
            assert seq[-1].strip()==part['last'],part['title']
            source='\n'.join(seq)
            body=[]
            for _,title,meaning,a,b in articles(part['lines'],source):
                where=f'Setup line {a+offset}' if a==b else f'Setup lines {a+offset}–{b+offset}'
                body.append((where,title,meaning,a,b))
            self.parts.append((part['title'],offset+1,source,body))

    def run(self,namespace):
        self.answer=inspect_cell(self.entry['probe'],namespace)
        assert self.answer==self.entry['expected'],(self.entry['n'],self.answer,self.entry['expected'])

    def html(self,notebook=False):
        d=self.entry
        assert self.parts and self.answer
        intro=(f'<details class="py-shared" id="python-shared"><summary>Inside the setup · {esc(d["title"])}</summary>'
               '<p>Optional reading. The line numbers here refer to the folded Shared setup cell. '
               'Read the extracts in context. The calculation to run is at the end.</p>'
               f'<p>{inline(d["lead"])}</p>')
        chunks=[intro]
        for title,start,source,body in self.parts:
            blocks=explain_lines(body,source,notebook=notebook)
            if notebook:
                chunks.append(f'<p><strong>{esc(title)}</strong></p>'+blocks)
            else:
                chunks.append(f'<div class="py-shared-part" data-setup-line="{start}">'
                              f'<h4>{esc(title)}</h4><dl>{blocks}</dl></div>')
        example=nbcode(d['probe']) if notebook else paint(d['probe'],False)
        result=nbcode(self.answer,True) if notebook else printed(self.answer)
        when=f'step {self.step}' if notebook else f'<a href="#python-{self.step}">step {self.step}</a>'
        chunks.append(f'<div class="py-probe"><p><b>Try this in a new cell after {when}.</b> {inline(d["question"])}</p>'
                      f'{example}<details><summary>Read this result</summary>{result}<p>{inline(d["read"])}</p>'
                      '</details></div></details>')
        return ''.join(chunks)


class Walkthrough:
    def __init__(self,n):
        self.n=n
        path=ROOT/'content'/'python'/f'lesson-{n:02}.json'
        self.guide=json.loads(path.read_text(encoding='utf8'))
        self.hand={h['step']: h for h in HAND if h['n']==n}
        self.split={t['step']:t for t in SPLITS if t['n']==n}
        assert self.hand and self.hand.keys()==self.split.keys()
        self.experiment=Experiment(n)
        self.figure=FigureCheck(n)
        self.pictures={}
        self.shared=SetupReading(n)
        self.steps=[]

    def intro(self, notebook=False):
        starter=setup_text()
        first=min(self.hand)
        if self.n in (8,9,10):
            starter=(f'<p>In <code>l{self.n}_</code> the first character is a lowercase letter L, '
                     f'followed by the lesson number and an underscore. It can look like the digit 1.</p>')+starter
        tools=''.join(f'<p>{inline(p)}</p>' for p in self.guide['helpers'])
        if notebook:
            return (f'<p>{inline(self.guide["goal"])}</p>'
                    f'<p>To work through one example on paper, open the line-by-line notes in step {first}. '
                    f'Look for <b>{esc(self.hand[first]["title"])}</b>. The next panel, '
                    '<b>One operation at a time</b>, separates a difficult line into smaller calculations.</p>'
                    '<details><summary>New to this code? Read the setup</summary>'
                    f'{starter}{tools}'
                    '<p><strong>If a cell stops</strong>, read the last line of the error. A <code>NameError</code> '
                    'often means a missed cell. A <code>KeyError</code> asks you to check the column names or row labels. '
                    'An <code>AssertionError</code> means a calculation ran but failed its check. Inspect both sides '
                    'before changing the code.</p><p>For the details behind the shared functions, '
                    'see <b>Inside the setup</b> after the last worked step.</p></details>\n')
        dates=('<p><a href="study-guide.html#timeline">Check which stores had alerts each week</a>. '
               'Use the dates to separate the forecast test, the pilot and the later rollout.</p>') if self.n>=6 else ''
        return (f'<details class="py-help"><summary>Getting started with this notebook</summary>{starter}'
                f'<h3>What the setup does for Lesson {self.n}</h3>{tools}'
                f'{dates}'
                '<p><a href="python-bridge.html#four-rows">Follow four rows through Python</a> · '
                '<a href="python-bridge.html#array-steps">Read a matrix</a> · '
                f'<a href="python-bridge.html#symbol-{self.n}">Try the key Python expression for Lesson {self.n}</a> · '
                '<a href="resources.html#notebooks">Open a notebook</a> · '
                '<a href="python-bridge.html#python-errors">Read an error message</a></p></details>')

    def record(self,i,source,env,title,prompt):
        entry=self.guide['steps'][i-1]
        notes=articles(entry['lines'],source)
        probe=entry['probe']
        output=inspect_cell(probe,env)
        if 'expected' in entry:
            assert output==entry['expected'],(self.n,i,output,entry['expected'])
        if i in self.split:
            match=self.split[i]
            assert source.splitlines()[self.hand[i]['line']-1]==match['original']
            verify_trace(match,env)
        guide=explain_lines(notes,source,notebook=True,hand=self.hand.get(i))
        reading=(f'<p>{inline(entry["why"])}</p>'
                 f'<p><b>Watch for this.</b> {inline(entry["trap"])}</p>')
        answer=printed(output)+reading
        self.steps.append(dict(source=source,title=title,prompt=prompt,notes=notes,probe=probe,answer=answer,
                               question=entry['question']))
        trial=self.experiment.notebook(env) if i==self.experiment.step else ''
        if i==self.figure.step:
            self.figure.run(env)
        if i in PYTHON_VIEWS.get(self.n,{}):
            self.pictures[i]=VisualStep(self.n,i,source,env)
        if i==self.shared.step:
            self.shared.run(env)
        more='\n\n'+self.shared.html(notebook=True)+'\n' if i==len(self.guide['steps']) else ''
        return (f'<details><summary>Step {i} · Read the Python line by line</summary>'
                '<p>Read each fragment in its original cell. The line numbers include comments. Run the complete cell before trying the check below.</p>'
                +guide+f'<p><b>Try this in a new cell.</b> {inline(entry["question"])}</p>'
                +nbcode(probe)+'<details><summary>Compare your output</summary>'+nbcode(output,True)+reading+'</details></details>\n'+trial+more)

    def attach_figures(self,i,cell):
        if i==self.figure.step:
            self.figure.attach(cell)
        if i in self.pictures:
            self.pictures[i].attach(cell)

    def html(self):
        n=self.n
        assert len(self.steps)==len(self.guide['steps'])
        cards=[]
        for i,step in enumerate(self.steps,1):
            explanations=explain_lines(step['notes'],step['source'],hand=self.hand.get(i))
            next_link=(f'<a href="#python-{i+1}">Go to step {i+1} →</a>' if i<len(self.steps)
                       else '<a href="#extension">Try the extension →</a>')
            cards.append(f"""<details class="py-step" id="python-{i}">
            <summary><span class="py-index">{i:02}</span> <span>{esc(step['title'])}</span></summary>
            <div class="py-inner"><p>{inline(step['prompt'])}</p>
            <details class="py-whole"><summary>See the complete cell</summary>{paint(step['source'])}</details>
            {self.pictures[i].html() if i in self.pictures else ''}
            <dl>{explanations}</dl>
            <div class="py-probe"><h4>Try it in a new cell</h4><p>{inline(step['question'])}</p>
            {paint(step['probe'],False)}
            <details><summary>Compare your output</summary>{step['answer']}</details></div>
            <nav class="py-nav"><a href="#python">All steps</a>{next_link}</nav></div></details>""")
        first=min(self.hand)
        close_up=''.join(f'<li><a href="#python-split-{j}">Step {j} · {esc(item["heading"])}</a></li>'
                         for j,item in sorted(self.split.items()))
        routes=''
        if self.pictures:
            links = [f'<a href="#python-visual-{j}">{esc(p.item["link"])}</a>'
                     for j,p in sorted(self.pictures.items())]
            routes='<p class="py-visual-links">Trace the data · '+' · '.join(links)+'</p>'
        return f"""<section id="python" class="py-guide" tabindex="-1">
        <p class="eyebrow">Lesson {n} · {len(self.steps)} steps</p>
        <h2>Read the Python step by step</h2>
        <p>{inline(self.guide["goal"])}</p>
        {self.figure.html()}
        <p>Start on paper with <a href="#python-hand-{first}">step {first} · {esc(self.hand[first]["title"])}</a>.</p>
        <div class="py-shortcuts">{routes}<p>Follow one line of Python in small steps</p><ul>{close_up}</ul></div>
        <p>To run the code, open the <a href="assets/lesson{n}-lab.ipynb" download>worked notebook</a> and start at the top. Line numbers restart for each cell. Each step has a short check with its output.</p>
        {self.intro()}{self.experiment.html()}<div class="py-steps">{''.join(cards)}</div>
        {self.shared.html()}
        <nav class="py-nav"><a href="lesson-{n}.html#full-reading">Back to Lesson {n}</a>
        <a href="#calculation">Full code listing ↓</a></nav></section>"""



class PracticeGuide:
    """Keep independent work free of answers and tie each solution to its own cell."""
    def __init__(self, n):
        path=ROOT/'content'/'python'/f'practice-{n:02}.json'
        guide=json.loads(path.read_text(encoding='utf8'))
        self.starter=guide['starter']
        self.steps=guide['steps']
        self.n=n

    def start(self):
        return ('<details><summary>Need help reading the starter?</summary>'
                '<p>Run the setup and starter in order. It is fine to see <code>None</code> while you work. '
                'If you try a short check, use a new code cell below the starter.</p>'
                +''.join(f'<p>{inline(p)}</p>' for p in self.starter)+'</details>\n')

    def solution(self,i,source,env):
        entry=self.steps[i-1]
        notes=articles(entry['lines'],source)
        probe=entry['probe']
        output=inspect_cell(probe,env)
        if 'expected' in entry:
            assert output==entry['expected'],(self.n,i,output,entry['expected'])
        explanation=explain_lines(notes,source,notebook=True)
        return (f'<details><summary>Calculation {i} · Read the Python line by line</summary>'
                '<p>Line numbers include comments. Read the fragments in order. Run the whole cell above, '
                'then try the check in a new cell.</p>'
                +explanation+'<p><b>Check a result.</b></p>'+nbcode(probe)+
                '<details><summary>Compare your output</summary>'
                +nbcode(output,True)+f'<p>{inline(entry["why"])}</p></details></details>\n')


class Experiment:
    """Run each value at the specified cell and retain static, accessible outputs."""

    def __init__(self,n):
        path=ROOT/'content'/'python'/'experiments.json'
        self.data=json.loads(path.read_text(encoding='utf8'))[n-1]
        self.n=n
        assert self.data['n']==n
        self.step=self.data['step']
        self.options=self.data['options']
        self.reading=json.loads((path.parent/'experiment-reading.json').read_text(encoding='utf8'))[n-1]
        assert self.reading['n']==n
        assert len(self.options)==3
        self.cases=[]

    def explain(self,code,notebook):
        notes=articles(self.reading['lines'],code)
        blocks=explain_lines(notes,code,notebook)
        if not notebook:
            blocks='<dl>'+blocks+'</dl>'
        return ('<details class="try-lines"><summary>Read this cell line by line</summary>'
                +blocks+'</details>')

    def notebook(self,env):
        d=self.data
        for option in self.options:
            first=d['param']+' = '+option['value']
            code=first+'\n'+d['body']
            # Each case uses its own names. No example edits any input table.
            trial=dict(env)
            out=io.StringIO()
            with contextlib.redirect_stdout(out):
                exec(compile(code,f'lesson-{self.n}-try-{option["label"]}','exec'),trial)
            output=out.getvalue().rstrip()
            assert output==option['expected'],(self.n,option['label'],output,option['expected'])
            self.cases.append((first,code,output,option['explain']))
        start=self.cases[d['initial']][1]
        changes=''.join(f'<li><code>{esc(v[0])}</code></li>' for v in self.cases)
        checks=''.join(f'<p><b>{esc(v[0])}</b></p>{nbcode(v[2],True)}<p>{inline(v[3])}</p>' for v in self.cases)
        return ('\n<details><summary>Change one line · '+esc(d['title'])+'</summary>'
                f'<p>{inline(d["question"])}</p><p>After step {self.step}, run this code in a new cell. '
                'Replace only its first line to try the other settings.</p>'
                f'{nbcode(start)}<ul>{changes}</ul><p>{inline(d["how"])}</p>'
                +self.explain(start,True)+
                f'<p>{inline(d["read"])}</p><details><summary>Compare all three results</summary>'
                +comparison(self.options,self.cases,self.reading,True)+checks+'</details></details>\n')

    def html(self):
        d=self.data
        assert len(self.cases)==3
        choices=[]
        results=[]
        for i,(choice,(first,code,output,explain)) in enumerate(zip(self.options,self.cases)):
            uid=f'setting-{self.n}-{i}'
            checked=' checked' if i==d['initial'] else ''
            choices.append(f'<input id="{uid}" type="radio" name="case-{self.n}" value="{i}"{checked}>'
                           f'<label for="{uid}">{esc(choice["label"])}</label>')
            listing=painted_lines(code,False)
            marked='<span class="py-change">'+listing[0]+'</span>\n'+'\n'.join(listing[1:])
            results.append(f'<div class="py-case"><pre><code>{marked}</code></pre>'
                           f'<div class="py-out"><b>Output</b>{printed(output)}'
                           f'<p>{inline(explain)}</p></div>'+self.explain(code,False)+'</div>')
        return f"""<details id="python-try" class="py-try">
        <summary>Change one line · {esc(d['title'])}</summary>
        <p>{inline(d['question'])}</p>
        <p>Choose a value to see the first line and the result from a saved run. To reproduce it, run through
        <a href="#python-{self.step}">step {self.step}</a> and use a new cell.</p>
        <fieldset><legend>{esc(d['legend'])}</legend>{''.join(choices)}
        <div class="py-trials" aria-live="polite" aria-atomic="true">{''.join(results)}</div>
        <details class="try-compare"><summary>Compare all three results</summary>
        {comparison(self.options,self.cases,self.reading,False)}</details></fieldset>
        <p>{inline(d['how'])}</p><p>{inline(d['read'])}</p></details>"""


class FigureCheck:
    """Derive an actual chart value in the state reached by the relevant cell."""
    def __init__(self,n):
        path=ROOT/'content'/'python'/'trace-figures.json'
        self.d=json.loads(path.read_text(encoding='utf8'))[n-1]
        assert self.d['n']==n
        self.step=self.d['step']
        self.markup=trace_data(n)
        self.key=re.search(r'data-art="([^"]+)"',self.markup).group(1)
        self.notes=articles(self.d['lines'],self.d['code'])
        self.output=None

    def run(self,env):
        # Each check uses new names in a separate mapping. The learner can run
        # it in a fresh cell without overwriting any input to the next stage.
        captured=io.StringIO()
        with contextlib.redirect_stdout(captured):
            exec(compile(self.d['code'],'<figure-check>','exec'),dict(env))
        self.output=captured.getvalue().rstrip()
        assert self.output==self.d['expected'], (self.key,self.output)

    def exercise(self,notebook=False):
        assert self.output
        d=self.d
        title = f'Step {self.step} · Check the numbers in Python' if notebook else 'Check the numbers in Python'
        if notebook:
            where='Run the cell above first.'
            source=nbcode(d['code'])
            output=nbcode(self.output,True)
            explain=explain_lines(self.notes,d['code'],True)
        else:
            where=f'Run the worked notebook through <a href="#python-{self.step}">step {self.step}</a>.'
            source='<div class="py-whole">'+paint(d['code'])+'</div>'
            output=printed(self.output)
            explain='<dl>'+explain_lines(self.notes,d['code'])+'</dl>'
        return (f'<details class="py-trace"><summary>{title}</summary>'
                f'<p><strong>{inline(d["question"])}</strong></p>'
                f'<p>{where} Predict the result, then try the following in a new cell.</p>'
                f'{source}<details><summary>Read the lines and compare results</summary>'
                f'{explain}<p><b>Output</b></p>{output}<p>{inline(d["read"])}</p></details></details>')

    def html(self):
        before=read_figure(self.key)
        assert self.markup.count(before)==1
        return self.markup.replace(before,read_figure(self.key,self.exercise()))

    def attach(self,cell):
        svg=re.search(r'<svg .*?</svg>',self.markup,re.S).group()
        image=notebook_image(cell,self.key,svg)
        art=READINGS[self.key]
        # Separate Markdown blocks by blank lines so attachments render in
        # nbconvert and in the interactive notebook.
        block=(f'\n\n**{art["name"]}**\n\n{image}\n\n'
               f'{read_figure(self.key)}\n\n{self.exercise(True)}\n')
        cell['source'].extend(block.splitlines(keepends=True))


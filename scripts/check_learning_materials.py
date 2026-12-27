"""Check the reading aids against the code the students receive.

The static check does not run notebooks. With --execute, replay every worked
cell in order, take a new inspection after each one and compare the result with
both the web page and the notebook. Keep student questions free of solutions.
"""
import ast
from base64 import b64decode
from collections import Counter
from contextlib import redirect_stdout, chdir
import io
import re
import json
from pathlib import Path
from textwrap import dedent
import sys
from xml.etree import ElementTree as ET

from python_walkthrough import inspect_cell, verify_trace, cell_for_trace
from slide_titles import Tree

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'dist'
DATA = ROOT / 'content' / 'python'
MAIN = [53,59,50,51,47,47,46,44,51,39]
LAB = [14,27,25,31,28,27,24,25,26,35]


def source(path):
    return path.read_text(encoding='utf-8')


def spec(name):
    return json.loads(source(DATA / (name+'.json')))


def classes(node, label):
    return [x for x in node.walk() if x.has(label)]


def first(node, label):
    found = node.find(lambda x:x.has(label))
    assert found is not None, label
    return found


def part(node, tag):
    found = node.find(lambda x:x.tag==tag)
    assert found is not None, tag
    return found


def notebook(n, name):
    path = SITE/'assets'/f'lesson{n}-{name}.ipynb'
    data = json.loads(source(path))
    assert data['nbformat']==4
    for cell in data['cells']:
        if cell['cell_type']=='markdown':
            # Inside an HTML disclosure, a blank line can make Markdown
            # consume subsequent Python comments as headings on export.
            for block in re.findall(r'<pre\b.*?</pre>', ''.join(cell['source']),re.S):
                assert not re.search(r'\n[ \t]*\n',block), (path.name,cell['id'],'blank line in raw markup')
    return {cell['id']:''.join(cell['source']) for cell in data['cells']}


def check_figure(figure, stories):
    key = figure.attrs['data-art']
    chart = part(figure,'svg')
    assert chart.attrs['role']=='img' and len(chart.attrs['aria-label'])>50, key
    assert chart.attrs['viewbox'].startswith('0 0 600 '), key
    for label in (item for item in chart.walk() if item.tag=='text'):
        assert label.text().strip(), key
    caption = part(figure, 'figcaption')
    detail = first(caption,'figure-reading')
    assert 'open' not in detail.attrs and 'open' not in first(detail,'figure-answer').attrs, key
    for field in ('name','look','work','ask','answer'):
        assert stories[key][field] in detail.text(), (key,field)
    if 'table' in stories[key]:
        table = part(detail, 'table')
        assert table.attrs['aria-label']
        assert len(stories[key]['table']) == sum(node.tag=='tr' for node in table.walk())
    return key


def check_readings(page, n, counts):
    course = json.loads(source(ROOT/'content'/'chart-focus.json'))
    expected = course.get(str(n), [])
    charts = classes(page,'course-plot')
    assert len(charts)==len(expected), n
    for i,(figure,story) in enumerate(zip(charts,expected),1):
        key=figure.attrs['data-plot']
        assert key==f'{n}-{i}'
        chart=part(first(figure,'art-canvas'),'svg')
        assert chart.attrs['aria-label']==story['chart'] and chart.attrs['role']=='img'
        detail=first(part(figure,'figcaption'),'figure-reading')
        assert 'open' not in detail.attrs and 'open' not in first(detail,'figure-answer').attrs
        for field in ('name','look','work','ask','answer'):
            assert story[field] in detail.text(), (key,field)
        if 'table' in story:
            rows=part(detail,'table')
            assert rows.attrs['aria-label']==story['name']
            assert len(story['table'])==sum(x.tag=='tr' for x in rows.walk())
        if key in ('3-7','3-8'):
            bars=[x for x in chart.walk() if 'data-count' in x.attrs]
            values=[int(x.attrs['data-count']) for x in bars]
            assert sum(values)==(2000 if i==7 else 30)
            # The independent check in check_figure_values uses the counts of
            # product-days in the CSVs. Also check the bars actually drawn here.
            if i==8:
                assert values==[3,10,5,7,2,2,0,1],values
            for x,v in zip(bars,values):
                assert abs(float(x.attrs['height'])-175*v/max(values))<1e-8
        counts['guided_plots']+=1


def analyze_cells(complete, notes, location):
    """In the rendered page, each code slice is an exact section of the full cell."""
    lines = complete.splitlines()
    ast.parse(dedent(complete))
    covered = set()
    for item in notes:
        start, stop = int(item.attrs['data-start']), int(item.attrs['data-stop'])
        section = set(range(start,stop+1))
        assert 1 <= start <= stop <= len(lines) and not section & covered, location
        assert first(item,'py-fragment').text() == '\n'.join(lines[start-1:stop]), (location,start,stop)
        covered.update(section)
    for index,line in enumerate(lines,1):
        if line.strip() and not line.lstrip().startswith('#'):
            assert index in covered,(location,index,line)
    return len(notes)


def run(snippet, context, name):
    code = compile(snippet, name, 'exec')
    with redirect_stdout(io.StringIO()):
        exec(code,context)


def probe(node, expected, context, where):
    box = first(node,'py-probe')
    shown = first(box,'py-list').text()
    assert shown==expected['probe'], where
    answer = part(part(box,'details'),'pre').text()
    assert answer and answer==expected.get('expected',answer), where
    if context is not None:
        assert inspect_cell(shown,context)==answer, where
    return answer


def default_text(root):
    """Only the initial diagram belongs in the static notebook image."""
    for node in root.elements():
        if node.attrs.get('style')=='display:none':
            continue
        if node.tag=='text':
            yield node.text()
        else:
            yield from default_text(node)


def check_notebook_images(n, lab_cells, lab, appendix, tracing, pictures, counts):
    default = first(appendix,'lesson-art')
    assert not default.has('py-picture')
    images={default.attrs['data-art']:tracing['step']}
    images.update({key:i for i,(key,_) in pictures.items()})
    seen=set()
    for cell in lab_cells:
        for filename,data in cell.get('attachments',{}).items():
            key=filename.removesuffix('.svg')
            assert filename==key+'.svg' and key in images and key not in seen
            assert cell['id']==f'walkthrough-{n}-{images[key]}'
            assert lab[cell['id']].count('](attachment:'+filename+')')==1
            svg=ET.fromstring(b64decode(data['image/svg+xml'],validate=True))
            web=part(appendix.find(lambda el:el.attrs.get('data-art')==key),'svg')
            assert svg.attrib['aria-label']==web.attrs['aria-label']
            assert svg.attrib['viewBox']==web.attrs['viewbox']
            assert svg.attrib['viewBox'].split()[2:]==[svg.attrib['width'],svg.attrib['height']]
            labels=[x.text for x in svg.iter() if x.tag.endswith('}text')]
            assert labels==list(default_text(web)) and len(labels)>=3,key
            assert all(not x.tag.endswith(('}script','}foreignObject')) for x in svg.iter())
            seen.add(key)
    assert set(images)==seen,(n,seen)
    counts['notebook_figures']+=len(seen)
    return default


def check_lesson(n, counts, stories, execute):
    from visual_cases import CASES
    from appendix_examples import OPENERS
    from python_figures import PYTHON_VIEWS
    pictures=PYTHON_VIEWS.get(n,{})
    from check_hand_tables import check_values
    hands={h['step']:h for h in spec('hand-checks') if h['n']==n}
    splits={h['step']:h for h in spec('one-line') if h['n']==n}
    assert splits.keys()==hands.keys()
    assert len(hands)==(2 if n==9 else 1)
    base = f'lesson-{n}'
    page = Tree(source(SITE/(base+'.html'))).root
    check_readings(page,n,counts)
    appendix = Tree(source(SITE/(base+'-appendix.html'))).root
    for node,expected,count in [(page,MAIN[n-1],2+len(CASES.get(n,()))),(appendix,LAB[n-1],1+len(pictures)+(n in OPENERS))]:
        slides = sum(len(json.loads(a.attrs['data-slide-titles'])) for a in node.walk()
                     if 'data-slide-titles' in a.attrs)
        assert slides == expected, (n,slides,expected)
        counts['slides'] += slides
        figures = classes(node,'lesson-art')
        assert len(figures)==count
        for figure in figures:
            key=check_figure(figure,stories)
            assert key not in counts['keys']
            counts['keys'].add(key)
    if n in OPENERS:
        view=first(appendix,'appendix-picture')
        card=stories[view.attrs['data-art']]
        assert first(view,'case-context').text()==card['setup']
        program=first(view,'small-python')
        snippet=first(first(program,'py-whole'),'py-list').text()
        assert snippet==card['snippet']
        counts['opening_lines']+=analyze_cells(snippet,classes(program,'py-explain'),f'opener-{n}')
        shown=part(first(program,'small-output'),'pre').text()
        assert shown==card['result']
        if execute:
            with redirect_stdout(io.StringIO()) as stream:
                exec(compile(snippet,'illustration','exec'),{})
            assert stream.getvalue().rstrip()==shown
        counts['opening_examples']+=1
    assert len(classes(page,'recall')) == 4 and len(classes(page,'recall-near'))==2
    assert all(x.find(lambda c:c.tag=='details') for x in classes(page,'recall'))
    assert len([x for x in page.walk() if x.attrs.get('href')==base+'-appendix.html#python']) >= 2
    counts['refreshers'] += 4
    guide=spec(f'lesson-{n:02}')['steps']
    practice=spec(f'practice-{n:02}')['steps']
    experiment=spec('experiments')[n-1]
    tracing=spec('trace-figures')[n-1]
    shared=spec('setup-guides')[n-1]
    extension=spec('extensions')[n-1]
    lab=notebook(n,'lab')
    lab_cells=json.loads(source(SITE/'assets'/f'lesson{n}-lab.ipynb'))['cells']
    web=check_notebook_images(n,lab_cells,lab,appendix,tracing,pictures,counts)
    student=notebook(n,'practice')
    solution=notebook(n,'practice-solutions')
    assert 'Need help reading the starter?' in student[f'p-reconstruct-{n}']
    assert not any('Read the Python line by line' in cell for cell in student.values())
    steps=classes(appendix,'py-step')
    fragments=[x for x in appendix.walk() if 'data-lab-step' in x.attrs]
    assert len(guide) == len(steps) == sum('data-complete-cell' in x.attrs for x in fragments)
    where=first(appendix,'py-shared')
    note=first(Tree(lab[f'walkthrough-{n}-{len(steps)}']).root,'py-shared')
    pieces=classes(where,'py-shared-part')
    assert len(pieces)==len(shared['parts'])
    setup=lab[f'setup-{n}'].splitlines()
    small=[t.text() for t in note.walk() if t.tag=='pre']
    for group,explanation in zip(pieces,shared['parts']):
        start=int(group.attrs['data-setup-line'])-1
        last=explanation['lines'][-1][0]
        original=setup[start:start+last]
        assert original[0].strip()==explanation['first'] and original[-1].strip()==explanation['last']
        fields=classes(group,'py-explain')
        assert all(first(item,'py-fragment').text() in small for item in fields)
        counts['setup_blocks']+=analyze_cells('\n'.join(original),fields,base)
        counts['setup_extracts']+=1
    assert shared['probe'] in small and shared['expected'] in small
    context = {} if execute else None
    if execute:
        run(lab[f'setup-{n}'],context,'setup')
        assert len(context['world']()['panel'])==4800
    for i, (step,entry) in enumerate(zip(steps,guide),1):
        name = f'stage-{n}-{i}'
        assert step.attrs['id']==f'python-{i}'
        complete = first(first(step,'py-whole'),'py-list').text()
        assert complete==lab[name].rstrip('\n'), (name,'web vs notebook')
        pieces = [frag for frag in fragments if int(frag.attrs['data-lab-step'])==i]
        # The single final JSON print is for the reference file only. The
        # classroom listing stops at the last stage of the calculation.
        report=f'print(json.dumps(lesson_result({n}), indent=2, allow_nan=False))'
        if i==len(steps):
            assert complete.endswith(report)
        displayed = complete.removesuffix(report).rstrip('\n')
        assert displayed == ''.join(x.text() for x in pieces).rstrip('\n'), (name,'slide')
        assert all(x.attrs['data-lab-note'] for x in pieces)
        assert 'data-complete-cell' in pieces[-1].attrs and all('data-complete-cell' not in p.attrs for p in pieces[:-1])
        counts['worked_blocks'] += analyze_cells(complete,classes(step,'py-explain'),name)
        if execute:
            run(complete,context,name)
        answer = probe(step,entry,context,name)
        if i==shared['step']:
            probe(where,shared,context,name+' shared function')
            counts['setup_checks']+=1
        reading = Tree(lab[f'walkthrough-{n}-{i}']).root
        for place in (step, reading):
            assert len(classes(place,'py-hand'))==int(i in hands)
            if i in hands:
                block=first(place,'py-hand')
                assert block.attrs.get('id')==f'python-hand-{i}' and 'open' not in block.attrs
                assert part(block,'summary').text()==hands[i]['title']
                assert first(block,'hand-answer').text().endswith(hands[i]['answer'].replace('`',''))
                tables=[node for node in block.walk() if node.tag=='table']
                assert len(tables)==len(hands[i]['tables'])
                for table,item in zip(tables,hands[i]['tables']):
                    rows=[[x.text() for x in r.elements()] for r in table.walk() if r.tag=='tr']
                    assert item['rows']==rows and item['caption']==part(table,'caption').text()
                seq=splits[i]
                split=first(place,'py-split')
                assert split.attrs['id']==f'python-split-{i}' and 'open' not in split.attrs
                assert complete.splitlines()[hands[i]['line']-1]==seq['original']
                assert f'from setup through step {i}.' in split.text()
                if place is step:
                    source_line=first(split,'py-source-line')
                    lo,hi=int(source_line.attrs['data-from']),int(source_line.attrs['data-to'])
                    assert 1<=lo<=hi==hands[i]['line']
                    assert part(source_line,'code').text()=='\n'.join(complete.splitlines()[lo-1:hi])
                blocks=classes(split,'py-piece')
                assert len(blocks)==len(seq['parts'])
                for show,part_spec in zip(blocks,seq['parts']):
                    assert [q.text() for q in show.walk() if q.tag=='pre']==[part_spec['code'],part_spec['output']]
                    assert part_spec['read'].replace(chr(96),'') in show.text()
                assert part(first(split,'py-whole'),'pre').text()==cell_for_trace(seq)
        if i in hands:
            if execute:
                check_values(hands[i],context)
                verify_trace(splits[i],context)
            counts['split_cells']+=1
            counts['split_steps']+=len(splits[i]['parts'])
            counts['hand_traces']+=1
            counts['hand_tables']+=len(hands[i]['tables'])
        pres = [p.text() for p in reading.walk() if p.tag=='pre']
        assert entry['probe'] in pres and answer in pres,(name,'notebook check')
        if i in pictures:
            key = pictures[i][0]
            data = stories[key]
            diagram = first(step,'py-picture')
            assert diagram.attrs['data-art']==key and diagram.attrs['id']==f'python-visual-{i}'
            needle=diagram.attrs['data-code-line']
            assert needle==complete.splitlines()[data['line']-1].strip()
            assert sum(needle==line.strip() for p in pieces for line in p.text().splitlines())==1
            # Number from the start of the complete cell, even if it spans
            # several slides. Every marked statement must be on this slide.
            assert int(diagram.attrs['data-anchor-line'])==data['line']
            block=next(p.text().rstrip().splitlines() for p in pieces
                       if needle in [line.strip() for line in p.text().splitlines()])
            first_line=data['line']-next(k for k,s in enumerate(block) if s.strip()==needle)
            assert block==complete.splitlines()[first_line-1:first_line-1+len(block)],key
            linked=[int(b.attrs['data-source-line']) for b in diagram.walk() if 'data-choice' in b.attrs]
            assert len(linked)>=2 and all(first_line<=line<first_line+len(block) for line in linked)
            assert linked=={'join-profile':[6,5,7],'match-index':[5,6,7]}.get(key,[data['line']]*len(linked))
            assert first(diagram,'case-prompt').text()==data['question']
            assert data['question'] in lab[f'walkthrough-{n}-{i}']
            assert data['answer'] in reading.text()
            assert appendix.find(lambda x:x.attrs.get('href')==f'#python-visual-{i}').text()==data['link']
            check = first(diagram,'py-picture-check')
            listings=[p.text() for p in check.walk() if p.tag=='pre']
            assert listings==[data['snippet'], data['result']] and all(code in pres for code in listings)
            assert data['read'].replace(chr(96),'') in check.text()
            if execute:
                assert inspect_cell(data['snippet'],context)==data['result'],key
            counts['illustrated_steps']+=1
        counts['worked_steps'] += 1
        if i==tracing['step']:
            figure_check=first(web,'py-trace')
            snippet=first(first(figure_check,'py-whole'),'py-list').text()
            assert snippet==tracing['code'] and snippet in pres
            output=[x.text() for x in figure_check.walk() if x.tag=='pre'][-1]
            assert output==tracing['expected'] and output in pres
            assert tracing['read'] in figure_check.text() and tracing['read'] in reading.text()
            counts['figure_blocks'] += analyze_cells(snippet,classes(figure_check,'py-explain'),name)
            if execute:
                captured=io.StringIO()
                with redirect_stdout(captured):
                    exec(compile(snippet,'figure-check','exec'),dict(context))
                assert captured.getvalue().rstrip()==output
            counts['figure_checks']+=1
        if i==experiment['step']:
            box=first(appendix,'py-try')
            cases=classes(box,'py-case')
            buttons=[q for q in box.walk() if q.tag=='input' and q.attrs.get('type')=='radio']
            assert len(buttons)==len(cases)==3 and sum('checked' in z.attrs for z in buttons)==1
            assert 'checked' in buttons[experiment['initial']].attrs
            from experiment_chart import metric
            comparison=first(box,'cmp-data')
            table_rows=part(comparison,'tbody').elements()
            reading=spec('experiment-reading')[n-1]
            assert len(table_rows)==3 and reading['title']==part(comparison,'caption').text()
            for ci,(choice, case) in enumerate(zip(experiment['options'],cases)):
                snippet = part(case,'pre').text()
                lines=analyze_cells(snippet,classes(case,'py-explain'),f'experiment-{n}-{ci}')
                assert lines==len(reading['lines'])
                if ci==experiment['initial']:
                    counts['experiment_blocks']+=lines
                row=table_rows[ci]
                label,estimate,extra=row.elements()
                v,value,other,span=metric(n,choice,choice['expected'])
                assert label.text()==choice['label'] and estimate.text()==value and extra.text()==other
                lo,hi=reading['scale']
                dot=first(row,'cmp-end').attrs['style']
                assert dot==f'left:{100*(v-lo)/(hi-lo):.6f}%'
                bar=first(row,'cmp-mark').attrs['style']
                a,b=span or sorted((0,v))
                x,y=100*(a-lo)/(hi-lo),100*(b-lo)/(hi-lo)
                assert bar==f'left:{x:.6f}%;width:{y-x:.6f}%'
                assert reading['answer'] in comparison.text()
                assert snippet == experiment['param']+' = '+choice['value']+'\n'+experiment['body']
                assert choice['expected']==part(first(case,'py-out'),'pre').text()
                assert choice['expected'] in pres
                if execute:
                    output=io.StringIO()
                    with redirect_stdout(output):
                        exec(compile(snippet,'single-change','exec'),dict(context))
                    assert output.getvalue().rstrip()==choice['expected']
                counts['settings'] += 1
    ext=first(appendix,'py-extension')
    active=None
    for block in ext.walk():
        if block.has('py-whole'):
            if active is not None:
                counts['extension_blocks']+=analyze_cells(active,annotations,f'extension-{n}')
            active=first(block,'py-list').text()
            annotations=[]
            if execute:
                run(active,context,f'extension-{n}')
        elif block.has('py-explain'):
            annotations.append(block)
    assert active is not None
    counts['extension_blocks']+=analyze_cells(active,annotations,f'extension-{n}')
    extension_answer = probe(ext,extension,context,f'extension-{n}')
    assert extension_answer in Tree(lab[f'extension-{n}']).root.text()
    counts['extensions']+=1

    if execute:
        context={}
        run(solution[f's-setup-{n}'],context,'practice setup')
    for i,entry in enumerate(practice,1):
        key=f's-work-{n}-{i}'
        block=solution[key]
        explanation=Tree(solution[f's-guide-{n}-{i}']).root
        checks = [q.text() for q in explanation.walk() if q.tag=='pre']
        assert checks[-2]==entry['probe'] and checks[-1]==entry.get('expected',checks[-1])
        if execute:
            run(block,context,key)
            assert inspect_cell(entry['probe'],context)==checks[-1],key
        assert len(checks)==len(entry['lines'])+2
        counts['solution_steps']+=1
        counts['solution_blocks']+=len(entry['lines'])


def reading_examples(counts,execute):
    from reading_examples import basic_env
    samples=spec('reading-examples')
    assert len(samples)==9
    for filename,items in (('lesson-1.html',samples[:7]),('resources.html',samples[7:])):
        doc=Tree(source(SITE/filename)).root
        # The new self-contained diagram cells have a separate coverage check.
        diagram_cells = {id(pre) for cell in classes(doc,'practice-cell')
                         for pre in classes(cell, 'py-whole')}
        assert len(diagram_cells)==(1 if filename=='lesson-1.html' else 0), filename
        codes=[code for code in classes(doc,'py-whole') if id(code) not in diagram_cells]
        details=classes(doc,'py-context')
        assert len(codes)==len(details)==len(items),filename
        context=None
        for i,(block,annotation,sample) in enumerate(zip(codes,details,items)):
            source_code=part(block,'code').text()
            name=annotation.attrs['id']
            if execute:
                if i==0 or filename=='resources.html':
                    context={}
                elif i in (3,4,5):
                    context=basic_env()
                with chdir(SITE/'assets'):
                    run(source_code,context,name)
            counts['reading_blocks']+=analyze_cells(source_code,classes(annotation,'py-explain'),name)
            probe(annotation,sample,context,name)
            counts['reading_examples']+=1


def warmup_checks(primer, counts, execute):
    """Both activities start in a clean namespace and use only their own cells."""
    from python_warmup import NAME, produce, scene, verify_inputs
    records=verify_inputs()
    items=spec('warmup')
    nb=json.loads(source(SITE/'assets'/NAME))
    all_ids=[c['id'] for c in nb['cells']]
    assert len(all_ids)==len(set(all_ids))
    cells=[c for c in nb['cells'] if c['cell_type']=='code']
    snippets=[''.join(c['source']) for c in cells]
    tasks=classes(primer,'warm-task')
    assert len(items)==len(tasks)==2 and len(snippets)==12
    for k,(item,task) in enumerate(zip(items,tasks)):
        steps=classes(task,'py-piece')
        assert len(steps)==len(item['steps'])==6
        assert task.attrs['id']==item['id']
        assert len(classes(task,'warm-view'))==7
        ctx={}
        for i,(block,instruction) in enumerate(zip(steps,item['steps']),1):
            code=first(block,'py-list').text()
            assert code==snippets[k*6+i-1]==instruction['code']
            counts['warmup_blocks']+=analyze_cells(code,classes(block,'py-explain'),instruction['title'])
            answer=first(block,'warm-answer')
            output=part(answer,'pre').text()
            assert output==instruction['expected']
            assert 'open' not in answer.attrs
            if execute:
                assert produce(instruction,ctx)==output
                chart=scene(k,i,ctx,records)
                assert part(Tree(chart).root,'table').text()==part(answer,'table').text()
                assert chart in ''.join(nb['cells'][all_ids.index(f'warm-{k+1}-read-{i}')]['source'])
            counts['warmup_steps']+=1
    assert counts['warmup_blocks']==43 and counts['warmup_steps']==12


def check_symbols(primer,counts,execute):
    from python_warmup import produce, trace_symbol
    entries=spec('symbols')
    boxes=classes(primer,'syntax-example')
    assert len(entries)==len(boxes)==10
    for n,(box,item) in enumerate(zip(boxes,entries),1):
        assert box.attrs['id']==f'symbol-{n}' and 'open' not in box.attrs
        code=first(box,'py-list').text()
        assert code==item['code']
        counts['symbol_blocks']+=analyze_cells(code,classes(box,'py-explain'),f'symbol-{n}')
        before,after=item['change']
        assert code.count(before)==1 and '\n' not in after
        revised=code.replace(before,after)
        original=first(box,'syntax-result')
        fresh=first(box,'syntax-tweak')
        assert part(original,'pre').text()==item['expected']
        assert item['after'] in fresh.text()
        assert part(fresh,'code').text()==next(v for v in revised.splitlines() if after in v)
        counts['symbol_tables']+=len(classes(box,'warm-view'))
        if execute:
            namespace={}
            produce(dict(item,title=f'original {n}'),namespace)
            assert part(Tree(trace_symbol(n,namespace)).root,'table').text()==part(box,'table').text()
            produce(dict(code=revised,expected=item['after'],title=f'change {n}'),{})
        counts['symbol_cells']+=1
    assert counts['symbol_blocks']==44 and counts['symbol_tables']==10


def check_reference(primer, counts, execute):
    name='python-by-hand.pdf'
    binary=(SITE/'assets'/name).read_bytes()
    assert (ROOT/'static'/name).read_bytes()==binary
    assert binary.startswith(b'%PDF-') and binary.rstrip().endswith(b'%%EOF')
    assert len(re.findall(rb'/Type\s*/Page\b',binary))==2
    for page in [primer, Tree(source(SITE/'resources.html')).root]:
        links=[a.attrs['href'] for a in page.walk() if a.tag=='a' and 'download' in a.attrs]
        assert 'assets/'+name in links and 'assets/python-warmup.ipynb' in links
    cells=spec('reference')
    assert len(cells)==8
    for i,cell in enumerate(cells):
        code=cell['x']
        ast.parse(code)
        if i in (0,3):
            ns={}
        if execute:
            buf=io.StringIO()
            with redirect_stdout(buf):
                exec(compile(code,f'<handout {i+1}>','exec'),ns)
            assert buf.getvalue().rstrip()==cell['answer'], ('handout',i+1)
            if i==2:
                assert ns['rates'].index.tolist()==['S001','S002']
                assert ns['totals'].values.tolist()==[[27,280],[21,280]]
                changed=cells[0]['x'].replace('18, 9, 12','18, 10, 12')
                run(changed,ns,'<week two>')
                run(cells[1]['x'],ns,'<week two>')
                run(code,ns,'<week two>')
                assert (ns['rates']>10).tolist()==[False,False]
                assert (ns['rates']>=10).tolist()==[True,False]
        counts['reference_cells']+=1


def check_calendar(counts,execute):
    from study_calendar import active_counts
    page=Tree(source(SITE/'study-guide.html')).root
    chart=first(page,'case-chart')
    rows=part(chart,'tbody').elements()
    expected=active_counts()
    assert len(rows)==3 and [int(y.text()) for y in part(chart,'tfoot').walk() if y.tag=='td']==[0,0,51,76]
    for r,record in zip(rows,expected):
        values=[x for x in r.walk() if x.tag=='td']
        assert [int(x.text()) for x in values]==record
        assert [part(x,'i').attrs['style'] for x in values]==[f'width:{2*k}%' for k in record]
    box=first(page,'week-cell')
    src=first(box,'py-list').text()
    assert src==spec('timeline')['code']
    counts['calendar_blocks']=analyze_cells(src,classes(box,'py-explain'),'timeline')
    assert spec('timeline')['expected'] in box.text()
    if execute:
        from retail_case import world
        buf=io.StringIO()
        with redirect_stdout(buf):
            exec(compile(src,'<calendar>','exec'),dict(world=world))
        assert buf.getvalue().rstrip()==spec('timeline')['expected']


def check_budget(counts,execute):
    page=Tree(source(SITE/'synthesis.html')).root
    chart=first(page,'bill-check')
    assert chart.attrs['id']=='budget-intervals'
    inputs=[i.attrs for i in chart.walk() if i.tag=='input']
    assert [int(i['value']) for i in inputs]==[20,24,35]
    assert ['checked' in i for i in inputs]==[True,False,False]
    original=[]
    for n in (7,9,10):
        r=json.loads(source(SITE/'assets'/f'lesson{n}-results.json'))
        e=r['effect'] if n!=9 else r
        original.append([e.get('value',e.get('estimate')),e['low'],e['high']])
    cell=first(chart,'budget-cell')
    code=first(cell,'py-list').text()
    assert code==spec('budget')['code'] and spec('budget')['expected'] in cell.text()
    counts['budget_blocks']=analyze_cells(code,classes(cell,'py-explain'),'synthesis')
    for bill in (20,24,35):
        plot=first(chart,f'money-{bill}')
        intervals=[x for x in plot.walk() if x.tag=='li']
        assert len(intervals)==3
        counts['budget_options']+=1
        for li,rate in zip(intervals,original,strict=True):
            m,a,b=[140*(p/100)*6-bill for p in rate]
            axis=first(li,'money-track')
            assert part(axis,'i').attrs['style']==f'left:{(20+a)/50*100:.6f}%;width:{(b-a)/50*100:.6f}%'
            assert part(axis,'b').attrs['style']==f'left:{(20+m)/50*100:.6f}%'
            assert f'{m:.2f} CU'.replace('-','−') in first(li,'money-target').text()
            assert f'{a:.2f} to {b:.2f} CU'.replace('-','−') in first(li,'money-read').text()
        if execute:
            env={}
            redirected=io.StringIO()
            with redirect_stdout(redirected):
                exec(compile(code.replace('weekly_cost = 24',f'weekly_cost = {bill}'),'<net savings>','exec'),env)
            assert env['weekly_cost']==bill
            if bill==24:
                assert redirected.getvalue().rstrip()==spec('budget')['expected']
            for values,bounds in zip(env['net'],original,strict=True):
                assert [round(float(x),2) for x in values]==[round(p*8.4-bill,2) for p in bounds]


def check(execute=False):
    from check_figure_values import check as verify_numbers
    verify_numbers()
    for asset in ('style.css','app.js','student.css','presentation.css','presentation.js'):
        assert source(ROOT/'static'/asset)==source(SITE/'assets'/asset),asset
    stories = json.loads(source(ROOT/'content'/'figure-readings.json'))
    counts=Counter()
    counts['keys']=set()
    for n in range(1,11):
        check_lesson(n,counts,stories,execute)
    keys=counts.pop('keys')
    from visual_cases import CASES
    from python_figures import PYTHON_VIEWS
    extras=sum(map(len,PYTHON_VIEWS.values()))
    assert counts['opening_examples']==4 and counts['opening_lines']==20
    assert set(stories)==keys and len(keys)==30+sum(map(len,CASES.values()))+extras+counts['opening_examples']
    counts['diagrams']=len(keys)
    reading_examples(counts,execute)
    primer=Tree(source(SITE/'python-bridge.html')).root
    warmup_checks(primer,counts,execute)
    check_symbols(primer,counts,execute)
    check_reference(primer,counts,execute)
    check_calendar(counts,execute)
    check_budget(counts,execute)
    intro=spec('first_steps')
    readings=classes(primer,'py-primer')
    assert len(readings)==len(intro)==12
    context=None
    if execute:
        from retail_case import world
        def read_csv(filename,**kwargs):
            assert filename=='stores.csv'
            return (SITE/'assets'/filename).open(**kwargs)
        context={'world':world,'np':__import__('numpy'),'pd':__import__('pandas'),'open':read_csv}
    for number,(block,specification) in enumerate(zip(readings,intro),1):
        assert block.attrs['id']==f'example-{number}'
        if execute:
            run(first(block,'py-list').text(),context,f'example-{number}')
        probe(block,specification,context,f'example-{number}')
        counts['primer_blocks']+=len(classes(block,'py-explain'))
    counts['primer_examples']=len(readings)
    assert counts['slides']==749 and counts['settings']==30
    assert counts['guided_plots']==55
    assert counts['experiment_blocks']==53
    assert counts['hand_traces']==11 and counts['hand_tables']==16
    assert counts['setup_checks']==10 and counts['setup_extracts']==18 and counts['setup_blocks']==78
    assert counts['split_cells']==11 and counts['split_steps']==45
    assert counts['notebook_figures']==10+extras
    assert counts['figure_checks']==10 and counts['illustrated_steps']==extras
    print(json.dumps(dict(counts,executed=execute),sort_keys=True))


if __name__=='__main__':
    check('--execute' in sys.argv)


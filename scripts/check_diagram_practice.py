"""The optional paper exercises use the very same vector figures as the course.

The small cells on the answer sheets are independent and require only the
Python standard library. Check them and their cross-references even on
machines without a PDF renderer.
"""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import base64
import hashlib
import json
import re
import xml.etree.ElementTree as ET

from slide_titles import Tree

ROOT = Path(__file__).resolve().parents[1]


def print_version(sheets):
    """Catch outdated paper figures, captions, page references and answers."""
    def drawing(node):
        return [node.tag, node.attrs, node.text() if node.tag=='text' else '',
                [drawing(child) for child in node.elements()]]
    snapshot = [{**{k:v for k,v in sheet.items() if k not in ('svg','lines')},
                 'svg':drawing(sheet['svg'])} for sheet in sheets]
    data = json.dumps(snapshot, sort_keys=True).encode('utf-8')
    return hashlib.sha256(data).hexdigest()


def check_in_reading(n, figure, item, labels):
    """Each fold in the reading must reproduce the standalone notebook cell."""
    def single(root, cls):
        (node,) = [x for x in root.walk() if x.has(cls)]
        return node

    cell = single(figure, 'practice-cell')
    assert cell.attrs['id'] == f'practice-python-{n}'
    headings = [x.text() for x in cell.walk() if x.tag=='summary']
    assert headings == [f'Try {len(item["lines"])} lines of Python',
                        'Read the Python line by line', 'Check the output', 'Compare both runs']
    assert all('open' not in e.attrs for e in cell.walk() if e.tag=='details')
    assert single(cell, 'py-list').text() == item['code']
    notes = [x for x in cell.walk() if x.has('py-explain')]
    assert len(notes)==len(item['lines'])==len(labels['labels'])
    for k, (note, title, source, story) in enumerate(zip(
            notes, labels['labels'], item['code'].splitlines(), item['lines'], strict=True), 1):
        assert title in note.text() and story in note.text()
        assert single(note,'py-fragment').text() == source
        assert note.attrs['data-start'] == note.attrs['data-stop'] == str(k)
    output = single(cell, 'small-output')
    first, modified = [x for x in output.walk() if x.tag=='pre']
    assert first.text()==item['output'] and item['explain'] in output.text()
    change = item['change']
    before = item['code'].splitlines()
    after = item['code'].replace(change['before'], change['after']).splitlines()
    assert [b for a,b in zip(before,after,strict=True) if a!=b]==[modified.text()]
    assert change['prompt'] in output.text() and change['reply'] in single(cell,'cell-change').text()
    table = single(cell, 'practice-results')
    values = [[x.text() for x in row.elements()] for row in table.walk() if row.tag=='tr']
    assert values[0]==['Result','First run','After edit']
    def tokens(raw):
        return re.findall(r'True|False|[-+]?\d+(?:\.\d+)?', raw)
    checked = []
    for name, old, new in zip(labels['rows'],tokens(item['output']),tokens(change['output']),strict=True):
        if name:
            checked.append([name,old,new])
        else:
            assert old==new
    assert values[1:]==checked
    link, = [e for e in cell.walk() if e.tag=='a']
    assert link.attrs['href']=='assets/diagram-practice.ipynb' and 'download' in link.attrs


def cases(reader=None):
    activities = json.loads((ROOT/'content/diagram-practice.json').read_text(encoding='utf-8'))
    readings = json.loads((ROOT/'content/figure-readings.json').read_text(encoding='utf-8'))
    assert len(activities) == len({x['key'] for x in activities}) == 10
    for n, item in enumerate(activities, 1):
        assert len(item['questions']) == len(item['answers']) == 3
        assert all(x.strip() for group in ('questions', 'answers') for x in item[group])
        assert all(len(line) <= 60 for line in item['code'].splitlines())
        change = item['change']
        assert item['code'].count(change['before']) == 1 and change['after'] != change['before']
        trial = item['code'].replace(change['before'], change['after'])
        for program, expected in [(item['code'], item['output']), (trial, change['output'])]:
            output = StringIO()
            with redirect_stdout(output):
                exec(compile(program, f'practice sheet {n}', 'exec'), {})
            assert output.getvalue().rstrip() == expected, (n, output.getvalue())
        if reader:
            root = reader(n)
        else:
            text = (ROOT / 'dist' / f'lesson-{n}.html').read_text(encoding='utf-8')
            root = Tree(text).root
        figure, = [x for x in root.walk() if x.attrs.get('id') == 'visual-' + item['key']]
        svg, = [x for x in figure.walk() if x.tag == 'svg']
        section, = [b for b in root.walk() if b.has('teaching-block') and figure in b.walk()]
        heading = section.attrs['data-presentation-title']
        outline = root.find(lambda x: x.has('skim-outline'))
        titles = [a.text() for a in outline.walk() if a.tag == 'a']
        assert titles.count(heading) == 1, (n, heading)
        number = titles.index(heading) + 1
        lab, description = readings[item['key']]['python']
        link = figure.find(lambda e: e.has('figure-to-code')).find(lambda e: e.tag == 'a')
        assert link.attrs['href'] == f'lesson-{n}-appendix.html#python-{lab}'
        check_in_reading(n, figure, item, readings[item['key']]['practice'])
        yield dict(item, number=n, svg=svg, slide=number, stage=lab, related=description)


def check_book(sheets):
    """Keep unexecuted exercises, default images and hints paired with the PDF."""
    notebook = json.loads((ROOT/'dist/assets/diagram-practice.ipynb').read_text(encoding='utf8'))
    cells = notebook['cells']
    assert (notebook['nbformat'], notebook['nbformat_minor']) == (4, 5)
    assert len(cells) == len(set(cell['id'] for cell in cells)) == 31
    assert cells[0]['id']=='start-here' and cells[0]['cell_type']=='markdown'
    for n, item in enumerate(sheets, 1):
        page, program, check = cells[3*n-2:3*n+1]
        assert (page['cell_type'], program['cell_type'], check['cell_type']) == ('markdown', 'code', 'markdown')
        assert program['execution_count'] is None and not program['outputs']
        assert ''.join(program['source'])==item['code']
        before, after = (Tree(''.join(c['source'])).root for c in (page, check))
        assert all(x in before.text() for x in [item['headline'],item['read'],item['setup'],
                                                *item['questions'],*item['answers'],*item['lines']])
        assert all(x in after.text() for x in [item['explain'],item['output'],item['change']['prompt'],
                                               item['change']['reply'],item['change']['output'],item['reply']])
        for root, count in [(before,2), (after,3)]:
            folds = [node for node in root.walk() if node.tag=='details']
            assert len(folds)==count and all('open' not in node.attrs for node in folds)
            assert all(any(x.tag=='summary' for x in node.elements()) for node in folds)
        source = [p.text() for p in before.walk() if p.tag=='pre']
        assert source==item['code'].splitlines() and len(source)==len(item['lines'])
        key = item['key']+'.svg'
        assert list(page['attachments'])==[key] and '(attachment:'+key+')' in ''.join(page['source'])
        image = ET.fromstring(base64.b64decode(page['attachments'][key]['image/svg+xml'],validate=True))
        svg = item['svg']
        assert image.get('aria-label') == svg.attrs['aria-label'] and image.get('viewBox') == svg.attrs['viewbox']
        assert image.get('width')=='600'
        assert not any(x.tag.endswith(('script','foreignObject','image','use')) for x in image.iter())
        words = [t.text for t in image.iter('{http://www.w3.org/2000/svg}text')]
        hidden = {id(x) for g in svg.walk() if g.attrs.get('style')=='display:none' for x in g.walk()}
        expected = [x.text() for x in svg.walk() if x.tag=='text' and id(x) not in hidden]
        assert expected==words, (n,expected,words)
        html = (ROOT/'dist'/f'lesson-{n}.html').read_text(encoding='utf8')
        appendix = (ROOT/'dist'/f'lesson-{n}-appendix.html').read_text(encoding='utf8')
        assert 'href="assets/diagram-practice.pdf" download' in html
        assert all(f'href="assets/diagram-practice.{suffix}" download' in appendix for suffix in ('pdf','ipynb'))


def check(reader=None):
    sheets = list(cases(reader))
    pdf = (ROOT/'dist/assets/diagram-practice.pdf').read_bytes()
    assert pdf == (ROOT/'static/diagram-practice.pdf').read_bytes()
    assert pdf.startswith(b'%PDF-') and pdf.rstrip().endswith(b'%%EOF')
    assert len(re.findall(rb'/Type\s*/Page\b',pdf)) == 20
    assert print_version(sheets).encode('ascii') in pdf, 'Regenerate the PDF using extras/build_diagram_practice.py'
    check_book(sheets)
    print(f"Checked {len(sheets)} illustrated practice sheets, "
          f"{sum(len(c['answers']) for c in sheets)} worked answers and "
          f"{len(sheets)} standalone Python cells with one change each, "
          f"{sum(len(c['lines']) for c in sheets)} annotated lines, ten embedded diagrams and "
          "matching code, output and changes in the ten lesson readings.")


if __name__ == '__main__':
    check()

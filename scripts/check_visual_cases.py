"""Check what students see in the new figures, including the plotted marks.

Read the public CSVs and generated HTML, independently of the drawing routines.
When an example or one of its input files changes, check both the display and
the explanation. The final slide-title check is in check_math_titles.py.
"""
from collections import Counter, defaultdict
from csv import DictReader
from functools import lru_cache
import json
from math import isclose, sqrt
from pathlib import Path
from statistics import mean, stdev, variance

import numpy as np

from slide_titles import Tree


ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'dist'


def rows(name):
    with (SITE / 'assets' / (name + '.csv')).open(encoding='utf-8', newline='') as csv:
        return list(DictReader(csv))


@lru_cache(None)
def page(number, lab=False):
    route = '-appendix' if lab else ''
    text = (SITE / f'lesson-{number}{route}.html').read_text(encoding='utf-8')
    return Tree(text).root


def one(items):
    result, = items
    return result


def nodes(root, tag):
    return [item for item in root.walk() if item.tag == tag]


def cls(root, name):
    return one(item for item in root.walk() if item.has(name))


def picture(number, key, kind):
    """The original evidence and the code route must work in a static file."""
    doc = page(number)
    view = one(item for item in doc.walk() if item.attrs.get('id') == 'visual-' + key)
    assert view.has('visual-case') and view.attrs['data-art'] == key
    assert cls(view, 'case-prompt').text().strip().endswith('?')
    assert len(cls(view, 'case-context').text().split())>=25
    assert cls(view, 'case-back').attrs['href']=='#quick-practice'
    if key not in ('return-to-usual','partner-change','same-adopters'):
        # Ten starting points in the existing student and teacher disclosures.
        shortcuts = [one(nodes(p, 'a')) for p in doc.walk() if p.has('picture-link')]
        assert len(shortcuts)==2 and not shortcuts[0].has('project-case')
        assert shortcuts[1].has('project-case')
        for link in shortcuts:
            assert link.attrs['href']=='#visual-'+key
    assert cls(view, 'figure-evidence').attrs['data-label'] == kind
    assert cls(view, 'figure-answer').tag == 'details'
    assert 'open' not in cls(view, 'figure-answer').attrs
    card = one(section for section in doc.walk() if section.has('teaching-visual')
               and view in section.elements())
    assert card.elements()[0] is view and len(card.elements()) == 2
    assert cls(card, 'figure-notes').text().startswith('Discuss.')
    href = one(nodes(cls(view, 'figure-to-code'), 'a')).attrs['href']
    path, step = href.split('#')
    assert path == f'lesson-{number}-appendix.html'
    target = one(x for x in page(number, True).walk() if x.attrs.get('id') == step)
    assert target.has('py-step'), (key, href)
    svg = one(nodes(cls(view, 'art-canvas'), 'svg'))
    assert svg.attrs['role'] == 'img' and len(svg.attrs['aria-label']) >= 60
    return view, svg


def text_at(group, x):
    return [t.text() for t in nodes(group, 'text') if float(t.attrs['x']) == x]


def cells(view):
    table = one(nodes(cls(view, 'figure-evidence'), 'table'))
    return [[cell.text() for cell in row.elements()] for row in nodes(table, 'tr')]


def reshape(panel):
    view, svg = picture(1, 'reshape-keys', 'key points')
    groups = nodes(svg, 'g')
    assert [g.attrs['data-store'] for g in groups] == ['S001', 'S002']
    out = exposure = 0
    for group in groups:
        store = group.attrs['data-store']
        pair = [panel[store, week] for week in (1, 2)]
        reported = [r['stockout_days'] for r in pair]
        assert text_at(group, 56) == [store]*2 and text_at(group, 142) == ['1', '2']
        assert text_at(group, 226) == reported
        assert text_at(group, 378) == [store]
        assert text_at(group, 467) + text_at(group, 550) == reported
        out += sum(int(x) for x in reported)
        exposure += sum(int(r['exposure']) for r in pair)
    assert (out, exposure) == (48, 560) and '48 stockout product-days' in svg.text()
    assert f'{out*100/exposure:.2f}%' in view.text()
    assert out + 11 - int(panel['S001', 2]['stockout_days']) == 50


def denominators(panel, stores):
    view, svg = picture(2, 'two-starts', 'table')
    counts = Counter()
    for store, profile in stores.items():
        reports = [panel[store, week] for week in range(1, 9)]
        rate = 100 * sum(int(x['stockout_days']) for x in reports) / sum(
            int(x['exposure']) for x in reports)
        assert isclose(rate, float(profile['baseline_rate']), abs_tol=1e-7)
        long_wait = int(profile['lead_days']) >= 4
        band = (rate > 10) + (rate > 15)
        counts[long_wait, band] += 1
    bands = [[counts[wait, ix] for ix in range(3)] for wait in (True, False)]
    assert bands == [[1, 50, 28], [19, 51, 1]]
    columns = cells(view)
    assert columns[0] == ['Delivery time', '4–5 days', '2–3 days']
    for index, group in enumerate(bands, start=1):
        assert columns[1][index] == str(sum(group))
        assert [r[index] for r in columns[2:]] == [f'{100*x/sum(group):.2f}%' for x in group]
    leaves = [(int(g.attrs['data-count']), g.attrs['data-rate']) for g in nodes(svg, 'g')]
    assert leaves == [(51, 'other'), (28, 'high'), (1, 'high'), (70, 'other')]
    assert [int(nodes(g, 'text')[-1].text()) for g in nodes(svg, 'g')] == [51, 28, 1, 70]
    long_high, short_high = (band[-1] for band in bands)
    for denom in [sum(bands[0]), long_high+short_high]:
        assert f'{long_high} ÷ {denom} ≈ {100*long_high/denom:.2f}%' in svg.text()
    assert f'{100*long_high/len(stores):.2f}%' in cls(view, 'figure-answer').text()
    assert sum(sum(band[1:]) for band in bands) == 130  # separate Python cutoff


def paired(panel):
    view, svg = picture(3, 'paired-gaps', 'table')
    audit = rows('shelf-audit')
    assert len(audit) == len({row['store_id'] for row in audit}) == 30
    system = [panel[row['store_id'], 16] for row in audit]
    assert {s['exposure'] for s in audit + system} == {'140'}
    expected = [(a['store_id'], int(s['stockout_days']), int(a['stockout_days']))
                for a, s in zip(audit, system)]
    groups = [g for g in nodes(svg, 'g') if 'data-store' in g.attrs]
    assert len(groups) == 4
    for g, (store, s, a) in zip(groups, expected):
        assert (g.attrs['data-store'], int(g.attrs['data-system']), int(g.attrs['data-audit'])) == (store, s, a)
        # Use two tick labels as an independent calibration for the two symbols.
        ticks = {int(t.text()):float(t.attrs['x']) for t in nodes(svg, 'text')
                 if t.attrs['y'] == '359'}
        per_day = (ticks[25]-ticks[10])/15
        circle = one(nodes(g, 'circle'))
        square = one(x for x in nodes(g, 'rect') if x.attrs['width'] == x.attrs['height'])
        assert isclose((float(circle.attrs['cx'])-ticks[10])/per_day + 10, s)
        center = float(square.attrs['x']) + float(square.attrs['width'])/2
        assert isclose((center-ticks[10])/per_day + 10, a)
        assert text_at(g, 545) == [f'{a-s:+d}'.replace('-', '−')]
    ar = [a*100/140 for _, _, a in expected]
    sr = [s*100/140 for _, s, _ in expected]
    gaps = [a-s for a, s in zip(ar, sr)]
    unpaired = sqrt((variance(ar)+variance(sr))/len(ar))
    paired_se = stdev(gaps)/sqrt(len(gaps))
    inset = cls(view, 'paired-precision')
    for value in [unpaired, paired_se, stdev(ar), stdev(sr), stdev(gaps)]:
        assert f'{value:.3f}' in inset.text()
    bars = [one(g.elements()).attrs['style'] for g in inset.walk() if g.has('precision-scale')]
    assert bars == [f'width:{se*100:.1f}%' for se in [unpaired, paired_se]]
    assert unpaired > paired_se and f'{gaps[2]:.2f}' == '9.29'
    assert cells(view)[3][0] == 'S079' and '9.29' in cells(view)[3][-1]


def alternatives(view, svg):
    """Check the no-JS fallback and each accessible replacement."""
    buttons = nodes(cls(view, 'case-choices'), 'button')
    scenes = [g for g in nodes(svg, 'g') if 'data-scene' in g.attrs]
    assert len(buttons) == len(scenes) > 1
    assert len(set(g.attrs['data-scene'] for g in scenes)) == len(scenes)
    for i, (btn, g) in enumerate(zip(buttons, scenes)):
        assert btn.attrs['data-choice'] == g.attrs['data-scene']
        assert btn.attrs['aria-pressed'] == str(i == 0).lower()
        assert ('display:none' in g.attrs.get('style', '')) == bool(i)
        assert len(btn.attrs['data-description']) >= 60 and btn.text()
        assert len(btn.attrs['data-caption']) >= 40
    assert cls(view, 'case-result').text() == buttons[0].attrs['data-caption']
    assert svg.attrs['aria-label'] == buttons[0].attrs['data-description']
    return list(zip(buttons, scenes))


def influence(stores):
    view, svg = picture(4, 'moving-store', 'table')

    def fit(pairs):
        mx, my = map(mean, zip(*pairs))
        slope = sum((x-mx)*(y-my) for x, y in pairs)/sum((x-mx)**2 for x, _ in pairs)
        return slope, my-slope*mx

    all_points = [(1, 6), (2, 8), (3, 10), (4, 12), (5, 14)]
    states = [(3, 16), (6, 22), (6, 16)]
    ticks = {t.text(): float(t.attrs['x']) for t in nodes(svg, 'text') if t.attrs['y'] == '322'}
    marks = {t.text(): float(t.attrs['y']) for t in nodes(svg, 'text') if t.attrs['x'] == '39'}

    def x(value):
        return 1 + 5*(float(value)-ticks['1'])/(ticks['6']-ticks['1'])

    def y(value):
        # Tick labels sit eight units below their reference lines.
        return 24*(float(value)-marks['0']+8)/(marks['24']-marks['0'])

    comparisons = alternatives(view, svg)
    assert len(comparisons) == len(states)
    for (btn, group), point in zip(comparisons, states):
        a, b = fit(all_points+[point])
        assert all_points == [(x(c.attrs['cx']), y(c.attrs['cy'])) for c in nodes(group, 'circle')]
        square = one(nodes(group, 'rect'))
        assert point == (x(float(square.attrs['x']) + float(square.attrs['width'])/2),
                         y(float(square.attrs['y']) + float(square.attrs['height'])/2))
        adjusted, original, *gap = nodes(group, 'line')
        for line, (slope, offset) in zip([adjusted, original], [(a, b), fit(all_points)]):
            for end in ['1', '2']:
                xp, yp = x(line.attrs['x'+end]), y(line.attrs['y'+end])
                assert isclose(yp, offset+slope*xp, abs_tol=.0001)
        assert f'{a:.2f}' in group.text() and f'{a:.2f}' in btn.attrs['data-caption']
        assert f'{a:.2f}' in btn.attrs['data-description']
        diff = point[1] - 4 - 2*point[0]
        assert diff == (y(gap[0].attrs['y1'])-y(gap[0].attrs['y2']) if gap else 0)
        assert f'+{diff}' in btn.text()
        if diff:
            residual = point[1]-(a*point[0]+b)
            assert f'{residual:.2f}'.rstrip('0').rstrip('.')+' points above' in view.text()
    # The small illustration must be distinct from the 150-store sensitivity fit.
    panel = {id_:(int(r['lead_days']), float(r['baseline_rate'])) for id_,r in stores.items()}
    full = fit(list(panel.values()))[0]
    omit = {id_:fit([pair for k, pair in panel.items() if k != id_])[0] for id_ in panel}
    worst = max(omit, key=lambda id_: abs(full-omit[id_]))
    assert worst == 'S081'
    lesson = page(4).text()
    assert all(value in lesson for value in [worst, f'{full:.5f}', f'{omit[worst]:.5f}'])


def collinearity():
    view, svg = picture(5, 'remaining-variation', 'table')
    table = cells(view)
    spans = []
    for i, group in enumerate(nodes(svg, 'g'), start=1):
        explained = int(group.attrs['data-explained'])
        fraction = (100-explained)/100
        full, remaining = nodes(group, 'rect')
        assert isclose(float(remaining.attrs['width'])/float(full.attrs['width']), fraction)
        assert f'{explained}% explained' in group.text()
        assert f'{100-explained}% left' in group.text()
        horizontal, left, right = nodes(group, 'line')
        assert horizontal.attrs['x1'] == left.attrs['x1'] == left.attrs['x2']
        assert horizontal.attrs['x2'] == right.attrs['x1'] == right.attrs['x2']
        spans.append(float(horizontal.attrs['x2'])-float(horizontal.attrs['x1']))
        multiple = sqrt(1/fraction)
        assert isclose(spans[-1]/spans[0], multiple)
        assert f'×{multiple:g}' in group.text()
        assert np.allclose([float(t) for t in table[i]], [explained/100, 1/fraction, multiple])
    assert len(spans) == 3
    assert f'{.12/sqrt(.09):.2f}' in cls(view, 'figure-answer').text()


def forecasts(panel):
    view, svg = picture(6, 'forecast-handoff', 'table')
    # Refit the additive model on raw CSV columns with an intercept. The
    # published notebook uses a pipeline with standardized columns.
    report = json.loads((SITE / 'assets/lesson6-results.json').read_text(encoding='utf8'))
    features = ['lag_rate', 'lead_days', 'urban', 'demand_forecast', 'promotion_plan']
    sample = [v for (sid, week),v in panel.items() if 3 <= week <= 16]
    X = np.array([[1] + [float(row[key]) for key in features] for row in sample])
    y = np.array([100*int(row['stockout_days'])/int(row['exposure']) for row in sample])
    week = np.array([int(row['week']) for row in sample])
    assert np.allclose(X[:,1], [float(panel[row['store_id'], int(row['week'])-1]['stockout_rate'])
                                for row in sample])
    def model(last_training_week):
        mask = week <= last_training_week
        beta = np.linalg.lstsq(X[mask], y[mask], rcond=None)[0]
        return X @ beta
    def rmse(gaps):
        return np.sqrt(np.mean(np.square(gaps)))
    val = np.hstack([(y-model(end))[(week>end) & (week<=end+2)] for end in [7, 9, 11]])
    choice = min(report['scores'], key=lambda row: row['rmse'])
    assert len(report['scores']) == 5 and choice['model'] == 'Linear regression'
    assert isclose(choice['rmse'], rmse(val), abs_tol=1e-7)
    pred = model(13)
    dev, test = week <= 13, week > 13
    stages = [g for g in nodes(svg,'g') if 'data-stage' in g.attrs]
    assert len(stages) == 3
    assert [len(val), dev.sum(), test.sum()] == [900, 1650, 450]
    for g, interval, count in zip(stages, ['8–13','3–13','14–16'], [len(val),dev.sum(),test.sum()]):
        assert interval in g.text() and f'{count:,} rows' in g.text()
    for g in (x for x in nodes(svg,'g') if 'data-week' in x.attrs):
        w = int(g.attrs['data-week'])
        k = one(i for i,r in enumerate(sample) if r['store_id'] == 'S001' and week[i] == w)
        assert [label.text() for label in nodes(g,'text')] == [
            str(w), f'{X[k,1]:.3f}%', f'{pred[k]:.3f}%', f'{y[k]:.3f}%']
    assert [g.attrs['data-week'] for g in nodes(svg,'g') if 'data-week' in g.attrs] == ['14','15']
    gaps = [y[test]-pred[test], y[test]-np.mean(y[dev])]
    assert f'{np.mean(y[dev]):.2f}%' in view.text()
    assert [row[1:] for row in cells(view)[1:]] == [
        [f'{rmse(g):.3f}', f'{np.mean(abs(g)):.3f}'] for g in gaps]
    assert all(f'{rmse(g):.3f}' in view.text() for g in gaps)


def assigned(panel, stores):
    view, svg = picture(7, 'pilot-units', 'table')
    pilot = [sid for sid, s in stores.items() if s['cohort'] == 'Pilot']
    counts = Counter()
    for sid in pilot:
        arm = one({panel[sid, wk]['offer'] for wk in range(17, 25)})
        counts[arm] += 1
    groups = [g for g in nodes(svg, 'g') if 'data-arm' in g.attrs]
    assert Counter(g.attrs['data-arm'] for g in groups) == counts == {'0':25, '1':25}
    assert all(len(nodes(g, 'circle')) == 8 for g in groups)
    assert sum(len(nodes(g, 'circle')) for g in groups) == 400
    assert '800 weekly rows' in cls(view, 'figure-answer').text() and len(pilot)*16 == 800


def open_paths():
    view, svg = picture(8, 'path-switches', 'table')
    graph = [('C','A'), ('C','B'), ('B','E'), ('D','E')]
    order = 'ACBED'
    edges = set(graph)
    colliders = {node for left,node,right in zip(order, order[1:], order[2:])
                 if (left,node) in edges and (right,node) in edges}
    assert colliders == {'E'}
    table = cells(view)
    cases = nodes(svg, 'g')
    assert len(cases) == 3
    for i, (group, fixed) in enumerate(zip(cases, ['', 'E', 'EC']), start=1):
        assert fixed == group.attrs['data-held']
        # Only one path. E has no descendants in this diagram.
        blocking = (colliders-set(fixed)) | (set(fixed)-colliders)
        assert ''.join(blocking) == group.attrs['data-block']
        assert table[i][1] == ('Yes' if blocking else 'No')
        if blocking:
            assert table[i][2].startswith(group.attrs['data-block']+' ')
        assert ('Blocked' if blocking else 'Open') in group.text()
        labels = {t.text():float(t.attrs['x']) for t in nodes(group,'text') if t.text() in order}
        assert ''.join(labels) == order
        assert {float(b.attrs['x'])+float(b.attrs['width'])/2 for b in nodes(group,'rect')} == {
            labels[n] for n in fixed}
        assert {float(c.attrs['cx']) for c in nodes(group,'circle')} == {
            labels[n] for n in order if n not in fixed}
        arrows = nodes(group,'polygon')
        assert len(arrows) == len(graph)
        for (u,v), arrow in zip(graph,arrows):
            tip, base, other = (float(pt.split(',')[0]) for pt in arrow.attrs['points'].split())
            assert (tip-base)*(labels[v]-labels[u]) > 0
            assert isclose(abs(tip-labels[v]), 26)
        # Only the pair of diagonals representing the actual cross is slanted.
        diagonals = [l for l in nodes(group,'line') if l.attrs['y1'] != l.attrs['y2']]
        assert len(diagonals) == 2*len(blocking)
        for line in diagonals:
            assert (float(line.attrs['x1'])+float(line.attrs['x2']))/2 == labels[one(blocking)]
    assert 'B is a noncollider' in cls(view,'figure-answer').text()


def matching(panel, stores):
    view, svg = picture(9, 'shrinking-pool', 'table')
    voluntary = {sid:r for sid,r in stores.items() if r['cohort']=='Voluntary'}
    records = {}
    for sid, store in voluntary.items():
        after = [panel[sid,k] for k in range(17,25)]
        group = int(one({p['offer'] for p in after}))
        y = 100*sum(int(p['stockout_days']) for p in after)/sum(int(p['exposure']) for p in after)
        x = int(store['lead_days']),int(store['urban']),int(float(store['baseline_rate'])//5)
        records[sid] = x,group,y
    all_ids = {sid for sid,(_,flag,_) in records.items() if flag}
    assert len(records) == 50 and len(all_ids) == 26
    eligible = [all_ids]
    comparisons = []
    gaps = []
    for size in [2,3]:
        pool = {sid:[j for j,(x,flag,y) in records.items() if not flag and x[:size]==records[sid][0][:size]]
                for sid in all_ids}
        keep = {s for s in pool if pool[s]}
        eligible.append(keep)
        gains = {sid:mean([records[j][2] for j in pool[sid]])-records[sid][2] for sid in keep}
        assert f'{mean(gains.values()):.5f}' in view.text()
        comparisons.append(pool)
        gaps.append(gains)
        if size==2:
            assert {records[sid][0][0] for sid in all_ids-keep} == {5}
            for days in range(2,6):
                for city in (0,1):
                    counts = Counter(g for x,g,y in records.values() if x[:2] == (days,city))
                    assert cells(view)[days-1][city+1] == f'{counts[1]} adopted, {counts[0]} did not'
            assert pool['S062']==pool['S080'] and len(pool['S062'])==5
            controls = [float(stores[s]['baseline_rate']) for s in pool['S062']]
            for rate in [min(controls),max(controls),float(stores['S062']['baseline_rate'])]:
                assert f'{rate:.2f}%' in view.text()
        else:
            assert not pool['S062'] and len(pool['S080'])==5
    stages = [g for g in nodes(svg,'g') if 'data-rule' in g.attrs]
    assert len(stages)==3 and list(map(len,eligible))==[26,20,13]
    x_positions = {}
    for i, (group,keep) in enumerate(zip(stages,eligible)):
        assert f'{len(keep)} of 26' in group.text()
        dots = [t for t in nodes(group,'g') if 'data-store' in t.attrs]
        assert len(dots)==26 and {t.attrs['data-store'] for t in dots}==all_ids
        for t in dots:
            s = t.attrs['data-store']
            state = 'kept' if s in keep else 'lost' if s in eligible[i-1] else 'prior'
            assert state == t.attrs['data-state']
            assert len(nodes(t,'rect'))==int(s=='S062')
            if state=='kept':
                x = float(one(nodes(t,'circle')).attrs['cx'])
            else:
                segments = nodes(t,'line')
                assert len(segments)==(2 if state=='lost' else 1)
                x = (float(segments[0].attrs['x1'])+float(segments[0].attrs['x2']))/2
            assert x_positions.setdefault(s,x)==x
    assert len(set(x_positions.values()))==26
    arrow = one(nodes(svg,'polygon'))
    assert float(arrow.attrs['points'].split(',')[0])==x_positions['S062']

    # Separate the change of adopters from the change of control group.
    comparison, plot = picture(9, 'same-adopters', 'formula')
    broad, narrow = gaps
    common = set(broad) & set(narrow)
    assert len(common) == 13 and common == set(narrow)
    changed = [s for s in common if comparisons[0][s]!=comparisons[1][s]]
    assert changed == ['S099']
    assert [len(p['S099']) for p in comparisons] == [8, 2]
    levels = [mean(broad.values()), mean(broad[s] for s in common), mean(narrow.values())]
    assert levels[0]<levels[2]<levels[1]
    dropped = mean(broad[s] for s in set(broad)-common)
    assert isclose(20*levels[0], 13*levels[1]+7*dropped)
    assert isclose(13*(levels[1]-levels[2]), broad['S099']-narrow['S099'])
    assert 'S099' in comparison.text()
    for value in [dropped, broad['S099'], narrow['S099'], broad['S099']-narrow['S099'],
                  levels[1]-levels[2],levels[2]-levels[0]]:
        assert f'{value:.3f}' in comparison.text(),value
    stages = [g for g in nodes(plot,'g') if 'data-stage' in g.attrs]
    assert text_at(plot,60)==['2.5','2.6','2.7','2.8','2.9']
    for j,(g,value) in enumerate(zip(stages,levels,strict=True)):
        assert int(g.attrs['data-stage'])==j
        assert words(g)==[f'{value:.3f}',('20 adopters','13 adopters','Same 13')[j],
                          ('Wait + city','Wait + city','Add band')[j]]
        if j<2:
            y=float(one(nodes(g,'circle')).attrs['cy'])
        else:
            mark=one(nodes(g,'rect')).attrs
            y=float(mark['y'])+float(mark['height'])/2
        assert isclose((270-y)/500+2.5,value,abs_tol=.000002)


def sensitivity(panel, stores):
    view, svg = picture(10, 'competing-savings', 'formula')
    rollout = [s for s in stores if stores[s]['cohort']=='Rollout']
    groups = defaultdict(list)
    for sid in rollout:
        def rate(start):
            obs = [panel[sid,week] for week in range(start,start+8)]
            return 100 * sum(int(r['stockout_days']) for r in obs)/sum(int(r['exposure']) for r in obs)
        groups[panel[sid,25]['offer']].append(rate(25)-rate(17))
    assert len(groups['0'])==len(groups['1'])==25
    gain = mean(groups['0'])-mean(groups['1'])
    assert isclose(gain*25*8*140/100,1284)
    cost = 12+8
    conversion = 140*.01*6
    floor = cost/conversion
    assert f'{floor:.3f}' in svg.text() and f'{gain:.3f}' in svg.text()
    assert f'{gain-floor:.6f}' in cls(view,'figure-answer').text()
    assert isclose((gain-2.20)*conversion-cost,.04) and (gain-2.21)*conversion<cost
    choices = alternatives(view,svg)
    assert len(choices)==4
    for (button,group), other in zip(choices,[0,1,2.2,2.5]):
        assert float(button.text())==other
        total, alerts, result = nodes(group,'rect')
        assert isclose(float(alerts.attrs['width'])/float(total.attrs['width']), 1-other/gain, abs_tol=1e-6)
        marker = nodes(group,'line')[-1]
        assert isclose((float(marker.attrs['x1'])-float(total.attrs['x']))/float(total.attrs['width']),
                       floor/gain, abs_tol=1e-6)
        gross = conversion*(gain-other)
        net = gross-cost
        assert f'{other:.3f}' in group.text() and f'{gain-other:.3f}' in group.text()
        assert f'{gross:.2f}' in group.text()
        assert f'{net:+.2f}'.replace('-', '−') in group.text()
        assert f'{abs(net):.2f}' in button.attrs['data-caption']
    # Separate, deliberately untreated example of regression toward the mean.
    reading, chart = picture(10,'return-to-usual','table')
    table = cells(reading)
    lines = nodes(chart, 'g')
    assert len(lines) == 2
    endpoints, gaps = [], []
    for i,(line,prior) in enumerate(zip(lines,[18,10]),1):
        mark = one(nodes(line,'line'))
        assert int(line.attrs['data-before'])==prior
        assert f'{prior}%' in line.text()
        signed = f'{14-prior:+d}'.replace('-', '−')+' points'
        assert signed in line.text() and table[i][1:]==[f'{prior}%','14%',signed]
        endpoints.append([float(mark.attrs[key]) for key in ('x2','y2')])
        gaps.append(float(mark.attrs['y1'])-float(mark.attrs['y2']))
    assert endpoints[0]==endpoints[1] and gaps[0]==-gaps[1] < 0
    assert '−8 points' in reading.text() and '−4 points' in cls(reading,'figure-answer').text()


def picture_step(number, step, key):
    doc = page(number, True)
    parent = one(n for n in doc.walk() if n.attrs.get('id') == f'python-{step}')
    view = cls(parent, 'py-picture')
    assert view.attrs['id']==f'python-visual-{step}' and view.attrs['data-art']==key
    assert cls(parent,'figure-notes').text().startswith('Discuss.')
    assert cls(view,'case-prompt').text().endswith('?')
    assert cls(view,'py-picture-check').tag=='details'
    svg = one(nodes(cls(view,'art-canvas'),'svg'))
    modes = alternatives(view,svg)
    return view,svg,modes


def marked(root, key):
    return [g for g in nodes(root,'g') if g.attrs.get('data-item')==key]


def words(g):
    return [item.text() for item in nodes(g,'text')]


def rederive_pairs(x, treated):
    """Refit the penalised score with Newton steps instead of the lab estimator.

    Rounding the input columns can alter low decimal places. Compare the
    selected pairs and the weights, not the last bit of the coefficients.
    """
    design = np.column_stack((np.ones(len(treated)),x))
    controls = np.where(treated==0)[0]
    penalty = np.diag([0,1,1,1])
    coef = np.zeros(4)
    for _ in range(20):
        prob = 1/(1+np.exp(-design@coef))
        gradient = design.T@(prob-treated) + penalty@coef
        hessian = design.T@((prob*(1-prob))[:,None]*design) + penalty
        change = np.linalg.solve(hessian,gradient)
        coef -= change
        if np.max(np.abs(change)) < 1e-10:
            break
    assert np.max(np.abs(change)) < 1e-10
    logits = design@coef
    cutoff = .2*np.std(logits,ddof=1)
    pairs=[]
    for i in np.where(treated==1)[0]:
        distances = np.abs(logits[i]-logits[controls])
        j = controls[np.where(distances<=distances.min()+1e-8)[0][0]]
        if abs(logits[i]-logits[j])<=cutoff:
            pairs.append((int(i),int(j)))
    return pairs,logits,cutoff


def partner_rule(ids, treated, city, pairs, logits, cutoff):
    """Repeat both searches with independently fitted scores. Also test the boundary."""
    view,svg = picture(9, 'partner-change', 'table')
    modes = alternatives(view, svg)
    before = dict(pairs)
    after,nearest = {},{}
    pool = np.flatnonzero(treated==0)
    for i in np.flatnonzero(treated):
        options = pool[city[pool]==city[i]]
        diff = np.abs(logits[i]-logits[options])
        j = nearest[i] = options[np.flatnonzero(diff<=diff.min()+1e-8)[0]]
        if abs(logits[i]-logits[j]) <= cutoff:
            after[i]=j
    assert len(pool)==24 and (len(before),len(after))==(19,18)
    assert after.keys()<=before.keys()
    assert sum(before[i]!=j for i,j in after.items())==8
    assert {ids[i] for i in before.keys()-after.keys()}=={'S088'}
    assert cells(view)[1][-1]=='0.17333'
    assert cells(view)[2][-1]=='18 / 8'
    assert cells(view)[3][-1]==f'{len(set(after.values()))} / {max(Counter(after.values()).values())}'
    assert abs(cutoff-.17333)<.0002
    assert [button.text() for button,scene in modes]==['S056','S062','S088']
    for button,scene in modes:
        i=ids.index(button.text())
        assert city[i]!=city[before[i]] and city[i]==city[nearest[i]]
        marks=[g for g in nodes(scene,'g') if 'data-control' in g.attrs]
        assert len(marks)==2 and 'Limit 0.17333' in words(scene)
        for group,j in zip(marks,(before[i],nearest[i])):
            delta=float(group.attrs['data-gap'])
            assert group.attrs['data-control']==ids[j]
            # Allow for the small difference between convergence tolerances.
            assert abs(delta-abs(logits[i]-logits[j]))<.0002
            assert group.attrs['data-keep']==str(int(abs(logits[i]-logits[j])<=cutoff))
            assert f'{delta:.5f}' in words(group) and ids[j] in group.text()
            base,tick,limit,bar,end=nodes(group,'line')
            x0,x1=[float(base.attrs[p]) for p in ('x1','x2')]
            for mark,value in [(tick,.10),(limit,.1733319313),(bar,delta),(end,delta)]:
                assert isclose(float(mark.attrs['x2']),x0+(x1-x0)*value/.2,abs_tol=.002)
            if j==nearest[i] and ids[i]=='S062':
                assert round(cutoff,2)<delta<cutoff and f'{delta:.5f}'=='0.17026'
        expected=(f'{ids[nearest[i]]} replaces {ids[before[i]]}' if i in after
                  else f'No eligible match for {ids[i]}')
        assert expected in words(scene)


def visual_python(panel, stores):
    view,svg,modes = picture_step(1,4,'join-profile')
    lead = int(stores['S001']['lead_days'])
    assert len(modes)==3 and lead==4 and len(marked(svg,'joined'))==2
    assert words(one(marked(svg,'profile'))) == ['S001 · delivery', f'{lead} days']
    for w in (1,2):
        report = marked(svg,'report')[w-1]
        result = marked(svg,'joined')[w-1]
        report_count = int(panel['S001',w]['stockout_days'])
        assert int(result.attrs['data-days'])==lead
        assert int(result.attrs['data-count'])==int(report.attrs['data-count'])==report_count
        assert words(report) == [f'Week {w}  ·  {report_count}']
        assert words(result) == words(report)+[f'Delivery  {lead} days']
    assert 'left_only' in cls(view,'figure-answer').text()
    assert len([w for _,w in panel if w<=8])==1200

    ids = sorted(s for s in stores if stores[s]['cohort']=='Voluntary')
    lines = [[panel[s,w] for w in range(17,25)] for s in ids]
    assert len(lines)==50 and all(len(v)==8 for v in lines)
    treated = np.array([int(one({row['offer'] for row in l})) for l in lines])
    counts = np.array([[int(t['stockout_days']) for t in seq] for seq in lines])
    exposures = np.array([[int(t['exposure']) for t in seq] for seq in lines])
    y = 100*counts.sum(axis=1)/exposures.sum(axis=1)
    assert treated.sum()==26 and np.all(exposures==140)
    view,svg,modes = picture_step(9,1,'group-mean')
    weekly = marked(svg,'week')
    assert len(modes)==3 and len(weekly)==8 and ids[0]=='S051'
    for i,group in enumerate(weekly):
        assert int(group.attrs['data-week'])==i+17
        rate = counts[0,i]*100/140
        assert isclose(float(group.attrs['data-rate']),rate)
        assert words(group)==[f'{rate:.2f}%']
    assert counts[0].sum()==142 and exposures[0].sum()==1120
    assert words(one(marked(svg,'average')))[-2:]==['(S051, 0)',f'{y[0]:.2f}%']
    assert words(one(marked(svg,'columns')))[1::2]==['0',ids[0],str(treated[0]),f'{y[0]:.2f}%']

    view,svg,modes = picture_step(9,3,'match-index')
    covariates = np.array([[float(stores[s][k]) for k in ('lead_days','urban','baseline_rate')] for s in ids])
    x = (covariates-covariates.mean(axis=0))/covariates.std(axis=0)
    i = ids.index('S056')
    pool = np.where(treated==0)[0]
    distances = [np.dot(x[i]-x[j],x[i]-x[j]) for j in pool]
    best = distances.index(min(distances))
    j = int(pool[best])
    assert len(modes)==3 and (i,best,j,ids[j],ids[best])==(5,8,13,'S064','S059')
    for k,group in enumerate(marked(svg,'candidate'),7):
        row = pool[k]
        assert words(group)==[str(k),f'{distances[k]:.3f}',str(row),ids[row]]
        assert isclose(float(group.attrs['data-distance']),distances[k],abs_tol=1e-7)
    assert len(marked(svg,'candidate'))==3 and (counts[j].sum(),counts[i].sum())==(85,78)
    assert f'+{y[j]-y[i]:.3f} points' in one(marked(svg,'contrast')).text()
    assert f'{y[best]-y[i]:.2f} points' in cls(view,'figure-answer').text()

    view,svg,modes = picture_step(9,6,'control-weights')
    pairs,logits,cutoff = rederive_pairs(x,treated)
    partner_rule(ids,treated,covariates[:,1],pairs,logits,cutoff)
    assert len(pairs)==19 and len(modes)==2
    assert ids[dict(pairs)[i]]=='S059' and ids[j]=='S064'
    assert 'S059' in cls(view,'py-picture-check').text()
    assert [ids[a] for a,b in pairs if ids[b]=='S052']==['S072','S091','S094','S100']
    total = [b for a,b in pairs]
    distinct = sorted(set(total))
    assert len(distinct)==10
    treated_mean = mean(y[a] for a,b in pairs)
    for (button,scene),indices in zip(modes,[total,distinct]):
        freq = Counter(ids[j] for j in indices)
        stores_in_plot = marked(scene,'control')
        assert len(stores_in_plot)==len(freq)==10
        for group in stores_in_plot:
            s = group.attrs['data-store']
            assert len(nodes(group,'rect'))==int(group.attrs['data-uses'])==freq[s]
            assert words(group)==[str(freq[s])]
        control = mean(y[b] for b in indices)
        estimate = one(marked(scene,'estimate'))
        assert words(estimate)[1:6:2]==[f'{control:.4f}%',f'{treated_mean:.4f}%',f'{control-treated_mean:.2f} points']
        assert isclose(float(estimate.attrs['data-points']),control-treated_mean)
        assert f'{control-treated_mean:.2f} percentage points' in button.attrs['data-description']


def numeric_label(value, precision):
    v = (value if value else 0)
    return f'{v:.{precision}f}'.replace('-', '−')


def check_histogram_and_limit(stores):
    """Recover counts, areas and confidence limits from the published data."""
    from statistics import NormalDist
    _, svg, modes = picture_step(2,4,'area-share')
    rates = [float(row['baseline_rate']) for row in stores.values()]
    assert len(rates)==150 and len(modes)==2
    edges = {t.text():float(t.attrs['x']) for t in nodes(svg,'text')
             if t.text() in ('8%','10%','12%')}
    base,tick = [float(t.attrs['y1']) for t in nodes(svg,'line')[:2]]
    assert base>tick
    for (button,g), width in zip(modes,[2,4]):
        bars = marked(g,'bar')
        assert len(bars)==4//width
        area = 0
        for i,bar in enumerate(bars):
            left=8+i*width
            right=left+width
            count=sum(left<=r<right for r in rates)
            height=count/len(rates)/width
            assert words(bar)==[f'{height:.4f}',f'{count} stores']
            assert int(bar.attrs['data-count'])==count
            rect=nodes(bar,'rect')[0].attrs
            assert isclose(float(rect['x']),edges[f'{left}%'])
            assert isclose(float(rect['x'])+float(rect['width']),edges[f'{right}%'])
            assert isclose(float(rect['height'])*.05/(base-tick),height,abs_tol=1e-6)
            assert isclose(float(rect['y'])+float(rect['height']),base,abs_tol=1e-3)
            area+=width*height
        assert isclose(area,59/150) and f'{area:.1%}' in svg.text()
        assert str(width)+' points' in button.text()

    _, svg, modes = picture_step(3,6,'above-target')
    audit = rows('shelf-audit')
    n = len(audit)
    k = [int(a['stockout_days']) for a in audit]
    assert n==30 and {13,14,15}<=set(k) and k.count(14)==1
    z = NormalDist().inv_cdf(.975)
    assert len(modes)==2
    for (button,g), threshold in zip(modes,[15,14]):
        count = sum(v>=threshold for v in k)
        p = count/n
        share = one(marked(g,'share'))
        assert int(share.attrs['data-count'])==count
        assert words(share)[:3]==['No','Yes' if threshold==14 else 'No','Yes']
        # Wilson limits solve n(p-q)^2 = z² q(1-q).
        a,b,c = n+z*z,-2*count-z*z,n*p*p
        left,right = [(-b+sign*sqrt(b*b-4*a*c))/(2*a) for sign in (-1,1)]
        assert isclose(float(share.attrs['data-low']),left)
        assert isclose(float(share.attrs['data-high']),right)
        assert f'{p:.1%}' in share.text() and left<.5<right
        ruled = nodes(share,'line')
        l,r = (float(ruled[0].attrs[a]) for a in ['x1','x2'])
        for q,x in ((p, one(nodes(share,'circle')).attrs['cx']),
                    (left,ruled[-3].attrs['x1']), (right,ruled[-3].attrs['x2'])):
            assert isclose((float(x)-l)/(r-l),q,abs_tol=2e-6)
            assert f'{q:.1%}' in share.text()


def check_two_fits(stores):
    """Refit both regressions independently of the generated notebook."""
    obs = list(stores.values())
    rate = np.array([float(s['baseline_rate']) for s in obs])
    demand = np.array([float(s['baseline_demand']) for s in obs])
    # An equivalent basis: constant, slope before the knot, slope after.
    slow = np.minimum(demand-100,10)
    extra = np.maximum(demand-110,0)
    basis = np.column_stack((np.ones(len(obs)),slow,extra))
    intercept,early,late = np.linalg.solve(basis.T@basis,basis.T@rate)
    coeffs = [intercept,early*10,(late-early)*10]
    _, _, modes = picture_step(4,6,'hinge-switch')
    assert len(modes)==3
    for (button,g),d in zip(modes,(115,110,105)):
        simple = intercept + early*min(d-100,10)+late*max(d-110,0)
        assert str(d) in button.text()
        assert f'{simple:.3f}%' in one(marked(g,'sum')).text()
        terms = marked(g,'term')
        assert len(terms)==3
        for t,x,b in zip(terms,[1,(d-100)/10,max(d-110,0)/10],coeffs):
            assert isclose(float(t.attrs['data-value']),x)
            assert isclose(float(t.attrs['data-factor']),b,abs_tol=1e-7)
            assert '× '+numeric_label(b,5)==words(t)[-2]
            assert ('≈ ' if x else '')+numeric_label(x*b,4)==words(t)[-1]

    original=np.array([[1,float(r['lead_days']),int(r['urban']),float(r['baseline_demand'])-100,
                        float(r['promotion_share']),float(r['lead_days'])*int(r['urban'])] for r in obs])
    params = np.linalg.solve(original.T@original,original.T@rate)
    def gap(x):
        # Direct difference in two fitted rates at an otherwise equal profile.
        base = np.array([1,x,0,0,.25,0])
        return float((base+[0,0,1,0,0,x])@params-base@params)
    _, _, modes = picture_step(5,5,'moving-zero')
    assert len(modes)==3
    for (button,g),d in zip(modes,(3,2,5)):
        assert f'{d} days'==button.text()
        for line,ref in zip(marked(g,'gap'),(0,3),strict=True):
            assert isclose(float(line.attrs['data-base']),gap(ref),abs_tol=1e-7)
            assert int(line.attrs['data-offset'])==d-ref
            assert isclose(float(line.attrs['data-rate']),gap(d),abs_tol=1e-7)
            assert f'{gap(ref):.5f}' in line.text()
            assert f'{gap(3)-gap(2):.5f}' in line.text()
        assert f'{gap(d):.3f} points' in g.text()


def check_shrink_and_sign():
    # Minimise the squared loss plus penalty directly, without the threshold rule.
    _, svg, modes = picture_step(6,6,'soft-threshold')
    guess = np.arange(-3000,3001)/1000
    assert len(modes)==3
    for (button,g), penalty in zip(modes,(.5,2,3)):
        loss = (guess-2)**2/2+penalty*np.abs(guess)
        optimum = guess[np.argmin(loss)]
        row = one(marked(g,'shrink'))
        assert isclose(float(row.attrs['data-penalty']),penalty)
        assert isclose(float(row.attrs['data-coefficient']),optimum)
        dots = nodes(row,'circle')
        assert [float(k.attrs['cx']) for k in dots] == [222+156*x for x in (2,2-penalty,optimum)]
        assert f'Coefficient = {optimum:.1f}' in row.text()

    # Substitute T = 0.5X+u into Y and take a projection on T.
    _,_,modes = picture_step(8,5,'reversed-slope')
    assert len(modes)==3
    for (button,g),b in zip(modes,(-5,-2.5,-2)):
        # Vectors give coefficients on (X, u, e). Each is independent, Var 1.
        t,y = np.array([.5,1,0]),np.array([.5+b,1,1])
        slope = t@y/(t@t)
        case = one(marked(g,'comparison'))
        value = float(case.attrs['data-total'])
        assert isclose(value,slope,abs_tol=1e-8)
        assert isclose(float(case.attrs['data-contribution']),slope-1)
        tip = float(one(nodes(case,'polygon')).attrs['points'].split(',')[0])
        assert isclose((tip-300)/218,slope,abs_tol=1e-7)
        assert numeric_label(slope,1) in words(case)[-1]


def check_cluster_choices(panel, stores):
    """Check both the valid and the deliberately invalid uncertainty display."""
    from scipy.stats import t
    def rate(s,w):
        r=panel[s,w]
        return 100*int(r['stockout_days'])/int(r['exposure'])
    people = [[s for s,v in stores.items() if v['cohort']=='Pilot' and int(panel[s,17]['offer'])==j]
              for j in range(2)]
    by_store = [[mean(rate(s,w) for w in range(17,25)) for s in group] for group in people]
    by_week = [[rate(s,w) for s in group for w in range(17,25)] for group in people]
    _, svg, _ = picture_step(7,3,'counting-weeks')
    floor = 20/(140*.01*6)
    for i,(data,g) in enumerate(zip((by_store,by_week),marked(svg,'interval'),strict=True)):
        n,m = map(len,data)
        assert n==m and n+m==int(g.attrs['data-units'])
        a,b=variance(data[0])/n,variance(data[1])/m
        df=(a+b)**2 / (a*a/(n-1)+b*b/(m-1))
        gap=mean(data[0])-mean(data[1])
        half=t.isf(.025,df)*sqrt(a+b)
        assert (gap-half<floor)==(i==0)
        assert isclose(float(g.attrs['data-se']),sqrt(a+b))
        lines=nodes(g,'line')
        assert ('stroke-dasharray' in lines[2].attrs)==bool(i)
        dot=one(nodes(g,'circle'))
        for x,pt in [(gap,dot.attrs['cx']),(floor,lines[1].attrs['x1']),
                     (gap-half,lines[2].attrs['x1']),(gap+half,lines[2].attrs['x2'])]:
            assert isclose((float(pt)-60)/160+2,x,abs_tol=1e-5)
            assert f'{x:.3f}' in svg.text()

    _, _, modes = picture_step(10,5,'cluster-score')
    pool = [s for s,v in stores.items() if v['cohort']=='Rollout' and panel[s,25]['offer']=='1']
    assert len(pool)==25
    for (button,g),s in zip(modes,['S101','S114'],strict=True):
        assert s in pool and button.text()==s
        card=one(marked(g,'cluster'))
        errors=[]
        for w in [17,25]:
            periods={store:mean(rate(store,t) for t in range(w,w+8)) for store in pool}
            actual,fit=periods[s],mean(periods.values())
            errors.append(actual-fit)
            assert f'{actual:.5f} − {fit:.5f}' in card.text()
            assert numeric_label(actual-fit,5)+' pts' in card.text()
        plain=sum(v**2 for v in errors)
        full=plain+2*errors[0]*errors[1]
        assert isclose(float(card.attrs['data-first']),sum(errors))
        assert isclose(float(card.attrs['data-combined']),full)
        assert isclose(float(card.attrs['data-split']),plain)
        assert (full>plain)==(s=='S101')
        assert all(f'{x:.4f}' in words(card) for x in (full,plain))


def opening_examples():
    """Derive the four short examples from their displayed inputs."""
    from math import exp, log
    from statistics import pvariance

    goals = [
        (2,'probability','average-cost',12),
        (3,'inference-details','target-spread',14),
        (4,'regression-details','log-middle',19),
        (5,'multiple-regression-details','paired-slopes',16),
    ]
    for number, section, name, first in goals:
        lab = page(number, True)
        chapter = one(x for x in lab.walk() if x.attrs.get('id') == section)
        visual = cls(chapter, 'appendix-picture')
        assert visual.attrs['id'] == 'visual-' + name and visual.attrs['data-art'] == name
        assert not [c for c in chapter.elements() if 'data-slide-outline' in c.attrs]
        assert chapter.elements()[1] is visual and chapter.elements()[2].has('figure-notes')
        assert chapter.elements()[2].text().startswith('Discuss.')
        assert cls(visual,'case-prompt').text().endswith('?')
        assert cls(visual,'case-context').text() in chapter.elements()[2].text()
        evidence = cls(visual,'figure-evidence')
        assert len(nodes(evidence,'li')) == 3 and evidence.attrs['data-label'] == 'key points'
        sequence = nodes(cls(lab,'skim-outline'),'a')
        assert sequence[first-1].text() == json.loads(chapter.attrs['data-slide-titles'])[0]
        assert sequence[first-1].attrs['href'].endswith(f'present=1&slide={first}')
        assert not [x for x in nodes(visual,'details') if 'open' in x.attrs]
        chart = one(nodes(visual,'svg'))
        options = alternatives(visual,chart)
        assert len(options) == (3 if number == 5 else 2)
        for i, (btn, scene) in enumerate(options):
            labels = words(scene)
            if number == 2:
                costs = list(map(int,labels[:20]))
                prob = costs.count(6) / len(costs)
                assert len(nodes(scene,'rect')) == 22
                assert len(costs) == 20 and Counter(costs).keys() == {0,6}
                assert prob == (.15,.05)[i] and f'{prob:.0%}' in btn.text()
                assert f'{sum(costs)} ÷ 20 = {mean(costs):.2f} CU' in labels
                assert f'{mean(costs):.2f} CU' in btn.attrs['data-caption']
                assert isclose(.15*6 - (.05*6 + .40),.20)
            if number == 3:
                scale = {float(x.attrs['x']):int(x.text()) for x in nodes(chart,'text')
                         if x.text().isdigit()}
                assert list(scale.values()) == list(range(6,15))
                outcomes = [scale[float(x.attrs['cx'])] for x in nodes(scene,'circle')]
                outcomes.extend(scale[float(x.attrs['x'])+float(x.attrs['width'])/2]
                                for x in nodes(scene,'rect') if x.attrs['width']=='20')
                pairs = list(zip(outcomes[::2], outcomes[1::2]))
                assert pairs == [(6,14),(9,11),((12,14),(9,11))[i]]
                assert labels == [f'{mean(pair)}%' for pair in pairs]
                assert [pvariance(p) for p in pairs] == [16,1,1]
                assert [mean((v-10)**2 for v in p) for p in pairs] == [16,1,(10,1)[i]]
            if number == 4:
                lo, hi = [(4,16),(6.4,10)][i]
                centre = exp(mean([log(lo),log(hi)]))
                assert all(t in labels for t in [f'{lo}%',f'{hi}%',f'{mean([lo,hi]):g}%',f'{centre:g}%'])
                assert labels.count(f'+{(hi-lo)/2:g}') == 2
                assert labels.count(f'×{hi/centre:g}') == 2
                assert isclose(centre,8)
                assert isclose(mean([lo/centre,hi/centre]),(1.25,1.025)[i])
            if number == 5:
                def values(x):
                    return [int(t.text()) for t in nodes(scene,'text') if t.attrs['x']==str(x)]
                a, b, city = values(100), values(194), values(551)
                assert a == [1,1,2,2] and sorted(b) == [0,0,1,1]
                assert [u+v for u,v in zip(a,b)] == city and mean(city) == 2
                cov = mean((u-mean(a))*(v-mean(b)) for u,v in zip(a,b))
                assert cov == (-.25,0,.25)[i]
                assert pvariance(city) == pvariance(a)+pvariance(b)+2*cov == (0,.5,1)[i]
                blocks = nodes(scene,'rect')
                assert len(blocks)==12
                assert [sum(r.attrs['fill']!='#fffef8' for r in blocks[j:j+3])
                        for j in range(0,12,3)] == city


def check():
    panel = {(r['store_id'], int(r['week'])):r for r in rows('store-weeks')}
    stores = {r['store_id']:r for r in rows('stores')}
    assert (len(panel), len(stores)) == (4800, 150)
    reshape(panel)
    denominators(panel, stores)
    paired(panel)
    influence(stores)
    collinearity()
    forecasts(panel)
    assigned(panel, stores)
    open_paths()
    matching(panel, stores)
    sensitivity(panel, stores)
    visual_python(panel, stores)
    check_histogram_and_limit(stores)
    check_two_fits(stores)
    check_shrink_and_sign()
    check_cluster_choices(panel, stores)
    opening_examples()
    print('Verified the illustrated examples, input units, linked Python steps and plotted marks.')


if __name__ == '__main__':
    check()

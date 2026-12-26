"""Time and group labels for the retail case, from the released store-week records."""
import csv
import io
import json
from contextlib import redirect_stdout

from python_walkthrough import ROOT, articles, esc, explain_lines, paint, printed
from retail_case import world


COHORTS=(('Pilot',1,50),('Voluntary',51,100),('Rollout',101,150))
PERIODS=(1,9,17,25)


def active_counts():
    """A cell counts operating stores per week, never across the full eight weeks."""
    with (ROOT/'dist/assets/store-weeks.csv').open(encoding='utf-8-sig',newline='') as stream:
        rows=list(csv.DictReader(stream))
    assert len(rows)==len(set((r['store_id'],r['week']) for r in rows))==4800
    counts=[]
    for group,first,last in COHORTS:
        current=[r for r in rows if r['cohort']==group]
        ids={f'S{k:03d}' for k in range(first,last+1)}
        assert len(current)==1600 and {r['store_id'] for r in current}==ids
        weekly=[]
        for week in range(1,33):
            records=[r for r in current if int(r['week'])==week]
            assert {r['store_id'] for r in records}==ids
            weekly.append({r['store_id'] for r in records if r['active']=='1'})
        for start in PERIODS:
            assert all(stores==weekly[start-1] for stores in weekly[start-1:start+7])
        counts.append([len(weekly[start-1]) for start in PERIODS])
    assert counts==[[0,0,25,25],[0,0,26,26],[0,0,0,25]]
    return counts


def calendar():
    counts=active_counts()
    heads=''.join(f'<th scope="col">{a}–{a+7}</th>' for a in PERIODS)
    body=[]
    for (name,a,b),row in zip(COHORTS,counts):
        heading=f'{name}<small>S{a:03d}–S{b:03d}</small>'
        cells=''.join(f'<td>{k}<span aria-hidden="true"><i style="width:{2*k}%"></i></span></td>' for k in row)
        body.append(f'<tr><th scope="row">{heading}</th>{cells}</tr>')
    totals=''.join(f'<td>{sum(col)}</td>' for col in zip(*counts))
    return ('<div class="case-chart"><table>'
            '<caption>Stores with alerts running each week</caption>'
            f'<thead><tr><th scope="col">Weeks →</th>{heads}</tr></thead>'
            f'<tbody>{"".join(body)}</tbody>'
            f'<tfoot><tr><th scope="row">All stores</th>{totals}</tr></tfoot></table>'
            '<p>Each row follows a different group of 50 stores. The bars count how many '
            'had alerts running in any one week of that period. Read down a column to add the three groups.</p></div>')


def code_cell():
    ex=json.loads((ROOT/'content/python/timeline.json').read_text(encoding='utf-8'))
    env={'world':world}
    with redirect_stdout(io.StringIO()) as buf:
        exec(compile(ex['code'],'<store-calendar>','exec'),env)
    output=buf.getvalue().rstrip()
    assert output==ex['expected'] and len(env['panel'])==4800
    notes=articles(ex['lines'],ex['code'])
    return ('<details class="week-cell"><summary>Reproduce both weeks in Python</summary>'
            '<p>Run <b>Shared setup</b> in any worked lab notebook. In a new cell, select the two reports '
            'and compute costs before checking the recorded costs.</p>'
            f'<div class="py-whole">{paint(ex["code"])}</div>'
            '<details><summary>Read each line</summary><dl>'
            f'{explain_lines(notes,ex["code"])}</dl></details>'
            f'<details><summary>Compare the output</summary>{printed(output)}'
            '<p>Read the flags first, then the list of shortage counts and the list of costs. '
            'If the final line is False, check which flag triggered your charge and whether the weeks stayed in order.</p>'
            '</details></details>')


def study_calendar(timeline):
    return (calendar()+
        '<p>Weeks 17–24 are the outcome weeks for the pilot and the voluntary study. '
        'Those same dates give the <em>before</em> period for the later rollout. '
        'Follow only the third row into weeks 25–32 to study the rollout.</p>'
        '<details class="case-dates"><summary>See which weeks each analysis uses</summary>'+timeline+
        '<p>The last forecast test covers weeks 14–16, before any store uses alerts. '
        'The pilot and voluntary studies use separate stores. Both groups still have active stores after week 24, '
        'even though those later weeks fall outside the two analyses.</p></details>'
        '<div class="py-guide case-sample"><details class="case-dates" id="week-25">'
        '<summary>Follow S101 across the start of rollout</summary>'
        '<p>The file labels S101 as a rollout adopter in both weeks. The weekly charge applies only '
        'when alerts actually run. Which column would you use to calculate cost?</p>'
        '<div class="warmup"><div class="warm-view"><table>'
        '<caption>S101 · One row per store-week</caption>'
        '<thead><tr><th scope="col">Week</th><th scope="col">offer</th><th scope="col">active</th>'
        '<th scope="col">Stockout product-days</th></tr></thead><tbody>'
        '<tr><th scope="row">24</th><td>1</td><td class="warm-focus"><strong>0</strong></td><td>23</td></tr>'
        '<tr><th scope="row">25</th><td>1</td><td class="warm-focus"><strong>1</strong></td><td>21</td></tr>'
        '</tbody></table></div></div>'
        '<p>Each week covers 140 product-days. '
        'Allow 6 currency units (CU) per shortage and 20 CU per week with alerts. '
        'Did the two fewer shortages pay for the service?</p>'
        '<details><summary>Check the two costs</summary>'
        '<p>In week 24, <code>active</code> is 0. Cost is 23 × 6 = 138 CU. '
        'In week 25 it is 1. Cost is 21 × 6 + 20 = 146 CU. The two fewer shortages save 12 CU '
        'against a 20 CU charge, so recorded cost rises by 8 CU before any extra labour.</p>'
        '<p><code>offer</code> is the group label. Using it to charge S101 would wrongly add 20 CU in week 24. '
        'Using it to forecast week 14 would import a future decision into an earlier forecast.</p>'
        '<p>Comparing two weeks at one store cannot tell us what alerts caused. To estimate that, we need '
        'a credible comparison for how its shortages would otherwise have changed.</p></details>'
        +code_cell()+'</details></div>')


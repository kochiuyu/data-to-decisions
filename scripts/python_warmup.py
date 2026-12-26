"""Two optional, independently runnable Python refreshers using four store-weeks.

The web activity and the starter notebook come from one source. Run every cell
during the build, match the inputs to the public CSV and derive the diagrams
from the values that the learner would see after running each instruction.
"""
from contextlib import redirect_stdout
import csv
import io
import json

from python_walkthrough import (ROOT, articles, esc, explain_lines, inline,
                                nbcode, paint, printed)


NAME = 'python-warmup.ipynb'
INTRO = ('Use four rows from the simulated case. You can follow the pictures and reveal the results on this page, '
         'or open the starter notebook in Jupyter. Select a code cell and press Shift + Enter to run it. '
         'Work from the top of either activity. It needs only pandas or NumPy and no separate data file.')
TRACKS = ('For filtering and grouping, take the first activity. For regression and matching, try the second. '
          'Stop at the end of either activity. The other starts from scratch.')
NEXT = (
    'In Lesson 9 you will use the same grouping idea on 400 weekly records. '
    'Each of the 50 stores contributes eight weeks, so there should be 50 store rows after grouping.',
    'In Lesson 9 you will compare 26 adopters with 24 possible matches on three characteristics. '
    'Keep track of all three dimensions, then add the squared gaps across the characteristics to get a 26 by 24 table of squared distances.'
)
GO = ('See 400 store-weeks become 50 store rows', 'Trace the 26 by 24 matching calculation')
STEPS = (1, 3)


def scenarios():
    return json.loads((ROOT/'content/python/warmup.json').read_text(encoding='utf-8'))


def verify_inputs():
    with (ROOT/'dist/assets/baseline.csv').open(encoding='utf-8-sig',newline='') as f:
        rows=sorted((r['store_id'],int(r['week']),int(r['stockout_days']),int(r['exposure']))
                    for r in csv.DictReader(f) if r['store_id'] in ('S001','S002') and int(r['week'])<=2)
    assert rows==[('S001',1,18,140),('S001',2,9,140),('S002',1,12,140),('S002',2,9,140)]
    return rows


def grid(caption, headings, rows, hot=(), totals=()):
    """Row and column headers carry the meaning even without colour or styling."""
    def entry(i,j,v):
        tag='td' if j else 'th'
        attrs=' scope="row"' if not j else ''
        if (i,j) in hot or i in totals:
            attrs+=' class="warm-focus"'
            v='<strong>'+esc(str(v))+'</strong>'
        else:
            v=esc(str(v))
        return f'<{tag}{attrs}>{v}</{tag}>'
    assert all(len(r)==len(headings) for r in rows)
    labels=''.join(f'<th scope="col">{esc(v)}</th>' for v in headings)
    body=''.join('<tr>'+''.join(entry(i,j,v) for j,v in enumerate(row))+'</tr>' for i,row in enumerate(rows))
    return (f'<div class="warm-view"><table><caption>{esc(caption)}</caption><thead><tr>{labels}</tr></thead>'
            f'<tbody>{body}</tbody></table></div>')


def scene(track, number, env, records):
    if track==0:
        data=env['reports']
        assert list(data.iloc[:,:4].itertuples(index=False,name=None))==records
        if number==1:
            return grid('One row for a store in a week', ['Row','Store','Week','Empty','Checks'],
                        [[k,*v] for k,v in enumerate(records)],totals=(2,))
        rates=[f'{r:.2f}%' for r in data['rate']]
        if number==2:
            return grid('From count to percentage', ['Row','Empty','Checks','Rate'],
                        [[i,r[2],r[3],rates[i]] for i,r in enumerate(records)],hot={(i,3) for i in range(4)})
        if number==3:
            return grid('One test per row', ['Row','Store','Week','Rate','> 10?'],
                        [[i,*r[:2],rates[i],env['over'][i]] for i,r in enumerate(records)],totals=(0,))
        if number==4:
            k=env['flagged']
            assert list(k.index)==[0] and list(data.index)==[0,1,2,3]
            assert data.loc[data['week']==2].index.tolist()==[1,3]
            return grid('Keep two fields from the qualifying row', ['Row','Store','Week'],
                        [[i,*r] for i,r in enumerate(k.to_numpy())],totals=(0,))
        if number==5:
            totals=env['totals']
            return grid('Both weeks contribute to a store', ['Store','Empty','Checks'],
                        [[s,f'{records[2*i][2]} + {records[2*i+1][2]} = {p["empty"]}',p['checks']]
                         for i,(s,p) in enumerate(totals.iterrows())],hot={(0,1),(1,1)})
        return grid('One decision per store', ['Store','Two weeks','Rate','> 10?'],
                    [[s,f'{v["empty"]} / {v["checks"]}',f'{env["rates"][s]:.2f}%',env['rates'][s]>10]
                     for s,v in env['totals'].iterrows()],hot={(0,2),(1,2)})
    m=env['M']
    assert m.tolist()==[[x[2] for x in records[:2]],[x[2] for x in records[2:]]]
    stores=['S001','S002']
    weeks=['Week 1','Week 2']
    if number==1:
        return grid('Start at row 1. Move to column 0.', ['Store','0 · Week 1','1 · Week 2'],
                    [[f'{i} · {name}',*m[i]] for i,name in enumerate(stores)],hot={(1,0),(1,1)})
    if number==2:
        return grid('Read across for stores and down for weeks', ['Store','Week 1','Week 2','Sum →'],
                    [[s,*m[i],env['by_store'][i]] for i,s in enumerate(stores)]+
                    [['Sum ↓',*env['by_week'],int(m.sum())]],hot={(0,3),(1,3)},totals=(2,))
    if number in (3,4):
        a,v,left,top,heading=((m,env['weighted'],stores,weeks,'Each row is a store') if number==3 else
                   (env['turned'],env['alternative'],weeks,stores,'Each row is now a week'))
        factors=env['weights']
        assert (a*factors).sum(axis=1).tolist()==v.tolist()
        return grid(heading, ['Row',*top,'Sum →'], [['Weight',*factors,'1.00']]+
                    [[label,*[f'{x:g} × {y:g}' for x,y in zip(a[i],factors)],v[i]] for i,label in enumerate(left)],
                    hot={(1,3),(2,3)},totals=(0,))
    if number==5:
        centres=env['centres']
        assert centres.shape==(2,1) and centres[1,0]==10.5
        return grid('Repeat each mean across its own row', ['Store','Week 1','Week 2','Sum →'],
                    [[s,*[f'{x} − {centres[i,0]:g}' for x in m[i]],f'{env["offsets"][i].sum():g}']
                     for i,s in enumerate(stores)],hot={(0,3),(1,3)})
    assert (m-env['flat'][:,None]).tolist()==env['offsets'].tolist()
    return grid('A flat vector subtracts by column here', ['Store','Week 1','Week 2','Sum →'],
                [[s,*[f'{x} − {y:g}' for x,y in zip(m[i],env['flat'])],f'{env["wrong"][i].sum():+g}']
                 for i,s in enumerate(stores)],hot={(0,3),(1,3)})


def produce(step, namespace):
    with redirect_stdout(io.StringIO()) as result:
        exec(compile(step['code'],'<'+step['title']+'>','exec'),namespace)
    actual=result.getvalue().rstrip()
    assert actual==step['expected'],(step['title'],actual,step['expected'])
    return actual


def code_help(step,notebook):
    notes=articles(step['lines'],step['code'])
    content=explain_lines(notes,step['code'],notebook)
    body=content if notebook else '<dl>'+content+'</dl>'
    return ('<details class="warm-lines"><summary>Read each line</summary>'+body+'</details>')


def compare(step,chart,result,notebook):
    answer=nbcode(result,True) if notebook else printed(result)
    return ('<details class="warm-answer"><summary>Compare the output with the picture</summary>'
            '<p><strong>Python prints</strong></p>'+answer+chart+
            f'<p>{inline(step["why"])}</p><p><b>Try it.</b> {inline(step["check"])}</p>'
            f'<details><summary>Check your reasoning</summary><p>{inline(step["answer"])}</p></details></details>')


def lesson(track,specification,records,cells):
    def markdown(key,body):
        cells.append(dict(cell_type='markdown',metadata={},source=body.splitlines(keepends=True),
                          id=f'warm-{track+1}-{key}'))
    ns={}
    document=[]
    blurb=(f'<p><b>{esc(specification["headline"])}</b></p><p>{esc(specification["description"])}</p>'
           '<p>Predict the result, then run each cell or reveal its saved output here. '
           'This activity starts with its own data and needs no separate file.</p>')
    if not track:
        seed=grid('The four reports, in product-days', ['Store','Week','Empty','Checks'],records)
    else:
        seed=grid('The same counts of empty product-days', ['Store','Week 1','Week 2'],
                  [[r[0],r[2],s[2]] for r,s in zip(records[::2],records[1::2])])
    name=esc(specification['name'])
    short=specification['id']
    markdown('start',f'## {track+1}. {name}\n\n{blurb}{seed}')
    document.append(f'<details id="{short}" class="py-split warm-task"><summary>{name}</summary>'
                    f'{blurb}<div class="warm-intro">{seed}</div>'
                    f'<div class="py-moves" hidden role="group" aria-label="{name}">'
                    '<button type="button" class="py-prev">Back</button><span class="py-count" role="status"></span>'
                    '<button type="button" class="py-next">Next</button>'
                    '<button type="button" class="py-all" aria-pressed="false">Show all</button></div>')
    for i,step in enumerate(specification['steps'],1):
        actual=produce(step,ns)
        pic=scene(track,i,ns,records)
        title=esc(step['title'])
        prompt=inline(step['ask'])
        code=step['code']
        markdown(f'ask-{i}',f'### {i}. {title}\n\n<p>{prompt}</p>')
        cells.append(dict(cell_type='code',source=code.splitlines(keepends=True),
                          id=f'warm-{track+1}-run-{i}',execution_count=None,metadata={},outputs=[]))
        markdown(f'read-{i}',code_help(step,True)+'\n\n'+compare(step,pic,actual,True))
        document.append(f'<div class="py-piece"><p><b>{i}. {title}</b></p><p>{prompt}</p>'
                        f'<div class="py-whole">{paint(code)}</div>'+code_help(step,False)+
                        compare(step,pic,actual,False)+'</div>')
    final=f'<p>{NEXT[track]}</p>'
    markdown('end',final)
    document[-1]=document[-1].removesuffix('</div>')
    document.append(f'<div class="warm-finish">{final}<p><a href="lesson-9-appendix.html#python-split-{STEPS[track]}">'
                    f'{GO[track]}</a></p></div></div></details>')
    return ''.join(document)


def trace_symbol(n,env):
    """Make a compact paper trail from the values of the original cell."""
    if n==1:
        values=list(zip(env['empty'],env['missing'],env['negative'],env['flag'],strict=True))
        rows=[[('Missing' if m else f'{v:g}'),str(m),str(k),str(f)] for v,m,k,f in values]
        return grid('Either test can flag the report',['Count','Missing?','< 0?','Flag?'],rows,
                    hot={(i,3) for i,(_,_,_,f) in enumerate(values) if f})
    if n==2:
        group=env['groups']
        visits=env['visits']
        return grid('At 12%, check each rate before counting',
                    ['Group','Rates (%)','> 12?','Count'],
                    [[label,', '.join(map(str,series)),', '.join('Yes' if x>12 else 'No' for x in series),
                      int(visits[12].loc[label])] for label,series in group],hot={(0,3),(1,3)})
    if n==3:
        return grid('Keep repeated draws in the average',['Draws','Rates (%)','Mean'],
                    [[', '.join(map(str,idx)),' + '.join(map(str,values)),f'{values.mean():g}%']
                     for idx,values in zip(env['draws'],env['samples'],strict=True)],hot={(0,2),(1,2)})
    if n==4:
        X,weights=env['X'],env['beta']
        return grid('Multiply across a row, then add',['Days','Start','Extra','Forecast'],
                    [[r[1],f'{r[0]} × {weights[0]}',f'{r[1]} × {weights[1]}',f'{v}%']
                     for r,v in zip(X,X@weights,strict=True)],hot={(0,3),(1,3)})
    if n==5:
        matrix,c=env['V'],env['c']
        terms=c[:,None]*matrix*c[None,:]
        assert terms.sum()==env['variance']
        return grid('Each off-diagonal 1.5 contributes to the variance',['Term','First','Second','Sum'],
                    [[name,*[f'{x:g}' for x in row],f'{row.sum():g}']
                     for name,row in zip(('First','Second'),terms,strict=True)]+
                    [['Total',*[f'{x:g}' for x in terms.sum(axis=0)],f'{terms.sum():g}']],
                    hot={(0,2),(1,1)})
    if n==6:
        table,select=env['demand'],env['who']
        return grid('Position 0 and the selected store are different',['Position','Store','Match?','Plan'],
                    [[i,t.store,str(select.loc[i]),'Missing' if env['pd'].isna(t.plan) else f'{t.plan:g}']
                     for i,t in table.iterrows()],totals=tuple(i for i,v in enumerate(select) if v))
    if n==7:
        chosen,rates=env['offered'],env['rates']
        return grid('Reverse the mask to see the comparison stores',['Offer?','Rate','Offered','Other'],
                    [['Yes' if d else 'No',f'{r}%',f'{r}%' if d else '·','·' if d else f'{r}%']
                     for d,r in zip(chosen,rates,strict=True)]+
                    [['Mean','',f'{rates[chosen].mean():g}%',f'{rates[~chosen].mean():g}%']],totals=(4,))
    if n==8:
        known=env['known']
        return grid('A parent can occur on two arrows',['Arrow','End in set?','Keep start'],
                    [[f'{a} → {b}','Yes' if b in known else 'No',a if b in known else '·']
                     for a,b in sorted(env['edges'])],
                    hot={(i,2) for i,(a,b) in enumerate(sorted(env['edges'])) if a not in known and b in known})
    if n==9:
        table=env['gap']**2
        picks=table.argmin(axis=1)
        return grid('Squared gaps by wait in days. Choose the first minimum in each row.',
                    ['Adopter',*[f'{b} day'+('s' if b!=1 else '') for b in env['b']]],
                    [[f'{value} days',*map(int,row)] for value,row in zip(env['a'],table,strict=True)],
                    hot={(i,int(k)+1) for i,k in enumerate(picks)})
    assert n==10
    return grid('Change in percentage points (pp) for each store',['Store','Before','After','Change'],
                [[k,f'{r[0]}%',f'{r[1]}%',f'{env["change"].loc[k]:+} pp']
                 for k,r in env['wide'].iterrows()],hot={(0,3),(1,3)})


def syntax_help():
    """Ten short cells. Each variation must work from a fresh start."""
    data=json.loads((ROOT/'content/python/symbols.json').read_text(encoding='utf8'))
    assert len(data)==10
    content=['<details class="py-help" id="python-symbols"><summary>What does this Python symbol do?</summary>',
             '<p>Choose the lesson you are working on. These tiny examples use invented numbers. '
             'Each runs by itself in a new notebook. Predict the output, then change one thing and run the cell again. '
             'You can also read both results here.</p>']
    for n,item in enumerate(data,1):
        code=item['code']
        before,after=item['change']
        assert code.count(before)==1
        changed=code.replace(before,after)
        ns={}
        result=produce(dict(item,title=f'example {n}'),ns)
        second=produce(dict(code=changed,title=f'change {n}',expected=item['after']),{})
        snippet=next(line for line in changed.splitlines() if after in line)
        label=item['label']
        command,question=label.split(' · ')
        content.append(
            f'<details id="symbol-{n}" class="py-help syntax-example">'
            f'<summary>Lesson {n} · <code>{esc(command)}</code><br>{esc(question)}</summary>'
            f'<p>{inline(item["focus"])}</p>'+paint(code)+code_help(item,False)+
            '<details class="syntax-result"><summary>Check the first output</summary>'+printed(result)+trace_symbol(n,ns)+
            f'<p>{inline(item["ask"])}</p>'
            '<details class="syntax-tweak"><summary>Check the change and its effect</summary>'
            '<p>Use this line in place of the original and run the whole cell again.</p>'
            f'<pre class="py-fragment"><code>{esc(snippet)}</code></pre>'
            +printed(second)+f'<p>{inline(item["why"])}</p></details></details></details>')
    return ''.join(content)+'</details>'


def warmup(write):
    records=verify_inputs()
    data=scenarios()
    cells=[dict(cell_type='markdown',id='warm-welcome',metadata={},
                source=['# Two stores, two weeks\n\n',INTRO+'\n\n',TRACKS+'\n\n',
                        'Before each cell, predict the result. Click **Read each line** for help. '
                        'After you run the cell, compare the output with the picture below it.\n\n',
                        'The short column names *store*, *empty* and *checks* stand for '
                        '*store_id*, *stockout_days* and *exposure* in the case data.'])]
    parts=[lesson(k,block,records,cells) for k,block in enumerate(data)]
    notebook=dict(cells=cells,metadata={'kernelspec':{'name':'python3','display_name':'Python 3','language':'python'},
                                       'language_info':{'name':'python'}},nbformat=4,nbformat_minor=5)
    write('assets/'+NAME,json.dumps(notebook,indent=2,ensure_ascii=False)+'\n')
    return ('<div class="py-guide warmup" id="start-small"><p><strong>Returning to Python?</strong> '
            'Try a short example on this page or in Jupyter. '
            f'<a href="assets/{NAME}" download>Download the starter notebook</a> '
            'or keep the <a href="assets/python-by-hand.pdf" download>two-page Python reference (PDF)</a> beside you.</p>'+
            ''.join(parts)+syntax_help()+'</div>')


"""Small comparisons from the experiment's actual three saved Python printouts."""
from ast import literal_eval
from html import escape as esc


def metric(n, option, text):
    """Return the estimate, printed label, companion value and optional interval."""
    lines=text.splitlines()
    first=lines[0].split()
    if n==1:
        store=literal_eval(lines[1])[0]
        rate=literal_eval(lines[2])[0]
        return int(lines[0]),lines[0],f'{store} · {rate:.2f}%',None
    if n==2:
        a,b=literal_eval(lines[0])
        assert a+b==int(lines[1])
        return a+b,lines[1],f'{a} / {b}',None
    if n==3:
        lo,hi=literal_eval(lines[1])
        centre=(lo+hi)/2
        assert abs(centre-11.5)<1e-6
        return centre,f'{centre:.2f}%',f'{lo:.2f} to {hi:.2f}',(lo,hi)
    if n==4:
        return float(first[1]),first[1],first[0]+'%',None
    if n==5:
        outside,city=literal_eval(lines[0])
        assert abs((city-outside)-float(lines[1]))<0.00101
        return float(lines[1]),lines[1],f'{outside:.3f} / {city:.3f}',None
    if n==6:
        count=int(first[1])
        assert int(first[0])==3*int(option['value'])
        assert round(count*100/(int(first[0])*140),2)==float(first[2])
        return count,str(count),first[2]+'%',None
    if n==7:
        lo,hi=literal_eval(text[text.index('['):])
        return float(first[0]),first[0],f'{lo:.2f} to {hi:.2f}',(lo,hi)
    if n==8:
        other=1-float(option['value'])
        return float(lines[1]),lines[1],f'{100*other:.0f}%',None
    if n==9:
        rows,cols=literal_eval(lines[0])
        assert rows in (2,50,400)
        return rows,str(rows),str(cols),None
    assert n==10
    return float(first[1]),first[1],first[0],None


def scale(value,limits,reading):
    """A shared linear scale. Keep every actual value visible as normal text."""
    low,high=reading['scale']
    def x(v):
        assert low<=v<=high,(reading['n'],v)
        return 100*(v-low)/(high-low)
    origin=x(reading.get('ref',0))
    end=x(value)
    if limits:
        left,right=map(x,limits)
        assert left<=end<=right
        style='range'
    else:
        left,right=sorted((origin,end))
        style='loss' if value<0 else 'gain'
    guide=(f'<span class="cmp-origin" style="left:{origin:.6f}%"></span>'
           if 'ref' in reading else '')
    return ('<span class="cmp-scale" aria-hidden="true">'
            f'<span class="cmp-mark {style}" style="left:{left:.6f}%;width:{right-left:.6f}%"></span>'
            f'{guide}<span class="cmp-end {style}" style="left:{end:.6f}%"></span></span>')


def comparison(choices,cases,reading,notebook):
    n=reading['n']
    heads=''.join(f'<th scope="col">{esc(label)}</th>' for label in reading['cols'])
    rows=[]
    for choice,(_,_,text,_) in zip(choices,cases):
        estimate,label,extra,interval=metric(n,choice,text)
        graph='' if notebook else scale(estimate,interval,reading)
        rows.append(f'<tr><th scope="row">{esc(choice["label"])}</th>'
                    f'<td>{esc(label)}{graph}</td><td>{esc(extra)}</td></tr>')
    low,high=reading['scale']
    caption=esc(reading['title'])
    note=reading['note']
    if notebook:
        description={1:'Eligible stores are counted out of six. The last column gives the lowest reported rate.',
                     2:'Flagged stores are counted out of 150. The last column gives the two group counts, long waits first.',
                     3:'Each interval uses the same 30 stores. The audit rate and both endpoints are in percent. Compare the lower endpoints with 10%.',
                     4:'Squared errors are added across all 150 stores and expressed in squared percentage points. Each line has its own intercept.',
                     6:'Counts are stockout product-days identified across three historical weeks. Each rate uses the monitored product-days on that list.',
                     7:'Read the estimate and its approximate 95% interval in currency units per store-week. A value below zero is a loss.',
                     8:'Both within-group gaps stay fixed. Only the proposed mix changes.',
                     9:'All three calculations start with 400 weekly reports. Count the rows before attaching store characteristics.',
                     10:'The extra gain and the remaining reduction are in points. Savings are in currency units per store-week.'}
        note=description.get(n,note)
    zero=''
    if 'ref' in reading:
        reference=reading['ref']
        percent=100*(reference-low)/(high-low)
        zero=f'<span class="cmp-reference" style="left:{percent:.6f}%">{reference}</span>'
    limit='' if notebook else (f'<tr aria-hidden="true"><td></td><td><span class="cmp-limits">'
                               f'<span>{low}</span>{zero}<span>{high}</span></span></td><td></td></tr>')
    return ('<div class="cmp-data">'
            f'<table><caption>{caption}</caption><thead><tr>{heads}</tr></thead>'
            f'<tbody>{"".join(rows)}</tbody>'+('<tfoot>'+limit+'</tfoot>' if limit else '')+'</table>'
            f'<p>{esc(note)}</p><p><b>{esc(reading["ask"])}</b></p>'
            f'<details><summary>Check your reasoning</summary><p>{esc(reading["answer"])}</p></details></div>')


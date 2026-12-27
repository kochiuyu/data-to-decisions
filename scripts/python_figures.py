"""Small illustrations made from objects in the running Python examples.

Keep one source for the website, the optional view of a code slide and the
SVG attached to the worked notebook. The class deck retains the entire code
cell as its default. Printing uses the view selected in class. The data stay fixed.
"""
from collections import Counter
from html import escape
from math import isclose
from statistics import mean

from learning_art import BLUE, GREEN, RUST, INK, MUTED, GRID, SKY, MINT, PEACH, PAPER, READINGS
from visual_cases import Comparison


class Steps(Comparison):
    """Focus a row without hiding earlier computations or changing values."""

    def __init__(self, name, description, height):
        super().__init__(name, 'Follow the Python operations in order', height)
        self.description = description

    def focus(self, key, label, y, height, caption, ink=GREEN):
        with self.option(key, label, self.description, caption):
            self.box(4, y, 592, height, 'none', 11, ink, 3)
            self.box(3, y+8, 7, height-16, ink, 3)

    def paper_svg(self):
        # On paper every stage is equally important. The focus outlines are
        # purely a way of following the changing caption in an active window.
        return self.svg().split('<g data-scene=', 1)[0] + '</svg>'


def group(d, key, **data):
    values = ''.join(' data-'+name.replace('_', '-')+'="'+escape(str(value))+'"'
                     for name, value in data.items())
    d.parts.append(f'<g data-item="{escape(key)}"{values}>')


def end(d):
    d.parts.append('</g>')


def check_lines(source, expected):
    lines = source.splitlines()
    for number, token in expected.items():
        assert token in lines[number-1], ('Update the Python diagram for line', number, token)


def profile(source, env):
    check_lines(source, {5: "['store_id','lead_days','urban']", 6: "validate='many_to_one'",
                         7: "joined['_merge'].eq('both').all()"})
    data, stores, result = env['clean'], env['stores'], env['joined']
    sid = 'S001'
    pair = data.loc[(data.store_id == sid) & (data.week <= 2)].sort_values('week')
    counts = pair.stockout_days.astype(int).tolist()
    lead = int(stores.loc[stores.store_id == sid, 'lead_days'].item())
    assert counts == [18, 9] and lead == 4
    assert len(data) == len(result) == 1200 and len(stores) == stores.store_id.nunique() == 150
    assert result['_merge'].eq('both').all()
    assert result.loc[result.store_id == sid, 'lead_days'].eq(lead).all()
    d = Steps('join-profile', 'Two weekly rows for S001 have 18 and 9 stockout product-days. '
              'A single store profile supplies a four-day delivery time to both. The joined '
              'table still has one row per store-week. All 1,200 rows found a profile.', 368)
    d.label(300, 37, 'S001 · stockout product-days', 27, BLUE, weight=700)
    for i, (x, count) in enumerate(zip((150, 450), counts), 1):
        group(d, 'report', week=i, count=count)
        d.band(x-122, 52, 244, f'Week {i}  ·  {count}', SKY, BLUE, 26, 49)
        d.arrow(x, 110, x, 248, BLUE, 3)
        end(d)
    group(d, 'profile', store=sid, days=lead)
    d.box(183, 132, 234, 91, PEACH)
    d.label(300, 162, 'S001 · delivery', 25, RUST, weight=700)
    d.label(300, 207, f'{lead} days', 31, RUST, weight=700)
    d.arrow(182, 179, 151, 179, RUST)
    d.arrow(418, 179, 449, 179, RUST)
    end(d)
    for i, (x, count) in enumerate(zip((150, 450), counts), 1):
        group(d, 'joined', week=i, count=count, days=lead)
        d.box(x-122, 255, 244, 93, MINT)
        d.label(x, 286, f'Week {i}  ·  {count}', 25, GREEN)
        d.label(x, 330, f'Delivery  {lead} days', 25, INK)
        end(d)
    d.focus('reports', 'Reports', 5, 106,
            'Line 6 starts with the 1,200 reports in the table called clean. These are two of S001’s eight reports.')
    d.focus('lookup', 'Profile', 122, 111,
            'Line 5 gives each store one profile. Line 6 checks that the same ID cannot appear twice on that side.')
    d.focus('joined', 'Joined', 244, 118,
            'Line 7 checks both the 1,200 rows and the match status. A left join can keep a row even if its profile is missing.')
    return d


def store_mean(source, env):
    check_lines(source, {4: '.size().eq(8).all()', 5: '.stockout_rate.mean().reset_index()',
                         7: "validate='one_to_one'"})
    weekly = env['l9_post']
    groups = weekly.groupby(['store_id','offer']).stockout_rate
    rates = groups.mean()
    table = rates.reset_index()
    sid, status = 'S051', 0
    subset = weekly.loc[weekly.store_id == sid].sort_values('week')
    assert len(weekly) == 400 and groups.ngroups == 50 and groups.size().eq(8).all()
    assert list(subset.week) == list(range(17,25)) and subset.offer.eq(0).all()
    assert table.shape == (50,3) and table.offer.sum() == 26 and env['l9_v'].shape == (50,6)
    rate = rates.loc[sid,status]
    assert isclose(rate, 100*142/1120)
    assert table.loc[0,'store_id'] == sid and rate == table.loc[0,'stockout_rate']
    d = Steps('group-mean', 'Line 5 starts with 400 reports. S051 has eight weekly rates '
              'and did not adopt. Its group mean is 12.68%. Before reset_index the store '
              'and adoption status label the mean. Afterwards both are columns in a table '
              'of 50 rows. The mean stays the same.', 385)
    d.label(300, 37, 'S051 · weekly rates in weeks 17–24', 26, BLUE, weight=700)
    for i, report in enumerate(subset.itertuples()):
        x, y = 24 + 141*(i % 4), 51 + 51*(i // 4)
        group(d, 'week', week=report.week, rate=report.stockout_rate)
        d.band(x, y, 129, f'{report.stockout_rate:.2f}%', SKY, BLUE, 25, 43)
        end(d)
    d.arrow(300, 151, 300, 175, GREEN)
    group(d, 'average', groups=groups.ngroups, value=rate)
    d.label(151, 207, 'Group label', 25, RUST)
    d.label(450, 207, 'Mean rate', 25, GREEN)
    d.band(28, 218, 243, '(S051, 0)', PEACH, RUST, 26, 46)
    d.arrow(280, 241, 319, 241)
    d.band(330, 218, 243, f'{rate:.2f}%', MINT, GREEN, 26, 46)
    end(d)
    d.arrow(300, 270, 300, 292, GREEN)
    group(d, 'columns', rows=len(table), columns=len(table.columns))
    for x, name, cell in ((64, 'Row', '0'), (191, 'store_id', sid),
                          (317, 'offer', str(status)), (473, 'stockout_rate', f'{rate:.2f}%')):
        d.label(x, 321, name, 24, MUTED if name=='Row' else INK)
        d.label(x, 364, cell, 27, MUTED if name=='Row' else GREEN, weight=700)
    d.line(30, 333, 570, 333)
    end(d)
    d.focus('group', 'groupby', 5, 149,
            'Line 5 makes 50 groups from 400 reports. Each store keeps its adoption status for all eight weeks.')
    d.focus('average', 'mean', 174, 98,
            'Average the eight rates before rounding. The 0 in (S051, 0) means this store did not adopt.')
    d.focus('columns', 'reset_index', 293, 87,
            'The labels become columns. Row 0 is a new row number. The table has 50 rows and three columns before line 7 adds three more.')
    return d


def match(source, env):
    check_lines(source, {4: '.sum(axis=2)', 5: '.argmin(axis=1)', 6: 'l9_ct.index[j]',
                         7: 'l9_y[j]-l9_y[i]'})
    v, tr, ct = env['l9_v'], env['l9_tr'], env['l9_ct']
    r = tr.index.get_loc(v.index[v.store_id == 'S056'][0])
    distances = env['l9_dist'][r]
    position = int(env['l9_nearest'][r])
    i, j = int(tr.index[r]), int(ct.index[position])
    assert len(distances) == 24 and distances[position] == distances.min()
    assert (r,position,i,j) == (2,8,5,13) and env['l9_pairs'][r] == (i,j)
    assert v.loc[j,'store_id'] == 'S064' and v.loc[position,'store_id'] == 'S059'
    gap = env['l9_y'][j] - env['l9_y'][i]
    assert isclose(gap, .625)
    d = Steps('match-index', 'For adopter S056 the smallest squared distance among 24 '
              'controls is 0.107, at position 8 counting from zero. The control there '
              'is S064, row 13 in the full table. Its rate exceeds the rate of S056, '
              'row 5, by 0.625 percentage points.', 368)
    d.label(300, 37, 'S056 · three of 24 controls', 27, BLUE, weight=700)
    for y, label in ((83,'Position'),(125,'Distance²'),(198,'Row label'),(240,'Control')):
        d.label(27, y, label, 25, INK, 'start')
    for k in range(position-1, position+2):
        x = 364 + 141*(k-position)
        active = k == position
        ink = GREEN if active else MUTED
        group(d, 'candidate', position=k, label=ct.index[k], distance=distances[k])
        if active:
            d.box(x-61, 49, 122, 87, MINT)
            d.box(x-61, 167, 122, 87, MINT)
        d.label(x, 84, k, 28, ink, weight=700)
        d.label(x, 125, f'{distances[k]:.3f}', 26, ink)
        d.arrow(x, 140, x, 164, GREEN if active else GRID, 4 if active else 2)
        d.label(x, 199, ct.index[k], 28, ink, weight=700)
        d.label(x, 240, ct.iloc[k].store_id, 26, ink)
        end(d)
    group(d, 'contrast', adopter=i, control=j, value=gap)
    d.label(300, 303, 'S064 (row 13)  minus  S056 (row 5)', 25, INK)
    d.label(300, 347, f'Rate difference  +{gap:.3f} points', 28, GREEN, weight=700)
    end(d)
    d.focus('minimum', 'argmin', 5, 137,
            'Line 5 finds the smallest of 24 squared distances. Python calls the first position 0, so position 8 is the ninth entry.')
    d.focus('labels', 'index', 162, 99,
            'Line 6 looks up position 8 in the filtered controls. Its original row label is 13. Row 8 in the full table would give S059.')
    d.focus('pair', 'Rates', 269, 93,
            'Line 7 subtracts the adopter’s rate from its control’s rate. This pair’s gap of 0.625 points is one of 26 gaps we average.')
    return d


def weights(source, env):
    check_lines(source, {5: '<=l9_caliper', 6: 'l9_ps_pairs.append',
                         7: 'l9_used =', 8: 'for i,j in l9_ps_pairs'})
    used, kept = env['l9_used'], env['l9_kept']
    y = env['l9_y']
    counts = Counter(used)
    slots = sorted(counts, key=lambda k: (-counts[k], k))
    ids = [env['l9_v'].loc[k, 'store_id'] for k in slots]
    assert len(used) == len(kept) == 19 and len(slots) == 10
    assert all(s.startswith('S0') for s in ids) and ids[0] == 'S052' and counts[slots[0]] == 4
    d = Comparison('control-weights', 'Count one contribution per match or per distinct control', 370)
    d.label(300, 34, 'Uses of each control', 27, INK, weight=700)
    for col, sid in enumerate(ids):
        x = 48 + 56*col
        d.label(x, 226, sid[2:], 25, BLUE if col else RUST, weight=700)
    d.line(20, 194, 580, 194, MUTED)
    d.label(300, 260, 'Store IDs · 52 stands for S052', 24, MUTED)
    for mode, keys, tab, title, caption in (
        ('pairs', used, '19 matches', 'The matched calculation',
         'Line 8 gives each pair one place in the average. S052 supplies four of the 19 control rates.'),
        ('unique', slots, '10 controls', 'Counting each control once',
         'Unlike line 8, this comparison counts each control once. S052 gets one vote in ten. The adopter mean stays fixed.'),
    ):
        used_now = Counter(keys)
        control = float(mean(float(y[j]) for j in keys))
        treated = float(mean(float(y[i]) for i in kept))
        result = control-treated
        if mode == 'pairs':
            assert isclose(result, env['l9_ps'])
        desc = (f'{title}. Each square is one contribution. The ten controls in order are ' +
                ', '.join(f'{sid} with {used_now[k]}' for sid, k in zip(ids,slots)) +
                f'. Mean control rate {control:.4f}% minus adopter rate {treated:.4f}% '
                f'gives {result:.2f} percentage points, rounded.')
        with d.option(mode, tab, desc, caption):
            for col, (k,sid) in enumerate(zip(slots, ids)):
                x = 48 + 56*col
                group(d, 'control', store=sid, uses=used_now[k])
                ink = BLUE if col else RUST
                for q in range(used_now[k]):
                    d.square(x, 174-q*31, 26, ink)
                d.label(x, 148-(used_now[k]-1)*31, used_now[k], 25, ink, weight=700)
                end(d)
            group(d, 'estimate', controls=control, adopters=treated, points=result)
            d.box(8, 273, 584, 90, MINT if mode=='pairs' else PEACH)
            ink = GREEN if mode=='pairs' else RUST
            for x, title, value in (
                    (101, 'Controls', f'{control:.4f}%'),
                    (295, 'Adopters', f'{treated:.4f}%'),
                    (496, 'Gap', f'{result:.2f} points')):
                d.label(x, 305, title, 24, INK)
                d.label(x, 346, value, 25, ink, weight=700)
            d.label(199, 346, '−', 28, ink)
            d.label(388, 346, '≈', 28, ink)
            end(d)
    return d


def area_share(source, env):
    """Keep the scale fixed so two adjacent areas can be compared to one."""
    check_lines(source, {4:'np.histogram(rates, edges)',5:'len(rates)*width',7:'density*np.diff(edges)'})
    rates = env['rates']
    n = len(rates)
    assert n==150 and sum(8<=r<12 for r in rates)==59
    d = Comparison('area-share','Choose the width of each histogram bar in percentage points',376)
    d.label(300,32,'Stockout rates · density per point',26,INK,weight=700)
    base, scale = 259, 1250
    for label in (0,.05,.10,.15):
        at = base-scale*label
        d.label(82 if label else 64,at+8,'0' if not label else f'{label:.2f}',24,MUTED,'end')
        d.line(96,at,558,at,GRID if label else MUTED)
    for val in (8,10,12):
        x = 96+(val-8)*115.5
        d.line(x,base,x,base+6,MUTED)
        d.label(x,base+36,f'{val}%',25,MUTED)
    for width, caption in (
            (2,'Line 5 divides each count by 150 stores and a width of 2. Each bar’s area gives its share of the stores.'),
            (4,'One wider bar covers the same stores. Its height is 59 ÷ (150 × 4). Multiply by 4 to recover the share.')):
        starts = list(range(8,12,width))
        counts = [sum(int(a<=r<a+width) for r in rates) for a in starts]
        assert counts==([17,42] if width==2 else [59])
        parts = [f'{count} stores from {a}% up to but excluding {a+width}%, height {count/(n*width):.4f}'
                 for count,a in zip(counts,starts)]
        description = (f'Histogram of baseline stockout rates, bars {width} points wide. '+
                       '. '.join(parts)+'. Together they cover 59 of 150 stores, or 39.3%.')
        with d.option('width-'+str(width),f'{width} points wide',description,caption):
            for pos, (start,count) in enumerate(zip(starts,counts)):
                density = count/(n*width)
                w, h = 115.5*width, scale*density
                x, y = 96+pos*w, base-h
                ink, fill = (BLUE,SKY) if pos==0 and width==2 else (GREEN,MINT)
                group(d,'bar', start=start, end=start+width, count=count, density=density)
                d.box(x,y,w,h,fill,0,ink,2.4)
                d.box(x+w/2-56,y-37,112,32,PAPER,0)
                d.label(x+w/2,y-12,f'{density:.4f}',25,ink,weight=700)
                d.label(x+w/2,y+h/2+9,f'{count} stores',25,ink)
                end(d)
    d.band(18,315,564,'Area  =  59 ÷ 150  ≈  39.3%',MINT,GREEN,26,52)
    return d


def above_target(source, env):
    """One borderline store changes the count by one, not by ten percent."""
    from math import sqrt
    check_lines(source,{3:'np.mean(audit>10)',5:'centre =',6:'half ='})
    observed = env['audit']
    assert len(observed)==30 and (observed==10).sum()==1
    z = env['z']
    d=Comparison('above-target','Which stores count as missing the target?',398)
    d.label(300,34,'Three stores · 140 product-days each',25,INK,weight=700)
    columns=(241,379,517)
    d.label(23,81,'Stockouts',25,MUTED,'start')
    d.label(23,124,'Store rate',25,MUTED,'start')
    d.label(23,171,'Count it?',25,MUTED,'start')
    for x,count in zip(columns,(13,14,15)):
        rate = 100*count/140
        assert any(isclose(value,rate) for value in observed)
        if count==14:
            d.box(x-66,49,132,138,PEACH)
        d.label(x,82,count,26,RUST if count==14 else BLUE,weight=700)
        d.label(x,124,f'{rate:.2f}%',25,INK)
    d.line(18,195,582,195,GRID)
    d.label(300,269,'95% Wilson interval',24,MUTED)
    for strict, label in [(True,'Above 10%'),(False,'10% or more')]:
        included = observed>10 if strict else observed>=10
        k,n = int(included.sum()),len(observed)
        phat = k/n
        centre = (k+z**2/2)/(n+z**2)
        half = z*sqrt(k*(n-k)/n+z**2/4)/(n+z**2)
        lo,hi = centre-half,centre+half
        if strict:
            assert isclose(env['centre'],centre) and isclose(env['half'],half)
        message = ('The > sign on line 3 means strictly above 10%. The store with exactly 14 stockouts contributes a zero.'
                   if strict else 'What if the rule were >= rather than >? One more store would count. The share would rise by 1/30, about 3.33 points.')
        desc = (f'{label}. With 140 checks, 13 stockouts give a no, 14 give a '
                f'{"no" if strict else "yes"} and 15 give a yes. Across the sample '
                f'{k} of {n} stores meet this rule, or {phat:.1%}. The 95% Wilson '
                f'interval for the share extends from {lo:.1%} to {hi:.1%}.')
        with d.option('above' if strict else 'at-least', label, desc, message):
            group(d,'share', count=k, low=lo, high=hi)
            for x, flag in zip(columns, (False,not strict,True)):
                d.label(x,171,'Yes' if flag else 'No',26,GREEN if flag else MUTED,weight=700)
            d.label(300,232,f'{k} of {n} stores  ·  {phat:.1%}',28,GREEN,weight=700)
            left,right,point = (57+486*p for p in (lo,hi,phat))
            d.line(57,330,543,330,GRID,3)
            for x in [57,300,543]:
                d.line(x,321,x,340,MUTED,2)
            d.line(left,330,right,330,GREEN,6)
            for x,p in [(left,lo),(right,hi)]:
                d.line(x,318,x,342,GREEN,4)
                d.label(x,304,f'{p:.1%}',24,GREEN,'end' if p==lo else 'start',weight=700)
            d.dot(point,330,10,BLUE,PAPER,2)
            d.label(57,373,'0%',24,MUTED)
            d.label(300,373,'50%',24,MUTED)
            d.label(543,373,'100%',24,MUTED)
            end(d)
    return d


def number(v, digits=3):
    """Use the mathematical minus sign and avoid a distracting minus zero."""
    return f'{v if v else 0:.{digits}f}'.replace('-', '−')


def hinge(source, env):
    """Read the dot product vertically, then add across the bottom."""
    check_lines(source, {2:'np.maximum(z-1,0)',3:'lstsq(design,y',4:'design@spline_coef'})
    coef = env['spline_coef']
    assert len(coef)==3 and min(env['dx'])<105<115<max(env['dx'])
    d = Comparison('hinge-switch','Choose a demand index for a new store',390)
    for x,title in zip((101,300,499),('Constant','z','max(z−1, 0)')):
        d.label(x,88,title,25,MUTED)
    for idx, demand in enumerate((115,110,105)):
        z = (demand-100)/10
        h = max(z-1,0)
        terms = [1,z,h]
        products = [a*b for a,b in zip(terms,coef)]
        rate = sum(products)
        desc = (f'Demand {demand} gives z of {z:.1f} and a hinge of {h:.1f}. '
                f'Multiply the row 1, {z:.1f}, {h:.1f} by the coefficients in order. '
                f'The three contributions are {number(products[0],4)}, {number(products[1],4)} '
                f'and {number(products[2],4)}. Their sum predicts a stockout rate of {rate:.3f}%.')
        caption = ('At 115 the hinge contributes half of −0.964, or about −0.482 points. Add across the bottom to predict the rate.',
                   'At 110 the hinge is exactly zero. Both pieces of the fitted line meet here at the same rate.',
                   'At 105, z − 1 is −0.5. Line 2 keeps the larger of −0.5 and zero, so this column adds nothing.')[idx]
        with d.option(str(demand),f'Index {demand}',desc,caption):
            d.label(300,37,f'z = ({demand} − 100) ÷ 10 = {z:.1f}',27,INK,weight=700)
            for j,(x,value,b,total) in enumerate(zip((101,300,499),terms,coef,products)):
                group(d,'term', column=j, value=value, factor=b, product=total)
                ink,fill = (RUST,PEACH) if j==2 else (BLUE,SKY)
                d.box(x-86,101,172,146,fill)
                d.label(x,136,'1' if j==0 else number(value,1),28,ink,weight=700)
                d.label(x,181,f'× {number(b,5)}',24,ink)
                d.line(x-68,197,x+68,197,ink,2)
                d.label(x,232,'≈ '+number(total,4) if total else '0.0000',25,ink,weight=700)
                d.arrow(x,255,x,292,MUTED,2.5)
                end(d)
            group(d,'sum', rate=rate)
            d.band(13,303,574,f'Fitted stockout rate  ≈  {rate:.3f}%',MINT,GREEN,27,68)
            end(d)
    return d


def moving_zero(source, env):
    """Two positions on aligned rulers describe one unchanged comparison."""
    check_lines(source, {2:'(x-3)*u', 4:'np.allclose(C@bc,fitted)',7:'lead]); value = c@b'})
    b, bc = env['b'], env['bc']
    assert isclose(b[2]+3*b[5],bc[2]) and isclose(b[5],bc[5])
    assert set(env['x'])=={2,3,4,5}
    d = Comparison('moving-zero','Choose the same delivery time on both scales',385)
    d.label(18,36,'Wait in days',25,BLUE,'start',700)
    d.label(18,83,'Wait − 3',25,GREEN,'start',700)
    d.label(300,152,'Fitted urban gap · percentage points',25,INK,weight=700)
    for index, days in enumerate((3,2,5)):
        value = b[2]+days*b[5]
        shift = days-3
        assert isclose(value,env['contrasts'][days-2][1])
        assert isclose(value,bc[2]+shift*bc[5])
        caption = ('Read straight down. A three-day wait is zero on the second scale. Its urban gap is the new coefficient, 1.682 points.',
                   'Two days is one day below the new zero. Subtract one slope difference from the three-day gap.',
                   'Five days is two days above the new zero. Add two slope differences to the three-day gap.')[index]
        desc = (f'The observed delivery times of 2, 3, 4 and 5 days become −1, 0, 1 and 2. '
                f'{days} days lines up with {shift}. Starting at zero days or starting at three days '
                f'gives the same urban minus nonurban gap of {value:.3f} percentage points.')
        with d.option(f'd{days}',f'{days} days',desc,caption):
            for k in range(2,6):
                x = 236+101*(k-2)
                if k==days:
                    d.box(x-40,7,80,95,MINT,8,GREEN,2.4)
                for y,c,q in [(36,BLUE,k),(83,GREEN,k-3)]:
                    d.label(x,y,number(q,0),26,c,weight=700 if k==days else 500)
            for y,base,factor,label,ink,fill in [(202,b[2],days,'Original',BLUE,SKY),
                                                  (271,bc[2],shift,'Centred',GREEN,MINT)]:
                group(d,'gap',days=days,origin=days-factor,offset=factor,base=base,rate=value)
                d.box(13,y-34,574,54,fill)
                d.label(30,y,label,25,ink,'start')
                sign = '−' if factor<0 else '+'
                d.label(378,y,f'{base:.5f} {sign} {abs(factor)} × {b[5]:.5f}',25,ink,weight=700)
                end(d)
            d.label(300,349,f'Both give about {value:.3f} points',27,GREEN,weight=700)
    return d


def soft_threshold(source, env):
    """Separate subtracting a penalty from clipping the result at zero."""
    check_lines(source, {2:'centered_y = 2*z',5:'np.mean(z*centered_y)',
                         6:'np.sign(covariance)*max(abs(covariance)-alpha,0)'})
    signal = float(env['covariance'])
    assert isclose(signal,2)
    curve = env['soft_coefficients']
    assert len(curve)==5
    d = Comparison('soft-threshold','Set the penalty for one standardised predictor',383)
    x = lambda value: 222+156*value
    for y in (129,266):
        d.line(x(0),y-22,x(0),y+12,RUST,2.5)
        d.line(x(-1),y,x(2),y,MUTED)
        for k in (-1,0,1,2):
            d.line(x(k),y-6,x(k),y+6,MUTED)
            d.label(x(k),y+37,number(k,0),24,MUTED,halo=True)
    for index, a in ((1,.5),(3,2),(4,3)):
        raw = abs(signal)-a
        result = float(curve[index])
        assert isclose(max(0,raw),result)
        desc = (f'One predictor with signal +2. A penalty of {a} leaves {number(raw,1)} after subtraction. '
                f'The second line keeps the larger of that number and zero. The coefficient is {result:.1f}.')
        comment = {1:'All four products on line 5 equal 2. A penalty of 0.5 removes 0.5 and leaves a positive coefficient of 1.5.',
                   3:'The penalty matches the whole signal. Zero is the best coefficient for this one-predictor example.',
                   4:'Subtraction gives −1. Line 6 keeps zero because a magnitude cannot be negative. The slope cannot flip sign this way.'}[index]
        with d.option('p'+str(index),f'α = {a}',desc,comment):
            group(d,'shrink', penalty=a, raw=raw, coefficient=result)
            d.label(300,34,f'Signal +2  ·  penalty {a}',27,INK,weight=700)
            d.label(300,92,f'2 − {a} = {number(raw,1)}',25,BLUE,weight=700)
            d.arrow(x(2),129,x(raw)+11,129,BLUE,4,12)
            d.dot(x(2),129,7,PAPER,BLUE,3)
            d.dot(x(raw),129,10,BLUE)
            d.label(300,226,f'Keep the larger of {number(raw,1)} and 0',25,GREEN,weight=700)
            if raw<0:
                d.arrow(x(raw),266,x(0)-10,266,RUST,4,12)
            d.dot(x(result),266,11,GREEN,PAPER,2)
            d.band(30,322,540,f'Coefficient = {result:.1f}',MINT,GREEN,27,52)
            end(d)
    return d


def counting_weeks(source, env):
    """Show the cost decision lost by counting repeated weeks as new stores."""
    from math import sqrt
    check_lines(source,{3:'groupby',6:'var(ddof=1)',7:'v0/25+v1/25',10:'pilot_interval ='})
    panel = env['panel']
    assert len(panel)==400 and env['stores'].shape[0]==50
    assert len(env['control'])==len(env['offered'])==25
    summaries=panel.groupby('offer').stockout_rate.agg(['mean','var','size'])
    assert summaries['size'].eq(200).all()
    delta = env['reduction']
    assert isclose(summaries.loc[0,'mean']-summaries.loc[1,'mean'],delta)
    # Deliberately flawed alternative. This is the calculation the learner
    # should reject. The released interval uses the 50 assigned units.
    v = summaries['var']/summaries['size']
    df = v.sum()**2 / (v**2/(summaries['size']-1)).sum()
    wrong = sqrt(v.sum())
    h = env['t'].ppf(.975,df)*wrong
    target = 20/8.4
    readings = [('Use 50 stores',env['se'],*env['pilot_interval'],GREEN),
                ('Mistake · treat 400 rows as independent',wrong,delta-h,delta+h,RUST)]
    assert readings[0][2]<target<readings[1][2]
    alt = (f'Stockout reduction of {delta:.3f} points in both calculations. '
           f'Using 50 store averages gives a 95% interval from {readings[0][2]:.3f} to {readings[0][3]:.3f}, '
           f'including the break-even value of {target:.3f}. Counting 400 rows as independent '
           f'would give a misleading interval from {delta-h:.3f} to {delta+h:.3f}.')
    d = Steps('counting-weeks',alt,392)
    xpos = lambda effect: 60+160*(effect-2)
    d.label(300,33,'Reduction · 95% intervals in points',25,INK,weight=700)
    d.label(318,72,f'Break-even point  ≈  {target:.3f}',24,BLUE,weight=700)
    d.line(xpos(target),51,xpos(target),76,BLUE,3,'6 5')
    for index,(title,se,left,right,ink) in enumerate(readings):
        y=167+149*index
        group(d,'interval',units=(50,400)[index],low=left,high=right,se=se,estimate=delta)
        d.label(300,y-39,title,25,ink,weight=700,halo=True)
        d.line(xpos(2),y,xpos(5),y,GRID)
        d.line(xpos(target),y-29,xpos(target),y+19,BLUE,2.5,'6 5')
        d.line(xpos(left),y,xpos(right),y,ink,5,'9 7' if index else '')
        for value in (left,right):
            d.line(xpos(value),y-11,xpos(value),y+11,ink,3.5)
            d.label(xpos(value),y+43,f'{value:.3f}',24,ink,weight=700,halo=True)
        d.dot(xpos(delta),y,10,ink,PAPER,2)
        d.label(xpos(delta),y+43,f'{delta:.3f}',24,INK,weight=700)
        end(d)
    d.focus('stores','Store averages',94,136,
            'With 25 stores per group the standard error is 0.562 points. The interval includes break-even, so a small loss is plausible.')
    d.focus('rows','Common error',243,136,
            'If we ignored the common assignment of eight reports, the standard error would look like 0.321 points. That hides the risk of a loss.',RUST)
    return d


def reversed_slope(source, env):
    """Arrows are signed arithmetic, never a claim that T changes X."""
    check_lines(source, {2:'l8_sorting = .5/l8_var_t',3:'l8_short = 1-5*l8_sorting'})
    sorting = env['l8_sorting']
    assert isclose(sorting,.4) and isclose(env['l8_short'],1-5*sorting)
    d = Comparison('reversed-slope','Set the coefficient of X in the outcome equation',383)
    axis = lambda x: 300+218*x
    d.label(300,37,'At fixed X, a unit of T adds 1 to Y',26,INK,weight=700)
    for y in [80,228]:
        d.line(axis(-1),y,axis(1),y,GRID,3)
        for x,label in ((-1,'−1'),(0,'0'),(1,'+1')):
            d.line(axis(x),y-7,axis(x),y+7,MUTED,2)
            d.label(axis(x),y+39,label,24,MUTED)
    d.dot(axis(0),80,8,BLUE)
    d.arrow(axis(0),80,axis(1),80,BLUE,5,16)
    for index,(amount,caption) in enumerate((
            (5,'Higher T comes with higher X in a simple comparison. The −2 contribution outweighs +1. The fitted association is negative.'),
            (2.5,'Suppose X has slope −2.5. Subtract 2.5 × 0.4 from 1. The simple slope is zero. The fixed-X effect remains +1.'),
            (2,'Suppose X has slope −2. Subtract 2 × 0.4 from 1. The simple slope is +0.2. The fixed-X effect remains +1.'))):
        effect = -amount
        extra = effect*sorting
        short = 1+extra
        label = '−'+str(amount)
        value = ('+' if short>0 else '')+number(short,1)
        alt = (f'At fixed X an extra unit of T adds 1 to Y. When X is omitted, one unit '
               f'more T predicts {sorting} more X. X contributes {label} times {sorting}, or '
               f'{number(extra,1)}, to the slope. The unadjusted slope is {value}.')
        with d.option(f'x{index}',f'X slope {label}',alt,caption):
            group(d,'comparison',slope=effect,delta_x=sorting,contribution=extra,total=short)
            d.label(300,180,f'X contributes {label} × {sorting} = {number(extra,1)}',25,RUST,weight=700)
            d.dot(axis(1),228,8,RUST)
            d.arrow(axis(1),228,axis(short),228,RUST,5,16)
            d.band(15,302,570,f'Without X, 1 − {abs(extra):.1f} = {value}',MINT,GREEN,26,62)
            end(d)
    return d


def cluster_score(source, env):
    """Isolate just one cell of the matrix calculation for two real stores."""
    check_lines(source, {2:'l10_resid =',5:'l10_X[l10_idx].T@l10_resid[l10_idx]',
                         6:'np.outer(l10_score,l10_score)'})
    periods, X, residual = env['l10_periods'], env['l10_X'], env['l10_resid']
    d = Comparison('cluster-score','Compare stores with different residual signs',399)
    for i, sid in enumerate(['S101','S114']):
        pair = periods.loc[periods.store_id==sid].sort_values('after')
        idx = pair.index
        assert pair.after.tolist()==[0,1] and idx.tolist()==([0,1] if not i else [26,27])
        actual = pair.stockout_rate.to_numpy()
        fitted = X[idx]@env['l10_beta']
        errors = residual[idx]
        assert all(isclose(y-p,r) for y,p,r in zip(actual,fitted,errors))
        first = (X[idx].T@errors)[0]
        assert all(X[idx,0]==1) and isclose(first,sum(errors))
        together,separate = first**2,errors@errors
        assert isclose(together-separate,2*errors[0]*errors[1])
        caption = ('Both errors are negative. Squaring their sum adds twice their product, a positive amount.',
                   'The errors have opposite signs. They partly cancel if we add before squaring.')[i]
        desc = (f'{sid}. Subtract fitted from observed in each period. The two residuals are '
                f'{number(errors[0],5)} and {number(errors[1],5)} points. Their sum is '
                f'{number(first,5)}. Squaring the sum gives {together:.4f} for the first diagonal entry. '
                f'Adding the squares separately would give {separate:.4f}.')
        with d.option(sid.lower(),sid,desc,caption):
            group(d,'cluster',store=sid,first=first,combined=together,split=separate)
            d.label(300,32,f'{sid}  ·  observed minus fitted',26,INK,weight=700)
            for x,label,y,p,r in zip((153,447),('Before','After'),actual,fitted,errors):
                d.box(x-140,48,280,128,SKY,9)
                d.label(x,81,label,24,BLUE,weight=700)
                d.label(x,121,f'{y:.5f} − {p:.5f}',24,INK)
                d.label(x,162,f'≈ {number(r,5)} pts',25,BLUE,weight=700)
                d.arrow(x,182,300+(x-300)*.55,214,MUTED,2.6)
            d.band(51,222,498,f'First score entry  ≈  {number(first,5)}',MINT,GREEN,25,52)
            for x,title,val,ink in ((151,'Square the sum',together,GREEN),
                                    (449,'Add the squares',separate,RUST)):
                d.label(x,319,title,24,ink)
                d.label(x,365,f'{val:.4f}',30,ink,weight=700)
            d.line(300,300,300,372,GRID,2)
            end(d)
    return d


PYTHON_VIEWS = {
    1: {4: ('join-profile', profile)},
    2: {4: ('area-share', area_share)},
    3: {6: ('above-target', above_target)},
    4: {6: ('hinge-switch', hinge)},
    5: {5: ('moving-zero', moving_zero)},
    6: {6: ('soft-threshold', soft_threshold)},
    7: {3: ('counting-weeks', counting_weeks)},
    8: {5: ('reversed-slope', reversed_slope)},
    9: {1: ('group-mean', store_mean), 3: ('match-index', match), 6: ('control-weights', weights)},
    10: {5: ('cluster-score', cluster_score)},
}


def make_diagram(n, step, source, env):
    key, draw = PYTHON_VIEWS[n][step]
    diagram = draw(source, env)
    assert diagram.name == key and diagram.choices
    # A multi-part code cell may have its graph on an earlier frame.
    lines = [x.strip() for x in source.splitlines()]
    diagram.anchor_line = READINGS[key]['line']
    diagram.code_line = lines[diagram.anchor_line-1]
    assert diagram.code_line and lines.count(diagram.code_line)==1
    # Choose the relevant original line when the picture follows more than
    # one Python operation. The illustrated alternatives never edit that cell.
    follows = {'join-profile': {'reports':6, 'lookup':5, 'joined':7},
               'match-index': {'minimum':5, 'labels':6, 'pair':7}}.get(key)
    diagram.source_lines = follows or {option:diagram.anchor_line for option,*_ in diagram.choices}
    assert set(diagram.source_lines) == {option for option,*_ in diagram.choices}
    assert all(1<=i<=len(lines) and lines[i-1] for i in diagram.source_lines.values())
    return diagram


def illustrated_step(step, diagram, reading):
    """The whole illustration lives in the existing expandable step."""
    key = diagram.name
    data = READINGS[key]
    return (f'<figure class="lesson-art visual-case py-picture" id="python-visual-{step}" data-art="{key}" '
            f'data-anchor-line="{diagram.anchor_line}" data-code-line="{escape(diagram.code_line, quote=True)}">'
            f'<p class="case-prompt">{escape(data["question"])}</p>'
            f'<div class="art-canvas">{diagram.svg()}</div>{diagram.controls(source_lines=diagram.source_lines)}'
            f'<figcaption><span class="case-result" role="status" aria-atomic="true">'
            f'{escape(diagram.choices[0][-1])}</span>{reading}</figcaption></figure>'
            f'<template class="figure-notes"><p><b>Discuss.</b> {escape(data["teach"])}</p></template>')

"""Original diagrams shared by the full lesson, presenter view and print slides.

Every drawing replaces one existing visual block. Keep the underlying talking
points with the speaker notes. All values have text equivalents.
"""
from html import escape
import json
from pathlib import Path
from math import atan2, cos, sin, pi
from slide_titles import Tree

INK = '#183f36'
GREEN = '#12644f'
RUST = '#9c411c'
BLUE = '#27567c'
MUTED = '#465f59'
GRID = '#c7d5cd'
MINT = '#e2f1e7'
PEACH = '#fff0df'
SKY = '#e5eff7'
PAPER = '#fffef8'
READINGS = json.loads((Path(__file__).resolve().parents[1] / 'content' /
                      'figure-readings.json').read_text(encoding='utf-8'))
CHART_FOCUS = json.loads((Path(__file__).resolve().parents[1] / 'content' /
                         'chart-focus.json').read_text(encoding='utf-8'))


def read_figure(name, extra='', **options):
    """Narrate the marks, then ask for a fresh decision. Works without JavaScript."""
    return figure_tools(READINGS[name], extra, **options)


def figure_tools(item, extra='', *, title=None, evidence='', after_work=''):
    """Use the same accessible disclosure for original and illustrated examples."""
    table = evidence
    if 'table' in item:
        assert not evidence, 'Supply either the teaching table or a small figure table'
        labels,*rows = item['table']
        assert all(len(row)==len(labels) for row in rows)
        head = ''.join(f'<th scope="col">{escape(t)}</th>' for t in labels)
        data = ''.join(f'<tr><th scope="row">{escape(row[0])}</th>' +
                       ''.join(f'<td>{escape(t)}</td>' for t in row[1:]) +
                       '</tr>' for row in rows)
        table = (f'<table aria-label="{escape(item["name"])}"><thead><tr>{head}</tr></thead>'
                 f'<tbody>{data}</tbody></table>')
    if title is None:
        title = 'Read the figure and check it in Python' if extra else 'Read the figure'
    return (f'<div class="figure-tools"><details class="figure-reading">'
            f'<summary>{escape(title)}<span class="art-context"> · {escape(item["name"])}</span></summary>'
            f'<div class="art-lesson"><p><strong>{escape(item["name"])}</strong></p>'
            f'<p>{escape(item["look"])}</p>{table}<p>{escape(item["work"])}</p>{after_work}'
            f'<p class="figure-question"><strong>Try it.</strong> {escape(item["ask"])}</p>'
            f'<details class="figure-answer"><summary>Check your reasoning</summary>'
            f'<p>{escape(item["answer"])}</p></details>{extra}</div></details></div>')


def guide_existing_figures(n, html):
    """Preserve each plotted value, the order of slides and the original captions.

    Pair by lesson and SVG title. A renamed or reordered chart must be reviewed
    with its own reading exercise. Presenter view takes the reading as a note.
    """
    items = CHART_FOCUS.get(str(n), [])
    root = Tree(html).root
    figures = [x for x in root.walk() if x.tag=='figure' and not x.has('lesson-art')]
    assert len(items) == len(figures), (n, len(items), len(figures))
    edits = []
    for i,(item,figure) in enumerate(zip(items,figures), 1):
        chart, caption = figure.elements()
        assert chart.tag=='svg' and caption.tag=='figcaption'
        assert not figure.attrs and not caption.attrs
        assert chart.attrs['aria-label']==item['chart'], (n, i, chart.attrs, item['chart'])
        reading = figure_tools(item)
        svg = html[chart.start:chart.stop]
        original = html[caption.start:caption.stop].removesuffix('</figcaption>')
        block = (f'<figure class="course-plot" data-plot="{n}-{i}">'
                 f'<div class="art-canvas">{svg}</div>{original}{reading}</figcaption></figure>')
        edits.append((figure.start,figure.stop,block))
    for a,b,value in reversed(edits):
        html=html[:a]+value+html[b:]
    return html


class Diagram:
    """Use a fixed 600-unit canvas. Labels are live text, even in handouts."""
    def __init__(self, name, alt, height=270):
        self.name = name
        self.alt = alt
        self.height = height
        self.parts = []

    def label(self, x, y, value, size=22, color=INK, anchor='middle', weight=600, halo=False):
        outline = f' paint-order="stroke" stroke="{PAPER}" stroke-linejoin="round" stroke-width="5"' if halo else ''
        self.parts.append(f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{color}" '
                          f'text-anchor="{anchor}" font-weight="{weight}"{outline}>{escape(str(value))}</text>')

    def box(self, x, y, width, height, fill=MINT, radius=8, stroke='none', sw=1.5):
        self.parts.append(f'<rect x="{x:g}" y="{y:g}" width="{width:g}" height="{height:g}" '
                          f'fill="{fill}" rx="{radius}" stroke="{stroke}" stroke-width="{sw}"/>')

    def dot(self, x, y, r=7, color=GREEN, stroke='none', sw=2):
        self.parts.append(f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{color}" '
                          f'stroke="{stroke}" stroke-width="{sw}"/>')

    def line(self, x, y, u, v, color=GRID, w=2, dash=''):
        stroke = f' stroke-dasharray="{dash}"' if dash else ''
        self.parts.append(f'<line x1="{x:g}" y1="{y:g}" x2="{u:g}" y2="{v:g}" '
                          f'stroke="{color}" stroke-width="{w:g}" stroke-linecap="round"{stroke}/>')

    def arrow(self, x, y, u, v, color=GREEN, w=3, h=11, dash=''):
        a = atan2(v-y, u-x)
        self.line(x,y,u-0.6*h*cos(a),v-0.6*h*sin(a),color,w,dash)
        corners = [(u,v)] + [(u-h*cos(a+b),v-h*sin(a+b)) for b in (-pi/6,pi/6)]
        xy = ' '.join(f'{p:g},{q:g}' for p,q in corners)
        self.parts.append(f'<polygon points="{xy}" fill="{color}"/>')

    def square(self, x, y, s=12, fill=RUST):
        self.box(x-s/2,y-s/2,s,s,fill,1)

    def band(self, x, y, width, text, fill=MINT, color=GREEN, size=21, h=44):
        self.box(x,y,width,h,fill)
        self.label(x+width/2,y+h/2+size*.34,text,size,color)

    def svg(self):
        return (f'<svg viewBox="0 0 600 {self.height}" role="img" aria-label="{escape(self.alt, quote=True)}" '
                f'xmlns="http://www.w3.org/2000/svg">{"".join(self.parts)}</svg>')

    def figure(self, caption):
        return (f'<figure class="lesson-art" data-art="{self.name}">'
                f'<div class="art-canvas">{self.svg()}</div>'
                f'<figcaption>{escape(caption)}{read_figure(self.name)}</figcaption></figure>')


def match_votes():
    d = Diagram('reuse','Three alert stores each receive one match. Two matches point to B at 12% and one to C at 9%. The three matched rates average 11%.',282)
    d.label(95,28,'Using alerts',21,MUTED)
    d.label(307,28,'Match',21,MUTED)
    d.label(508,28,'Weight',21,MUTED)
    for j in range(3):
        y=70+j*64
        d.band(13,y-22,164,f'Store {j+1}',SKY,BLUE)
        d.arrow(181,y,230,(86,116,198)[j],GREEN if j<2 else RUST)
    d.box(235,54,144,94,MINT)
    d.label(307,91,'B',24,GREEN)
    d.label(307,129,'12%',25,GREEN)
    d.band(235,176,144,'C    9%',PEACH,RUST,23)
    for j in range(3):
        d.box(434+54*j,82,45,38,GREEN if j<2 else '#e0e7df',4)
        d.box(434+54*j,179,45,38,RUST if j==2 else '#e0e7df',4)
    d.label(508,148,'2 of 3',20,GREEN)
    d.label(508,244,'1 of 3',20,RUST)
    d.label(13,263,'(12% + 12% + 9%) ÷ 3 = 11%',23,INK,'start',700)
    return d.figure('Three pairs draw on only two comparison stores. An error in B’s rate enters the calculation twice.')


def matching_balance():
    d=Diagram('balance','Standardized differences, before and after matching. Delivery time moves from 0.88 to zero. Baseline rate moves from 0.64 to −0.24. Urban status moves from −0.09 to −0.52.',302)
    # Plot signed differences against one fixed denominator for each covariate.
    x=lambda value: 325+241*value
    d.dot(32,20,7,PAPER,BLUE,3)
    d.label(51,27,'Before',20,BLUE,'start')
    d.square(169,20,15,RUST)
    d.label(189,27,'Matched',20,RUST,'start')
    d.label(584,27,'0 = same mean',20,MUTED,'end')
    for a in (-.5,0,.5,1):
        d.line(x(a),48,x(a),250,INK if a==0 else GRID,2,'5 5' if a else '')
        d.label(x(a),282,str(a).replace('-','−'),19,MUTED)
    for i,(name,before,after) in enumerate([('Delivery',.88,0),('Baseline',.64,-.24),('Urban',-.09,-.52)]):
        y=79+70*i
        d.label(14,y+7,name,22,INK,'start')
        d.line(x(before),y,x(after),y,MUTED,3)
        d.dot(x(before),y,8,PAPER,BLUE,3)
        d.square(x(after),y,15,RUST)
        d.label(x(before),y-15,f'{before:.2f}'.replace('-','−'),18,BLUE)
        d.label(x(after),y+28,f'{after:.2f}'.replace('-','−') if after else '0',18,RUST)
    return d.figure('Standardized gaps before and after matching. For the 19 matched adopters, the urban gap is farther from zero. Can we trust the 3.54-point estimate?')


# A text anchor identifies the exact existing bullet list that a diagram replaces.
# Fail a future build if the source changes instead of attaching the wrong graphic.
PLATES = {
    9: (match_votes, 'propensity-matching', 'The first match retains 19 of 26 adopters', matching_balance,
        'Ask who supplies the second 12%. If B corrects its rate by three points, which two pairs change?',
        'Trace each mark towards or away from zero. Ask why matching on the score can leave an important predictor less balanced.'),
}


def illustration(n, original, detail=False):
    opening, _, _, second, cue, cue2 = PLATES[n]
    fig = (second if detail else opening)()
    return fig + f'<template class="figure-notes"><p><b>Discuss.</b> {escape(cue2 if detail else cue)}</p>{original}</template>'


def replace_points(n,key,html):
    if n not in PLATES or key != PLATES[n][1]:
        return html
    tree = Tree(html)
    anchor = PLATES[n][2]
    lists = [x for x in tree.root.walk() if x.tag=='ul' and anchor in x.text()]
    assert len(lists)==1,(n,key,anchor)
    item = lists[0]
    return html[:item.start]+illustration(n,html[item.start:item.stop],True)+html[item.stop:]


def daily_checks():
    d=Diagram('daily-checks','A has two marked checks out of ten, or 20%. B has three out of forty, or 7.5%. Each row holds ten checks.',263)
    d.square(23,20,17,RUST)
    d.label(44,27,'Empty',20,INK,'start')
    d.dot(144,20,8,PAPER,GREEN,2.5)
    d.label(163,27,'In stock',20,INK,'start')
    d.label(577,27,'One mark per day',19,MUTED,'end')
    for title,base,checks,missing,rate in [('A',73,10,2,'20%'),('B',126,40,3,'7.5%')]:
        d.label(25,base+9,title,27)
        for j in range(checks):
            x,y=80+(j%10)*31,base+30*(j//10)
            if j<missing:
                d.square(x,y,19,RUST)
            else:
                d.dot(x,y,9,PAPER,GREEN,2.5)
        d.label(572,base+8,f'{missing} ÷ {checks} = {rate}',24,RUST if title=='A' else GREEN,'end')
    d.line(12,100,587,100)
    d.label(572,193,'Four times',21,MUTED,'end')
    d.label(572,221,'as many checks',21,MUTED,'end')
    return d.figure('Read across each store. B reported one more empty day, but A ran out on a larger share of the days it checked.')


def duplicated_join():
    d=Diagram('join-keys','A join on store alone pairs both weekly reports with all three profiles. Two input rows become six. Counts and exposure triple, leaving this store’s rate unchanged.',267)
    d.label(88,26,'2 reports',21)
    d.label(296,26,'3 profiles',21)
    d.label(510,26,'6 joined rows',21)
    for j in range(2):
        d.band(14,82+71*j,146,f'Week {j+1}',MINT if j==0 else SKY,GREEN if j==0 else BLUE)
        for k in range(3):
            d.line(160,104+71*j,244,68+k*71,GREEN if j==0 else BLUE,2.6)
    for k,name in enumerate('ABC'):
        y=68+k*71
        d.band(245,y-22,102,name,PEACH,RUST)
        d.arrow(356,y,420,y)
        for j in range(2):
            d.band(428+84*j,y-22,74,f'{j+1} · {name}',MINT if j==0 else SKY,GREEN if j==0 else BLUE,21)
    return d.figure('All rows refer to the same store. A join on store ID alone repeats each week three times. Which date field would let you pick the right profile?')


def delivery_tree():
    d=Diagram('conditional-tree','Of 50 deliveries, 30 were on time and 20 were late. Four of the late deliveries were followed by empty shelves and 16 by stocked shelves. The number of empty shelves after on-time deliveries is unknown.',278)
    d.label(85,27,'Start',20,MUTED)
    d.label(297,27,'Arrival',20,MUTED)
    d.label(503,27,'Shelf',20,MUTED)
    d.band(8,102,149,'50 in all',SKY,BLUE,23,56)
    d.arrow(158,130,207,77)
    d.arrow(158,130,207,203,MUTED)
    d.band(212,48,168,'20 late',MINT,GREEN,23,56)
    d.band(212,175,168,'30 on time','#edf1ed',MUTED,22,56)
    d.arrow(382,76,417,58,RUST)
    d.arrow(382,76,417,127,GREEN)
    d.band(423,37,171,'4 empty',PEACH,RUST)
    d.band(423,105,171,'16 in stock')
    d.line(383,203,418,203,MUTED,2,'4 5')
    d.label(508,196,'Empty shelf',19,MUTED)
    d.label(508,224,'count unknown',18,MUTED)
    return d.figure('The four late deliveries followed by a shortage make up 4 ÷ 50 = 8% of all deliveries and 4 ÷ 20 = 20% of late deliveries. Which group does your question start with?')


def equal_means():
    d=Diagram('equal-means','Every store in A reports 10%. The three stores in B report 2%, 8% and 20%. Both averages are 10%, but only B has a store above 10%.',265)
    x=lambda t:125+21*t
    for val in (0,5,10,15,20):
        d.line(x(val),49,x(val),211,GRID,1.8)
        d.label(x(val),247,f'{val}%',20,MUTED)
    d.line(x(10),42,x(10),211,GREEN,2.7,'5 6')
    d.label(x(10),25,'Mean 10%',22,GREEN)
    for row,y in [('Group A',91),('Group B',178)]:
        d.label(8,y+7,row,21,INK,'start')
        d.line(x(0),y,x(20),y)
    for cy in (68,91,114):
        d.dot(x(10),cy,9,GREEN)
    for val in (2,8,20):
        d.square(x(val),178,17,RUST)
        d.label(x(val),154,f'{val}%',20,RUST)
    return d.figure('Each mark is a store. The stack at 10% contains three stores. With time for one visit, which individual rate would you investigate?')


def precision():
    d=Diagram('precision','At the same 12% estimate, the margins for 25, 50 and 100 independent stores are about 2, 1.4 and 1 percentage points. The three bars use the same scale.',261)
    x=lambda t:340+103*(t-12)
    for p in range(10,15):
        d.label(x(p),29,f'{p}%',21,INK)
        d.line(x(p),45,x(p),239,GREEN if p==12 else GRID,2,'4 5' if p==12 else '')
    d.label(13,29,'Stores',20,MUTED,'start')
    for c,(n,r) in enumerate([(25,2),(50,2**.5),(100,1)]):
        y=76+c*69
        color=[BLUE,GREEN,RUST][c]
        d.label(46,y+8,n,25,color)
        d.line(x(12-r),y,x(12+r),y,color,6)
        for sign in (-1,1):
            u=x(12+sign*r)
            d.line(u,y-10,u,y+10,color,3)
        d.dot(x(12),y,9,color,PAPER,2)
    return d.figure('Keep the estimate, spread and confidence level fixed. Double the sample and the margin falls to about 1.4 points. Double it again to reach 1 point.')


def sample_design():
    d=Diagram('comparison-test','One sample compares a mean with a fixed target. Paired observations compare changes within the same stores. Independent samples use two different groups of stores.',280)
    for i,(label,answer) in enumerate([('One sample','Mean vs 10%'),('Paired','Mean change'),('Independent','Gap in means')]):
        x=102+i*198
        d.label(x,29,label,21,INK)
        d.band(x-91,220,182,answer,[MINT,SKY,PEACH][i],[GREEN,BLUE,RUST][i],20)
        if i<2:d.line(x+99,12,x+99,264,GRID,1.5)
    for i,t in enumerate('ABC'):
        y=74+i*48
        d.dot(58,y,18,GREEN)
        d.label(58,y+7,t,19,PAPER)
        d.line(85,y,117,y,GRID,2)
        d.dot(248,y,18,BLUE)
        d.label(248,y+7,t,19,PAPER)
        d.arrow(275,y,325,y,BLUE,2.5)
        d.dot(352,y,18,BLUE)
        d.label(352,y+7,t,19,PAPER)
        d.dot(455,y,18,RUST)
        d.label(455,y+7,t,19,PAPER)
        d.square(543,y,34,BLUE)
        d.label(543,y+7,'DEF'[i],19,PAPER)
    d.line(129,53,129,191,GREEN,3,'6 6')
    d.label(129,132,'10%',21,GREEN)
    d.label(248,210,'First',17,MUTED)
    d.label(352,210,'Second',17,MUTED)
    return d.figure('Letters identify stores. Pair readings only when they belong together. Thirty stores measured twice give 30 changes, even though the file contains 60 readings.')


def residual():
    d=Diagram('residual','A line predicts 6% plus 2 points per day. At three days it predicts 12%. The observation at 10% sits two percentage points below the line.',279)
    x=lambda t:94+84*t
    y=lambda t:217-22*(t-6)
    for val in (6,8,10,12,14):
        d.label(62,y(val)+7,f'{val}%',20,MUTED,'end')
        d.line(88,y(val),434,y(val),GRID,1.5)
    for day in range(5):
        d.label(x(day),251,day,20,MUTED)
    d.label(504,251,'days',20,MUTED,'start')
    d.line(x(0),y(6),x(4),y(14),GREEN,4)
    d.dot(x(3),y(12),8,GREEN)
    d.line(x(3)+11,y(12),440,y(12),GREEN,2,'4 4')
    d.label(445,y(12)+7,'12% fitted',21,GREEN,'start')
    d.arrow(x(3),y(12)+12,x(3),y(10)-10,RUST,3,9)
    d.square(x(3),y(10),16,RUST)
    d.line(x(3)+11,y(10),440,y(10),RUST,2,'4 4')
    d.label(445,y(10)+7,'10% actual',21,RUST,'start')
    d.line(x(3),y(10)+12,x(3),y(6),MUTED,2,'3 5')
    d.label(445,193,'−2 points',23,RUST,'start')
    return d.figure('Start on the fitted line at three days. Move down to the observation. The signed move, 10% − 12% = −2 points, is the residual.')


def proportional_wait():
    d=Diagram('log-wait','Both waits increase by one day. Going from two to three is a 50% increase. Going from four to five is a 25% increase.',252)
    d.box(12,15,23,20,GREEN,3)
    d.label(46,32,'Original wait',20,GREEN,'start')
    d.box(222,15,23,20,RUST,3)
    d.label(259,32,'One extra day',20,RUST,'start')
    for j,prev in enumerate([2,4]):
        top=68+99*j
        for k in range(prev+1):
            d.box(14+58*k,top,52,48,GREEN if k<prev else RUST,5)
            d.label(40+k*58,top+32,str(k+1),21,PAPER)
        d.label(330,top+31,f'1 ÷ {prev}',24,INK,'start')
        d.label(578,top+32,'+50%' if j==0 else '+25%',28,RUST,'end',700)
    return d.figure('Count the green days first. Adding one day to a shorter wait produces a larger proportional change. The corresponding log changes are ln(3 ÷ 2) and ln(5 ÷ 4).')

def slopes():
    d=Diagram('daily-slopes','Two stores start at 10% after a four-day wait. At five days the city forecast is 11.8% and the other forecast is 11.5%. The 0.3-point gap is the difference between slopes.',286)
    d.label(104,26,'4 days',21,MUTED)
    d.label(351,26,'5 days',21,MUTED)
    d.line(104,44,104,229,GRID)
    d.line(351,44,351,229,GRID)
    d.line(104,229,351,229,GRID,2,'4 5')
    d.line(104,229,351,67,GREEN,5)
    d.line(104,229,351,94,RUST,4,'9 7')
    d.dot(351,67,8,GREEN)
    d.square(351,94,15,RUST)
    d.dot(104,229,9,BLUE)
    d.label(78,236,'10%',23,INK,'end')
    d.line(362,67,391,56,GREEN)
    d.label(399,60,'City  11.8%',23,GREEN,'start')
    d.line(362,94,391,111,RUST)
    d.label(399,120,'Other  11.5%',23,RUST,'start')
    d.box(379,151,213,87,SKY)
    d.label(485,182,'Gap after 1 day',20,BLUE)
    d.label(485,217,'0.3 points',25,BLUE)
    d.label(184,267,'Same starting rate',20,MUTED)
    return d.figure('Hold demand and promotions fixed. Each extra day adds 1.8 points in the city and 1.5 elsewhere. Only the difference between those rises widens the gap.')


def adjusted_slope():
    d=Diagram('residual-slope','Predict X, delivery days, and Y, the stockout rate, from the same controls. Subtract each fitted value from its observation. Regress the remaining rate on the remaining days.',282)
    d.band(8,8,228,'Delivery days  X',SKY,BLUE,21)
    d.band(364,8,228,'Stockout rate  Y',PEACH,RUST,21)
    d.arrow(122,58,122,97,BLUE)
    d.arrow(478,58,478,97,RUST)
    d.band(8,101,228,'X − fitted X',SKY,BLUE,22)
    d.band(364,101,228,'Y − fitted Y',PEACH,RUST,22)
    d.label(300,64,'Fit both using',18,MUTED)
    d.label(300,91,'the same controls',18,MUTED)
    d.line(206,79,134,79,MUTED,2,'4 4')
    d.line(394,79,466,79,MUTED,2,'4 4')
    d.arrow(122,151,196,199,BLUE)
    d.arrow(478,151,404,199,RUST)
    d.box(62,204,476,70,MINT)
    d.label(300,232,'Fit remaining rate on remaining days',21,GREEN)
    d.label(300,259,'Slope in percentage points per day',19,INK)
    return d.figure('Take out the same predictors on both sides before comparing what remains. With delivery × urban among the controls, this recovers the nonurban delivery slope.')


def forecast_slots():
    d=Diagram('review-slots','Three weeks each have 150 store forecasts. Rank five per week. Assess targeting on 15 slots and assess forecast error on all 450 predictions.',286)
    d.label(332,25,'All 150 stores each week',21,MUTED)
    for j in range(3):
        y=63+j*49
        d.label(7,y+7,'Week '+str(j+14),20,INK,'start')
        # One square is five stores out of 150. Rank within each week.
        for i in range(30):
            d.box(110+i*16,y-10,12,21,RUST if i==0 else '#b4cfc1',2)
    d.line(102,45,102,180,RUST,2)
    d.arrow(102,180,102,205,RUST)
    d.arrow(462,180,462,205,GREEN)
    d.box(6,209,278,72,PEACH)
    d.box(297,209,297,72,MINT)
    d.label(145,237,'15 review slots',22,RUST)
    d.label(145,265,'Count shortages',19,RUST)
    d.label(445,237,'450 forecasts',22,GREEN)
    d.label(445,265,'Measure error',19,GREEN)
    return d.figure('Each block represents five stores, ranked from highest risk on the left. Give each forecast one block per week for targeting. Use the entire row to measure prediction error.')


def frozen_median():
    d=Diagram('training-median','A missing forecast in week 8 gets the median learned from weeks 3 to 7. Weeks 8 and 9 are for validation. Only when both close can the next fit use weeks 3 to 9.',268)
    for i in range(7):
        x=12+83*i
        color=GREEN if i<5 else RUST
        d.box(x,57,76,53,color)
        d.label(x+38,92,str(i+3),24,PAPER)
    d.label(215,33,'Learn from weeks 3–7',22,GREEN)
    d.label(503,33,'Validate',21,RUST)
    d.line(14,120,418,120,GREEN,2)
    d.arrow(216,123,216,155,GREEN)
    d.band(72,161,287,'Training median',MINT,GREEN,22,53)
    d.line(360,187,465,187,GREEN,3)
    d.arrow(465,187,465,116,GREEN,3)
    d.label(551,169,'Held',18,RUST)
    d.label(551,193,'out',18,RUST)
    d.line(502,123,502,208,GRID,2,'4 4')
    d.label(299,251,'Refit with weeks 3–9 only after week 9 closes.',20,MUTED)
    return d.figure('Suppose a week 8 demand forecast is missing. Replace it using the training median. A week 9 value would bring future information into the forecast.')


def offer_groups():
    d=Diagram('offer-groups','The lottery assigned the offer. Of 20 stores offered alerts, 12 used them and 8 did not. The full offer group averaged 11% stockouts against 14% without an offer.',277)
    d.band(8,98,126,'Lottery',SKY,BLUE,22,58)
    d.arrow(138,127,179,63,GREEN)
    d.arrow(138,127,179,205,RUST)
    d.label(181,26,'20 offered',22,GREEN,'start')
    for i in range(20):
        x=192+23*(i%10)
        y=57+25*(i//10)
        if i<12: d.dot(x,y,9,GREEN)
        else: d.dot(x,y,8,PAPER,GREEN,2.5)
    d.label(181,119,'12 used',19,GREEN,'start')
    d.label(422,119,'8 did not',19,MUTED,'end')
    d.line(436,41,436,92,GREEN,2)
    d.arrow(436,67,488,67,GREEN)
    d.label(542,76,'11%',30,GREEN)
    d.band(184,177,234,'No offer',PEACH,RUST,22,56)
    d.arrow(425,205,488,205,RUST)
    d.label(542,215,'14%',30,RUST)
    d.label(300,267,'Estimated reduction   14% − 11% = 3 points',22)
    return d.figure('Keep all twenty offered stores together. Using alerts was a second decision made by managers. The lottery only assigned the offer.')


def effects():
    d=Diagram('effect-variation','Example effects of offering alerts minus usual conditions, in points. A is −1, B is 0, C is +1 and D is −1. C and D average zero even though each changed.',280)
    d.label(182,26,'Fewer shortages',20,GREEN)
    d.label(462,26,'More shortages',20,RUST)
    d.line(322,42,322,246,MUTED,2)
    for j,name in enumerate('ABCD'):
        y=66+j*50
        value=(-1,0,1,-1)[j]
        d.label(29,y+7,name,22)
        if value:
            color=GREEN if value<0 else RUST
            d.box(322+min(value,0)*171,y-12,171,24,color,3)
            d.label(322+value*206,y+7,'−1' if value<0 else '+1',21,color)
        else:
            d.dot(322,y,8,BLUE)
            d.label(350,y+7,'0',21,BLUE)
    d.label(322,269,'Offer minus usual rate, in points',20,MUTED)
    return d.figure('These are illustrative effects. Cover A and B. The changes at C and D cancel in the average, even though one store improves and the other gets worse.')


def timing():
    d=Diagram('timing','A slow delivery can lead both to signing up and to more shortages. An alert can lead to an earlier order and then fewer shortages. Only the first path is a shared cause.',279)
    d.label(10,26,'Before sign-up',21,BLUE,'start')
    d.label(584,26,'Compare similar waits',19,BLUE,'end')
    d.band(7,51,149,'Sign-up',SKY,BLUE,21,54)
    d.band(214,51,165,'Long wait',SKY,BLUE,21,54)
    d.band(435,51,158,'Shortages',SKY,BLUE,21,54)
    d.arrow(207,78,163,78,BLUE)
    d.arrow(386,78,428,78,BLUE)
    d.line(10,133,589,133)
    d.label(10,175,'After sign-up',21,GREEN,'start')
    d.label(584,175,'Let order timing vary',19,GREEN,'end')
    d.band(7,198,131,'Alert',MINT,GREEN,21,54)
    d.band(181,198,157,'Order early',MINT,GREEN,21,54)
    d.band(381,198,212,'Fewer shortages',MINT,GREEN,21,54)
    d.arrow(144,225,175,225)
    d.arrow(344,225,375,225)
    return d.figure('Start at the long wait and follow both arrows. Then start at the alert and follow its effect. Holding order timing fixed could hide a benefit of alerts.')


def mechanisms():
    d=Diagram('control-choice','Three simulations with a true reduction of 3 index units. Adding a control moves the estimates from 2.99 to −0.02 for a mediator, 1.13 to 3.09 for a common cause, and 3.01 to 2.19 for a collider.',286)
    x=lambda t:199+t*113
    d.label(20,26,'Estimated reduction in index units',21,INK,'start')
    d.label(581,26,'True = 3',20,GREEN,'end')
    for t in range(4):
        d.line(x(t),44,x(t),248,GREEN if t==3 else GRID,2.5 if t==3 else 1.6,'6 4' if t==3 else '')
        d.label(x(t),274,t,19,MUTED)
    for j,(lab,a,b) in enumerate([('Chain',2.99,-.02),('Fork',1.13,3.09),('Collider',3.01,2.19)]):
        y=76+j*71
        col=GREEN if j==1 else RUST
        d.label(12,y+7,lab,22,INK,'start')
        d.dot(x(a),y,8,PAPER,BLUE,3)
        d.arrow(x(a)+(11 if a<b else -11),y,x(b),y,col,4,15)
        d.label(x(a),y-14,f'{a:.2f}',18,BLUE)
        d.label(x(b),y+26,f'{b:.2f}'.replace('-','−'),18,col)
    return d.figure('Follow each arrow from the unadjusted estimate to the adjusted one. Only adjustment for the common cause in the fork moves the estimate closer to the true total benefit.')


def parallel_trends():
    d=Diagram('parallel-trends','The comparison group falls from 13% to 10%. Applying that three-point drop to 18% gives 15% without alerts. The observed 11% leaves a four-point benefit.',294)
    y=lambda p:236-(p-10)*24
    for p in (10,13,15,18):
        d.line(93,y(p),356,y(p),GRID,1.5)
    d.line(93,y(18),356,y(15),RUST,3.8,'10 7')
    d.line(93,y(18),356,y(11),GREEN,4.5)
    d.line(93,y(13),356,y(10),BLUE,3.5)
    d.square(356,y(15),15,RUST)
    for p,a,c in [(18,11,GREEN),(13,10,BLUE)]:
        d.dot(93,y(p),7,c)
        d.label(71,y(p)+8,f'{p}%',22,c,'end')
        d.dot(356,y(a),7,c)
    d.label(299,56,'Copy the 3-point fall',19,RUST)
    d.label(377,y(15)-4,'15% assumed',21,RUST,'start')
    d.line(384,y(15)+11,384,y(11)-11,INK,2)
    for p in (y(15)+11,y(11)-11):d.line(378,p,390,p,INK,2)
    d.label(397,172,'4 points',21,INK,'start')
    d.label(377,219,'11% observed',21,GREEN,'start')
    d.label(377,250,'10% comparison',20,BLUE,'start')
    d.label(93,280,'Before',21,MUTED)
    d.label(343,280,'After',21,MUTED)
    return d.figure('In this example the comparison stores improve. If the alert stores would have shared that three-point fall, their rate without alerts would be 15%. The dashed line marks that assumption.')


def cost_threshold():
    d=Diagram('cost-threshold','Take 18.52 currency units of expected weekly net saving per adopter. If an unrelated improvement explains one point, the estimate falls to 10.12. At two points it is 1.72 and its interval includes a loss.',285)
    x=lambda p:183+13*p
    d.label(11,23,'Other gain',19,MUTED,'start')
    d.label(575,23,'Net saving per adopter-week (CU)',19,MUTED,'end')
    for t in (0,10,20,30):
        d.line(x(t),41,x(t),240,INK if t==0 else GRID,2,'4 4' if t==0 else '')
        d.label(x(t),268,t,20,MUTED)
    for j in range(3):
        y=79+j*68
        d.label(8,y+8,str(j)+(' point' if j==1 else ' points'),20,INK,'start')
        a,b,v=12.91-8.4*j,24.13-8.4*j,18.52-8.4*j
        c=RUST if a<0 else GREEN
        d.line(x(a),y,x(b),y,c,4)
        for u in [a,b]:d.line(x(u),y-7,x(u),y+7,c,2)
        d.dot(x(v),y,8,c)
        d.label(x(v),y-14,f'{v:.2f}',20,c)
    return d.figure('Each unrelated point of improvement costs the alert estimate 8.40 CU. At two points, the 95% interval crosses zero. The estimated saving is positive but a loss is plausible.')

PLATES.update({
    1: (daily_checks,'theory-method','One-to-one • one weekly report',duplicated_join,
        'Ask the class to compare only the marked squares. Then uncover all the circles. Which store would they visit now?',
        'Give each report ten checks and one shortage. The join turns two shortages in twenty checks into six in sixty. Ask why the rate alone misses the error.'),
    2: (delivery_tree,'explore','Two groups of three stores each average',equal_means,
        'Ask a student to put a finger on the branch where a late delivery is already known. What would we need to compare the two risks?',
        'Ask for the highest individual rate before discussing the two means. Then ask whether the target of 10% includes exactly 10%.'),
    3: (precision,'theory-method','One sample • compare the audit mean',sample_design,
        'Read half the length of each interval, from the dot to either endpoint. Which sample size buys half the original margin?',
        'Match the letters before choosing a test. Ask what breaks if the two readings from store A are treated as two independent stores.'),
    4: (residual,'theory-fit-geometry','Compare a wait rising from 2 to 3 days',proportional_wait,
        'Start at the fitted value. Have the class name the direction before subtracting. How would a 14% observation change the sign?',
        'Give two groups one extra day each. Ask them to quote the increase relative to their own original wait before taking logs.'),
    5: (slopes,'reasoning-foundations','Predict delivery days X from the other columns Z',adjusted_slope,
        'Cover the right side and ask whether a common starting rate guarantees a common slope. Which of the three numbers gives the city increase?',
        'The control columns are identical in both fits. Ask what the residual for a one-day longer wait means and what units belong to the new slope.'),
    6: (forecast_slots,'theory-validation','Fit on weeks 3 to 7 and forecast weeks 8 and 9',frozen_median,
        'Ask whether an accurate prediction at the 100th store affects the shortlist score, the overall error, or both.',
        'Ask when the week 9 demand forecast becomes known. Learning the median from all weeks could leak information even if no outcome column was used.'),
    7: (offer_groups,'counterfactuals','Offer minus usual rate, in percentage points',effects,
        'Circle all twenty offered stores. Ask which of those stores cost the chain money and which managers made their own choice.',
        'Ask for the sign in the units of the outcome, then ask for the sign as a reduction. These hypothetical effects would not all be observable in one trial.'),
    8: (timing,'regression-effects','Which adjustment helps recover the total reduction',mechanisms,
        'Ask what could still happen if no alerts existed. Give an example of an earlier difference and a later response.',
        'Trace the three changes against the vertical reference at three. Ask students to defend the arrows before looking at the regression output.'),
    10: (parallel_trends,'act','Later-adopter reduction',cost_threshold,
         'Ask which point can never be observed in this rollout. What would go wrong if a change occurred only in alert stores?',
         'Ask which interval includes a loss, even though its centre is positive. The scenarios assume a known separate improvement. They do not measure staffing effects.'),
})

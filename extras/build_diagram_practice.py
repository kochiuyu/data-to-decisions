"""Make A4 practice pages, then the corresponding worked keys.

From the course root, after building the lessons, run this file with
Python 3.12 and ReportLab. The default fonts are Segoe UI, Georgia and
Consolas in the local Windows Fonts folder. Use --fonts for a local copy
with the same filenames. The finished PDF embeds subsets for offline use.
"""
import argparse
from io import StringIO
from pathlib import Path
import keyword
import os
import sys
import tokenize

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from check_diagram_practice import cases, print_version

W,H = A4
L,R = 42, W-42
COL = R-L
INK = '#183f36'
BODY = '#19372f'
GREEN = '#12644f'
BLUE = '#27567c'
RUST = '#9c411c'
MUTED = '#425f57'
LINE = '#aac0b6'
MINT = '#e5f1e9'
PALE = '#f1f6f2'
PAPER = '#fffef8'
SAND = '#fcf0de'
GLYPHS = {}


def load_fonts(folder):
    for alias,file in {'body':'segoeui', 'medium':'seguisb', 'bold':'segoeuib',
                       'title':'georgiab', 'mono':'consola', 'fixed-bold':'consolab'}.items():
        f = TTFont(alias, str(folder/(file+'.ttf')))
        pdfmetrics.registerFont(f)
        GLYPHS[alias] = f.face.charWidths.keys()


def width(s,font,size):
    return pdfmetrics.stringWidth(s,font,size)


def lines(value,space,font,size):
    """Preserve words and balance a very short final line."""
    words = value.split()
    rows = []
    line = []
    for word in words:
        if line and width(' '.join(line+[word]),font,size)>space:
            rows.append(line)
            line=[]
        line.append(word)
    if line:
        rows.append(line)
    if len(rows)>1:
        while len(rows[-2])>3 and len(rows[-1])<3:
            new = rows[-2][-1:] + rows[-1]
            if width(' '.join(new),font,size)>space:
                break
            rows[-1] = new
            rows[-2].pop()
    return [' '.join(row) for row in rows]


class Book:
    def __init__(self, output):
        self.c=Canvas(str(output), pagesize=A4, pageCompression=1, invariant=1,
                      initialFontName='body', initialFontSize=11)
        self.c.setTitle('Data to decisions | Diagram practice and worked answers')
        self.c.setAuthor('Data to decisions')
        self.c.setSubject('Ten retail decisions, with worked answers and short Python checks')
        self.c.setCreator('Data to decisions teaching materials')
        self.c.showOutline()
        self.page=0
        self.audit=[]

    def txt(self,x,y,value,font='body',size=11.5,col=BODY,align='left',limit=None,outline=None):
        c=self.c
        w=width(value,font,size)
        start=x-{'left':0,'mid':w*.5,'right':w}[align]
        assert start>=L-3 and start+w<=R+3 and 18<=y<=H-17,(self.page,start,y,w,value)
        assert limit is None or w<=limit+.1,(self.page,'text too long',round(w,1),limit,value)
        missing=set(ord(ch) for ch in value)-GLYPHS[font]
        assert not missing, (self.page,value,font,missing)
        c.setFillColor(HexColor(col))
        c.setFont(font,size)
        if outline:
            c.saveState()
            c.setStrokeColor(HexColor(outline[0]))
            c.setLineWidth(outline[1])
            c.setLineJoin(1)
            obj=c.beginText(start,H-y)
            obj.setTextRenderMode(1)
            obj.textOut(value)
            c.drawText(obj)
            c.restoreState()
        c.drawString(start,H-y,value)
        return w

    def para(self,x,y,value,space,size=11.5,leading=16,font='body',col=BODY):
        for row in lines(value,space,font,size):
            self.txt(x,y,row,font,size,col,limit=space)
            y+=leading
        return y

    def rule(self,x,y,end,color=LINE,weight=.65):
        self.c.setStrokeColor(HexColor(color))
        self.c.setLineWidth(weight)
        self.c.line(x,H-y,end,H-y)

    def box(self,x,y,w,h,fill,r=6):
        self.c.setFillColor(HexColor(fill))
        self.c.roundRect(x,H-y-h,w,h,r,stroke=0,fill=1)

    def figure(self, root, top, height):
        """Copy the first view of the source SVG as vectors with live text."""
        c=self.c
        _,_,w,h=map(float,root.attrs['viewbox'].split())
        scale=min((COL-36)/w,height/h)
        x0=(W-w*scale)/2
        y0=top+(height-h*scale)/2

        def paint(node):
            a=node.attrs
            if 'display:none' in a.get('style','').replace(' ',''):
                return
            tag=node.tag
            if tag in ('svg','g'):
                for child in node.elements():
                    paint(child)
                return
            def dim(name):
                return scale*float(a[name])
            def x(name='x'):
                return x0+dim(name)
            def y(name='y'):
                return H-y0-dim(name)
            stroke=a.get('stroke','none')
            fill=a.get('fill','none')
            weight=scale*float(a.get('stroke-width',1))
            if tag=='text':
                font={'700':'bold','600':'medium','500':'body','400':'body'}[a['font-weight']]
                pos={'start':'left','middle':'mid','end':'right'}[a['text-anchor']]
                size=dim('font-size')
                assert size>=10.8,(self.page,size,node.text())
                halo=(stroke,weight) if stroke!='none' else None
                value=node.text().replace('\u2013','-')
                self.txt(x(),H-y(),value,font,size,fill,pos,outline=halo)
                return
            c.saveState()
            c.setLineWidth(weight)
            if stroke!='none':
                c.setStrokeColor(HexColor(stroke))
            if fill!='none':
                c.setFillColor(HexColor(fill))
            if 'stroke-dasharray' in a:
                c.setDash([float(d)*scale for d in a['stroke-dasharray'].split()])
            if a.get('stroke-linecap')=='round':
                c.setLineCap(1)
            style={'stroke':int(stroke!='none'), 'fill':int(fill!='none')}
            if tag=='line':
                c.line(x('x1'),y('y1'),x('x2'),y('y2'))
            elif tag=='rect':
                c.roundRect(x(),y()-dim('height'),dim('width'),dim('height'),dim('rx'),**style)
            elif tag=='circle':
                c.circle(x('cx'),y('cy'),dim('r'),**style)
            elif tag=='polygon':
                path=c.beginPath()
                for t,point in enumerate(a['points'].split()):
                    xc,yc=map(float,point.split(','))
                    (path.moveTo if t==0 else path.lineTo)(x0+xc*scale,H-y0-yc*scale)
                path.close()
                c.drawPath(path,**style)
            else:
                raise ValueError(tag)
            c.restoreState()
        paint(root)

    def heading(self,item,worked):
        n=item['number']
        self.page+=1
        c=self.c
        key='answer' if worked else 'sheet'
        link=f'{key}-{n}'
        c.bookmarkPage(link)
        if n==1:
            c.bookmarkPage(key+'-start')
            c.addOutlineEntry('Worked answers and Python' if worked else 'Practice sheets',
                              key+'-start',level=0,closed=False)
        c.addOutlineEntry(f'{n:02}   {item["topic"]}',link,level=1)
        color=BLUE if worked else GREEN
        self.txt(L,44,'d.', 'title',23,color)
        self.txt(L+29,41,'DATA TO DECISIONS','bold',10,INK)
        self.txt(L+143,41,'/','body',10,MUTED)
        self.txt(L+155,41,'Worked answer' if worked else 'Practice','medium',11,color)
        self.txt(R,41,f'{n:02}    {item["topic"]}','bold',11.5,color,'right')
        self.rule(L,57,R,color,1)
        title=item['takeaway' if worked else 'headline']
        size=min(24.8,COL/width(title,'title',1))
        assert size>=20.5,(size,title)
        self.txt(L,95,title,'title',size,INK,limit=COL)

    def foot(self,item,worked):
        n=item['number']
        to=f'sheet-{n}' if worked else f'answer-{n}'
        label=f'Practice sheet   {n:02}' if worked else f'Worked answer   {n+10:02}'
        self.rule(L,780,R)
        self.txt(L,806,f'{self.page:02} / 20','bold',10,INK)
        self.txt(L+51,806,'Simulated retail case', 'body',10,MUTED)
        note=f'Lesson {n}, Python step {item["stage"]}' if worked else f'Lesson {n}, slide {item["slide"]}'
        self.txt(L+157,806,note,'medium',10,MUTED)
        self.box(R-132,790,132,25,PALE)
        self.txt(R-66,806.5,label,'bold',10.6,GREEN,'mid',limit=128)
        self.c.linkRect(label,to,Rect=(R-132,H-815,R,H-790),relative=0,thickness=0)
        self.c.showPage()

    def sheet(self,item):
        self.heading(item,False)
        y=self.para(L,123,item['setup'],COL,size=12,leading=16.8)
        assert y<=174,(self.page,'setup',y)
        self.box(L,172,COL,274,PAPER,8)
        self.figure(item['svg'],182,251)
        self.rule(L,446,R)
        end=self.para(L,464,item['read'],COL,11.2,15.2,col=MUTED)
        assert end<=497,(self.page,'guide',end)
        qs=[lines(x,COL-30,'medium',11.9) for x in item['questions']]
        questions=sum(len(x) for x in qs)
        # Leave two lines for each answer, including on the longest sheet.
        room=(759-518-questions*16.5)/3
        assert room>=35,(self.page,'writing room',room)
        y=518
        for i,rows in enumerate(qs,1):
            self.txt(L+2,y+1,str(i),'title',16,RUST)
            for row in rows:
                self.txt(L+30,y,row,'medium',11.9,INK,limit=COL-30)
                y+=16.5
            self.rule(L+30,y+room*.16,R,LINE,.5)
            self.rule(L+30,y+room*.6,R,LINE,.5)
            y+=room
        self.audit.append((self.page,questions,round(room,1)))
        self.foot(item,False)

    def snippet(self,item,y):
        code=item['code'].splitlines()
        result=item['output'].splitlines()
        size=10.35
        lead=14.1
        h=max(len(code),len(result))*lead+48
        split=R-125
        self.box(L,y,COL,h,PALE)
        self.txt(L+14,y+21,'Python 3.12    /    Run in a fresh cell','bold',10.7,GREEN)
        self.txt(split+13,y+21,'Output','bold',10.7,BLUE)
        self.c.setStrokeColor(HexColor(LINE))
        self.c.setLineWidth(.7)
        self.c.line(split,H-y-12,split,H-y-h+12)
        for i,line in enumerate(code):
            assert width(line,'mono',size)<split-L-21,(self.page,'line too wide',line)
        for tok in tokenize.generate_tokens(StringIO(item['code']).readline):
            if not tok.string.strip():
                continue
            row,col=tok.start
            key=keyword.iskeyword(tok.string) or tok.string in ('print','sum','abs','len','round')
            ink=RUST if tok.type in (tokenize.NUMBER,tokenize.STRING) else BLUE if key else BODY
            self.txt(L+14+width(' '*col,'mono',size),y+42+(row-1)*lead,tok.string,
                     'fixed-bold' if key else 'mono',size,ink)
        for i,row in enumerate(result):
            self.txt(split+13,y+42+i*lead,row,'mono',size,INK,limit=104)
        return y+h

    def answer(self,item):
        self.heading(item,True)
        y=127
        for i,answer in enumerate(item['answers'],1):
            self.txt(L+2,y+1,str(i),'title',15,RUST)
            y=self.para(L+30,y,answer,COL-30,11.6,16.4)+11
        start=max(y,316)
        bottom=self.snippet(item,start)
        y=self.para(L,bottom+24,item['explain'],COL,11.5,16.3)
        y=max(543,y+7)
        self.txt(L,y,'Try one change','bold',10.8,BLUE)
        change=item['change']
        y=self.para(L+91,y,change['prompt'],COL-91,11.3,15.6,font='medium',col=INK)
        y=self.para(L,y+3,change['reply'],COL,11.3,15.6)
        conversation=max(615,y+6)
        self.rule(L,conversation,R)
        self.txt(L,conversation+24,'FOR DISCUSSION','bold',10,RUST)
        y=self.para(L,conversation+48,item['discuss'],COL,13.5,18.5,font='bold',col=INK)
        y=self.para(L,y+5,item['reply'],COL,11.5,16.3)
        assert y<751,(self.page,'solution',y)
        self.txt(L,758,'In the lab','bold',10.7,GREEN)
        self.txt(L+58,758,item['related'],'medium',10.7,MUTED,limit=COL-60)
        self.audit.append((self.page,round(start,1),round(conversation,1),round(y,1)))
        self.foot(item,True)


def build(output,fonts):
    load_fonts(fonts)
    items=list(cases())
    output.parent.mkdir(exist_ok=True,parents=True)
    book=Book(output)
    book.c.setKeywords('retail, business statistics, Python, '+print_version(items))
    for item in items:
        book.sheet(item)
    for item in items:
        book.answer(item)
    assert book.page==20
    book.c.save()
    print(f'{output.name} | {len(items)} sheets, {len(items)} keys, {output.stat().st_size:,} bytes')
    print('Layout checks',book.audit)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'static/diagram-practice.pdf')
    parser.add_argument('--fonts',type=Path,default=Path(os.getenv('WINDIR',r'C:\Windows'))/'Fonts')
    args=parser.parse_args()
    build(args.output,args.fonts)

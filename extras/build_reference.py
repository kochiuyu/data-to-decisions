"""Recreate the optional, two-sided reference. No PDF tools are needed for the site build.

Run from the project root. Supply the font directory and the path to DejaVuSansMono.ttf.
Use Source Sans Pro Regular, SemiBold and Bold, plus Noto Serif Bold.
The short, runnable examples also form part of the normal executable course checks.
"""
import argparse
import io
import json
from pathlib import Path
import tokenize
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT=Path(__file__).resolve().parents[1]
CELLS=json.loads((ROOT/'content/python/reference.json').read_text(encoding='utf-8'))
W,H=A4
L,R=37,W-37
INK='#173D35'
TEXT='#1E392F'
BLUE='#244C72'
GREEN='#17614B'
RUST='#903B17'
DIM='#425E56'
PAPER='#F1F5EC'
WASH='#E6F1E9'
AMBER='#FDEEDC'
RULE='#ACBFB4'
WHITE='#FFFFFF'


def options():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--fonts',type=Path,required=True)
    p.add_argument('--mono',type=Path,required=True)
    p.add_argument('--output',type=Path,default=ROOT/'static/python-by-hand.pdf')
    return p.parse_args()


class Sheet:
    def __init__(self,args):
        files={'body':'SourceSansPro-Regular','bold':'SourceSansPro-Bold',
               'medium':'SourceSansPro-SemiBold','title':'NotoSerif-Bold'}
        paths={k:args.fonts/(name+'.ttf') for k,name in files.items()}
        paths['code']=args.mono
        for k,v in paths.items():
            pdfmetrics.registerFont(TTFont(k,str(v)))
        args.output.parent.mkdir(exist_ok=True,parents=True)
        self.c=Canvas(str(args.output),pagesize=A4,pageCompression=1,invariant=1,lang='en')
        self.c.setCreator('Data to decisions · Python by hand')
        self.c.setAuthor('Data to decisions')
        self.c.setTitle('Python by hand | Two stores, two weeks')
        self.c.setSubject('Read a filter and a group. Check array shapes, weights and row means.')
        self.notes=[]

    def txt(self,x,y,value,font='body',size=11,col=TEXT,align='left',limit=None):
        value=str(value)
        w=pdfmetrics.stringWidth(value,font,size)
        start=x-w*{'right':1,'left':0,'center':0.5}[align]
        if limit is not None and w>limit+0.2:
            self.notes.append((round(w-limit,1),value))
        if start<L-2 or start+w>R+2 or y>H-22 or y<19:
            self.notes.append(('margin',value))
        self.c.setFont(font,size)
        self.c.setFillColor(HexColor(col))
        self.c.drawString(start,H-y,value)
        return w

    def para(self,x,y,content,width,size=11.5,leading=14.5,col=TEXT,font='body'):
        for paragraph in content.split('\n'):
            row=''
            for item in paragraph.split():
                candidate=(row+' '+item).strip()
                if row and pdfmetrics.stringWidth(candidate,font,size)>width:
                    self.txt(x,y,row,font,size,col,limit=width)
                    y+=leading
                    row=item
                else:
                    row=candidate
            self.txt(x,y,row,font,size,col,limit=width)
            y+=leading
        return y-leading

    def line(self,x,y,x1,y1,col=RULE,thick=.7):
        self.c.setStrokeColor(HexColor(col))
        self.c.setLineWidth(thick)
        self.c.line(x,H-y,x1,H-y1)

    def rect(self,x,y,w,h,col):
        self.c.setFillColor(HexColor(col))
        self.c.rect(x,H-y-h,w,h,fill=1,stroke=0)

    def lead(self,x,y,x2,y2,col=GREEN):
        self.line(x,y,x2,y2,col,1.4)
        delta=4
        if y==y2:
            d=1 if x2>x else -1
            self.line(x2-d*delta,y-3,x2,y,col,1.4)
            self.line(x2-d*delta,y+3,x2,y,col,1.4)
        else:
            d=1 if y2>y else -1
            self.line(x-3,y2-d*delta,x,y2,col,1.4)
            self.line(x+3,y2-d*delta,x,y2,col,1.4)

    def head(self,num,topic,title,question):
        key='part'+str(num)
        self.c.bookmarkPage(key)
        self.c.addOutlineEntry(title,key)
        self.txt(L,36,'d.','title',21,INK)
        self.txt(L+31,34,'DATA TO DECISIONS    /    PYTHON BY HAND','bold',10,GREEN)
        self.txt(R,34,topic+'      /      0'+str(num),'bold',10,RUST,'right')
        self.line(L,46,R,46,INK,1.05)
        self.txt(L,81,title,'title',25,INK,limit=R-L)
        end=self.para(L,105,question,R-L,size=12.3,leading=15.6)
        assert end<=122,end

    def foot(self,num,hint):
        self.line(L,788,R,788)
        self.txt(L,805,'Simulated retail case   /   Python starter notebook','medium',9.8,DIM)
        self.txt(R,805,hint,'medium',9.8,DIM,'right')
        self.c.showPage()

    def sub(self,y,num,name):
        self.txt(L,y,num,'bold',12,RUST)
        self.txt(L+23,y,name,'bold',15,INK)

    def snippet(self,i,x,y,width,size=10.2,step=13.3):
        code=CELLS[i]['x']
        lines=code.splitlines()
        pad=9
        height=(len(lines)-1)*step+size+2*pad
        self.rect(x,y,width,height,PAPER)
        self.rect(x,y,2.5,height,GREEN)
        em=pdfmetrics.stringWidth('0','code',size)
        for line in lines:
            if len(line)*em>width-21:
                self.notes.append(('too wide '+str(len(line)*em-width+21),line))
        # Keep one text object for each runnable block. Spaces, indentation and
        # line endings can then be extracted exactly, even across colour changes.
        painter=self.c.beginText(x+11,H-y-pad-size*.83)
        painter.setFont('code',size,step)
        tokens=list(tokenize.generate_tokens(io.StringIO(code).readline))
        for index,line in enumerate(lines,1):
            previous=0
            for tok in tokens:
                if tok.start[0]!=index or not tok.string.strip():
                    continue
                col=INK
                if tok.type==tokenize.NUMBER: col=RUST
                elif tok.type==tokenize.STRING: col=BLUE
                elif tok.string in ('print','import','as','True','False'): col='#713665'
                painter.setFillColor(HexColor(col))
                painter.textOut(line[previous:tok.end[1]])
                previous=tok.end[1]
            painter.textLine(line[previous:])
        self.c.drawText(painter)
        return y+height

    def right(self,y,title,body,end,x=370):
        self.txt(x,y,title,'bold',11.7,GREEN,limit=R-x)
        bottom=self.para(x,y+16,body,R-x,size=11.3,leading=14.2)
        if bottom>end:
            self.notes.append((bottom-end,body))
        return bottom

    def reports(self):
        self.head(1,'pandas','Which store crosses the line?',
            'Flag a store when more than 10% of its checks find an empty shelf. One check covers one product on one day. What changes when you combine two weeks?')
        self.txt(L,148,'ONE ROW PER STORE PER WEEK','bold',10,GREEN)
        self.txt(370,148,'ONE ROW PER STORE','bold',10,GREEN)
        self.rect(L,156,279,21,INK)
        for x,s,align in [(46,'Store','left'),(115,'Week','right'),(171,'Empty','right'),(212,'Checks','right'),(261,'Rate','right'),(308,'Flag?','right')]:
            self.txt(x,170,s,'bold',10,WHITE,align)
        for j,row in enumerate([('S001',1,18,140,'12.86%','Yes'),('S001',2,9,140,'6.43%','No'),
                                ('S002',1,12,140,'8.57%','No'),('S002',2,9,140,'6.43%','No')]):
            top=177+j*21
            self.rect(L,top,279,21,AMBER if not j else PAPER if j%2 else WASH)
            for k,(x,value) in enumerate(zip([46,115,171,212,261,308],row)):
                self.txt(x,top+14,value,'bold' if k in (0,4,5) else 'body',
                         11,RUST if not j and k>=4 else INK,'left' if not k else 'right')
            self.line(L,top+21,316,top+21)
        self.line(370,156,R,156)
        for j,(store,n,rate) in enumerate([('S001',27,'9.64%'),('S002',21,'7.50%')]):
            y=198+42*j
            self.line(322,y-10,333,y-10,GREEN,1.1)
            self.line(333,y-10,333,y+10,GREEN,1.1)
            self.line(322,y+10,333,y+10,GREEN,1.1)
            self.lead(333,y,360,y)
            self.txt(370,y-3,store,'bold',12,INK)
            self.txt(421,y-3,f'{n} / 280','medium',11,TEXT)
            self.txt(R,y-3,rate,'bold',15,GREEN,'right')
            self.txt(370,y+12,'Below the two-week threshold','body',10.5,DIM)
            self.line(370,y+21,R,y+21)
        self.txt(370,170,'Store','bold',10,INK)
        self.txt(421,170,'Empty / checks','bold',10,INK)
        self.txt(R,170,'Rate','bold',10,INK,'right')
        self.txt(L,283,'S001 is flagged in week 1. Over both weeks, neither store crosses 10%.','medium',12.3,INK,limit=R-L)
        self.sub(312,'01','Create the four reports')
        bottom=self.snippet(0,L,323,318)
        self.right(338,'Read the shape first',
             'Each list fills a column. Read across the first entries to find S001, week 1, with 18 empty checks out of 140.\nThe shape (4, 4) means four rows and four columns. The next block adds a fifth column.',bottom)
        self.sub(472,'02','Find the weeks above 10%')
        bottom=self.snippet(1,L,483,318)
        self.right(497,'Which rows survive?',
             'The test gives True, False, False, False. In .loc the filter goes before the comma and column names follow it. Position 0 in .iloc picks the first match. Expect S001 and week 1.',bottom)
        self.sub(611,'03','Return to all four rows to compare stores')
        bottom=self.snippet(2,L,622,318)
        self.right(636,'Add counts, then divide',
             'Group reports by store. Using only flagged rows would discard week 2. S001 has 18 + 9 empty checks out of 280. Both flags are False.',bottom)
        self.rect(L,714,R-L,59,AMBER)
        self.txt(L+11,731,'Try it   /   Replace the 9 for S001 in week 2 with 10 and run all three blocks again.','bold',11.5,RUST,limit=R-L-22)
        self.para(L+11,749,'S001 now has 28 / 280 = 10%. The test rates > 10 still gives False. Keep these new counts and change only the last line to use rates >= 10. S001 now qualifies.',R-L-22,11.3,14.2)
        self.foot(1,'Next   /   Read the same counts as a matrix')

    def orientation(self):
        self.head(2,'NumPy','Which way do the numbers run?',
             'Use the same four shortage counts. A row follows one store. A column follows one week. Before you run the code, decide which label should survive the calculation.')
        self.sub(150,'01','Read the two axes')
        self.snippet(3,L,162,249)
        self.snippet(4,L,227,249)
        self.txt(305,174,'Store','bold',10.8,DIM)
        self.txt(382,174,'Week 1','bold',10.8,DIM,'center')
        self.txt(446,174,'Week 2','bold',10.8,DIM,'center')
        self.txt(537,174,'Total','bold',10.8,GREEN,'center')
        for r,(store,a,b,tot) in enumerate([('S001',18,9,27),('S002',12,9,21)]):
            y=196+28*r
            self.rect(352,y-15,126,25,WASH)
            self.txt(305,y,store,'bold',11,INK)
            self.txt(382,y,a,'code',11,INK,'center')
            self.txt(446,y,b,'code',11,INK,'center')
            self.lead(484,y-4,510,y-4)
            self.txt(537,y,tot,'bold',13,GREEN,'center')
        self.txt(305,265,'Total','bold',10.8,BLUE)
        for x,t in [(382,30),(446,18)]:
            self.lead(x,237,x,251,BLUE)
            self.txt(x,265,t,'bold',13,BLUE,'center')
        self.txt(305,290,'axis=1  across','medium',11.5,GREEN)
        self.txt(435,290,'axis=0  down','medium',11.5,BLUE)
        self.para(L,314,'Python counts positions from 0. M[1, 0] is 12 in row 2, column 1. With axis=1 you add across each row and keep the stores. With axis=0 you add down each column and keep the weeks.',R-L,11.7,14.5)
        self.sub(357,'02','Give the second week more weight')
        bottom=self.snippet(5,L,369,249)
        self.para(305,383,'For each row, @ multiplies its entries by the weights and adds the products. Writing M.T swaps the rows and columns. What do the weights mean after that swap?',R-305,11.3,13.8)
        self.line(L,435,R,435)
        self.txt(L,454,'M @ weights','code',10.7,GREEN)
        self.txt(286,454,'[11.25, 9.75]','code',10.7,GREEN,'right')
        self.txt(305,454,'M.T @ weights','code',10.7,BLUE)
        self.txt(R,454,'[13.5, 9.0]','code',10.7,BLUE,'right')
        self.para(L,472,'Weight the weeks. S001 gives 18 × 0.25 + 9 × 0.75 = 11.25. Each result belongs to a store.',247,11.4,14.2)
        self.para(305,472,'Weight the stores. Week 1 gives 18 × 0.25 + 12 × 0.75 = 13.5. Each result belongs to a week.',R-305,11.4,14.2)
        self.sub(525,'03','Subtract each store’s own mean')
        self.para(L,546,'S001 averages 13.5 empty checks per week. S002 averages 10.5. Which shape keeps each mean with its store? Shading shows what Python subtracts. Check the sum of the two differences.',R-L,11.7,14.5)
        for x,correct in ((L,True),(305,False)):
            width=249 if correct else R-305
            fg,bg=(GREEN,WASH) if correct else (RUST,AMBER)
            label='Column of means   (2, 1)' if correct else 'Flat array of means   (2,)'
            self.txt(x,584,label,'bold',12,fg)
            self.snippet(6 if correct else 7,x,594,width,size=9.55,step=13.1)
            for r,row in enumerate([['13.5','13.5'],['10.5','10.5']] if correct else [['13.5','10.5'],['13.5','10.5']]):
                y=674+21*r
                self.txt(x,y,['S001','S002'][r],'medium',10.9,INK)
                self.rect(x+40,y-13,87,19,bg)
                for j,value in enumerate(row):
                    self.txt(x+62+j*43,y,value,'code',10.2,fg,'center')
                s=[0,0] if correct else [3,-3]
                self.txt(x+138,y,'Sum after','medium',10.8,DIM)
                self.txt(x+209,y,s[r],'bold',12.6,fg,'right')
            body=('Each store keeps its own mean. For S001 the differences are 4.5 and -4.5, which sum to 0.' if correct
                  else 'The means line up with weeks. S001 gets 18 - 13.5 and 9 - 10.5, which sum to 3.')
            self.para(x,717,body,width,11.2,13.5)
        self.line(L,745,R,745)
        self.txt(L,764,'Check   /   After subtracting a row’s own mean, its differences must sum to zero.','bold',12,INK,limit=R-L)
        self.foot(2,'Next   /   Lesson 9, matching stores')

    def write(self):
        self.reports()
        self.orientation()
        self.c.save()
        if self.notes:
            raise ValueError(self.notes)


if __name__=='__main__':
    args=options()
    Sheet(args).write()
    print(args.output.name)


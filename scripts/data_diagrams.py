"""Data transformations for the guided Python readings."""
from learning_art import Diagram, INK, GREEN, RUST, BLUE, MUTED, GRID, MINT, PEACH, SKY, PAPER


def weeks_to_store():
    d=Diagram('weeks-to-store','For store S051, the 8 rates from weeks 17 through 24 average to 12.68%. Repeating the same operation for all 50 stores turns 400 weekly rows into 50 store rows.',278)
    weekly=[19,20,16,24,15,15,16,17]
    mean=100*sum(weekly)/(8*140)
    assert round(mean,2)==12.68
    d.label(14,23,'S051 · weekly stockout rates',21,INK,'start')
    d.label(519,23,'Mean',21,MUTED)
    for tick in (0,10,20):
        y=209-tick*8.4
        d.label(51,y+6,f'{tick}%',17,MUTED,'end')
        d.line(57,y,376,y)
    for i,num in enumerate(weekly):
        x=61+i*40
        h=num*6
        d.box(x,209-h,28,h,BLUE,3)
        d.label(x+14,234,17+i,18,MUTED)
    d.label(215,265,'Week',19,MUTED)
    d.line(57,209-mean*8.4,376,209-mean*8.4,PAPER,6)
    d.line(57,209-mean*8.4,376,209-mean*8.4,RUST,3,'6 6')
    d.arrow(383,130,436,130,GREEN,3)
    d.box(445,69,148,123,MINT)
    d.label(519,109,'S051',22,INK)
    d.label(519,151,f'{mean:.2f}%',27,GREEN)
    d.label(515,226,'1 store row',19,GREEN)
    return d.figure('The dashed line marks the average of the eight rates for S051. The code repeats that calculation for each store. The 400 weekly reports become 50 rows, one for each store that made an adoption decision.')


def repairs():
    d=Diagram('repair-counts','Of 1,212 submitted rows, 12 are exact copies. Of the remaining 1,200 reports, 12 need their counts corrected. All 1,200 store-weeks stay in the final table.',300)
    d.label(135,28,'Reports',22,MUTED)
    d.label(418,28,'What changes?',22,MUTED)
    for i,(name,desc) in enumerate([('1,212','Raw export'), ('1,200','Unique store-weeks'),('1,200','Verified store-weeks')]):
        y=67+102*i
        d.band(41,y-22,186,name,SKY if not i else MINT, BLUE if not i else GREEN,26)
        d.label(275,y+7,desc,22,INK,'start')
        if i<2:
            d.arrow(134,y+27,134,y+75)
            d.label(173,y+58,('Remove 12 exact copies','Repair 12 counts in place')[i],21,RUST,'start')
    return d.figure('The two 12s have different jobs. Removing duplicate reports changes the number of rows. Correcting a damaged count keeps its store and week in the data.')


def risk_grid():
    d=Diagram('store-grid','Each mark is a store. The long-lead group includes 78 above the 10% limit and one at or below. The short-lead group includes 52 above and 19 at or below.',296)
    d.dot(20,22,8,GREEN)
    d.label(36,29,'Above 10%',21,INK,'start')
    d.square(281,22,15,BLUE)
    d.label(298,29,'At or below 10%',21,INK,'start')
    for i,(label,total,over) in enumerate([('4–5 days',79,78),('2–3 days',71,52)]):
        y=61+122*i
        for j in range(total):
            x=16+(j%16)*22
            v=y+(j//16)*21
            if j<over:
                d.dot(x,v,7,GREEN)
            else:
                d.square(x,v,13,BLUE)
        d.label(481,y+14,label,21,MUTED)
        d.label(481,y+51,f'{over} of {total}',25,INK)
        d.label(481,y+85,f'{100*over/total:.1f}%',23,GREEN)
    d.line(12,163,583,163)
    return d.figure('Read one group at a time. The denominator is every mark in that group. If you look only at long delivery times, you miss all 52 green circles in the second group.')


def audit_gaps():
    d=Diagram('audit-histogram','Audit minus system in percentage points. From −5 to 11 the eight two-point bins contain 3, 10, 5, 7, 2, 2, 0 and 1 stores. S079 is the single store in the last bin.',314)
    d.label(18,27,'Stores',21,INK,'start')
    d.label(586,27,'S079    +9.29 points',21,RUST,'end')
    for v in [0,5,10]:
        y=230-17*v
        d.label(43,y+7,str(v),19,MUTED,'end')
        d.line(56,y,570,y)
    for i,count in enumerate((3,10,5,7,2,2,0,1)):
        x=58+64*i
        if count:
            d.box(x+1,230-count*17,62,count*17,BLUE if i!=7 else RUST,1)
        d.label(x+32,223-count*17,str(count),18,INK,halo=True)
    for i in range(9):
        d.label(58+64*i,256,str(2*i-5).replace('-','−'),19,MUTED)
    d.line(218,39,218,115,GREEN,2.5,'4 6')
    d.line(218,147,218,230,PAPER,3,'4 6')
    d.label(218,27,'Zero',19,GREEN)
    d.arrow(538,43,538,179,RUST,2.5)
    d.label(300,300,'Audit − system (percentage points)',22,INK)
    return d.figure('Each bar counts stores in a two-point interval. The bin from −1 to under 1 can hold small differences of either sign as well as exact agreement. Even with a mean gap near zero, S079 deserves a closer look.')


def loss_curve():
    d=Diagram('slope-cost','Each slope gets its best intercept. Squared error is 854.61 at slope 0, 454.80 at 1, 386.39 at the minimum near 1.619 and 412.37 at 2.',322)
    # Profile the intercept so every trial line passes through the sample centre.
    best=1.618721619374507
    error=lambda b:386.39021178209015+178.69333333333333*(b-best)**2
    x=lambda b:77+153*b
    y=lambda loss:244-(loss-300)*.305
    d.label(15,25,'Sum of squared errors',21,INK,'start')
    for v in (300,500,700,900):
        d.label(66,y(v)+6,v,18,MUTED,'end')
        d.line(x(0),y(v),x(3.25),y(v))
    for s in range(4):
        d.label(x(s),271,s,20,MUTED)
        d.line(x(s),y(300),x(s),y(300)+5,MUTED)
    for i in range(80):
        a=i/25
        d.line(x(a),y(error(a)),x(a+.04),y(error(a+.04)),BLUE,4)
    d.line(x(best),y(error(best)),x(best),244,GREEN,2,'5 5')
    d.dot(x(best),y(error(best)),8,RUST)
    d.label(322,91,'Lowest error',21,INK)
    d.label(322,119,'386.39 at 1.619',22,RUST,halo=True)
    d.arrow(324,135,x(best),y(error(best))-15,RUST,2)
    d.label(302,312,'Trial slope (points per delivery day)',22,INK)
    return d.figure('Each trial line passes through the average delivery time and rate. Moving the slope in either direction from 1.619 increases the sum of squared errors across the 150 stores.')


def slope_uncertainty():
    d=Diagram('covariance-shift','For the urban slope add 0.01471 and 0.02593, then add twice the covariance, about −0.02965. The variance of the sum is 0.01099 and its square root is 0.105 points per day.',325)
    start=206
    scale=lambda v:start+8900*v
    a,b,c=.014709002396505822,.025933754224711298,-.01482563741068366
    d.label(12,25,'Variance of the urban slope',20,INK,'start')
    for y,label,lo,hi,amount,col in [
            (65,'Days',0,a,'0.01471',BLUE),
            (131,'Interaction',a,a+b,'+0.02593',BLUE),
            (197,'2 × covariance',a+b,a+b+2*c,'−0.02965',RUST),
            (263,'Together',0,a+b+2*c,'0.01099',GREEN)]:
        d.label(12,y+7,label,20,INK,'start')
        d.arrow(scale(lo),y,scale(hi),y,col,10,17)
        if y!=263:
            d.line(scale(hi),y+8,scale(hi),y+57,MUTED,2,'4 4')
        d.label((scale(hi)+scale(lo))/2,y-12,amount,19,col)
    d.line(start,45,start,273,INK,2)
    d.label(301,313,'Standard error = √0.01099 ≈ 0.105 points per day',20,GREEN)
    return d.figure('Start at zero. Add the first two variances, then move left by twice the size of the negative covariance. The green arrow measures the remaining variance. Take its square root to get a standard error.')


def train_and_validate():
    d=Diagram('validation-reversal','Among two candidate methods, quadratic has lower pooled training error, 2.756 versus 2.790. On later validation weeks, linear has lower error, 2.780 versus 2.800 points.',326)
    d.label(10,25,'RMSE in points',21,INK,'start')
    d.square(270,18,15,BLUE)
    d.label(289,25,'Training',20,BLUE,'start')
    d.dot(440,18,8,RUST)
    d.label(459,25,'Validation',20,RUST,'start')
    left,right=170,473
    y=lambda v:260-3300*(v-2.75)
    for tick in (2.75,2.77,2.79,2.81):
        d.line(72,y(tick),572,y(tick))
        d.label(62,y(tick)+6,f'{tick:.2f}',18,MUTED,'end')
    for x1,x2,a,b,c in [(left,right,2.79046548,2.75571124,BLUE),
                        (left,right,2.77980017,2.79974073,RUST)]:
        d.line(x1,y(a),x2,y(b),c,4)
        for x,v in [(x1,a),(x2,b)]:
            if c==BLUE:
                d.square(x,y(v),15,c)
            else:
                d.dot(x,y(v),8,c)
            d.label(x-18 if x==left else x+18,y(v)+7,f'{v:.3f}',20,c,'end' if x==left else 'start',halo=True)
    d.label(left,301,'Linear',22,INK)
    d.label(right,301,'Quadratic',22,INK)
    return d.figure('Read the squares first. The quadratic model fits the training rows more closely. Now read the circles. On later weeks its error is 0.020 points higher. The zoomed scale makes this small reversal visible.')


def lottery_pairs():
    d=Diagram('lottery-pairs','With two of four stores assigned, six equally likely pairs give treated minus control gaps of −2.5, −1, −1, 0.5, 0.5 and 2. Their mean is −0.25.',309)
    x=lambda value:352+83*value
    d.label(11,24,'Pair',20,MUTED,'start')
    d.label(576,24,'Treated − control',20,MUTED,'end')
    d.line(x(0),39,x(0),249,INK,2)
    d.line(x(-.25),39,x(-.25),249,RUST,2,'4 4')
    for i,(pair,v) in enumerate([('0, 1',-2.5),('0, 2',-1),('0, 3',-1),('1, 2',.5),('1, 3',.5),('2, 3',2)]):
        y=54+i*36
        d.label(11,y+7,pair,20,INK,'start')
        d.line(x(0),y,x(v),y,BLUE,5)
        d.dot(x(v),y,7,BLUE)
        d.label(x(v)+(-15 if v<0 else 15),y+6,str(v).replace('-','−'),20,BLUE,'end' if v<0 else 'start')
    d.label(215,24,'Average −0.25',20,RUST)
    d.label(352,271,'0',18,INK)
    d.label(205,293,'Lower with treatment',19,BLUE)
    d.label(484,293,'Higher',19,BLUE)
    return d.figure('The pair names use Python positions 0 to 3. One draw can give a gap of +2 even though the average over all six draws is −0.25. In this example a negative gap means fewer shortages.')


def population_mix():
    d=Diagram('target-mix','The long-lead group has the larger observed gap. The share on long waits is 12 of 26 for adopters, 18 of 50 for all stores and 6 of 24 for nonadopters. The corresponding gaps are 2.639, 2.512 and 2.375 percentage points.',310)
    d.label(12,24,'Long wait',20,BLUE,'start')
    d.label(12,51,'3.311 points',20,BLUE,'start')
    d.label(274,24,'Short wait',20,GREEN)
    d.label(274,51,'2.063 points',20,GREEN)
    d.label(586,24,'Weighted gap',20,INK,'end')
    d.label(586,51,'in points',20,MUTED,'end')
    for i,(population,slow,total) in enumerate([('Adopters',12,26),('All stores',18,50),('Nonadopters',6,24)]):
        y=93+i*80
        w=slow/total
        d.label(11,y,population,20,INK,'start')
        d.label(11,y+25,f'{slow} of {total} long',18,MUTED,'start')
        d.box(184,y-14,252*w,39,BLUE,3)
        d.box(184+252*w,y-14,252*(1-w),39,GREEN,3)
        d.line(184+252*w,y-13,184+252*w,y+24,PAPER,3)
        d.label(184+126*w,y+12,slow,20,PAPER)
        d.label(310+126*w,y+12,total-slow,20,PAPER)
        d.label(525,y+14,f'{w*3.31101190+(1-w)*2.06278345:.3f}',25,INK)
    return d.figure('Each bar represents a different population. The numbers are store counts. Within-group gaps stay fixed. Changing the share of long waits alone changes the answer, even before you ask whether the gaps are causal.')


def rollout_counterfactual():
    d=Diagram('rollout-calculation','Adopters go from 13.73% to 10.39%. The comparison group goes from 10.36% to 11.60%. Applying that rise to adopters gives a hypothetical 14.97%. With unrounded rates the implied reduction rounds to 4.59 percentage points.',344)
    y=lambda pct:264-(pct-10)*43
    before,after=153,375
    ca,cb,ta,tb=10.357142857,11.596428571,13.732142857,10.385714286
    hypothetical=ta+cb-ca
    d.label(151,26,'Before',21,INK)
    d.label(375,26,'After',21,INK)
    for v in (10,12,14):
        d.line(69,y(v),403,y(v))
        d.label(56,y(v)+6,f'{v}%',18,MUTED,'end')
    d.line(before,y(ca),after,y(cb),BLUE,4)
    d.line(before,y(ta),after,y(tb),GREEN,4)
    d.line(before,y(ta),after,y(hypothetical),RUST,3,'7 7')
    for x,v,color,offset in [(before,ta,GREEN,-16),(before,ca,BLUE,32),(after,cb,BLUE,-15),(after,tb,GREEN,31)]:
        if color==BLUE:
            d.square(x,y(v),14,color)
        else:
            d.dot(x,y(v),8,color)
        d.label(x,y(v)+offset,f'{v:.2f}%',19,color,halo=True)
    d.dot(after,y(hypothetical),7,PAPER,RUST,3)
    d.label(524,26,'14.97%',22,RUST)
    d.label(524,55,'no alerts',19,RUST)
    d.line(389,y(hypothetical),456,y(hypothetical),RUST,2,'4 5')
    d.line(389,y(tb),456,y(tb),GREEN,2,'4 5')
    d.arrow(452,y(hypothetical)+4,452,y(tb)-3,INK,2.5)
    d.label(520,141,'4.59',23,INK)
    d.label(520,175,'points',20,INK)
    d.dot(37,322,7,GREEN)
    d.label(55,329,'Adopters',19,GREEN,'start')
    d.square(203,322,13,BLUE)
    d.label(220,329,'Comparison',19,BLUE,'start')
    d.line(389,322,427,322,RUST,3,'6 5')
    d.label(440,329,'Assumed',19,RUST,'start')
    return d.figure('In the rollout data, the comparison group gets worse. Add its 1.239-point rise to the adopters’ starting rate. The dashed path assumes they would have faced that rise without alerts. Use unrounded rates to get the 4.59-point gap.')


TRACES = {1:repairs, 2:risk_grid, 3:audit_gaps, 4:loss_curve, 5:slope_uncertainty,
          6:train_and_validate, 7:lottery_pairs, 8:population_mix, 9:weeks_to_store, 10:rollout_counterfactual}


def trace_data(n):
    return TRACES[n]()


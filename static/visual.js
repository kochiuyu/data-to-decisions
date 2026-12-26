// A small diagram for each short worked example. No axes or denominators move
// when the learner changes a setting. Rates are in percent, gaps in points.
function illustrate(n, v) {
  const green='#10634e', rust='#9c411c', blue='#265b7e', ink='#173e35'
  const grey='#506860', grid='#c1d2c7', paper='#fffef8', mint='#e5f4e9', peach='#fff0df'
  const line=(a,b,c,d,color=ink,dash='',sw=2.5)=>'<line x1="'+a+'" y1="'+b+'" x2="'+c+'" y2="'+d+'" stroke="'+color+'" stroke-width="'+sw+'" stroke-dasharray="'+dash+'"/>'
  const dot=(x,y,r=4.5,fill=green,stroke='none',sw=1.6)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+fill+'" stroke="'+stroke+'" stroke-width="'+sw+'"/>'
  const box=(x,y,w,h,fill=paper,stroke='none',r=5,sw=1.4)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+fill+'" stroke="'+stroke+'" rx="'+r+'" stroke-width="'+sw+'"/>'
  const square=(x,y,color=rust,r=5,stroke='none')=>box(x-r,y-r,2*r,2*r,color,stroke,1.4)
  const tag=(x,y,label,color=ink,anchor='middle',size=15,weight=600)=>'<text x="'+x+'" y="'+y+'" fill="'+color+'" text-anchor="'+anchor+'" font-size="'+size+'" font-weight="'+weight+'">'+label+'</text>'
  const row=(x,y,label,color=ink,size=15)=>tag(x,y,label,color,'start',size)
  const arrow=(x,y,a,b,c=ink)=>{
    const rad=Math.atan2(b-y,a-x),p=8*Math.cos(rad),q=8*Math.sin(rad)
    return line(x,y,a-p*.7,b-q*.7,c,'',2)+'<polygon fill="'+c+'" points="'+a+','+b+' '+(a-p+q*.5)+','+(b-q-p*.5)+' '+(a-p-q*.5)+','+(b-q+p*.5)+'"/>'
  }
  const svg=(h,s,alt)=>'<svg class="sketch" viewBox="0 0 320 '+h+'" role="img" aria-label="'+alt+'" xmlns="http://www.w3.org/2000/svg">'+s+'</svg>'
  const note=(s)=>'<p class="sketch-key">'+s+'</p>'
  const percent=x=>+(x.toFixed(1))+'%'
  // Keep the prediction visible before any number is chosen. Use the
  // same colours, directions and units as the revealed result.
  if(v===null){
    let art='',alt='',ask='',h=88
    if(n===1){
      art=tag(96,15,'Daily checks',grey)+tag(244,15,'Empty / all',grey)
      ;[[39,2,'A'],[73,3,'B']].forEach(([y,k,shop])=>{
        art+=row(7,y+5,shop,ink,17)
        for(let i=0;i<(k===2?10:3);i++)art+=i<k?square(37+i*14,y):dot(37+i*14,y,4.5,paper,green)
        if(k===3)art+=line(78,y,145,y,grey,'4 4',1.8)+tag(163,y+5,'?',grey,'middle',18)
        art+=tag(244,y+6,k===2?'2 / 10':'3 / ?',ink,'middle',19,750)
      })
      alt='Shop A had two empty checks in ten days. B had three empty checks in an unknown number of days.'
      ask='Squares mark empty checks. Choose how many days B checked.'
    }
    if(n===2){
      h=101
      for(let i=0;i<50;i++){
        const x=15+15*(i%10),y=15+17*Math.floor(i/10)
        art+=i<4?square(x,y):i<20?dot(x,y):dot(x,y,4.5,paper,grey)
      }
      art+=row(173,18,'20 late',green)+row(173,39,'4 then empty',rust)
        +line(9,49,308,49,grid,'',1.4)+row(173,78,'30 on time',grey)
      alt='Among 50 deliveries, 20 were late and 30 on time. Four of the late deliveries were followed by an empty shelf.'
      ask='The four squares stay. Would you divide by 50 deliveries or by 20?'
    }
    if(n===3){
      const x=p=>182+55*(p-12)
      for(let p=10;p<=14;p++)art+=tag(x(p),16,p+'%',grey,'middle',14)
      art+=line(x(12),23,x(12),84,grey,'3 4',1.3)
      ;[[2,38,'25',green],[1,73,'Goal',rust]].forEach(([m,y,label,c])=>{
        art+=tag(54,y+5,label,c,'end',16)+line(x(12-m),y,x(12+m),y,c,'',3)
          +line(x(12-m),y-6,x(12-m),y+6,c,'',2)+line(x(12+m),y-6,x(12+m),y+6,c,'',2)+dot(x(12),y,4.3,c)
      })
      alt='The 25-store audit spans 10 to 14 percent. The goal spans 11 to 13 percent. Both have centre 12 percent.'
      ask='The goal is half as wide. Predict a sample size, then try it.'
    }
    if(n===4){
      h=116
      art=tag(136,17,'Observed',rust)+tag(249,17,'Forecast',green)
      ;[[48,1],[91,3]].forEach(([y,k])=>{
        art+=row(11,y+5,k===1?'1 day':'3 days',grey)
        art+=box(90,y-16,92,32,peach,rust)+tag(136,y+6,'10%',rust,'middle',17)
        art+=box(203,y-16,92,32,mint,green)+tag(249,y+6,'?',green,'middle',18)
      })
      alt='Both stores observed 10 percent. The one-day and three-day forecasts are unknown.'
      ask='Start at 6% and add two points for each day. Choose a wait to see the gap.'
    }
    if(n===5){
      h=107
      art=tag(131,16,'2 days',grey)+tag(261,16,'3 days',grey)
      ;[[45,'Outside',green],[86,'City',rust]].forEach(([y,label,c])=>{
        art+=row(7,y+5,label,c)+tag(131,y+6,'10%',c,'middle',17,720)
          +arrow(167,y,220,y,c)+tag(261,y+6,'?',c,'middle',18,720)
      })
      alt='Both locations start at 10 percent with two days of waiting. Their forecasts after another day are unknown.'
      ask='The shops start together. Predict which rate will rise faster.'
    }
    if(n===6){
      h=114
      art=tag(192,17,'Each box is one shop-day',grey)
      ;[43,76].forEach((y,j)=>{
        art+=row(8,y+5,'Shop '+(j+1),ink)
        for(let i=0;i<7;i++)art+=square(96+i*32,y,paper,10,grey)+tag(96+i*32,y+5,'?',grey,'middle',14)
      })
      art+=tag(191,109,'7 days per shop',green)
      alt='Two rows of seven unfilled boxes. Each row is one selected shop. Results for both forecasts are still hidden.'
      ask='One week, two picks per list. Predict the maximum possible count, then reveal a list.'
    }
    if(n===7){
      h=85
      art=tag(160,16,'20 offered',ink)+line(158,22,95,35,green,'',1.8)+line(162,22,251,35,rust,'',1.8)
      for(let i=0;i<20;i++)art+=i<12?dot(15+i*14,48,5,green):square(204+(i-12)*14,48,rust,5)
      art+=tag(92,77,'12 used it',green)+tag(253,77,'8 did not',rust)
      alt='Twenty stores received offers. Twelve used the service and eight did not.'
      ask='The lottery chose the 20. Who decided which 12 used the service?'
    }
    if(n===8){
      h=86
      const points=[53,160,267]
      art=arrow(16,40,307,40,grey)
      ;[['Before','Wait'],['Decision','Sign-up'],['After','Order time']].forEach(([when,term],j)=>{
        art+=tag(points[j],21,when,grey)+dot(points[j],40,5,green)+tag(points[j],72,term,ink,'middle',16)
      })
      alt='Timeline. Delivery waits were known before sign-up. Order timing can change after sign-up.'
      ask='The arrow shows time. Which difference could already have influenced sign-up?'
    }
    if(n===9){
      h=90
      ;[51,154,257].forEach((x,j)=>{
        art+=tag(x,17,'Pair '+(j+1),grey)+box(x-43,32,86,42,j===2?peach:mint,j===2?rust:green)
          +tag(x,59,j===2?'C · 9%':'B · 12%',j===2?rust:green,'middle',16,740)
      })
      alt='Three matching cards read B 12 percent, B 12 percent and C 9 percent.'
      ask='Start at 12%, then change B. Predict how many cards will change.'
    }
    if(n===10){
      h=102
      art=tag(136,17,'Before',grey)+tag(266,17,'After',grey)
      ;[[45,'Alerts','18%','11%',green],[83,'Others','13%','?',blue]].forEach(([y,label,a,b,c])=>{
        art+=row(7,y+5,label,c)+tag(136,y+6,a,c,'middle',17,720)
          +arrow(171,y,225,y,c)+tag(266,y+6,b,c,'middle',17,720)
      })
      alt='Alert shops went from 18 to 11 percent. Other shops started at 13 percent. Their later rate is unknown.'
      ask='Change the drop at the other shops. What part of the seven points is left?'
    }
    return '<div class="prediction-picture">'+svg(h,art,alt)+note(ask)+'</div>'
  }
  if (n===1) {
    const rate=300/v
    let art=square(16,15)+row(28,20,'Empty',rust)+dot(145,15,4.5,paper,green)+row(157,20,'In stock',green)
    ;[[10,2,54,'A'],[v,3,97,'B']].forEach(([days,count,y,name])=>{
      const pct=100*count/days
      art+=row(7,y+5,name,ink,18)
      for(let j=0;j<days;j++){
        const x=37+(j%10)*14,cy=y+Math.floor(j/10)*14
        art+=j<count?square(x,cy,rust,5):dot(x,cy,4.5,paper,green)
      }
      art+=tag(202,y+5,count+' / '+days,grey)+tag(313,y+6,percent(pct),ink,'end',18,750)
    })
    art+=line(6,76,314,76,grid,'',1.3)
    return svg(151,art,'A has 2 empty checks in 10, or 20%. B has 3 in '+v+', or '+percent(rate)+'.')+
      note('One mark per daily check. Count the squares, then count all the marks for that shop.')
  }
  if (n===2) {
    const count=v?20:50
    let art=box(5,6,155,v?36:89,mint,green,7,2)
    for (let j=0;j<50;j++) {
      const x=15+15*(j%10),y=17+17*Math.floor(j/10)
      art+=j<4?square(x,y):j<20?dot(x,y):dot(x,y,4.5,paper,v?'#8b9c93':grey)
    }
    art+=row(172,19,'20 late',green)+row(172,38,'4 of these empty',rust,14)
       +row(172,69,'30 on time',grey)+row(172,87,v?'Set aside':'Also counted',grey,14)
       +tag(160,125,'4 ÷ '+count+' = '+400/count+'%',ink,'middle',20,750)
    return svg(136,art,'The four squares are late deliveries followed by an empty shelf. The outlined group contains '+count+' deliveries. The fraction is '+400/count+'%.')+
      note('Divide by the number inside the box. The four squares mark late deliveries followed by an empty shelf. We have no shelf counts for the 30 on-time deliveries.')
  }
  if (n===3) {
    const m=10/Math.sqrt(v),x=rate=>182+55*(rate-12)
    let art=box(x(11),26,110,93,mint,'none',0)+line(182,27,182,120,green,'3 4',1.6)
    for(let p=10;p<=14;p++)art+=tag(x(p),17,p+'%',grey,'middle',14)
    const marks=v===25?[[25,55],['Goal',99]]:[[25,40],[v,74],['Goal',108]]
    marks.forEach(([q,y])=>{
      const focus=q===v,w=q==='Goal'?1:10/Math.sqrt(q)
      const a=x(12-w),b=x(12+w),color=focus?green:q==='Goal'?rust:grey
      art+=tag(54,y+5,q,color,'end',16)+line(a,y,b,y,color,'',focus?5:2.2)
          +line(a,y-6,a,y+6,color,'',2)+line(b,y-6,b,y+6,color,'',2)
          +dot(x(12),y,focus?5:3,color)
    })
    const result=percent(12-m)+' to '+percent(12+m)
    art+=tag(160,150,v+' stores · '+result,green,'middle',17,750)
    let trials=line(156,6,156,111,ink,'3 4',1.5)+tag(156,130,'True mean · 12%')
    const means=[-0.7,0,1.15,0.3].map(z=>12+z*m)
    means.forEach((a,j)=>{
      const px=156+31*(a-12),y=16+26*j,miss=Math.abs(a-12)>m,c=miss?rust:green
      trials+=line(px-31*m,y,px+31*m,y,c)+(miss?square(px,y,c):dot(px,y,4.5,c))
    })
    return svg(162,art,'The goal is 11% to 13%. At '+v+' stores the range is '+result+'.')+
       '<details><summary>What if we repeated the audit?</summary>'+
       svg(140,trials,'Three ranges include 12%. The third, marked by a square, misses it.')+
       '<p>Imagine the true mean is 12%. Four illustrative audits give '+means.map(a=>a.toFixed(1)+'%').join(', ')+'. Centre a range on each estimate using the selected margin. The third range misses 12%. The square marks that estimate.</p><p>These four examples deliberately include a miss. If the assumptions hold, a 95% method covers the true mean in about 95 out of every 100 random audits over many repetitions.</p></details>'
  }
  if (n===4) {
    const x=k=>54+80*k,y=p=>128-(p-6)*14
    const fit=6+2*v,gap=10-fit
    let art=dot(15,13,5,green)+row(27,18,'Forecast',green)+square(156,13)+row(168,18,'Observed',rust)
    for(let p=6;p<=12;p+=2)art+=tag(42,y(p)+5,p+'%',grey,'end',14)+line(49,y(p),304,y(p),grid,'',1)
    art+=line(x(0),y(6),x(3),y(12),green,'',3)
    for(let k=0;k<=3;k++)art+=tag(x(k),152,k+'d',k===v?ink:grey,'middle',15,k===v?800:500)
    art+=line(x(v),y(10),x(v),y(fit),rust,'3 2',2.5)
        +square(x(v),y(10),rust,6.5)+dot(x(v),y(fit),gap?5:3.7,green,paper)
    const diff=gap>0?'+'+gap:gap<0?'−'+Math.abs(gap):'0'
    return svg(161,art,'At '+v+' days, the forecast is '+fit+'%. The observed 10% is '+diff+' points from the line.')+
       note('Observed 10% − forecast '+fit+'% = <strong>'+diff+' points</strong>')
  }
  if (n===5){
    const x=k=>58+111*k,y=p=>147-(p-10)*27
    const a=10+1.5*v,b=10+1.8*v
    let art=dot(16,14,5,green)+row(29,19,'Outside',green)+square(158,14)+row(170,19,'City',rust)
    for(let p=10;p<=14;p+=2)art+=tag(45,y(p)+4,p+'%',grey,'end',14)+line(56,y(p),306,y(p),grid,'',1.2)
    art+=line(x(v),y(14),x(v),y(10),grey,'3 4',1.5)
        +line(x(0),y(10),x(2),y(13),green,'',2.4)+line(x(0),y(10),x(2),y(13.6),rust,'7 4',2.7)
    for(let k=0;k<=2;k++)art+=tag(x(k),172,k===0?'Start':'+'+k+'d',k===v?ink:grey,'middle',15,k===v?800:500)
    art+=square(x(v),y(b),rust,5.6)+dot(x(v),y(a),v?4.5:3.6,green,paper,1.3)
    return svg(182,art,'For '+v+' extra days beyond a two-day wait, the city forecast is '+percent(b)+' and the outside forecast is '+percent(a)+'.')+
      note('After '+(v+2)+' days in total · Outside '+percent(a)+' · City '+percent(b))
  }
  if (n===6) {
    const visible=v===2?['A','B']:[v===0?'A':'B']
    let art=square(20,14)+row(33,19,'Shortage',rust)+square(160,14,paper,5,green)+row(173,19,'No shortage',green)
    visible.forEach((label,j)=>{
      const counts=label==='A'?[7,5]:[6,3],y=47+67*j
      art+=row(8,y+16,'List '+label,ink,16)
      counts.forEach((q,i)=>{
        for(let k=0;k<7;k++)art+=square(77+k*19,y+i*21,k<q?rust:paper,7,k<q?'none':green)
      })
      art+=tag(261,y+5,counts.join(' + '),grey)
          +tag(261,y+27,counts[0]+counts[1]+' of 14',ink,'middle',17,750)
    })
    if(v===2)art+=line(6,92,312,92,grid,'',1.4)
    const desc=visible.map(x=>x==='A'?'List A covers 7 plus 5, or 12 of 14 shop-days.':'List B covers 6 plus 3, or 9 of 14 shop-days.').join(' ')
    return svg(v===2?155:89,art,desc)+note('One row per shop. The seven squares show totals for a week, grouped by outcome. The dates are unknown.')+
      '<details><summary>Which weeks can choose the forecast?</summary><p>Fit each rule on past weeks. Compare them on later weeks to choose a rule. Save the last weeks for one final test. Looking at those results while choosing a rule would make the test less informative.</p></details>'
  }
  if (n===7) {
    const selected=v===0?20:12,pct=v===0?11:9
    let art=box(8,6,v===0?304:184,72,mint,green,8,2)
    for(let i=0;i<20;i++) {
      const used=i<12,x=used?28+27*(i%6):211+27*((i-12)%4),y=19+(Math.floor((used?i:i-12)/(used?6:4)))*21
      art+=used?dot(x,y,6.5,green):square(x,y,v?paper:rust,6.5,rust)
    }
    art+=tag(96,67,'12 users',green)+tag(253,67,'8 others',rust)
        +tag(84,108,'No offer',grey)+tag(231,108,v?'Users only':'All offered',grey)
        +tag(84,139,'14%',ink,'middle',23,750)+tag(231,139,pct+'%',ink,'middle',23,750)
        +line(158,96,158,144,grid,'',1.3)
    return svg(152,art,selected+' of 20 offered stores are included. Compare '+pct+'% with 14% for those without an offer.')+
      note('The box includes '+selected+' of the 20 shops offered reminders. The eight squares are the shops that ignored them.')+
      '<details><summary>What rate did the other eight shops have?</summary><p>Give each shop equal weight and use the stated rates as exact values. The mean for all 20 was 11%. Their rates add up to 20 × 11 = 220. The 12 users contribute 12 × 9 = 108. That leaves 220 − 108 = 112 for the eight others, or 112 ÷ 8 = 14% on average.</p><p>This happens to equal the no-offer average. Would those same eight shops have had a 14% rate without an offer? We never saw that outcome for them.</p></details>'
  }
  if (n===8) {
    const node=(x,y,w,name,active)=>{
      const body=box(x,y,w,34,active?mint:paper,active?green:grey,7,active?3:1.4)+tag(x+w/2,y+22,name,active?green:ink)
      return active?body+box(x-4,y-4,w+8,42,'none',green,9,1.5):body
    }
    let art=arrow(110,42,50,91,blue)+arrow(210,42,265,91,blue)
       +arrow(50,128,108,v===2?161:166,rust)+arrow(212,v===2?161:166,268,128,rust)
       +node(103,7,114,'Prior wait',v===1)
       +node(4,92,97,'Sign-up',false)+node(210,92,106,'Shortages',false)
       +node(96,167,128,'Order timing',v===2)
    const explanation=['No variable held fixed.','Hold the earlier wait fixed.','Hold order timing fixed.'][v]
    return svg(209,art,'Prior wait can affect both sign-up and shortages. Sign-up may affect shortages through order timing. '+explanation)+
      note(v?'The double border marks the factor held fixed. Which path does it block?':'Read each arrow from cause to possible effect. Neither path is blocked.')
  }
  if (n===9) {
    let art=''
    ;[51,154,257].forEach((x,j)=>{
       art+=tag(x,19,'Pair '+(j+1),grey)+box(x-43,66,86,37,j===2?peach:mint,j===2?rust:green)
          +tag(x,90,(j===2?'C · 9%':'B · '+v+'%'),j===2?rust:green,'middle',16,740)
    })
    art+=line(8,40,197,40,green,'',1.5)+arrow(51,39,51,64,green)+arrow(154,39,154,64,green)
       +tag(103,37,'B used twice',green,'middle',14,750)+arrow(257,30,257,64,rust)
       +tag(160,133,'('+v+'% + '+v+'% + 9%) ÷ 3 = '+((2*v+9)/3)+'%',ink,'middle',18,750)
    return svg(145,art,'The same shop B supplies two rates of '+v+'%. C supplies one of 9%. The average across three pairs is '+((2*v+9)/3)+'%.')
  }
  if (n===10) {
    const x1=54,x2=179,y=p=>24+11*(18-p)
    const expected=18-v,other=13-v
    let art=tag(43,y(18)+5,'18%',green,'end')+tag(43,y(13)+5,'13%',blue,'end')
       +line(x1,y(13),x2,y(other),blue,'',2.5)+line(x1,y(18),x2,y(11),green,'',v===7?5:3.2)
       +line(x1,y(18),x2,y(expected),rust,'6 5',2.6)
       +dot(x1,y(18),5,green)+square(x1,y(13),blue)+square(x2,y(other),blue)
       +dot(x2,y(expected),6,paper,rust,2)+dot(x2,y(11),v===7?3.8:5,green)
    const py=y(expected)-(v===7?13:0),ay=y(11)+(v===3?-5:v===7?10:0),oy=y(other)+(v===3?8:0)
    ;[[expected,py,'assumed',rust],[11,ay,'actual',green],[other,oy,'others',blue]].forEach(([pct,labelY,name,c])=>{
       art+=line(x2+7,y(pct),x2+18,labelY,c,'',1.4)+row(x2+23,labelY+5,pct+'% '+name,c,15)
    })
    art+=tag(x1,185,'Before',grey)+tag(x2,185,'After',grey)
    return svg(195,art,'Other shops go from 13% to '+other+'%. Alert shops go from 18% to 11%. Applying the other shops’ drop gives '+expected+'% without alerts.')+
      note('The dashed line starts at 18% and copies the other shops’ change. It shows what we assume would have happened to the alert shops without alerts. Its gap from 11% is '+(7-v)+' percentage points.')
  }
  return ''
}
